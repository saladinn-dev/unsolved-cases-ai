#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
Fix All Audio Narrations (Single Voice Narrator Tool)
=============================================================================
Regenerates full-length, authentic Central Kurdish (Sorani) audio stories
for all archive cases using Google Gemini TTS with a STRICT Single-Voice
Narrator architecture (Single Turn, Single Text Block, Algenib male voice).

Key Features:
  1. SINGLE TEXT BLOCK (Single Turn):
     Unifies title, synopsis, detailed investigation, facts, and theories
     into ONE cohesive Kurdish text block inside a single user input turn.
     Eliminates multi-segment paragraph splitting so the Gemini TTS model
     never interprets the text as a multi-party dialogue or alternates voices.

  2. EXCLUSIVE SINGLE VOICE CONFIGURATION:
     Explicitly configures the deep, resonant documentary male voice:
       "generation_config": {
         "speech_config": [
           { "voice": "Algenib" }
         ]
       }

  3. ADVANCED KURDISH PURIFICATION:
     - Normalizes Persian characters and zero-width non-joiners (ZWNJ).
     - Translates numbers and dates (both Arabic-Indic and Latin) into spoken Kurdish words.
     - Replaces foreign loanwords (Arabic, Persian, Turkish).
     - Expands acronyms (FBI -> ئێف بی ئای, DNA -> دی ئێن ئەی, etc.).
     - Strips Latin characters to prevent model language drift.
     - Strictly enforces military translation: "سەربازێکی دێرین" (never "پێشمەرگە" for foreign veterans).

  4. PRODUCTION RESILIENCE:
     - Multi-key rotation across all GEMINI_API_KEY_* environment variables.
     - Automatic model fallback from gemini-3.8-flash-tts to gemini-3.8-flash-lite-tts on 429 rate limits.
     - Atomic updates to data/cases.json, data/cases.js, data.js, and data/cases/{id}.json.
     - CLI options: --all, --case <id>, --force, --limit <n>, --delay <sec>, --dry-run, --list.
=============================================================================
"""

from __future__ import annotations

import argparse
import base64
import json
import logging
import os
import re
import sys
import time
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Set UTF-8 encoding for Windows terminal output
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Ensure project root is in sys.path
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

# Import core modules and helpers from agent.py
try:
    from agent import (
        BASE_DIR,
        DATA_AUDIO_DIR,
        DATA_CASES_DIR,
        DATA_CASES_JS,
        DATA_CASES_JSON,
        DATA_DIR,
        DATA_JS,
        GEMINI_TTS_ENDPOINT,
        GEMINI_TTS_FALLBACK_MODEL,
        GEMINI_TTS_PRIMARY_MODEL,
        GEMINI_TTS_STYLE,
        GEMINI_TTS_VOICE,
        build_full_audio_script,
        get_all_gemini_api_keys,
        purify_all_cases_in_dataset,
        purify_case_object,
        purify_kurdish_for_tts,
        update_case_audio_in_datasets,
    )
except ImportError as imp_err:
    print(f"[FATAL] Failed to import agent.py modules: {imp_err}")
    sys.exit(1)

import requests
from dotenv import load_dotenv

# Setup clean colorful logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("fix_audio")

_key_idx: int = 0


def get_audio_duration_seconds(audio_path: Path) -> float:
    """Returns the duration of a WAV file in seconds, or 0.0 if not readable."""
    if not audio_path.exists() or audio_path.suffix.lower() != ".wav":
        return 0.0
    try:
        with wave.open(str(audio_path), "rb") as w:
            return w.getnframes() / float(w.getframerate())
    except Exception:
        return 0.0


def synthesize_single_voice_tts(
    story_text: str,
    output_path: Path,
    voice: str = "Algenib",
    style: str = GEMINI_TTS_STYLE,
) -> bool:
    """
    Synthesizes speech using Google's official Gemini TTS REST API strictly
    as a Single Turn with a Single Text Block and a single Algenib voice.

    Guarantees:
      - All case sections are inside ONE text element.
      - Exactly ONE user turn in 'input'.
      - Exactly ONE voice 'Algenib' in generation_config.speech_config.
      - No speaker switching or dialog simulation.
    """
    global _key_idx

    keys = get_all_gemini_api_keys()
    if not keys:
        log.error("هیچ Gemini API Key یەک لە ناو فایلی .env یان سیستەمدا نەدۆزرایەوە!")
        return False

    story_text = purify_kurdish_for_tts(story_text).strip()
    if not story_text or len(story_text) < 5:
        log.warning("دەقی دۆسیەکە زۆر کورتە یان بەتاڵە.")
        return False

    content_item: Dict[str, Any] = {
        "type": "text",
        "text": story_text,
    }
    if style:
        content_item["annotations"] = [{
            "type": "speech_metadata",
            "style": style,
        }]

    models_to_try = [GEMINI_TTS_PRIMARY_MODEL, GEMINI_TTS_FALLBACK_MODEL]

    for model_name in models_to_try:
        num_keys = len(keys)
        switched_to_fallback = False

        for _ in range(num_keys):
            active_key = keys[_key_idx % num_keys]
            _key_idx += 1

            headers = {
                "x-goog-api-key": active_key,
                "Content-Type": "application/json",
            }
            payload = {
                "model": model_name,
                "input": [{
                    "type": "user_input",
                    "content": [content_item],
                }],
                "response_format": {"type": "audio"},
                "generation_config": {
                    "speech_config": [
                        {"voice": voice or "Algenib"}
                    ]
                }
            }

            key_masked = active_key[:6] + "..." + active_key[-4:]
            log.info(
                "داواکاری Gemini TTS (%s, voice: %s, Single Turn, Key: %s, %d پیت)...",
                model_name,
                voice or "Algenib",
                key_masked,
                len(story_text),
            )

            try:
                resp = requests.post(
                    GEMINI_TTS_ENDPOINT,
                    headers=headers,
                    json=payload,
                    timeout=180,
                )

                if resp.status_code == 200:
                    data = resp.json()
                    audio_b64 = None
                    steps = data.get("steps", [])
                    for step in steps:
                        if step.get("type") == "model_output":
                            for item in step.get("content", []):
                                if item.get("type") == "audio":
                                    audio_b64 = item.get("data")
                                    break
                        if audio_b64:
                            break

                    if audio_b64:
                        wav_bytes = base64.b64decode(audio_b64)
                        if len(wav_bytes) > 500:
                            output_path.parent.mkdir(parents=True, exist_ok=True)
                            output_path.write_bytes(wav_bytes)
                            log.info(
                                "✔ فایلی دەنگیی WAV دروستکرا بە سەرکەوتوویی (%d بایت, مۆدێل: %s): %s",
                                len(wav_bytes),
                                model_name,
                                output_path.name,
                            )
                            return True
                        else:
                            log.warning("بڕی بایتەکانی دەنگ زۆر کەمە (%d bytes).", len(wav_bytes))
                    else:
                        log.warning("وەڵامی Gemini TTS بەشی دەنگی (audio) تێدا نەبوو.")

                elif resp.status_code == 429:
                    log.warning(
                        "ڕێژەی سنووردارکراو (HTTP 429 Rate Limit) لەسەر مۆدێلی %s بە کلیل %s.",
                        model_name,
                        key_masked,
                    )
                    if model_name == GEMINI_TTS_PRIMARY_MODEL:
                        log.info("گۆڕینی ڕاستەوخۆ بۆ مۆدێلی یەدەگ: %s...", GEMINI_TTS_FALLBACK_MODEL)
                        switched_to_fallback = True
                        break
                    time.sleep(2)

                else:
                    log.warning(
                        "هەڵەی سێرڤەری Gemini TTS (کۆد %d): %s",
                        resp.status_code,
                        resp.text[:300],
                    )
                    time.sleep(1)

            except Exception as req_err:
                log.warning("هەڵە لە پەیوەندی کردن بە Gemini TTS: %s", req_err)
                time.sleep(1)

        if not switched_to_fallback and model_name == GEMINI_TTS_PRIMARY_MODEL:
            log.info("تەواوبوونی هەوڵەکان لەسەر مۆدێلی سەرەکی؛ تاقیکردنەوەی مۆدێلی دووەم %s...", GEMINI_TTS_FALLBACK_MODEL)

    log.error("دروستکردنی دەنگ سەرکەوتوو نەبوو پاش بەکارهێنانی هەموو کلیل و مۆدێلەکان.")
    return False


def fix_case_audio(
    case_data: Dict[str, Any],
    voice: str = "Algenib",
    force: bool = True,
    dry_run: bool = False,
) -> bool:
    """
    Generates a unified single-voice narration for a specific case and saves it to data/audio/{id}.wav.
    """
    case_id = case_data.get("id")
    title = case_data.get("title", case_id)
    if not case_id:
        return False

    clean_id = re.sub(r"[^a-zA-Z0-9_\-]", "_", case_id).strip("_") or "case_audio"
    target_wav_path = DATA_AUDIO_DIR / f"{clean_id}.wav"

    # Build continuous single story text
    full_script = build_full_audio_script(case_data)
    if not full_script or len(full_script.split()) < 5:
        log.warning("دەقی دۆسیەی '%s' زۆر کورتە بۆ دروستکردنی دەنگ.", case_id)
        return False

    word_count = len(full_script.split())
    char_count = len(full_script)

    if dry_run:
        log.info("[DRY RUN] دەقی ئامادەکراو بۆ دۆسیەی '%s' (%s):", title, clean_id)
        log.info("  ژمارەی وشە: %d | ژمارەی پیت: %d", word_count, char_count)
        log.info("  سەرەتای دەقەکە: %s...", full_script[:150].replace("\n", " "))
        log.info("  کۆتایی دەقەکە: ...%s", full_script[-150:].replace("\n", " "))
        return True

    log.info("دەستپێکردنی دروستکردنی دەنگ بۆ: '%s' (%s) [%d پیت, %d وشە]...", title, clean_id, char_count, word_count)

    success = synthesize_single_voice_tts(
        story_text=full_script,
        output_path=target_wav_path,
        voice=voice,
    )

    if success and target_wav_path.exists() and target_wav_path.stat().st_size > 1000:
        rel_path = f"data/audio/{target_wav_path.name}"
        duration = get_audio_duration_seconds(target_wav_path)
        log.info("✔ ماوەی فایلی دەنگ: %.1f چرکە | قەبارە: %.2f مێگابایت", duration, target_wav_path.stat().st_size / (1024 * 1024))
        update_case_audio_in_datasets(case_id, rel_path)
        return True

    return False


def list_cases_status():
    """Prints a clean status report of all cases in the dataset and their audio."""
    if not DATA_CASES_JSON.exists():
        print("Dataset data/cases.json not found!")
        return

    data = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
    all_cases: List[Tuple[str, Dict[str, Any]]] = []
    if data.get("featured"):
        all_cases.append(("Featured", data["featured"]))
    for c in data.get("cases", []):
        all_cases.append(("Case", c))

    print("\n" + "=" * 90)
    print(f"{'#':<4} {'جۆر':<9} {'ناسنامە (ID)':<40} {'ماوە (چرکە)':<12} {'قەبارە':<10} {'ناونیشان'}")
    print("=" * 90)

    for idx, (ctype, c) in enumerate(all_cases, 1):
        cid = c.get("id", "")
        title = c.get("title", "")[:35]
        audio_rel = c.get("audio_url") or c.get("narration_audio") or ""
        audio_path = BASE_DIR / audio_rel if audio_rel else None

        if audio_path and audio_path.exists():
            duration = get_audio_duration_seconds(audio_path)
            size_mb = f"{audio_path.stat().st_size / (1024 * 1024):.1f} MB"
            dur_str = f"{duration:.1f}s"
        else:
            dur_str = "نەبوو"
            size_mb = "0 MB"

        print(f"{idx:<4} {ctype:<9} {cid:<40} {dur_str:<12} {size_mb:<10} {title}")

    print("=" * 90)
    print(f"کۆی گشتی دۆسیەکان: {len(all_cases)}\n")


def parse_args():
    parser = argparse.ArgumentParser(
        description="نوێکردنەوەی دەنگی سەرجەم دۆسیەکان بە یەک بێژەری جێگیر (Gemini TTS Single Voice Narrator)."
    )
    parser.add_argument(
        "--all",
        action="store_true",
        default=True,
        help="نوێکردنەوەی هەموو دۆسیەکانی ناو ئەرشیڤ (بنەڕەتی: چالاکە).",
    )
    parser.add_argument(
        "--case",
        type=str,
        default=None,
        help="دیاریکردنی دۆسیەیەکی دیاریکراو بە ناسنامە یان کۆد (نموونە: cooper یان 040).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="سنووردارکردن بۆ ژمارەیەکی دیاریکراوی دۆسیەکان.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=2.5,
        help="ماوەی وەستان (بە چرکە) لە نێوان دۆسیەکان بۆ دوورکەوتنەوە لە Rate Limit (بنەڕەتی: 2.5).",
    )
    parser.add_argument(
        "--voice",
        type=str,
        default="Algenib",
        help="دەنگی بێژەری پیاو (بنەڕەتی: Algenib).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="پیشاندانی دەقە پاککراوەکان بەبێ پەیوەندیکردن بە Gemini TTS API.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="پیشاندانی خشتەی هەموو دۆسیەکان و دۆخی دەنگەکانیان.",
    )
    parser.add_argument(
        "--skip-purify",
        action="store_true",
        help="دەستپێکردن بەبێ خاوێنکردنەوەی دەقی دۆسیەکان.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.list:
        list_cases_status()
        return 0

    print("=" * 80)
    print("      ئامرازی نوێکردنەوەی دەنگەکان بە یەک دەنگی جێگیر (Single Voice Narrator)")
    print("      Google Gemini TTS: gemini-3.8-flash-tts | Voice: Algenib")
    print("=" * 80)

    # 1. Clean dataset text first unless skipped
    if not args.skip_purify and not args.dry_run:
        log.info("پاککردنەوەی دەقەکانی زمانی کوردی لە فایلەکانی داتاسێتدا...")
        purify_all_cases_in_dataset()

    if not DATA_CASES_JSON.exists():
        log.error("فایلی داتاسێت data/cases.json نەدۆزرایەوە!")
        return 1

    dataset_obj = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
    all_cases: List[Tuple[str, Dict[str, Any]]] = []

    featured = dataset_obj.get("featured")
    if featured and isinstance(featured, dict) and featured.get("id"):
        all_cases.append(("Featured", featured))

    for c in dataset_obj.get("cases", []):
        all_cases.append(("Case", c))

    # Filter for a specific case if requested
    if args.case:
        target = args.case.strip().lower()
        matched = []
        for ctype, c in all_cases:
            cid = str(c.get("id", "")).lower()
            code = str(c.get("code", "")).lower()
            if target == cid or target == code or target in cid:
                matched.append((ctype, c))
        if not matched:
            log.error("دۆسیەی '%s' لە ناو داتاسێتدا نەدۆزرایەوە!", args.case)
            return 1
        all_cases = matched

    if args.limit > 0:
        all_cases = all_cases[:args.limit]

    total_count = len(all_cases)
    log.info("ژمارەی ئەو دۆسیانەی نوێ دەکرێنەوە: %d دۆسیە", total_count)

    success_count = 0
    fail_count = 0

    for idx, (ctype, c) in enumerate(all_cases, 1):
        cid = c.get("id", "unknown")
        title = c.get("title", cid)
        print("\n" + "-" * 70)
        log.info("[%d/%d] پرۆسەکردنی (%s): %s (%s)", idx, total_count, ctype, title, cid)

        ok = fix_case_audio(
            case_data=c,
            voice=args.voice,
            force=True,
            dry_run=args.dry_run,
        )

        if ok:
            success_count += 1
            log.info("✔ دۆسیەی [%d/%d] بە سەرکەوتوویی تەواو بوو.", idx, total_count)
        else:
            fail_count += 1
            log.warning("✖ دۆسیەی [%d/%d] سەرکەوتوو نەبوو.", idx, total_count)

        if idx < total_count and not args.dry_run:
            log.info("وەستان بۆ ماوەی %.1f چرکە بۆ پاراستنی کوۆتا...", args.delay)
            time.sleep(args.delay)

    print("\n" + "=" * 80)
    log.info("تەواوبوونی پرۆسە: %d دۆسیە بە سەرکەوتوویی نوێکرانەوە، %d سەرکەوتوو نەبوون.", success_count, fail_count)
    print("=" * 80)
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

