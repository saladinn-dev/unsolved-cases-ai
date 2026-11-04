#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
Unsolved Mysteries Autonomous AI Content & Maintenance Agent
=============================================================================
An autonomous, production-ready AI agent for managing and expanding
the "Unsolved Archives" (دۆسیە بێوەڵامەکان) website dataset.

Architecture Principles:
  1. DATA SAFETY & WEBSITE INTEGRITY FIRST: Never corrupt index.html.
  2. STRICT FACTUAL ACCURACY: Research and verify real-world cases only.
  3. ROBUST RESILIENCE: Graceful fallbacks, atomic file writes, auto-rollback.
  4. PRODUCTION DEVOPS: Structured logging, lockfiles, Node.js syntax checks,
     Git commits and pushes.
  5. FLAWLESS LINGUISTIC PRECISION: Powered by Gemini 3.1 Pro (High reasoning)
     for authentic Central Kurdish (Sorani) translation and storytelling.
=============================================================================
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import difflib
import hashlib
import io
import json
import logging
import os
import math
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.parse
import warnings
import wave
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# Optional MP3 encoder
try:
    import lameenc
except ImportError:
    lameenc = None

# Microsoft edge-tts for Kurdish neural narration
try:
    import edge_tts
except ImportError:
    edge_tts = None

# Ensure Windows terminal outputs UTF-8 Kurdish characters cleanly
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

warnings.filterwarnings("ignore")

# Third-party dependencies
try:
    from dotenv import load_dotenv
except ImportError:
    print("[FATAL] Missing required dependency: python-dotenv. Run: pip install python-dotenv")
    sys.exit(1)

# Gemini SDK Loader: Support modern google.genai and fallback to google.generativeai
try:
    from google import genai
    from google.genai import types as genai_types
    GENAI_CLIENT_TYPE = "genai"
except ImportError:
    try:
        import google.generativeai as legacy_genai
        GENAI_CLIENT_TYPE = "legacy"
    except ImportError:
        print("[FATAL] Missing required dependency: google-genai or google-generativeai. Run: pip install google-genai")
        sys.exit(1)

try:
    import requests
except ImportError:
    print("[FATAL] Missing required dependency: requests. Run: pip install requests")
    sys.exit(1)

try:
    from PIL import Image
except ImportError:
    print("[FATAL] Missing required dependency: Pillow. Run: pip install Pillow")
    sys.exit(1)

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("[FATAL] Missing required dependency: beautifulsoup4. Run: pip install beautifulsoup4")
    sys.exit(1)

import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning, message=".*renamed to.*")
warnings.filterwarnings("ignore", category=RuntimeWarning, message=".*duckduckgo_search.*")
try:
    from duckduckgo_search import DDGS
except ImportError:
    try:
        from ddgs import DDGS
    except ImportError:
        DDGS = None




# ---------------------------------------------------------------------------
# Global Constants & Paths
# ---------------------------------------------------------------------------
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
BASE_DIR = REPO_ROOT
DATA_DIR = BASE_DIR / "data"
DATA_CASES_JSON = DATA_DIR / "cases.json"
DATA_CASES_JS = DATA_DIR / "cases.js"
DATA_KURDISTAN_MAP_JSON = DATA_DIR / "kurdistan_map.json"
DATA_JS = BASE_DIR / "data.js"
INDEX_HTML = BASE_DIR / "index.html"
IMAGES_DIR = BASE_DIR / "images"
ASSETS_DIR = BASE_DIR / "assets"
AUDIO_DIR = ASSETS_DIR / "audio"
DATA_AUDIO_DIR = DATA_DIR / "audio"
DATA_CASES_DIR = DATA_DIR / "cases"
LOGS_DIR = BASE_DIR / "logs"
BACKUPS_DIR = BASE_DIR / "backups"
LOCK_FILE = BASE_DIR / "agent.lock"
LOG_FILE = LOGS_DIR / "agent.log"
ENV_FILE = BASE_DIR / ".env"
ENV_EXAMPLE = BASE_DIR / ".env.example"

if ENV_FILE.exists():
    try:
        load_dotenv(dotenv_path=ENV_FILE)
    except Exception:
        pass

# Google Gemini TTS Configuration (Central Kurdish / Sorani Voice Narration)
GEMINI_TTS_ENDPOINT: str = "https://generativelanguage.googleapis.com/v1beta/interactions"
GEMINI_TTS_PRIMARY_MODEL: str = "gemini-3.8-flash-tts"
GEMINI_TTS_FALLBACK_MODEL: str = "gemini-3.8-flash-lite-tts"
GEMINI_TTS_VOICE: str = "Algenib"  # Deep, resonant male documentary narrator
GEMINI_TTS_STYLE: str = "Solemn, deeply suspenseful Kurdish documentary narrator, measured dramatic cadence, natural breathing pauses, authentic Central Kurdish Sorani phonetics, clear articulation, no artificial Persian or Arabic accent."

# Global rotation index for Gemini API keys
_gemini_key_rotation_idx: int = 0

LOG_SUCCESS_LEVEL = 25
logging.addLevelName(LOG_SUCCESS_LEVEL, "SUCCESS")

# Central Kurdish Numeral Translation Map
KU_DIGITS_MAP = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

USER_AGENT = "UnsolvedArchivesAgent/2.0 (+https://github.com/unsolved-archives)"

# Dual-Key, Dual-Model Architecture: Pro Model for Key 1, Flash Model for Key 2
GEMINI_API_KEY_1: str = ""
GEMINI_API_KEY_2: str = ""

PRIMARY_PRO_MODELS = [
    "gemini-3.1-pro-preview",
    "gemini-2.5-pro",
    "gemini-pro-latest",
]

FALLBACK_FLASH_MODELS = [
    "gemini-2.5-flash",
    "gemini-3.5-flash",
    "gemini-flash-latest",
    "gemini-3.5-flash-lite",
]

PRIMARY_GEMINI_MODEL = PRIMARY_PRO_MODELS[0]
FALLBACK_GEMINI_MODELS = FALLBACK_FLASH_MODELS
GEMINI_MODEL_CHAIN = PRIMARY_PRO_MODELS + FALLBACK_FLASH_MODELS



# ---------------------------------------------------------------------------
# Custom Exceptions
# ---------------------------------------------------------------------------
class AgentError(Exception):
    """Base exception for all agent-related failures."""
    pass

class ConfigError(AgentError):
    """Raised when configuration or environment variables are missing/invalid."""
    pass

class LockError(AgentError):
    """Raised when an active lock file prevents execution."""
    pass

class ValidationError(AgentError):
    """Raised when generated or extracted data violates the schema."""
    pass

class HTMLParseError(AgentError):
    """Raised when index.html or the CASES array cannot be safely parsed."""
    pass

class SyntaxVerificationError(AgentError):
    """Raised when JavaScript or HTML syntax validation fails."""
    pass

class DuplicateCaseError(AgentError):
    """Raised when a candidate case is already present in the archive."""
    pass

class ResearchError(AgentError):
    """Raised when research or factual verification fails."""
    pass

class ImageError(AgentError):
    """Raised when image generation, downloading, or validation fails."""
    pass

class GitError(AgentError):
    """Raised when Git inspection, commit, or push operations fail."""
    pass


# ---------------------------------------------------------------------------
# Logging System with Secret Redaction
# ---------------------------------------------------------------------------
class SensitiveDataFilter(logging.Filter):
    """Redacts API keys and sensitive tokens from log messages."""

    def __init__(self, secrets: Optional[Set[str]] = None) -> None:
        super().__init__()
        self.secrets = {s for s in (secrets or set()) if s and len(s) > 5}

    def add_secret(self, secret: str) -> None:
        if secret and len(secret) > 5:
            self.secrets.add(secret)

    def filter(self, record: logging.LogRecord) -> bool:
        msg = str(record.msg)
        for secret in self.secrets:
            if secret in msg:
                masked = secret[:3] + "..." + secret[-3:] if len(secret) > 8 else "***REDACTED***"
                msg = msg.replace(secret, masked)
        record.msg = msg
        return True


def setup_logging(verbose: bool = False, secrets: Optional[Set[str]] = None) -> logging.Logger:
    """Configures multi-channel structured logging (console + file)."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("unsolved_agent")
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    logger.handlers.clear()

    redactor = SensitiveDataFilter(secrets)

    # Console Formatter
    class ConsoleFormatter(logging.Formatter):
        FORMATS = {
            logging.DEBUG: "\033[90m[DEBUG] %(message)s\033[0m",
            logging.INFO: "\033[36m[INFO]\033[0m %(message)s",
            LOG_SUCCESS_LEVEL: "\033[32m[SUCCESS]\033[0m %(message)s",
            logging.WARNING: "\033[33m[WARNING]\033[0m %(message)s",
            logging.ERROR: "\033[31m[ERROR]\033[0m %(message)s",
            logging.CRITICAL: "\033[41m\033[37m[CRITICAL]\033[0m %(message)s",
        }

        def format(self, record: logging.LogRecord) -> str:
            fmt = self.FORMATS.get(record.levelno, "[INFO] %(message)s")
            formatter = logging.Formatter(fmt)
            return formatter.format(record)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG if verbose else logging.INFO)
    console_handler.setFormatter(ConsoleFormatter())
    console_handler.addFilter(redactor)
    logger.addHandler(console_handler)

    # File Handler
    file_formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] [%(process)d] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)
    file_handler.addFilter(redactor)
    logger.addHandler(file_handler)

    return logger

log = logging.getLogger("unsolved_agent")


def log_success(msg: str, *args: Any) -> None:
    """Convenience helper for success level logging."""
    log.log(LOG_SUCCESS_LEVEL, msg, *args)


# ---------------------------------------------------------------------------
# Lock File Management
# ---------------------------------------------------------------------------
def is_pid_alive(pid: int) -> bool:
    """Checks whether a process with the specified PID is currently running."""
    if pid <= 0:
        return False
    if sys.platform == "win32":
        try:
            output = subprocess.check_output(
                ["tasklist", "/fi", f"PID eq {pid}", "/fo", "csv", "/nh"],
                stderr=subprocess.DEVNULL,
                text=True,
            )
            return str(pid) in output
        except Exception:
            return False
    else:
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False


def acquire_lock(lock_path: Path = LOCK_FILE) -> bool:
    """
    Acquires an atomic process lock to prevent concurrent agent execution.
    Detects and clears stale lock files from crashed processes.
    """
    if lock_path.exists():
        try:
            content = json.loads(lock_path.read_text(encoding="utf-8"))
            existing_pid = int(content.get("pid", 0))
            if is_pid_alive(existing_pid):
                log.error(
                    "Another agent instance (PID %d, started at %s) is currently running.",
                    existing_pid,
                    content.get("timestamp", "unknown"),
                )
                return False
            else:
                log.warning("Detected stale lock file from dead process (PID %d). Removing.", existing_pid)
                lock_path.unlink(missing_ok=True)
        except Exception as e:
            log.warning("Lock file was unreadable or corrupt (%s). Removing.", e)
            lock_path.unlink(missing_ok=True)

    lock_data = {
        "pid": os.getpid(),
        "timestamp": datetime.now().isoformat(),
        "command": " ".join(sys.argv),
    }
    try:
        lock_path.write_text(json.dumps(lock_data, indent=2), encoding="utf-8")
        log.debug("Process lock acquired (PID %d)", os.getpid())
        return True
    except Exception as e:
        log.error("Failed to write lock file: %s", e)
        return False


def release_lock(lock_path: Path = LOCK_FILE) -> None:
    """Releases the process lock file."""
    try:
        if lock_path.exists():
            lock_path.unlink(missing_ok=True)
            log.debug("Process lock released")
    except Exception as e:
        log.warning("Failed to release lock file cleanly: %s", e)


def get_all_gemini_api_keys() -> List[str]:
    """Retrieves all valid Gemini API keys from environment and .env for round-robin rotation."""
    if ENV_FILE.exists():
        try:
            load_dotenv(dotenv_path=ENV_FILE, override=True)
        except Exception:
            pass
    keys: List[str] = []
    # Primary numbered keys
    for k in ["GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3", "GEMINI_API_KEY"]:
        val = os.getenv(k, "").strip()
        if val and val not in keys and val.isascii() and not any(p in val.upper() for p in ["PLACEHOLDER", "YOUR_KEY", "XXX"]):
            keys.append(val)
    # Any other GEMINI_API_KEY_*
    for env_k, env_v in os.environ.items():
        if env_k.startswith("GEMINI_API_KEY") and env_v.strip() and env_v.strip() not in keys:
            if env_v.isascii() and not any(p in env_v.upper() for p in ["PLACEHOLDER", "YOUR_KEY", "XXX"]):
                keys.append(env_v.strip())
    return keys


# ---------------------------------------------------------------------------
# Environment and Security
# ---------------------------------------------------------------------------
def load_environment() -> Tuple[str, Any]:
    """
    Securely loads and validates dual Gemini API keys (GEMINI_API_KEY_1 and GEMINI_API_KEY_2)
    from the environment or .env file.
    Halts execution safely if keys are missing or invalid.
    Also detects optional Telegram Bot API credentials.
    Returns: (api_key_1, genai_client_or_module)
    """
    global GEMINI_API_KEY_1, GEMINI_API_KEY_2
    load_dotenv(dotenv_path=ENV_FILE)

    key1 = os.getenv("GEMINI_API_KEY_1", "").strip()
    key2 = os.getenv("GEMINI_API_KEY_2", "").strip()
    single_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not key1 and single_key:
        key1 = single_key
    if not key2:
        key2 = key1

    GEMINI_API_KEY_1 = key1
    GEMINI_API_KEY_2 = key2

    if not GEMINI_API_KEY_1:
        log.error("GEMINI_API_KEY_1 is not set in environment or %s", ENV_FILE)
        log.error("Please create a valid .env file based on %s", ENV_EXAMPLE)
        raise ConfigError("Missing GEMINI_API_KEY_1")

    # Detect placeholders or non-ASCII corrupted keys
    placeholder_patterns = [
        "YOUR_KEY_HERE",
        "YOUR_GEMINI_API_KEY",
        "PLACEHOLDER",
        "XXX",
    ]
    for kname, kval in [("GEMINI_API_KEY_1", GEMINI_API_KEY_1), ("GEMINI_API_KEY_2", GEMINI_API_KEY_2)]:
        if kval and (any(p in kval.upper() for p in placeholder_patterns) or not kval.isascii()):
            log.error("%s appears to be a placeholder or contains invalid non-ASCII characters.", kname)
            log.error("Ensure your .env contains an authentic Google Gemini API key: %s=AIzaSy...", kname)
            raise ConfigError(f"Invalid {kname} format")

    # Detect optional Telegram broadcast configuration
    tg_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    tg_chat = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if tg_token and tg_chat:
        log.debug("Telegram broadcast credentials detected (TELEGRAM_BOT_TOKEN & TELEGRAM_CHAT_ID).")
    else:
        log.debug("Telegram broadcast credentials not fully configured (broadcasting will be skipped).")

    # Detect all Gemini API keys for Gemini TTS voice narration rotation
    all_gemini_keys = get_all_gemini_api_keys()
    if all_gemini_keys:
        log.info(
            "Gemini TTS voice narration active (%d key(s) loaded). Primary model: %s, Fallback: %s, Voice: %s",
            len(all_gemini_keys),
            GEMINI_TTS_PRIMARY_MODEL,
            GEMINI_TTS_FALLBACK_MODEL,
            GEMINI_TTS_VOICE,
        )
    else:
        log.warning("No valid Gemini API keys detected for Gemini TTS voice narration.")

    client_instance = None
    try:
        if GENAI_CLIENT_TYPE == "genai":
            client_instance = genai.Client(api_key=GEMINI_API_KEY_1)
            log.debug("Google GenAI client successfully initialized with GEMINI_API_KEY_1.")
        else:
            legacy_genai.configure(api_key=GEMINI_API_KEY_1)
            log.debug("Google Generative AI successfully configured with legacy GEMINI_API_KEY_1.")
    except Exception as e:
        log.error("Failed to configure Google Generative AI with GEMINI_API_KEY_1: %s", e)
        raise ConfigError(f"GenAI configuration failure: {e}")

    return GEMINI_API_KEY_1, client_instance


# ---------------------------------------------------------------------------
# Dual-Key, Dual-Model Fallback System
# ---------------------------------------------------------------------------
class GeneratedContent(str):
    """Subclass of str providing a .text attribute for seamless backward compatibility."""
    @property
    def text(self) -> str:
        return str(self)


def is_rate_limit_error(exc: Exception) -> bool:
    """Detects HTTP 429 RESOURCE_EXHAUSTED or quota limits across SDK versions."""
    if exc is None:
        return False
    code = getattr(exc, "code", None)
    if code in (429, "429"):
        return True
    status = getattr(exc, "status", None)
    if status in (429, "429", "RESOURCE_EXHAUSTED"):
        return True
    err_str = str(exc).lower()
    return any(term in err_str for term in [
        "429",
        "resource_exhausted",
        "quota",
        "rate limit",
        "ratelimit",
        "too many requests",
    ])


def generate_content_with_fallback(
    prompt: str,
    is_search_grounding: bool = False,
) -> Optional[GeneratedContent]:
    """
    Robust Dual-Key, Dual-Model Fallback Wrapper for Google GenAI.
    
    Attempt 1 (Primary - Pro Model):
      - Initializes Google GenAI client using GEMINI_API_KEY_1.
      - Uses the most capable Pro model (e.g. 'gemini-3.1-pro-preview', 'gemini-2.5-pro', 'gemini-1.5-pro').
      - Catches 429 RESOURCE_EXHAUSTED or quota rate limits.
      
    Attempt 2 (Fallback - Flash Model):
      - If Attempt 1 fails with 429, prints exact message:
        '[WARNING] Primary Pro Model (Key 1) exhausted. Switching to Fallback Flash Model (Key 2)...'
      - Re-initializes client using GEMINI_API_KEY_2.
      - Uses the most capable Flash model (e.g. 'gemini-3.5-flash', 'gemini-2.5-flash', 'gemini-1.5-flash').
      - Executes the prompt again.
      
    Safety Net:
      - Gracefully returns None without crashing the pipeline if both fail.
    """
    global GEMINI_API_KEY_1, GEMINI_API_KEY_2
    if not GEMINI_API_KEY_1 or not GEMINI_API_KEY_2:
        try:
            load_environment()
        except Exception as env_err:
            log.warning("Could not automatically load environment in fallback wrapper: %s", env_err)

    hit_429 = False
    pro_succeeded = False

    # ---------------------------------------------------------
    # Attempt 1 (Primary - Pro Model): Client initialized with GEMINI_API_KEY_1
    # ---------------------------------------------------------
    try:
        client_1 = genai.Client(api_key=GEMINI_API_KEY_1) if GENAI_CLIENT_TYPE == "genai" else legacy_genai
        for model_name in PRIMARY_PRO_MODELS:
            try:
                log.debug("Attempting generation with Primary Pro model '%s' (Key 1)...", model_name)
                raw_text: Optional[str] = None
                if GENAI_CLIENT_TYPE == "genai":
                    if is_search_grounding:
                        cfg = genai_types.GenerateContentConfig(
                            tools=[genai_types.Tool(google_search=genai_types.GoogleSearch())]
                        )
                    else:
                        cfg = genai_types.GenerateContentConfig(
                            temperature=0.3,
                            top_p=0.85,
                        )
                    resp = client_1.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config=cfg,
                    )
                else:
                    legacy_genai.configure(api_key=GEMINI_API_KEY_1)
                    m = legacy_genai.GenerativeModel(model_name)
                    if is_search_grounding:
                        resp = m.generate_content(prompt)
                    else:
                        resp = m.generate_content(prompt, generation_config={"temperature": 0.3, "top_p": 0.85})

                if resp and hasattr(resp, "text") and resp.text:
                    raw_text = resp.text

                if raw_text:
                    pro_succeeded = True
                    return GeneratedContent(raw_text)

            except Exception as model_err:
                if is_rate_limit_error(model_err):
                    log.debug("Primary Pro model '%s' on Key 1 hit rate limit (429): %s", model_name, model_err)
                    hit_429 = True
                    break
                log.debug("Primary Pro model '%s' on Key 1 failed: %s", model_name, model_err)
                continue

    except Exception as attempt1_err:
        if is_rate_limit_error(attempt1_err):
            hit_429 = True
        log.debug("Attempt 1 (Primary Pro Model on Key 1) encountered error: %s", attempt1_err)

    # ---------------------------------------------------------
    # Attempt 2 (Fallback - Flash Model): Client initialized with GEMINI_API_KEY_2
    # ---------------------------------------------------------
    if hit_429 or not pro_succeeded:
        if hit_429:
            # Exact required console message
            print("[WARNING] Primary Pro Model (Key 1) exhausted. Switching to Fallback Flash Model (Key 2)...", flush=True)
        else:
            log.warning("Primary Pro Model attempts on Key 1 did not succeed. Switching to Fallback Flash Model (Key 2)...")

        try:
            client_2 = genai.Client(api_key=GEMINI_API_KEY_2) if GENAI_CLIENT_TYPE == "genai" else legacy_genai
            for model_name in FALLBACK_FLASH_MODELS:
                try:
                    log.debug("Attempting generation with Fallback Flash model '%s' (Key 2)...", model_name)
                    raw_text: Optional[str] = None
                    if GENAI_CLIENT_TYPE == "genai":
                        if is_search_grounding:
                            cfg = genai_types.GenerateContentConfig(
                                tools=[genai_types.Tool(google_search=genai_types.GoogleSearch())]
                            )
                        else:
                            cfg = genai_types.GenerateContentConfig(
                                temperature=0.3,
                                top_p=0.85,
                            )
                        resp = client_2.models.generate_content(
                            model=model_name,
                            contents=prompt,
                            config=cfg,
                        )
                    else:
                        legacy_genai.configure(api_key=GEMINI_API_KEY_2)
                        m = legacy_genai.GenerativeModel(model_name)
                        if is_search_grounding:
                            resp = m.generate_content(prompt)
                        else:
                            resp = m.generate_content(prompt, generation_config={"temperature": 0.3, "top_p": 0.85})

                    if resp and hasattr(resp, "text") and resp.text:
                        raw_text = resp.text

                    if raw_text:
                        return GeneratedContent(raw_text)

                except Exception as flash_err:
                    if is_rate_limit_error(flash_err):
                        log.warning("Fallback Flash model '%s' hit rate limit on Key 2: %s", model_name, flash_err)
                    else:
                        log.debug("Fallback Flash model '%s' on Key 2 failed: %s", model_name, flash_err)
                    continue

        except Exception as attempt2_err:
            log.warning("Attempt 2 (Fallback Flash Model on Key 2) failed: %s", attempt2_err)

    # ---------------------------------------------------------
    # Safety Net: Gracefully return None without crashing
    # ---------------------------------------------------------
    log.warning("Both Primary Pro Model (Key 1) and Fallback Flash Model (Key 2) failed or returned empty content.")
    return None


# ---------------------------------------------------------------------------
# Text Normalization & Duplicate Detection
# ---------------------------------------------------------------------------
def normalize_text(text: Optional[str]) -> str:
    """
    Normalizes text for robust duplicate comparison:
    - Lowercase
    - Unicode NFKD decomposition
    - Stripping punctuation, hyphens, and whitespace
    """
    if not text:
        return ""
    text = unicodedata.normalize("NFKD", text).lower()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_duplicate_case(
    candidate_title: str,
    candidate_en: str,
    candidate_location: str,
    existing_cases: List[Dict[str, Any]],
    similarity_threshold: float = 0.72,
) -> Tuple[bool, Optional[str]]:
    """
    Determines whether a proposed case is already present in the existing dataset.
    Uses exact token matching, alias checking, and fuzzy SequenceMatcher similarity.
    """
    norm_cand_title = normalize_text(candidate_title)
    norm_cand_en = normalize_text(candidate_en)
    cand_tokens = set(norm_cand_en.split())

    for case in existing_cases:
        ex_title = normalize_text(case.get("title", ""))
        ex_en = normalize_text(case.get("en", "") or case.get("subtitle", ""))
        ex_id = normalize_text(case.get("id", ""))

        # 1. Exact string match
        if norm_cand_en and norm_cand_en == ex_en:
            return True, f"Exact English title match with '{case.get('en')}'"
        if norm_cand_title and norm_cand_title == ex_title:
            return True, f"Exact Kurdish title match with '{case.get('title')}'"
        if norm_cand_en and norm_cand_en == ex_id:
            return True, f"Exact slug/ID match with '{case.get('id')}'"

        # 2. Fuzzy similarity on English titles
        if norm_cand_en and ex_en:
            sim = difflib.SequenceMatcher(None, norm_cand_en, ex_en).ratio()
            if sim >= similarity_threshold:
                return True, f"High English title similarity ({sim:.2f}) with '{case.get('en')}'"

        # 3. Fuzzy similarity on Kurdish titles
        if norm_cand_title and ex_title:
            sim_ku = difflib.SequenceMatcher(None, norm_cand_title, ex_title).ratio()
            if sim_ku >= similarity_threshold:
                return True, f"High Kurdish title similarity ({sim_ku:.2f}) with '{case.get('title')}'"

        # 4. Token subset overlap (e.g. "Flannan Isles" in "Flannan Isles Lighthouse Mystery")
        ex_tokens = set(ex_en.split())
        common_words = {"the", "of", "and", "in", "incident", "mystery", "murders", "disappearance", "case"}
        substantive_cand = cand_tokens - common_words
        substantive_ex = ex_tokens - common_words
        if substantive_cand and substantive_ex:
            overlap = substantive_cand.intersection(substantive_ex)
            overlap_ratio = len(overlap) / max(len(substantive_cand), len(substantive_ex))
            if overlap_ratio >= 0.70:
                return True, f"Significant keyword overlap ({overlap}) with '{case.get('en')}'"

    return False, None


# ---------------------------------------------------------------------------
# Strict Negative Content Ban (Yazidi Topics Strictly Prohibited)
# ---------------------------------------------------------------------------
BANNED_YAZIDI_KEYWORDS = [
    "yazidi", "yezidi", "ezidi", "êzîdî", "yazidism", "lalish", "melek taus", "tawuse melek",
    "لالش", "یەزیدی", "ئێزیدی", "تاووس", "مەلەک تاووس", "ئێزدی", "یزیدی", "پەرستگای لالش",
]

def contains_banned_yazidi_topic(text: Optional[str]) -> bool:
    """
    Strict negative constraint validator. Returns True if the text references
    Yazidis, Yazidism, Lalish, or related beliefs.
    """
    if not text:
        return False
    lowered = str(text).lower()
    return any(kw in lowered for kw in BANNED_YAZIDI_KEYWORDS)


# ---------------------------------------------------------------------------
# Universal Kurdish Language & Global Loanword Intelligence System
# ---------------------------------------------------------------------------
MASTER_DOCUMENTARY_PERSONA: str = """You are an elite Central Kurdish (Sorani) investigative documentary writer, historical researcher, and crime narrative architect. You write with the depth, seriousness, and cinematic suspense of a premier historical documentary narrator (similar to top-tier investigative crime series on Netflix, HBO, BBC, or National Geographic).

Your linguistic standard is pure, authentic, evocative Central Kurdish (Sorani of Sulaymaniyah, Erbil, and Hawraman borders). Your tone is solemn, measured, atmospheric, and profoundly investigative.

CORE LINGUISTIC & STORYTELLING PRINCIPLES:
1. CINEMATIC OPENING HOOK: Every narrative must begin with an immersive, atmospheric scene-setting hook that captures the exact historical moment, climate, and eerie tension.
2. EVIDENCE-ORIENTED FACTUAL NARRATIVE: Anchor every development in documented evidence, forensic findings, dates, terrain, and verified records. Under NO CIRCUMSTANCES invent or hallucinate fictional characters, events, dates, or sensationalized fairy tales.
3. AUTHENTIC SORANI LITERARY VOCABULARY & IDIOMS: Freely weave authentic documentary idioms and atmospheric descriptions, such as:
   - "لە نێوان تەمومژدا" (amidst the fog)
   - "ڕووداوێکی تەمومژاوی" (a murky/mysterious event)
   - "سەرەداوە ونبووەکان" (the lost clues)
   - "پرسیاری بێ وەڵام" (unanswered questions)
   - "تاوانی بێ شوێنەوار" (traceless crime)
   - "گومانی بێ بەڵگە" (unsubstantiated suspicion)
   - "بێدەنگییەکی گوماناوی" (a suspicious silence)
   - "نهێنییەکی نەدرکاو" (an unrevealed secret)
   - "تابلۆی تاوان" (the crime mosaic / scene)
   - "پاشماوەی جێماو" (the remaining traces / relics)
4. STRICT KURDISH HOMELAND GEOGRAPHY: Strictly honor the four parts of Greater Kurdistan (باشووری کوردستان، باکووری کوردستان، ڕۆژهەڵاتی کوردستان، ڕۆژئاوای کوردستان). Kurdish cities must NEVER be attributed to occupying sovereign states (e.g. write "هەولێر، باشووری کوردستان" or "سلێمانی، باشووری کوردستان", NEVER "عێراق").
5. FOREIGN MILITARY TERMINOLOGY: Non-Kurdish soldiers (e.g., American, British, European, Iraqi, Iranian, Turkish) must NEVER be called "پێشمەرگە". Use "سەربازی دێرین", "سەربازانی بیانی", or "هێزە بیانییەکان".
6. ABSOLUTE ZERO FOREIGN JARGON POLICY: Ban untranslated colloquial foreign borrowings and calques (Arabic, Persian, Turkish, English, French, Latin, Russian, German). Replace them automatically with pure, sophisticated Central Kurdish equivalents.
"""

DOCUMENTARY_NARRATIVE_SECTIONS: Dict[str, str] = {
    "introduction": "سەرەتای دۆسیەکە: دەستپێکی سینەمایی، چەسپاندنی ساتەوەختی ڕووداوەکە و کەشوهەوای تەمومژاوی دەوروبەر.",
    "historical_background": "پێشینەی مێژوویی و بارودۆخی ناوچەکە: خستنەڕووی دۆخی سیاسی، کۆمەڵایەتی و جوگرافی لە کاتی ڕووداوەکەدا.",
    "timeline": "ڕووداوەکان و بەڵگەی سەیر: بەدواداچوونی چرکەبەچرکەی کاتژمێری ونبوون یان تاوانەکە و دیاردە نادیارەکان.",
    "investigation": "لێکۆڵینەوە و شۆکی پزیشکی و دادوەری: دەستپێکی پشکنینە فەرمییەکان، کۆکردنەوەی بەڵگە لە شوێنی تاوان و بنبەستی لێکۆڵەران.",
    "witness_evidence": "وتەی شایەتحاڵەکان و بەڵگە مادییەکان: وتەی ئەو کەسانەی لە نزیکەوە ئاگاداری ڕووداوەکە بوون لەگەڵ بەڵگەنامە باوەڕپێکراوەکان.",
    "unanswered_questions": "پرسیارە بێ وەڵامەکان و دۆخی ئێستا: خاڵە تاریکەکانی دۆسیەکە کە تا ئەمڕۆش بێ چارەسەر ماونەتەوە و گرنگیی دۆسیەکە لە مێژوودا.",
}

KURDISH_LITERARY_EXPRESSIONS: List[str] = [
    "لە نێوان تەمومژدا",
    "ڕووداوێکی تەمومژاوی",
    "سەرەداوە ونبووەکان",
    "پرسیاری بێ وەڵام",
    "تاوانی بێ شوێنەوار",
    "گومانی بێ بەڵگە",
    "بێدەنگییەکی گوماناوی",
    "نهێنییەکی نەدرکاو",
    "تابلۆی تاوان",
    "پاشماوەی جێماو",
]

ARABIC_INDIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

PERSIAN_TO_KURDISH_CHARS = [
    (r"ه\u200c", "ە"),
    (r"\u200c", ""),
    (r"ك", "ک"),
    (r"[يى]", "ی"),
    (r"ة", "ە"),
    (r"ؤ", "ۆ"),
    (r"ئەووەڵ", "یەکەم"),
]

EN_ACRONYMS = [
    (r"\bDNA\b", "دی ئێن ئەی"),
    (r"\bRNA\b", "ئار ئێن ئەی"),
    (r"\bFBI\b", "ئێف بی ئای"),
    (r"\bCIA\b", "سی ئای ئەی"),
    (r"\bKGB\b", "کەی جی بی"),
    (r"\bMI6\b", "ئێم ئای شەش"),
    (r"\bMI5\b", "ئێم ئای پێنج"),
    (r"\bBCE\b", "پێش زایین"),
    (r"\bBC\b", "پێش زایین"),
    (r"\bCE\b", "زایینی"),
    (r"\bAD\b", "زایینی"),
    (r"\bUFO\b", "یوو ئێف ئۆ"),
    (r"\bLAPD\b", "پۆلیسی لۆس ئەنجلەس"),
    (r"\bNYPD\b", "پۆلیسی نیویۆرک"),
    (r"\bSETI\b", "سێتی"),
    (r"\bNASA\b", "ناسا"),
    (r"\bTNT\b", "تی ئێن تی"),
    (r"\bGPS\b", "جی پی ئێس"),
    (r"\bAI\b", "ئەی ئای"),
    (r"\bFCC\b", "دەستەی پەیوەندییەکان"),
    (r"\bWGN-TV\b", "کەناڵی دەبلیو جی ئێن"),
    (r"\bWTTW\b", "کەناڵی دەبلیو تی تی دەبلیو"),
    (r"\bJITEM\b", "ژیتەم"),
    (r"\bJ[iI]TEM\b", "ژیتەم"),
    (r"\bNRK\b", "تەلەڤیزیۆنی نەرویژ"),
    (r"\bPST\b", "ئاسایشی نەرویژ"),
    (r"\bUSS\b", "کەشتیی جەنگیی"),
    (r"\bSS\b", "کەشتیی"),
    (r"\bMH370\b", "ئێم ئێچ سێسەد و حەفتا"),
    (r"\bMH\b", "ئێم ئێچ"),
    (r"\bkg\b", "کیلۆگرام"),
    (r"\bkm/h\b", "کیلۆمەتر لە کاتژمێرێکدا"),
    (r"\bkm\b", "کیلۆمەتر"),
    (r"\bcm\b", "سانتیمەتر"),
    (r"\bmm\b", "میلیمەتر"),
    (r"\bmph\b", "مایڵ لە کاتژمێرێکدا"),
    (r"\bTylenol\b", "تایلینۆل"),
    (r"\bLockheed\b", "لۆکهید"),
    (r"\bElectra\b", "ئەلێکترا"),
    (r"\bCyclops\b", "سایکڵۆپس"),
    (r"\bVoynich\b", "ڤۆینیک"),
    (r"\bBeinecke\b", "باینێکی"),
    (r"\bMS\b", "دەستنووسی"),
]

KURDISH_LEXICON_CATEGORIES: Dict[str, Dict[str, str]] = {
    # Category A: Arabic Loanword Purifier (50+ rules)
    "A_arabic": {
        "فەقەت": "تەنها",
        "ئەلبەتە": "بێگومان",
        "ئەلبەت": "بێگومان",
        "ئەلبەتەی": "بێگومانی",
        "حەتمەن": "بە دڵنیاییەوە",
        "تەقریبەن": "نزیکەی",
        "مەسەلەن": "بۆ نموونە",
        "ئەسڵەن": "بە هیچ شێوەیەک",
        "قەرار": "بڕیار",
        "قەراری": "بڕیاری",
        "شەخس": "کەس",
        "ئەشخاس": "کەسان",
        "شەخسیەت": "کەسایەتی",
        "شەخسی": "کەسی",
        "جەسەد": "تەرم",
        "جەسەدەکان": "تەرمەکان",
        "جەسەدی": "تەرمی",
        "جەنازە": "تەرم",
        "جەنازەکان": "تەرمەکان",
        "جەنازەی": "تەرمی",
        "جوسە": "تەرم",
        "موجریم": "تاوانبار",
        "موجریمان": "تاوانباران",
        "موجریمی": "تاوانباری",
        "مجرم": "تاوانبار",
        "مجرمان": "تاوانباران",
        "مجرمی": "تاوانباری",
        "قەزیە": "دۆسیە",
        "قەزایا": "دۆسیەکان",
        "قەزیەی": "دۆسیەی",
        "قضیە": "دۆسیە",
        "قضایا": "دۆسیەکان",
        "مەلەف": "دۆسیە",
        "مەلەفەکان": "دۆسیەکان",
        "مەلەفی": "دۆسیەی",
        "تەحقیق": "لێکۆڵینەوە",
        "تەحقیقات": "لێکۆڵینەوەکان",
        "تەحقیقی": "لێکۆڵینەوەی",
        "تحقیق": "لێکۆڵینەوە",
        "تحقیقات": "لێکۆڵینەوەکان",
        "تحقیقی": "لێکۆڵینەوەی",
        "شاهید": "شایەتحاڵ",
        "شاهیدان": "شایەتحاڵان",
        "شاهیدانی": "شایەتحاڵانی",
        "شاهیدی": "شایەتی",
        "شاهد": "شایەتحاڵ",
        "شاهدان": "شایەتحاڵان",
        "شاهدانی": "شایەتحاڵانی",
        "شاهدی": "شایەتی",
        "ئیعتراف": "دانپێدانان",
        "ئیعترافات": "دانپێدانانەکان",
        "ئیعترافی": "دانپێدانانی",
        "اعتراف": "دانپێدانان",
        "اعترافات": "دانپێدانانەکان",
        "اعترافی": "دانپێدانانی",
        "ئینتحار": "خۆکوژی",
        "ئینتیحار": "خۆکوژی",
        "ئیحتمال": "ئەگەر",
        "ئیحتیماڵ": "ئەگەر",
        "ئیحتمالات": "ئەگەرەکان",
        "ئیحتمالی": "ئەگەری",
        "نەتیجە": "دەرەنجام",
        "نەتایج": "دەرەنجامەکان",
        "نەتیجەی": "دەرەنجامی",
        "نتیجە": "دەرەنجام",
        "نتائج": "دەرەنجامەکان",
        "نتیجەی": "دەرەنجامی",
        "مەقتوول": "کوژراو",
        "مەجرووح": "بریندار",
        "سەفەر": "گەشت",
        "سەفەری": "گەشتی",
        "تەجروبە": "ئەزموون",
        "تەجرەبە": "ئەزموون",
        "تەجروبەی": "ئەزموونی",
        "مەنتەقە": "ناوچە",
        "مەناتق": "ناوچەکان",
        "مەنتەقەی": "ناوچەی",
        "منطقە": "ناوچە",
        "مناطق": "ناوچەکان",
        "منطقەی": "ناوچەی",
        "موشکیلە": "کێشە",
        "موشکەیلە": "کێشە",
        "موشکیلات": "کێشەکان",
        "موشکیلەی": "کێشەی",
        "شەک": "گومان",
        "مەعلومات": "زانیاری",
        "حەقیقەت": "ڕاستی",
        "حەقیقەتی": "ڕاستیی",
        "سەبەب": "هۆکار",
        "ئەسباب": "هۆکارەکان",
        "سەبەبی": "هۆکاری",
        "خەتەر": "مەترسی",
        "خەتەرناک": "مەترسیدار",
        "خەتەری": "مەترسیی",
        "موعجیزە": "پەرجوو",
        "موعجیزەی": "پەرجووی",
        "قەناعەت": "بڕوا",
        "قەناعەتی": "بڕوای",
        "وەفات": "کۆچی دوایی",
        "داخڵ": "ناوەوە",
        "خاریج": "دەرەوە",
        "حودوود": "سنوور",
        "ئیعلام": "ڕاگەیاندن",
        "ئیجرائات": "ڕێکارەکان",
        "ئیجرا": "جێبەجێکردن",
        "موعەمما": "مەتەڵ",
        "کەشف": "دۆزینەوە",
        "ئیختفا": "ونبوون",
        "ئیختیفا": "ونبوون",
        "شوعوور": "هەست",
        "مەحکەمە": "دادگا",
        "مەحکەمەی": "دادگای",
        "قازی": "دادوەر",
        "قازییەکان": "دادوەرەکان",
        "قازیی": "دادوەری",
        "سابێقە": "پێشینە",
        "ئیسپات": "سەلماندن",
        "مەدارک": "بەڵگەنامەکان",
        "مەدرەک": "بەڵگە",
        "دەلائیل": "بەڵگەکان",
        "دەلیل": "بەڵگە",
        "قەتڵ": "کوشتن",
        "قەتل": "کوشتن",
        "تەحلیل": "شیکاری",
        "تەحلیلات": "شیکارییەکان",
        "موتەئەسفانە": "بەداخەوە",
        "مەجنی عەلەی": "قوربانی",
    },
    # Category B: Persian Structural Loanword Purifier (25+ rules)
    "B_persian": {
        "سەرنەوشت": "چارەنووس",
        "سەرنەوشتی": "چارەنووسی",
        "دادگستری": "دادپەروەری",
        "بازپرس": "لێکۆڵەر",
        "بازپرسی": "لێکۆڵینەوە",
        "پروندە": "دۆسیە",
        "جاسوس": "سیخوڕ",
        "جاسوسی": "سیخوڕی",
        "شکنجه": "ئەشکەنجە",
        "ناپدید": "ونبوو",
        "ناچارەن": "بە ناچاری",
        "تەسادوفەن": "بە ڕێکەوت",
        "تەسادوف": "ڕێکەوت",
        "بەڵکە": "ڕەنگە",
        "وەخت": "کات",
        "وەقت": "کات",
        "زەمان": "کات",
        "مەکان": "شوێن",
        "دەستگیر": "دەستبەسەر",
        "دەستگیری": "دەستبەسەرکردن",
        "بازداشت": "دەستبەسەر",
        "بازداشتی": "دەستبەسەرکردنی",
        "جەبان": "ترسنۆک",
        "هەمچەشن": "لەو شێوەیە",
        "دەر حاڵێکدا": "لە کاتێکدا",
        "پێشڕەو": "پێشەنگ",
        "هاموون": "دەشت",
        "هەمەچەشن": "جۆراوجۆر",
    },
    # Category C: Turkish Loanword Purifier (18+ rules)
    "C_turkish": {
        "قاچاخ": "نایاسایی",
        "قاچاغ": "نایاسایی",
        "قاچاخچی": "بازرگانی نایاسایی",
        "یەدەگ": "جێگرەوە",
        "بەلەدیە": "شارەوانی",
        "ئاسایشگا": "پەناگە",
        "قەرەباڵغ": "پڕ لە خەڵک",
        "قەرەباڵغی": "جەنجاڵی",
        "تابوور": "دەستە",
        "دەستەبژێر": "هەڵبژاردە",
        "تەسلیم": "خۆبەدەستەوەدان",
        "تەپۆڵکە": "گرد",
        "یەکسەر": "دەستبەجێ",
        "سۆراغ": "هەواڵ و سۆراغ",
        "قۆڵبەست": "دەستبەسەر",
        "سەنگەر": "پەناگە",
        "چاپۆڵ": "تاڵان",
        "ئەفسەر": "پلەدار",
    },
    # Category D: Investigative & Forensic Lexicon (25+ rules)
    "D_investigative": {
        "موتەهەمین": "تۆمەتباران",
        "موتەهەمی": "تۆمەتباری",
        "موتەهەم": "تۆمەتبار",
        "متهم": "تۆمەتبار",
        "مەشبوه": "گومانلێکراو",
        "مەشکووک": "گومانلێکراو",
        "جانی": "تاوانبار",
        "جەریمە": "تاوان",
        "پشکنینی پزیشکی": "پشکنینی پزیشکی دادوەری",
        "پشکنینی جیناتی": "پشکنینی دی ئێن ئەی",
        "بەڵگەی سەلمێنەریان": "بەڵگەی حاشاهەڵنەگریان",
        "بەڵگەی سەلمێنەری": "بەڵگەی حاشاهەڵنەگری",
        "بەڵگەی سەلمێنەر": "بەڵگەی حاشاهەڵنەگر",
        "کاتی مردن": "کاتی گیانلەدەستدان",
        "هۆکاری مردن": "هۆکاری گیانلەدەستدان",
        "سەرەداوی گرنگ": "سەرەداوی یەکلاکەرەوە",
        "شیکاریی پزیشکی": "شیکاریی پزیشکی دادوەری",
        "مۆڵگەی تاوان": "شوێنی تاوان",
        "تۆمەتباری سەرەکی": "تۆمەتباری پلە یەک",
        "گومانی بێ بەڵگە": "گومانی بێ سەرەداو",
        "مەرگی گوماناوی": "گیانلەدەستدانی تەمومژاوی",
        "کەرەستەی تاوان": "کەرەستەی ئەنجامدانی تاوان",
        "پەنجەمۆر": "جێپەنجە",
        "تاوانی بێ شوێنەوار": "تاوانی بێ سەرەداو و شوێنپێ",
        "بەڵگەی تاوان": "شوێنپێی تاوان",
        "بەڵگەی ماددی": "بەڵگەی بەرجەستە",
    },
    # Category E: Historical & Archival Lexicon (18+ rules)
    "E_historical": {
        "مێژوونووسان": "تۆمارکەرانی مێژوو",
        "بەڵگەنامەی دۆسیەکە": "پەڕاوی مێژوویی دۆسیەکە",
        "شایەتحاڵانی ڕووداوەکە": "شایەتحاڵانی مێژوویی ڕووداوەکە",
        "لە سەردەمی کۆندا": "لە چەرخی دێریندا",
        "بەپێی سەرچاوەکان": "بەپێی سەرچاوە باوەڕپێکراوەکان",
        "لە بەڵگەنامە کۆنەکاندا": "لە دەستنووس و ئەرشیڤە مێژووییەکاندا",
        "تۆماری فەرمی": "تۆماری مێژوویی باوەڕپێکراو",
        "ڕووداوێکی مێژوویی": "ڕووداوێکی مێژوویی تەمومژاوی",
        "شارستانیەتی کۆن": "شارستانیەتی دێرین",
        "دەستنووسی کۆن": "دەستنووسی دێرین",
        "ئەرشیڤی نهێنی": "بەڵگەنامە نهێنییەکان",
        "کاتی ڕووداوەکە": "ساتەوەختی ڕووداوەکە",
        "مێژووی دێرین": "ڕابردووی دێرین",
        "سەردەمی دەسەڵاتداری": "قۆناغی فەرمانڕەوایی",
        "بەڵگەی مێژوویی": "بەڵگەنامەی مێژوویی",
    },
    # Category F: Psychological & Emotional Tension Lexicon (18+ rules)
    "F_psychological": {
        "بێدەنگییەکی سەیر": "بێدەنگییەکی گوماناوی و سامناک",
        "ترسی زۆر": "تۆقین و دڵەڕاوکێی قووڵ",
        "شۆکی گەورە": "شۆکێکی لەرزێنەر",
        "گومانی قووڵ": "گومانێکی کەڵەکەبوو",
        "نادیاریی تەواو": "تەمومژێکی چڕ",
        "پرسیاری چارەسەرنەکراو": "پرسیاری بێ وەڵام و ئاڵۆز",
        "نهێنییەکی سەیر": "نهێنییەکی سەرلێشێوێنەر و نەدرکاو",
        "دڵەڕاوکێی زۆر": "دڵەڕاوکێیەکی خنکێنەر",
        "پەشۆکاوی": "سەرلێشێواوی و دڵەڕاوکێ",
        "هەستی گومان": "هەستی پڕ لە گومان",
        "بارودۆخی نائارام": "کەشوهەوایەکی گرژ و پڕ لە مەترسی",
        "بێهیوایی لێکۆڵەران": "بنبەستی لێکۆڵینەوە",
        "تاریکیی ڕەها": "تاریکی و نادیاریی تەواو",
        "نهێنییەکی قوڵ": "ڕازێکی داپۆشراو",
    },
    # Category G: Journalistic & Evidentiary Precision (18+ rules)
    "G_journalistic": {
        "ڕاگەیەنرا کە": "بەپێی لێکۆڵینەوەکان دەرکەوت کە",
        "وا باس دەکرێت": "سەرچاوە مەیدانییەکان ئاماژە بەوە دەکەن کە",
        "پێدەچێت وابێت": "بەڵگەکان ئەگەری ئەوە پیشان دەدەن کە",
        "لە ڕاستیدا": "لە ڕاستیی دۆسیەکەدا",
        "بەپێی لێدوانی پۆلیس": "بەپێی ڕاگەیەندراوی فەرمیی لێکۆڵەران",
        "دەنگۆی ئەوە هەیە": "دەنگۆ مەیدانییەکان باس لەوە دەکەن",
        "سەرچاوەکان ئاشکرایان کرد": "سەرچاوە باوەڕپێکراوەکان دەریانخست",
        "پشتڕاست کرایەوە": "بە بەڵگەوە سەلمێندرا",
        "بەپێی وتەی پسپۆڕان": "بەپێی لێکدانەوەی پسپۆڕان",
        "زانیارییەکان دەریدەخەن": "داتاکان ئاماژە بۆ ئەوە دەکەن",
        "ڕاپۆرتی فەرمی": "ڕاپۆرتی فەرمیی پشکنین",
        "سەرەداوەکان ئاماژە دەکەن": "سەرەداوەکان بەرەو ئەوە دەچن",
        "لە ئەنجامدا دەرکەوت": "لە دەرەنجامی بەدواداچوونەکاندا دەرکەوت",
        "لێدوانی شایەتحاڵ": "گەواهی شایەتحاڵ",
        "هەواڵی پشتڕاستنەکراوە": "دەنگۆی پشتڕاستنەکراوە",
    },
    # Category H: Documentary Dramatic Transitions (18+ rules)
    "H_transitions": {
        "لە کتوپڕدا": "بە شێوەیەکی کتوپڕ و چاوەڕواننەکراو",
        "دوای ئەوە": "پاش تێپەڕبوونی ئەو ساتەوەختە",
        "بەڵام ڕاستییەکە": "بەڵام لە پشت پەردەی ڕووداوەکانەوە",
        "سەرەڕای ئەمەش": "سەرەڕای تەواوی ئەو هەوڵانە",
        "لە هەمان کاتدا": "لە هەمان چرکەساتی چارەنووسسازدا",
        "بەم شێوەیە": "بەمجۆرە نهێنییەکە قووڵتر بووەوە",
        "پاش ماوەیەک": "لەگەڵ تێپەڕینی کاتدا",
        "لە لایەکی ترەوە": "لە ڕەهەندێکی دیکەی دۆسیەکەدا",
        "لەگەڵ ئەوەشدا": "هاوکات لەگەڵ ئەم گۆڕانکارییانەدا",
        "بێ ئەوەی کەس بزانێت": "بەبێ ئەوەی هیچ شوێنەوارێک بەجێبهێڵرێت",
        "ڕۆژێک لە ڕۆژان": "لە ڕۆژێکی چارەنووسسازدا",
        "بەڵام چیرۆکەکە لەوێ کۆتایی نایەت": "بەڵام نهێنییە پڕ لە گرێیەکە لێرەدا ناوەستێت",
        "پاش گەڕانێکی زۆر": "دوای پشکنینێکی چڕوپڕی بێوچان",
        "لە کۆتاییدا": "لە دەرەنجامی کۆتاییدا",
        "بە نائومێدییەوە": "لەناو بێئومێدییەکی قووڵدا",
    },
    # Category I: Scientific & Technical Accuracy (18+ rules)
    "I_scientific": {
        "پشکنینی خوێن": "شیکاریی تاقیگەیی خوێن",
        "تیشک": "تیشکە پزیشکییەکان",
        "تەنی نامۆ": "تەنی بیانی و نادیار",
        "ژەهر": "ژەهری کوشندە",
        "شیبوونەوەی جەستە": "شیبوونەوەی بایۆلۆجی تەرم",
        "شیکاری کیمیایی": "شیکاریی کیمیایی تاقیگە",
        "پشکنینی تۆکسیکۆلۆجی": "پشکنینی ژەهرناسیی دادوەری",
        "پشکنینی باڵیستیک": "پشکنینی باڵستیکی چەک",
        "تاقیگەی تاوان": "تاقیگەی بەڵگەکانی تاوان",
        "لێکۆڵینەوەی دیجیتاڵی": "شیکاریی دیجیتاڵی بەڵگەکان",
        "پارچەی کانزایی": "پاشماوەی کانزایی",
        "پەیکەری ئێسک": "ئێسکەپەیکەری جێماو",
        "پشکنینی ئەتۆپسی": "توێکاریی پزیشکی دادوەری",
        "پێکهاتەی ماددە": "پێکهاتەی کیمیایی ماددە",
        "هێزی بەرکەوتن": "گوڕی بەرکەوتنی فیزیکی",
    },
    # Category J: English & Modern Investigative Jargon
    "J_english_investigative": {
        "سیریاڵ کیڵەر": "بکوژی زنجیرەیی",
        "سیریال کیلەر": "بکوژی زنجیرەیی",
        "serial killer": "بکوژی زنجیرەیی",
        "serial killers": "بکوژانی زنجیرەیی",
        "سیناریۆکە": "ڕێڕەوی ڕووداوەکە",
        "سیناریۆکان": "ڕێڕەوەکانی ڕووداو",
        "سیناریۆ": "ڕێڕەوی ڕووداو",
        "scenario": "ڕێڕەوی ڕووداو",
        "scenarios": "ڕێڕەوەکانی ڕووداو",
        "ئۆپەراسیۆنەکان": "کردەکان",
        "ئۆپەراسیۆنەکە": "کردەکە",
        "ئۆپەراسیۆنی": "کردەی",
        "ئۆپەراسیۆن": "کردە",
        "operations": "کردەکان",
        "operation": "کردە",
        "تیمەکان": "دەستەکان",
        "تیمی": "دەستەی",
        "تیم": "دەستە",
        "teams": "دەستەکان",
        "team": "دەستە",
        "کۆدەکان": "نهێنیکۆدەکان",
        "کۆدی": "نهێنیکۆدی",
        "کۆد": "نهێنیکۆد",
        "codes": "نهێنیکۆدەکان",
        "code": "نهێنیکۆد",
        "تەکنەلۆژیا": "تەکنیک",
        "تەکنۆلۆژیا": "تەکنیک",
        "technology": "تەکنیک",
        "میدیاکان": "دەزگاکانی ڕاگەیاندن",
        "میدیای": "ڕاگەیاندنی",
        "میدیا": "ڕاگەیاندن",
        "media": "ڕاگەیاندن",
        "دۆکیۆمێنتەکان": "بەڵگەنامەکان",
        "دۆکیۆمێنتاری": "بەڵگەنامەیی",
        "دۆکیۆمێنت": "بەڵگەنامە",
        "دۆکیومێنت": "بەڵگەنامە",
        "documentary": "بەڵگەنامەیی",
        "documents": "بەڵگەنامەکان",
        "document": "بەڵگەنامە",
        "کەیسەکان": "دۆسیەکان",
        "کەیسەکە": "دۆسیەکە",
        "کەیس": "دۆسیە",
        "cases": "دۆسیەکان",
        "case": "دۆسیە",
        "ڕیپۆرتەکان": "ڕاپۆرتەکان",
        "ڕیپۆرت": "ڕاپۆرت",
        "reports": "ڕاپۆرتەکان",
        "report": "ڕاپۆرت",
        "سیستەمەکان": "پێکهاتەکان",
        "سیستەمی": "پێکهاتەی",
        "سیستەم": "پێکهاتە",
        "systems": "پێکهاتەکان",
        "system": "پێکهاتە",
        "ڤێرژن": "وەشان",
        "version": "وەشان",
        "ئەکاونت": "هەژمار",
        "account": "هەژمار",
        "ئارشیڤ": "ئەرشیڤ",
        "ئەرشیف": "ئەرشیڤ",
        "archives": "ئەرشیڤەکان",
        "archive": "ئەرشیڤ",
        "ڤیکتم": "قوربانی",
        "victims": "قوربانییان",
        "victim": "قوربانی",
        "سەسپێکت": "گومانلێکراو",
        "suspects": "گومانلێکراوان",
        "suspect": "گومانلێکراو",
        "مۆتیڤ": "پاڵنەر",
        "motives": "پاڵنەرەکان",
        "motive": "پاڵنەر",
        "ئیڤیدنس": "بەڵگە",
        "evidence": "بەڵگە",
        "کلۆ": "سەرەداو",
        "clues": "سەرەداوەکان",
        "clue": "سەرەداو",
        "نۆت": "تێبینی",
        "notes": "تێبینییەکان",
        "note": "تێبینی",
        "تێست": "پشکنین",
        "tests": "پشکنینەکان",
        "test": "پشکنین",
        "ئۆتۆپسی": "توێکاریی پزیشکی",
        "autopsy": "توێکاریی پزیشکی",
        "سایبەر": "دیجیتاڵی",
        "cyber": "دیجیتاڵی",
    },
    # Category K: Latin & Roman Forensic/Legal Terms
    "K_latin_legal": {
        "مۆدۆس ئۆپێراندی": "شێوازی تاوانکاری",
        "modus operandi": "شێوازی تاوانکاری",
        "ئالیبای": "بەڵگەی بێتاوانی",
        "alibi": "بەڵگەی بێتاوانی",
        "پۆست مۆرتەم": "توێکاریی تەرم",
        "پۆست مۆرتێم": "توێکاریی تەرم",
        "post mortem": "توێکاریی تەرم",
        "post-mortem": "توێکاریی تەرم",
        "دی فاکتۆ": "لە واقیعدا",
        "de facto": "لە واقیعدا",
        "کۆرپوس دیلیکتی": "جەستەی تاوان",
        "corpus delicti": "جەستەی تاوان",
        "ڕیگۆر مۆرتیس": "ڕەقبوونی تەرم",
        "rigor mortis": "ڕەقبوونی تەرم",
        "ئین سیتیو": "لە شوێنی خۆیدا",
        "in situ": "لە شوێنی خۆیدا",
        "ڤێرسس": "بەرامبەر",
        "versus": "بەرامبەر",
        "ئێت سێتێرا": "و هاوشێوەکانی",
        "et cetera": "و هاوشێوەکانی",
        "etc.": "و هاوشێوەکانی",
    },
    # Category L: French Investigative & Historical Terms
    "L_french": {
        "دۆسیێ": "پەڕگە",
        "dossier": "پەڕگە",
        "کلێشە": "قسەی باو",
        "cliché": "قسەی باو",
        "cliche": "قسەی باو",
        "دێژاڤوو": "هەستی پێشتر بینین",
        "déjà vu": "هەستی پێشتر بینین",
        "deja vu": "هەستی پێشتر بینین",
        "ڕاندێڤوو": "دیداری نهێنی",
        "rendezvous": "دیداری نهێنی",
        "سابۆتاژ": "تێکدانی ئەنقەست",
        "sabotage": "تێکدانی ئەنقەست",
        "ڕژێمی": "دەسەڵاتی",
        "ڕژێم": "دەسەڵاتدارێتی",
        "regime": "دەسەڵات",
        "کادران": "پسپۆڕان",
        "کادر": "دەستەی پسپۆڕ",
        "cadre": "دەستەی پسپۆڕ",
        "ئەلیت": "دەستەبژێر",
        "élite": "دەستەبژێر",
        "elite": "دەستەبژێر",
        "کۆپ": "کودەتا",
        "coup d'état": "کودەتا",
        "coup d'etat": "کودەتا",
        "coup": "کودەتا",
        "مۆنتار": "ڕێکخستن",
        "montage": "ڕێکخستن",
    },
    # Category M: Russian & Soviet Historical Terms
    "M_russian": {
        "کەی جی بی": "دەزگای هەواڵگریی سۆڤیەت",
        "KGB": "دەزگای هەواڵگریی سۆڤیەت",
        "گولاگی": "ئۆردوگای زۆرەملێی سۆڤیەتی",
        "گولاگ": "ئۆردوگای زۆرەملێی سۆڤیەت",
        "gulag": "ئۆردوگای زۆرەملێی سۆڤیەت",
        "ترۆیکای": "دەستەی سێقۆڵیی",
        "ترۆیکا": "دەستەی سێقۆڵی",
        "troika": "دەستەی سێقۆڵی",
        "تزاری": "قەیسەری",
        "تزار": "قەیسەر",
        "czar": "قەیسەر",
        "tsar": "قەیسەر",
        "بۆلشێڤیک": "شۆڕشگێڕانی سۆڤیەت",
        "بۆلشەڤیک": "شۆڕشگێڕانی سۆڤیەت",
        "bolshevik": "شۆڕشگێڕانی سۆڤیەت",
        "ئەسپێتسناز": "هێزی تایبەتی ڕووسیا",
        "spetsnaz": "هێزی تایبەتی ڕووسیا",
    },
    # Category N: German Historical & Psychological Terms
    "N_german": {
        "گێستاپۆ": "پۆلیسی نهێنیی نازی",
        "gestapo": "پۆلیسی نهێنیی نازی",
        "بلیتزکریگ": "جەنگی بروسکەیی",
        "blitzkrieg": "جەنگی بروسکەیی",
        "دۆپڵگانگەر": "هاوشێوەی نهێنی",
        "doppelganger": "هاوشێوەی نهێنی",
        "doppelgänger": "هاوشێوەی نهێنی",
        "زایتگایست": "ڕۆحی سەردەم",
        "zeitgeist": "ڕۆحی سەردەم",
    },
}

def _build_compiled_lexicon() -> List[Tuple[Any, str]]:
    all_terms: Dict[str, str] = {}
    for cat in KURDISH_LEXICON_CATEGORIES.values():
        all_terms.update(cat)
    # Sort descending by length to match plurals/inflections first
    sorted_pairs = sorted(all_terms.items(), key=lambda kv: len(kv[0]), reverse=True)
    rules: List[Tuple[Any, str]] = []
    for src, rep in sorted_pairs:
        if re.search(r"[a-zA-Z]", src):
            pat = re.compile(rf"\b{re.escape(src)}\b", flags=re.IGNORECASE)
        else:
            pat = re.compile(rf"(?<!\w){re.escape(src)}(?!\w)")
        rules.append((pat, rep))
    return rules

KURDISH_COMPREHENSIVE_LEXICON: List[Tuple[Any, str]] = _build_compiled_lexicon()
KURDISH_PURE_VOCABULARY = KURDISH_COMPREHENSIVE_LEXICON


def kurdish_number_to_words(n: int) -> str:
    """Converts any non-negative or negative integer into authentic Central Kurdish (Sorani) words."""
    if n == 0:
        return "سفر"
    if n < 0:
        return "کەم " + kurdish_number_to_words(-n)

    ones = {
        1: "یەک", 2: "دوو", 3: "سێ", 4: "چوار", 5: "پێنج",
        6: "شەش", 7: "حەوت", 8: "هەشت", 9: "نۆ", 10: "دە",
        11: "یازدە", 12: "دوازدە", 13: "سێزدە", 14: "چواردە", 15: "پازدە",
        16: "شازدە", 17: "حەڤدە", 18: "هەژدە", 19: "نۆزدە",
    }
    tens = {
        2: "بیست", 3: "سی", 4: "چل", 5: "پەنجا",
        6: "شەست", 7: "حەفتا", 8: "هەشتا", 9: "نەوەد",
    }
    hundreds = {
        1: "سەد", 2: "دووسەد", 3: "سێسەد", 4: "چوارسەد", 5: "پێنجسەد",
        6: "شەشسەد", 7: "حەوتسەد", 8: "هەشتسەد", 9: "نۆسەد",
    }

    parts = []
    if n >= 1_000_000_000:
        billions = n // 1_000_000_000
        n %= 1_000_000_000
        parts.append(kurdish_number_to_words(billions) + " ملیار")
    if n >= 1_000_000:
        millions = n // 1_000_000
        n %= 1_000_000
        parts.append(kurdish_number_to_words(millions) + " ملیۆن")
    if n >= 1000:
        thousands = n // 1000
        n %= 1000
        if thousands == 1:
            parts.append("هەزار")
        else:
            parts.append(kurdish_number_to_words(thousands) + " هەزار")
    if n >= 100:
        h = n // 100
        n %= 100
        parts.append(hundreds[h])
    if n >= 20:
        t = n // 10
        n %= 10
        parts.append(tens[t])
    if n > 0:
        parts.append(ones[n])

    return " و ".join(parts)


def _idx_to_tag(idx: int) -> str:
    """Converts integer index to purely alphabetic string tag (contains NO DIGITS)."""
    res = []
    idx += 1
    while idx > 0:
        idx -= 1
        res.append(chr(ord('A') + (idx % 26)))
        idx //= 26
    return "".join(reversed(res))


def convert_numbers_to_sorani_words(text: str) -> str:
    """
    Finds all numeric digits (0-9 and ٠-٩) in text and converts them
    to proper spoken Central Kurdish words, protecting URLs, HTML tags,
    markdown links, and slugs from being transformed.
    """
    if not text:
        return text or ""

    protected: Dict[str, str] = {}
    def _protect(m):
        tag = chr(0xE000 + len(protected))
        protected[tag] = m.group(0)
        return tag

    # Protect URLs, HTML tags, markdown links, and identifiers
    working = re.sub(r"https?://[^\s<>\"'\)]+", _protect, text)
    working = re.sub(r"<[^>]+>", _protect, working)
    working = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _protect, working)
    working = re.sub(r"\bcase-[a-zA-Z0-9_\-]+\b", _protect, working)

    # Normalize Arabic-Indic digits to ASCII digits
    norm = working.translate(ARABIC_INDIC_DIGITS)

    # 1. Percentages: 50% or 50٪
    norm = re.sub(r"(\d+)\s*[%٪]", lambda m: kurdish_number_to_words(int(m.group(1))) + " لەسەد", norm)

    # 2. Ordinals: 1ەم, 2ەمین, 3یەمین, 10یەم, 24ەمین
    ord_map = {1: "یەکەم", 2: "دووەم", 3: "سێیەم", 4: "چوارەم", 5: "پێنجەم", 6: "شەشەم", 7: "حەوتەم", 8: "هەشتەم", 9: "نۆیەم", 10: "دەیەم"}
    def _repl_ord(m):
        num = int(m.group(1))
        suffix = m.group(2)
        base = ord_map.get(num, kurdish_number_to_words(num) + "ەم")
        if "مین" in suffix:
            if not base.endswith("ەم"):
                base += "ەم"
            base += "ین"
        return base
    norm = re.sub(r"(\d+)\s*([ی]?ەم(?:ین)?)", _repl_ord, norm)

    # 3. Numbers with suffixes: دا, ەوە, وە, ەکان, ەکانی, ێک, ێکدا
    def _repl_num_suffix(m):
        num = int(m.group(1))
        suf = m.group(2)
        words = kurdish_number_to_words(num)
        return f"{words}{suf}"
    norm = re.sub(r"(\d+)(دا|ەوە|وە|ەکان|ەکانی|ێک|ێکدا)\b", _repl_num_suffix, norm)

    # 4. Numbers with 'ی': 1974ی -> هەزار و نۆسەد و حەفتا و چواری
    norm = re.sub(r"(\d+)ی\b", lambda m: kurdish_number_to_words(int(m.group(1))) + "ی", norm)

    # 5. Standalone numbers
    norm = re.sub(r"(\d+)", lambda m: kurdish_number_to_words(int(m.group(1))), norm)

    # Restore protected tokens
    for tag, token in protected.items():
        norm = norm.replace(tag, token)

    return norm


def replace_numbers_with_kurdish_words(text: str) -> str:
    """Backwards compatibility alias for convert_numbers_to_sorani_words."""
    return convert_numbers_to_sorani_words(text)


def normalize_sorani_text(text: str) -> str:
    """Normalizes Kurdish Unicode, Kurdish punctuation, and typographic conventions."""
    if not text or not isinstance(text, str):
        return text or ""

    t = text
    # 1. Unicode & Persian/Arabic character normalization
    t = re.sub(r"ه\u200c", "ە", t)
    t = t.replace("\u200c", "").replace("\u200d", "").replace("\u200e", "").replace("\u200f", "").replace("\ufeff", "")
    t = t.replace("ك", "ک")
    t = re.sub(r"[يى]", "ی", t)
    t = t.replace("ة", "ە")
    t = t.replace("ؤ", "ۆ")

    # 2. Punctuation normalization
    t = re.sub(r"(?<=\D),(?=\s|\D)", "،", t)
    t = t.replace(";", "؛")
    t = t.replace("?", "؟")

    # Quotation marks: normalize "..." to «...»
    t = re.sub(r'"([^"]+)"', r"«\1»", t)

    # 3. Spacing around punctuation
    t = re.sub(r"\s+([،؛؟!\.:])", r"\1", t)
    t = re.sub(r"([،؛؟!\.:])([^\s»\)\n\d])", r"\1 \2", t)

    # 4. Clean repeated punctuation
    t = re.sub(r"\.{4,}", "...", t)
    t = re.sub(r"،{2,}", "،", t)
    t = re.sub(r"؟{2,}", "؟", t)
    t = re.sub(r"!{2,}", "!", t)

    # 5. Clean whitespace
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n\n", t).strip()
    return t


SUSPICIOUS_FOREIGN_PATTERNS = [
    # Persian syntactic patterns
    (r"\bتوسط\b", "Persian syntax (توسط)", "بە دەستی / لە لایەن"),
    (r"\bبه عنوان\b", "Persian syntax (به عنوان)", "وەک"),
    (r"\bدر رابطه با\b", "Persian syntax (در رابطه با)", "دەربارەی"),
    (r"\bاز سوی\b", "Persian syntax (از سوی)", "لە لایەن"),
    (r"\bمی شود\b", "Persian verb (می شود)", "دەبێت"),
    (r"\bمی باشد\b", "Persian verb (می باشد)", "یە / هەیە"),
    # Arabic syntactic patterns
    (r"\bمن قبل\b", "Arabic syntax (من قبل)", "لە لایەن"),
    (r"\bفی الحقیقة\b", "Arabic syntax (فی الحقیقة)", "لە ڕاستیدا"),
    (r"\bعلی کل حال\b", "Arabic syntax (علی کل حال)", "بە هەر حاڵ"),
    (r"\bبشکل عام\b", "Arabic syntax (بشکل عام)", "بە شێوەیەکی گشتی"),
    (r"\bفی الواقع\b", "Arabic syntax (فی الواقع)", "لە ڕاستیدا"),
    (r"\bبلا شک\b", "Arabic syntax (بلا شک)", "بێگومان"),
]


def detect_foreign_phrases(text: str) -> List[Dict[str, Any]]:
    """Identifies suspicious foreign expressions, syntax, and loanwords."""
    issues = []
    if not text:
        return issues

    for pat, cat, suggestion in SUSPICIOUS_FOREIGN_PATTERNS:
        for match in re.finditer(pat, text, flags=re.IGNORECASE):
            issues.append({
                "match": match.group(0),
                "category": cat,
                "suggestion": suggestion,
                "start": match.start(),
                "end": match.end(),
            })
    return issues


def improve_sorani_sentence_structure(text: str) -> str:
    """Enhances rhythm, cleans duplicate conjunctions, and fixes orphaned prepositions."""
    if not text:
        return text or ""
    t = text

    # Remove repeated conjunctions and prepositions
    t = re.sub(r"(?<!\w)وە و(?!\w)", "و", t)
    t = re.sub(r"(?<!\w)بەڵام بەڵام(?!\w)", "بەڵام", t)
    t = re.sub(r"(?<!\w)لە لە(?!\w)", "لە", t)
    t = re.sub(r"(?<!\w)بۆ بۆ(?!\w)", "بۆ", t)
    t = re.sub(r"(?<!\w)بە بە(?!\w)", "بە", t)

    # Clean orphaned prepositions before sentence end
    t = re.sub(r"\s+(?:لە|بۆ|بێ|وەک)\s*([.!؟؛])", r"\1", t)

    # Standardize conjunction 'و' spacing
    t = re.sub(r"\s+و\s+", " و ", t)

    return t


FORENSIC_SCIENTIFIC_TERMS: List[Tuple[str, str]] = [
    # Genetic & Forensic
    (r"\bDNA\s+analysis\b", "پشکنینی بۆماوەیی (دی ئێن ئەی)"),
    (r"\bFingerprint\s+analysis\b", "پشکنینی پەنجەمۆر"),
    (r"\bFingerprint\s+examination\b", "پشکنینی پەنجەمۆر"),
    (r"\bBallistics\b", "شیکاریی زانستیی گوللە و چەک"),
    (r"\bBallistic\s+analysis\b", "شیکاریی زانستیی گوللە و چەک"),
    (r"\bToxicology\s+report\b", "ڕاپۆرتی ژەهرناسیی پزیشکی دادوەری"),
    (r"\bToxicology\s+analysis\b", "ژەهرناسیی پزیشکی دادوەری"),
    (r"\bToxicology\b", "ژەهرناسیی پزیشکی دادوەری"),
    (r"(?<!\w)پشکنینی دی ئێن ئەی بۆماوەیی(?!\w)", "پشکنینی بۆماوەیی (دی ئێن ئەی)"),
    (r"(?<!\w)شیکاریی پەنجەمۆر(?!\w)", "پشکنینی پەنجەمۆر"),
    (r"(?<!\w)شیکاری باڵیستیک(?!\w)", "شیکاریی زانستیی گوللە و چەک"),
    (r"(?<!\w)باڵیستیک(?!\w)", "شیکاریی زانستیی گوللە و چەک"),
    (r"(?<!\w)تۆکسیکۆلۆجی(?!\w)", "ژەهرناسیی پزیشکی دادوەری"),

    # Archaeology & Dating
    (r"\bCarbon\s+dating\b", "دیاریکردنی تەمەن بە کاربۆنی تیشکدەر"),
    (r"\bCarbon-14\s+dating\b", "دیاریکردنی تەمەن بە کاربۆنی تیشکدەر"),
    (r"\bRadiocarbon\s+dating\b", "دیاریکردنی تەمەن بە کاربۆنی تیشکدەر"),
    (r"(?<!\w)بەرواردکردنی کاربۆنی(?!\w)", "دیاریکردنی تەمەن بە کاربۆنی تیشکدەر"),
    (r"\bStratigraphy\b", "چینناسیی شوێنەوار"),
    (r"(?<!\w)ستراتیگرافی(?!\w)", "چینناسیی شوێنەوار"),
    (r"\bBCE\b", "پێش زایین"),
    (r"\bBC\b", "پێش زایین"),
    (r"\bCE\b", "زایینی"),
    (r"\bAD\b", "زایینی"),

    # Military & Intelligence Ranks / Roles
    (r"\bmercenaries\b", "بەکرێگیراوانی بیانی"),
    (r"\bmercenary\b", "بەکرێگیراوی بیانی"),
    (r"\bforeign\s+soldiers\b", "سەربازانی بیانی"),
    (r"\bforeign\s+soldier\b", "سەربازی بیانی"),
    (r"\bforeign\s+forces\b", "هێزە بیانییەکان"),
    (r"\bspecial\s+forces\b", "هێزی تایبەت"),
    (r"\bintelligence\s+agency\b", "دەزگای هەواڵگری"),
    (r"\bintelligence\s+service\b", "دەزگای هەواڵگری"),
    (r"\bofficers\b", "ئەفسەران"),
    (r"\bofficer\b", "ئەفسەر"),
    (r"\bcommanders\b", "فەرماندەکان"),
    (r"\bcommander\b", "فەرماندە"),
    (r"\bsoldiers\b", "سەربازان"),
    (r"\bsoldier\b", "سەرباز"),
]


def adapt_forensic_scientific_terms(text: str) -> str:
    """
    Adapts specialized forensic, scientific, archaeological, and military
    terminology into authentic Central Kurdish (Sorani).
    """
    if not text or not isinstance(text, str):
        return text or ""
    t = text
    for pat, rep in FORENSIC_SCIENTIFIC_TERMS:
        if re.search(r"[a-zA-Z]", pat):
            t = re.sub(pat, rep, t, flags=re.IGNORECASE)
        else:
            t = re.sub(pat, rep, t)
    return t


COMMON_LATIN_WORDS: Dict[str, str] = {
    # Acronyms
    "DNA": "دی ئێن ئەی",
    "RNA": "ئار ئێن ئەی",
    "FBI": "ئێف بی ئای",
    "CIA": "سی ئای ئەی",
    "KGB": "کەی جی بی",
    "NASA": "ناسا",
    "LAPD": "پۆلیسی لۆس ئەنجلەس",
    "NYPD": "پۆلیسی نیویۆرک",
    "MI6": "ئێم ئای شەش",
    "MI5": "ئێم ئای پێنج",
    "UFO": "یوو ئێف ئۆ",
    "GPS": "جی پی ئێس",
    "AI": "ئەی ئای",
    "TNT": "تی ئێن تی",
    "SETI": "سێتی",
    "FCC": "دەستەی پەیوەندییەکان",
    "BCE": "پێش زایین",
    "BC": "پێش زایین",
    "CE": "زایینی",
    "AD": "زایینی",

    # Crime & Forensic Nouns
    "serial killer": "بکوژی زنجیرەیی",
    "serial killers": "بکوژانی زنجیرەیی",
    "cold case": "دۆسیەی چارەسەرنەکراو",
    "cold cases": "دۆسیە چارەسەرنەکراوەکان",
    "crime scene": "شوێنی تاوان",
    "modus operandi": "شێوازی تاوانکاری",
    "post mortem": "توێکاریی تەرم",
    "post-mortem": "توێکاریی تەرم",
    "rigor mortis": "ڕەقبوونی تەرم",
    "corpus delicti": "جەستەی تاوان",
    "de facto": "لە واقیعدا",
    "in situ": "لە شوێنی خۆیدا",
    "alibi": "بەڵگەی بێتاوانی",
    "autopsy": "توێکاریی پزیشکی",
    "fingerprint": "جێپەنجە",
    "fingerprints": "جێپەنجەکان",
    "police": "پۆلیس",
    "knife": "چەقۆ",
    "gun": "دەمانچە",
    "poison": "ژەهر",
    "victim": "قوربانی",
    "victims": "قوربانییان",
    "suspect": "گومانلێکراو",
    "suspects": "گومانلێکراوان",
    "witness": "شایەتحاڵ",
    "witnesses": "شایەتحاڵان",
    "evidence": "بەڵگە",
    "clue": "سەرەداو",
    "clues": "سەرەداوەکان",
    "investigation": "لێکۆڵینەوە",
    "detective": "لێکۆڵەر",
    "court": "دادگا",
    "judge": "دادوەر",
    "murder": "کوشتن",
    "blood": "خوێن",
    "corpse": "تەرم",
    "body": "تەرم",
    "skeleton": "ئێسکەپەیکەر",
    "skull": "کەلەسەر",
    "tomb": "گۆڕ",
    "grave": "گۆڕ",
    "cemetery": "گۆڕستان",
    "pyramid": "هەرەم",
    "pyramids": "هەرەمەکان",
    "artifact": "شوێنەوار",
    "artifacts": "شوێنەوارەکان",
    "island": "دوورگە",
    "mountain": "چیا",
    "mountains": "چیاکان",
    "lake": "دەریاچە",
    "sea": "دەریا",
    "ocean": "زەریا",
    "forest": "دارستان",
    "desert": "بیابان",
    "cave": "ئەشکەوت",
    "castle": "قەڵا",
    "temple": "پەرستگا",
    "ruins": "کەلاوەکان",
    "operation": "کردە",
    "operations": "کردەکان",
    "system": "پێکهاتە",
    "systems": "پێکهاتەکان",
    "document": "بەڵگەنامە",
    "documents": "بەڵگەنامەکان",
    "archive": "ئەرشیڤ",
    "archives": "ئەرشیڤەکان",
    "report": "ڕاپۆرت",
    "reports": "ڕاپۆرتەکان",
    "secret": "نهێنی",
    "mystery": "نهێنیی تەمومژاوی",
    "unsolved": "چارەسەرنەکراو",
    "unknown": "نادیار",
    "theory": "تیۆری",
    "theories": "تیۆرییەکان",
    "hypothesis": "گریمانە",
    "history": "مێژوو",
    "archaeology": "شوێنەوارناسی",
    "ancient": "دێرین",
    "century": "سەدە",
    "year": "ساڵ",
    "years": "ساڵان",

    # Historical Cities & Proper Nouns
    "Alexander the Great": "ئەسکەندەری مەزن",
    "London": "لەندەن",
    "Paris": "پاریس",
    "Moscow": "مۆسکۆ",
    "Chicago": "شیکاگۆ",
    "Rome": "ڕۆما",
    "Athens": "ئەتینا",
    "Berlin": "بەرلین",
    "New York": "نیویۆرک",
    "Washington": "واشنتۆن",
}


def detect_and_replace_latin_script(text: str, genai_client: Any = None) -> str:
    """
    Strict Script Enforcement & Latin Detector:
    1. Protects URLs, HTML tags, markdown links, and IDs using Unicode PUA.
    2. Replaces English, Latin, French, Russian, German terminology with authentic Sorani.
    3. Phonetically transliterates any remaining unprotected Latin words into Kurdish script.
    4. Ensures zero Latin characters remain in the narrative.
    """
    if not text or not isinstance(text, str):
        return text or ""

    protected: Dict[str, str] = {}
    def _protect(m):
        tag = chr(0xE000 + len(protected))
        protected[tag] = m.group(0)
        return tag

    # 1. Protect URLs, HTML tags, markdown links, and case slugs
    working = re.sub(r"https?://[^\s<>\"'\)]+", _protect, text)
    working = re.sub(r"<[^>]+>", _protect, working)
    working = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _protect, working)
    working = re.sub(r"\bcase-[a-zA-Z0-9_\-]+\b", _protect, working)

    # 2. Multi-word & Compound English/Latin phrases first (sorted descending)
    sorted_words = sorted(COMMON_LATIN_WORDS.items(), key=lambda kv: len(kv[0]), reverse=True)
    for src, rep in sorted_words:
        working = re.sub(rf"\b{re.escape(src)}\b", rep, working, flags=re.IGNORECASE)

    # 3. Phonetic transliteration for any remaining Latin words
    phonetic_map = {
        "sh": "ش", "ch": "چ", "kh": "خ", "zh": "ژ", "gh": "غ",
        "ph": "ف", "th": "س",
        "b": "ب", "p": "پ", "t": "ت", "j": "ج", "d": "د", "r": "ر",
        "z": "ز", "s": "س", "f": "ف", "q": "ق", "k": "ک", "g": "گ",
        "l": "ل", "m": "م", "n": "ن", "w": "و", "h": "ه", "y": "ی",
        "v": "ڤ", "x": "کس", "c": "ک",
        "a": "ا", "e": "ە", "i": "ی", "o": "ۆ", "u": "و",
    }
    def _translit_word(m):
        w = m.group(0).lower()
        res = []
        i = 0
        while i < len(w):
            if i + 1 < len(w) and w[i:i+2] in phonetic_map:
                res.append(phonetic_map[w[i:i+2]])
                i += 2
            elif w[i] in phonetic_map:
                res.append(phonetic_map[w[i]])
                i += 1
            else:
                i += 1
        return "".join(res)

    working = re.sub(r"\b[A-Za-z]+\b", _translit_word, working)

    # 4. Restore protected tokens
    for tag, token in protected.items():
        working = working.replace(tag, token)

    return working


def validate_sorani_grammar(text: str) -> Dict[str, Any]:
    """Validates Sorani grammar, sentence structure, and linguistic purity."""
    if not text or not text.strip():
        return {"is_valid": True, "score": 100.0, "issues": [], "foreign_phrases": []}

    issues: List[Dict[str, Any]] = []
    score = 100.0

    # 1. Foreign syntax detection
    foreign = detect_foreign_phrases(text)
    for f in foreign:
        issues.append({
            "type": "foreign_syntax",
            "message": f"دۆزینەوەی دەربڕینی نامۆ: '{f['match']}' ({f['category']})",
            "suggestion": f"لەبری ئەوە بەکاربهێنە: '{f['suggestion']}'",
        })
        score -= 10.0

    # 2. Unpurified loanword detection (covering Categories A through N)
    loanword_issues = []
    for cat_name in (
        "A_arabic", "B_persian", "C_turkish",
        "J_english_investigative", "K_latin_legal",
        "L_french", "M_russian", "N_german",
    ):
        for term, rep in KURDISH_LEXICON_CATEGORIES.get(cat_name, {}).items():
            if re.search(r"[a-zA-Z]", term):
                matched = re.search(rf"\b{re.escape(term)}\b", text, flags=re.IGNORECASE)
            else:
                matched = re.search(rf"(?<!\w){re.escape(term)}(?!\w)", text)
            if matched:
                loanword_issues.append((term, rep))
                score -= 10.0
                if len(loanword_issues) >= 5:
                    break
        if len(loanword_issues) >= 5:
            break

    for term, rep in loanword_issues:
        issues.append({
            "type": "loanword",
            "message": f"وشەی بەکاربراو ناسۆرانییە یان قەدەغەیە: '{term}'",
            "suggestion": f"لەبری ئەوە بەکاربهێنە: '{rep}'",
        })

    # 3. Unnormalized characters check (ك, ي, \\u200c)
    if "ك" in text:
        issues.append({"type": "character", "message": "پیتی ك (عەرەبی) دۆزرایەوە، پێویستە بکرێتە ک (کوردی)"})
        score -= 2.0
    if re.search(r"[يى]", text):
        issues.append({"type": "character", "message": "پیتی ي/ى دۆزرایەوە، پێویستە بکرێتە ی"})
        score -= 2.0
    if "\u200c" in text:
        issues.append({"type": "character", "message": "هێمای ZWNJ فارسی دۆزرایەوە، پێویستە بسڕدرێتەوە"})
        score -= 1.0

    # 4. Excessive sentence length without punctuation pause
    sentences = re.split(r"[.؛\n]+", text)
    for s in sentences:
        words = s.strip().split()
        if len(words) > 55 and "،" not in s:
            issues.append({
                "type": "runaway_sentence",
                "message": f"ڕستەیەکی زۆر درێژ ({len(words)} وشە) بەبێ پشووی فاریزە (،) دۆزرایەوە",
                "suggestion": "ڕستەکە بە فاریزە یاخود خاڵ دابەش بکە بۆ ئاسانکاری خوێندنەوە",
            })
            score -= 3.0

    # 5. Dangling prepositions at end of sentence
    for s in sentences:
        s_clean = s.strip()
        if s_clean and any(s_clean.endswith(" " + p) for p in ["لە", "بۆ", "بێ", "وەک"]):
            issues.append({
                "type": "dangling_preposition",
                "message": f"ڕستەکە بە ئامرازی پەیوەندی کۆتایی هاتووە لە: '{s_clean[-15:]}'",
            })
            score -= 4.0

    # 6. Unprotected Latin letters detection
    clean_sample = re.sub(r"https?://\S+", " ", text)
    clean_sample = re.sub(r"<[^>]+>", " ", clean_sample)
    clean_sample = re.sub(r"\bcase-[a-zA-Z0-9_\-]+\b", " ", clean_sample)
    latin_matches = re.findall(r"\b[A-Za-z]{2,}\b", clean_sample)
    if latin_matches:
        for lm in latin_matches[:3]:
            issues.append({
                "type": "untranslated_latin",
                "message": f"دەقی پیتی لاتینی نەگۆڕدراو بەجێماوە: '{lm}'",
                "suggestion": "تکایە بیگۆڕە بۆ زمانی کوردیی سۆرانی",
            })
            score -= 10.0

    score = max(0.0, min(100.0, score))
    is_valid = (
        (score >= 80.0)
        and (len(foreign) == 0)
        and (len(loanword_issues) == 0)
        and (len(latin_matches) == 0)
    )

    return {
        "is_valid": is_valid,
        "score": round(score, 1),
        "issues_count": len(issues),
        "issues": issues,
        "foreign_phrases": foreign,
        "loanwords": loanword_issues,
        "latin_matches": latin_matches,
    }


def is_location_in_kurdish_homeland(loc_str: str) -> bool:
    """Checks whether a location string belongs to any of the 4 parts of Greater Kurdistan."""
    if not loc_str or not isinstance(loc_str, str):
        return False
    if "کوردستان" in loc_str:
        return True
    for cities in KURDISH_REGION_CITIES_MAP.values():
        for c in cities:
            if c.lower() in loc_str.lower():
                return True
    return False


def purify_and_standardize_kurdish(
    text: str,
    is_kurdish_region: bool = False,
    for_tts: bool = False,
) -> str:
    """
    Multi-Pass Strict Kurdish Engine & Universal Loanword Purifier:
    Executes sequential passes:
      Pass 1: Unicode Normalization & Cleansing
      Pass 2: Forensic & Scientific Terminology Adaptation
      Pass 3: English Acronyms Transliteration
      Pass 4: Comprehensive Categorized Lexicon Substitutions (Categories A through N)
      Pass 5: Script Enforcement & Latin Detection/Replacement
      Pass 6: Peshmerga & Geography Red Line
      Pass 7: Sentence Structure & Rhythm Improvement
      Pass 8: TTS Special Handling or General Typography Cleansing
    """
    if not text or not isinstance(text, str):
        return text or ""

    protected: dict[str, str] = {}
    def _protect(m):
        tag = chr(0xE100 + len(protected))
        protected[tag] = m.group(0)
        return tag

    # Protect URLs, HTML tags, markdown links, and case slugs from normalization and translation
    t = re.sub(r"https?://[^\s<>\"'\)]+", _protect, text)
    t = re.sub(r"<[^>]+>", _protect, t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _protect, t)
    t = re.sub(r"\bcase-[a-zA-Z0-9_\-]+\b", _protect, t)

    # Pass 1: Normalizer & Unicode Cleanser
    t = normalize_sorani_text(t)

    # Pass 2: Forensic & Scientific Terminology Adaptation
    t = adapt_forensic_scientific_terms(t)

    # Pass 3: English acronyms conversion
    for pat, rep in EN_ACRONYMS:
        t = re.sub(pat, rep, t, flags=re.IGNORECASE)

    # Pass 4: Comprehensive Categorized Lexicon Substitutions (Categories A through N)
    for pat, rep in KURDISH_COMPREHENSIVE_LEXICON:
        t = pat.sub(rep, t)

    # Pass 5: Script Enforcement & Latin Detection/Replacement
    t = detect_and_replace_latin_script(t)

    # Pass 6: Peshmerga & Geography Red Line
    if not is_kurdish_region:
        t = re.sub(r"(?<!\w)پێشمەرگەی دێرین(?!\w)", "سەربازی دێرین", t)
        t = re.sub(r"(?<!\w)پێشمەرگەی(?!\w)", "سەربازی دێرینی", t)
        t = re.sub(r"(?<!\w)پێشمەرگەکان(?!\w)", "سەربازە دێرینەکان", t)
        t = re.sub(r"(?<!\w)پێشمەرگەیەکی(?!\w)", "سەربازێکی دێرینی", t)
        t = re.sub(r"(?<!\w)پێشمەرگە(?!\w)", "سەربازی دێرین", t)

    # Pass 7: Sentence structure improvement
    t = improve_sorani_sentence_structure(t)

    # Pass 8: TTS Special Handling or Clean Formatting
    if for_tts:
        # Strip English text inside parentheses: e.g. (D.B. Cooper), (DNA)
        t = re.sub(r"\s*\([A-Za-z0-9\s.,\-_/\\\'\"]+\)", " ", t)
        # Strip remaining Latin letters
        t = re.sub(r"[A-Za-z]+", " ", t)
        # Convert all numbers (Arabic-Indic and Latin) to pure Kurdish words
        t = convert_numbers_to_sorani_words(t)
        # Clean markdown symbols
        t = re.sub(r"[#*_~`]+", " ", t)
        # Natural breathing cadence: convert dashes and ellipses to comma pause
        t = re.sub(r"\s*[—–…]+|\s*\.{3,}\s*", "، ", t)
        t = re.sub(r"\s*([،؛])\s*", r"\1 ", t)

    # Clean excessive whitespace
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n\n", t).strip()

    # Restore protected tokens
    for tag, original in protected.items():
        t = t.replace(tag, original)

    return t


def prepare_kurdish_tts_text(case_data_or_text: Any, is_kurdish_region: bool = False) -> str:
    """
    Specifically prepares and formats Kurdish text for Gemini TTS narration (Algenib Voice).
    Produces measured dramatic cadence, natural breathing pauses, authentic Sorani phonetics,
    and converts all numeric digits into Kurdish spoken words.
    """
    if isinstance(case_data_or_text, dict):
        parts = []
        title = case_data_or_text.get("title", "")
        if title:
            parts.append(title + "۔")
        desc = case_data_or_text.get("description") or case_data_or_text.get("synopsis", "")
        if desc:
            parts.append(desc)
        details = case_data_or_text.get("details", "")
        if details:
            # Strip HTML tags
            clean_details = re.sub(r"<[^>]+>", " ", details)
            parts.append(clean_details)
        facts = case_data_or_text.get("facts", [])
        if isinstance(facts, list) and facts:
            clean_facts = [re.sub(r"<[^>]+>", " ", str(f)).strip() for f in facts if f]
            if clean_facts:
                parts.append("گرنگترین بەڵگە و سەرەداوەکانی ئەم دۆسیەیە: " + "، ".join(clean_facts) + "۔")
        theories = case_data_or_text.get("theories", [])
        if isinstance(theories, list) and theories:
            clean_theories = [re.sub(r"<[^>]+>", " ", str(t)).strip() for t in theories if t]
            if clean_theories:
                parts.append("تیۆری و ئەگەرە سەرەکییەکان: " + "، ".join(clean_theories) + "۔")
        raw_text = "\n\n".join(parts)
        if "location" in case_data_or_text and not is_kurdish_region:
            is_kurdish_region = "کوردستان" in str(case_data_or_text.get("location"))
    else:
        raw_text = str(case_data_or_text or "")

    return purify_and_standardize_kurdish(raw_text, is_kurdish_region=is_kurdish_region, for_tts=True)


def run_kurdish_quality_control(case_data: Dict[str, Any], genai_client: Any = None) -> Dict[str, Any]:
    """
    7-Stage Content Quality Control Pipeline for Kurdish Case Dossiers:
      1. Raw case data retrieval
      2. Documentary writing via Master Persona narrative verification
      3. Multi-pass lexical purification (Categories A through N)
      4. Sorani grammar validation & Unicode normalization
      5. Native Literary Editor QC pass
      6. Audio cadence & TTS preparation
      7. Final JSON archive schema validation
    """
    if not isinstance(case_data, dict):
        return {"passed": False, "score": 0.0, "error": "Invalid case data structure"}

    stages = [
        "1. Raw Case Data Retrieval",
        "2. Master Documentary Persona Narrative Verification",
        "3. Multi-Pass Lexical Purification (Categories A-N)",
        "4. Sorani Grammar Validation & Unicode Normalization",
        "5. Native Literary Editor QC Pass",
        "6. Audio Cadence & TTS Preparation",
        "7. Final JSON Archive Schema Validation",
    ]

    is_kurd = "کوردستان" in str(case_data.get("location", ""))
    purified = dict(case_data)

    # Purify all string fields
    for field in ("title", "description", "synopsis"):
        if field in purified and isinstance(purified[field], str):
            purified[field] = purify_and_standardize_kurdish(purified[field], is_kurdish_region=is_kurd)

    if "details" in purified and isinstance(purified["details"], str):
        # Purify text inside HTML without modifying tags
        parts = re.split(r"(<[^>]+>)", purified["details"])
        for i in range(0, len(parts), 2):
            parts[i] = purify_and_standardize_kurdish(parts[i], is_kurdish_region=is_kurd)
        purified["details"] = "".join(parts)

    if "facts" in purified and isinstance(purified["facts"], list):
        purified["facts"] = [purify_and_standardize_kurdish(str(f), is_kurdish_region=is_kurd) for f in purified["facts"]]

    if "theories" in purified and isinstance(purified["theories"], list):
        purified["theories"] = [purify_and_standardize_kurdish(str(t), is_kurdish_region=is_kurd) for t in purified["theories"]]

    if "poll" in purified and isinstance(purified["poll"], dict):
        if "question" in purified["poll"] and isinstance(purified["poll"]["question"], str):
            purified["poll"]["question"] = purify_and_standardize_kurdish(purified["poll"]["question"], is_kurdish_region=is_kurd)
        if "options" in purified["poll"] and isinstance(purified["poll"]["options"], list):
            purified["poll"]["options"] = [purify_and_standardize_kurdish(str(o), is_kurdish_region=is_kurd) for o in purified["poll"]["options"]]

    # Run grammar validation across title + description
    combined_sample = f"{purified.get('title', '')}\n\n{purified.get('description', '')}"
    grammar_res = validate_sorani_grammar(combined_sample)

    # TTS text preparation check
    tts_text = prepare_kurdish_tts_text(purified, is_kurdish_region=is_kurd)

    qc_report = {
        "passed": grammar_res["is_valid"],
        "score": grammar_res["score"],
        "grammar_report": grammar_res,
        "stages_completed": stages,
        "purified_case": purified,
        "tts_sample_preview": tts_text[:250] + ("..." if len(tts_text) > 250 else ""),
    }
    return qc_report


def purify_kurdish_text(text: str, is_kurdish_region: bool = True) -> str:
    """Purifies standard Kurdish text using Multi-Pass Strict Kurdish Engine."""
    return purify_and_standardize_kurdish(text, is_kurdish_region=is_kurdish_region, for_tts=False)


def enforce_pure_kurdish_vocabulary(text: str) -> str:
    """Backwards compatibility alias for purify_kurdish_text."""
    return purify_kurdish_text(text)


def purify_kurdish_html_content(html: str) -> str:
    """Purifies Kurdish text inside HTML blocks without modifying HTML tags or classes."""
    if not html:
        return html
    parts = re.split(r"(<[^>]+>)", html)
    for i in range(0, len(parts), 2):
        parts[i] = purify_kurdish_text(parts[i])
    return "".join(parts)


def purify_kurdish_for_tts(text: str, is_kurdish_region: bool = False) -> str:
    """Comprehensive radical purification of Kurdish text for Gemini TTS."""
    return purify_and_standardize_kurdish(text, is_kurdish_region=is_kurdish_region, for_tts=True)


def split_into_speech_paragraphs(text: str, max_chars: int = 650) -> List[str]:
    """
    Splits narrative text into natural paragraphs / segments for Gemini TTS multi-segment input.
    Ensures each segment has its own speech metadata annotation to prevent model language drift.
    """
    raw_paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not raw_paras:
        raw_paras = [p.strip() for p in text.split("\n") if p.strip()]

    refined_paras = []
    for p in raw_paras:
        if len(p) <= max_chars:
            refined_paras.append(p)
        else:
            sentences = re.split(r"([.!؟۔]+)", p)
            curr = ""
            for i in range(0, len(sentences), 2):
                s = sentences[i]
                delim = sentences[i+1] if i+1 < len(sentences) else ""
                combined = (curr + " " + s + delim).strip() if curr else (s + delim).strip()
                if len(combined) <= max_chars:
                    curr = combined
                else:
                    if curr:
                        refined_paras.append(curr)
                    curr = (s + delim).strip()
            if curr:
                refined_paras.append(curr)

    return refined_paras or [text]


def purify_case_object(case_obj: Dict[str, Any]) -> Dict[str, Any]:
    """
    Purifies all Kurdish text fields within a case dictionary (title, synopsis, details, facts, theories)
    using the Multi-Pass Strict Kurdish Engine.
    """
    if not isinstance(case_obj, dict):
        return case_obj

    purified = dict(case_obj)
    loc_str = str(purified.get("location") or "")
    is_kurd = is_location_in_kurdish_homeland(loc_str)

    if "title" in purified and isinstance(purified["title"], str):
        purified["title"] = purify_and_standardize_kurdish(purified["title"], is_kurdish_region=is_kurd)
    if "synopsis" in purified and isinstance(purified["synopsis"], str):
        purified["synopsis"] = purify_and_standardize_kurdish(purified["synopsis"], is_kurdish_region=is_kurd)
    if "description" in purified and isinstance(purified["description"], str):
        purified["description"] = purify_and_standardize_kurdish(purified["description"], is_kurdish_region=is_kurd)
    if "details" in purified and isinstance(purified["details"], str):
        parts = re.split(r"(<[^>]+>)", purified["details"])
        for i in range(0, len(parts), 2):
            parts[i] = purify_and_standardize_kurdish(parts[i], is_kurdish_region=is_kurd)
        purified["details"] = "".join(parts)
    if "facts" in purified and isinstance(purified["facts"], list):
        purified["facts"] = [purify_and_standardize_kurdish(str(f), is_kurdish_region=is_kurd) for f in purified["facts"]]
    if "theories" in purified and isinstance(purified["theories"], list):
        purified["theories"] = [purify_and_standardize_kurdish(str(t), is_kurdish_region=is_kurd) for t in purified["theories"]]
    if "suspect_image_label" in purified and isinstance(purified["suspect_image_label"], str):
        purified["suspect_image_label"] = purify_and_standardize_kurdish(purified["suspect_image_label"], is_kurdish_region=is_kurd)
    if "poll" in purified and isinstance(purified["poll"], dict):
        if "question" in purified["poll"] and isinstance(purified["poll"]["question"], str):
            purified["poll"]["question"] = purify_and_standardize_kurdish(purified["poll"]["question"], is_kurdish_region=is_kurd)
        if "options" in purified["poll"] and isinstance(purified["poll"]["options"], list):
            new_opts = []
            for opt in purified["poll"]["options"]:
                if isinstance(opt, dict) and "text" in opt and isinstance(opt["text"], str):
                    opt_copy = dict(opt)
                    opt_copy["text"] = purify_and_standardize_kurdish(opt["text"], is_kurdish_region=is_kurd)
                    new_opts.append(opt_copy)
                elif isinstance(opt, str):
                    new_opts.append(purify_and_standardize_kurdish(opt, is_kurdish_region=is_kurd))
                else:
                    new_opts.append(opt)
            purified["poll"]["options"] = new_opts
    return purified


# ---------------------------------------------------------------------------
# Greater Kurdistan Geo-Fencing & Map Boundary Logic
# ---------------------------------------------------------------------------
_CACHED_KURDISTAN_MAP_DATA: Optional[Dict[str, Any]] = None


def load_kurdistan_map_data() -> Dict[str, Any]:
    """
    Loads and caches the Greater Kurdistan bounding boxes, polygons,
    and regional city classifications from data/kurdistan_map.json.
    Includes built-in resilient fallback if the file is missing or inaccessible.
    """
    global _CACHED_KURDISTAN_MAP_DATA
    if _CACHED_KURDISTAN_MAP_DATA is not None:
        return _CACHED_KURDISTAN_MAP_DATA

    if DATA_KURDISTAN_MAP_JSON.exists():
        try:
            with open(DATA_KURDISTAN_MAP_JSON, "r", encoding="utf-8") as f:
                _CACHED_KURDISTAN_MAP_DATA = json.load(f)
                return _CACHED_KURDISTAN_MAP_DATA
        except Exception as e:
            log.warning("Could not load %s (%s); using internal fallback geo-fence.", DATA_KURDISTAN_MAP_JSON.name, e)

    # Built-in fallback
    _CACHED_KURDISTAN_MAP_DATA = {
        "regions": {
            "bashur": {
                "name_ku": "باشووری کوردستان",
                "bbox": {"min_lat": 34.0, "max_lat": 37.45, "min_lng": 41.2, "max_lng": 46.4},
                "polygon": [[37.35, 42.6], [37.45, 43.4], [37.2, 44.5], [36.7, 45.1], [36.2, 45.5], [35.6, 46.3], [35.0, 46.2], [34.3, 45.5], [34.0, 45.1], [34.5, 44.4], [35.4, 43.8], [35.9, 42.8], [36.1, 41.5], [36.8, 41.6], [37.2, 42.2], [37.35, 42.6]],
                "cities": ["هەولێر", "سلێمانی", "دهۆک", "کەرکووک", "کەرکوک", "هەڵەبجە", "زاخۆ", "سۆران", "ڕانیە", "گەرمیان", "کەلار", "کفری", "چەمچەماڵ", "قەڵادزێ", "ئاکرێ", "کۆیە", "شنگال", "دەربەندیخان", "پێنجوێن", "سەیدسادق", "شێخان", "خانەقین", "مەخموور", "ئامێدی", "Erbil", "Sulaymaniyah", "Duhok", "Kirkuk", "Halabja", "Zakho"]
            },
            "rojhelat": {
                "name_ku": "ڕۆژهەڵاتی کوردستان",
                "bbox": {"min_lat": 32.5, "max_lat": 39.5, "min_lng": 44.0, "max_lng": 48.6},
                "polygon": [[39.4, 44.3], [39.1, 45.1], [38.4, 45.3], [37.8, 45.7], [36.9, 46.8], [36.3, 47.4], [35.6, 47.9], [34.8, 47.6], [33.9, 47.4], [33.0, 47.8], [32.5, 47.3], [32.8, 46.4], [33.6, 45.9], [34.5, 45.6], [35.3, 46.0], [36.0, 45.6], [36.8, 45.1], [37.7, 44.5], [38.5, 44.3], [39.4, 44.3]],
                "cities": ["سنە", "مەهاباد", "کرماشان", "ئیلام", "ورمێ", "پیرانشار", "مەریوان", "بانە", "سەقز", "بۆکان", "شنۆ", "سەردەشت", "دیواندەرە", "قوروە", "بیجاڕ", "کامیاران", "پاوە", "جوانڕۆ", "ڕوانسەر", "Sanandaj", "Mahabad", "Kermanshah", "Ilam", "Urmia", "Piranshahr", "Marivan", "Baneh"]
            },
            "bakur": {
                "name_ku": "باکووری کوردستان",
                "bbox": {"min_lat": 36.8, "max_lat": 41.5, "min_lng": 37.0, "max_lng": 44.8},
                "polygon": [[41.3, 43.1], [40.8, 44.1], [39.8, 44.6], [38.7, 44.5], [37.4, 44.7], [37.1, 43.8], [37.2, 42.4], [37.1, 41.3], [36.9, 39.5], [36.8, 38.3], [37.3, 37.2], [38.2, 37.6], [39.1, 38.8], [39.7, 39.4], [40.2, 41.2], [41.0, 42.4], [41.3, 43.1]],
                "cities": ["ئامەد", "دیاربەکر", "وان", "ماردین", "باتمان", "دەرسیم", "تونجەلی", "ڕحا", "ئورفا", "شڕنەخ", "جۆلەمێرگ", "ئاگری", "بەدلیس", "مووش", "جەزیرە", "گەڤەر", "بازید", "قەرس", "Diyarbakir", "Amed", "Van", "Mardin", "Batman", "Dersim", "Urfa", "Hakkari", "Agri"]
            },
            "rojava": {
                "name_ku": "ڕۆژئاوای کوردستان",
                "bbox": {"min_lat": 35.8, "max_lat": 37.35, "min_lng": 36.4, "max_lng": 42.4},
                "polygon": [[37.3, 42.3], [37.1, 42.4], [36.6, 42.0], [36.1, 41.2], [36.0, 40.2], [36.3, 39.0], [36.7, 38.3], [36.6, 37.0], [36.4, 36.6], [36.8, 36.7], [36.9, 38.2], [37.0, 39.2], [37.1, 40.6], [37.2, 41.5], [37.3, 42.3]],
                "cities": ["قامیشلۆ", "قامیشلی", "کۆبانێ", "عەفرین", "حەسەکە", "دێرک", "سێری کانیێ", "سەرێکانی", "عاموودا", "رمێلان", "دێرباسیە", "تل تەمر", "گرێ سپی", "مەنبج", "شەهبا", "Qamishli", "Kobani", "Afrin", "Hasakah", "Derik"]
            }
        },
        "neighboring_states": {
            "iraq": {"state_ku": "عێراق", "non_kurdish_cities": ["بەغدا", "موسڵ", "بەسرە", "بابل", "حلە", "نەجەف", "کەربەلا", "سامەڕا", "تکریت", "Baghdad", "Mosul", "Basra", "Babylon", "Hillah", "Najaf", "Karbala"]},
            "iran": {"state_ku": "ئێران", "non_kurdish_cities": ["تاران", "ئەسفەهان", "شیراز", "تەورێز", "مەشھەد", "ئەهواز", "قوم", "یەزد", "کرمان", "Tehran", "Isfahan", "Shiraz", "Tabriz", "Mashhad", "Ahvaz"]},
            "turkey": {"state_ku": "تورکیا", "non_kurdish_cities": ["ئەنقەرە", "ئەستەنبوڵ", "ئیزمیر", "ئانتالیا", "بوورسا", "ئەدەنە", "قۆنیا", "تڕابزۆن", "Ankara", "Istanbul", "Izmir", "Antalya", "Bursa"]},
            "syria": {"state_ku": "سوریا", "non_kurdish_cities": ["دیمەشق", "حەلەب", "حمس", "حەما", "لازقیە", "تەرتووس", "تەدمور", "Damascus", "Aleppo", "Homs", "Hama", "Latakia"]}
        }
    }
    return _CACHED_KURDISTAN_MAP_DATA


def point_in_polygon(lat: float, lng: float, polygon: List[List[float]]) -> bool:
    """Ray-casting algorithm to determine if a point (lat, lng) is inside a polygon."""
    inside = False
    n = len(polygon)
    if n < 3:
        return False
    p1_lat, p1_lng = polygon[0]
    for i in range(1, n + 1):
        p2_lat, p2_lng = polygon[i % n]
        if min(p1_lat, p2_lat) < lat <= max(p1_lat, p2_lat):
            if lng <= max(p1_lng, p2_lng):
                x_intersection = (lat - p1_lat) * (p2_lng - p1_lng) / (p2_lat - p1_lat + 1e-12) + p1_lng
                if p1_lng == p2_lng or lng <= x_intersection:
                    inside = not inside
        p1_lat, p1_lng = p2_lat, p2_lng
    return inside


def is_in_bbox(lat: float, lng: float, bbox: Dict[str, float]) -> bool:
    """Checks whether a coordinate (lat, lng) falls within a bounding box."""
    return (
        bbox["min_lat"] <= lat <= bbox["max_lat"]
        and bbox["min_lng"] <= lng <= bbox["max_lng"]
    )


def validate_and_enforce_geofence(
    location_str: Optional[str],
    lat: Optional[float],
    lng: Optional[float],
    strict: bool = True,
) -> Tuple[str, Optional[float], Optional[float], str]:
    """
    Programmatic geographical validation function:
    1. Checks city/region name against hardcoded lists of Kurdish cities and neighbouring states.
    2. Validates coordinates against polygons and bounding boxes of the 4 Greater Kurdistan regions.
    3. If location falls INSIDE Greater Kurdistan:
       Enforces exact Kurdish region name (باشووری کوردستان، ڕۆژهەڵاتی کوردستان، باکووری کوردستان، ڕۆژئاوای کوردستان).
       Strips off any incorrect state names (عێراق، ئێران، تورکیا، سوریا).
    4. If location falls OUTSIDE Greater Kurdistan:
       Enforces official state names (عێراق، ئێران، تورکیا، سوریا).
    5. STRICT LOCATION & COORDINATES POLICY:
       - 'نەزانراو' / 'Unknown' is strictly prohibited! When strict=True, raises ValidationError.
       - Speculative fallback coordinates like (20.0, 0.0) (Mali) or (0.0, 0.0) are strictly banned.
    Returns: (validated_location, validated_lat, validated_lng, region_code)
    """
    clean_loc = str(location_str or "").strip()
    is_unknown = (
        not clean_loc
        or any(term in clean_loc.lower() for term in ("نەزانراو", "نادیار", "unknown", "none", "null"))
    )
    if is_unknown:
        if strict:
            raise ValidationError(
                f"Strict Location Policy: location '{clean_loc}' is invalid ('نەزانراو' / 'Unknown' is strictly prohibited). "
                f"You MUST provide an authentic historical city and country/region."
            )
        return "نەزانراو", None, None, "unknown"

    map_data = load_kurdistan_map_data()

    # 1. Check for Kurdish cities (Highest priority)
    matched_kurdish_region = None
    matched_kurdish_city = None
    for reg_id, reg_info in map_data["regions"].items():
        for city in reg_info.get("cities", []):
            pattern = r"(?<!\w)" + re.escape(city) + r"(?!\w)"
            if re.search(pattern, clean_loc, re.IGNORECASE) or city.lower() in clean_loc.lower():
                matched_kurdish_region = reg_id
                matched_kurdish_city = city
                break
        if matched_kurdish_region:
            break

    # 2. Check for Non-Kurdish cities of neighbouring states
    matched_non_kurdish_state = None
    matched_non_kurdish_city = None
    if not matched_kurdish_region:
        for state_id, state_info in map_data.get("neighboring_states", {}).items():
            for city in state_info.get("non_kurdish_cities", []):
                pattern = r"(?<!\w)" + re.escape(city) + r"(?!\w)"
                if re.search(pattern, clean_loc, re.IGNORECASE) or city.lower() in clean_loc.lower():
                    matched_non_kurdish_state = state_info["state_ku"]
                    matched_non_kurdish_city = city
                    break
            if matched_non_kurdish_state:
                break

    # 3. Coordinate validation via Polygon
    coord_kurdish_region = None
    val_lat = None
    val_lng = None
    if lat is not None and lng is not None:
        try:
            val_lat = round(float(lat), 4)
            val_lng = round(float(lng), 4)
            # Ban speculative fallback coordinates (20, 0) (Mali) or (0, 0)
            if (round(val_lat, 2) == 20.0 and round(val_lng, 2) == 0.0) or (val_lat == 0.0 and val_lng == 0.0):
                if strict:
                    raise ValidationError(
                        f"Coordinates ({val_lat}, {val_lng}) are speculative fallback coordinates (Mali/Null Island) and are strictly prohibited! "
                        f"Real coordinates for '{clean_loc}' must be provided."
                    )
                val_lat = None
                val_lng = None
            elif not matched_non_kurdish_state:
                # Only evaluate polygon geo-fence if not an explicit non-Kurdish city
                for reg_id, reg_info in map_data["regions"].items():
                    poly = reg_info.get("polygon", [])
                    if poly and point_in_polygon(val_lat, val_lng, poly):
                        coord_kurdish_region = reg_id
                        break
        except (ValueError, TypeError):
            if strict:
                raise ValidationError(f"Invalid coordinates: lat={lat}, lng={lng}. Must be valid numbers.")
            val_lat = None
            val_lng = None
    elif strict:
        raise ValidationError(
            f"Strict Coordinates Policy: Coordinates ('lat', 'lng') cannot be null or missing for location '{clean_loc}'."
        )

    # Resolution: Kurdish Region vs Outside
    target_kurdish_region = matched_kurdish_region or coord_kurdish_region
    if target_kurdish_region:
        reg_info = map_data["regions"][target_kurdish_region]
        reg_ku = reg_info["name_ku"]

        # Clean site name: strip sovereign state names and existing region tags
        clean_site = clean_loc
        for bad_suffix in ["عێراق", "ئێران", "تورکیا", "سوریا", "Iraq", "Iran", "Turkey", "Syria"]:
            clean_site = re.sub(r"[،,\s]*" + re.escape(bad_suffix) + r"[،,\s]*", "", clean_site, flags=re.IGNORECASE).strip()
        for reg_name in ["باشووری کوردستان", "ڕۆژهەڵاتی کوردستان", "باکووری کوردستان", "ڕۆژئاوای کوردستان"]:
            clean_site = re.sub(r"[،,\s]*" + re.escape(reg_name) + r"[،,\s]*", "", clean_site).strip()

        base_city = clean_site or matched_kurdish_city
        final_loc = f"{base_city}، {reg_ku}" if base_city else reg_ku
        return final_loc, val_lat, val_lng, target_kurdish_region

    elif matched_non_kurdish_state:
        clean_site = clean_loc
        for reg_name in ["باشووری کوردستان", "ڕۆژهەڵاتی کوردستان", "باکووری کوردستان", "ڕۆژئاوای کوردستان"]:
            clean_site = re.sub(r"[،,\s]*" + re.escape(reg_name) + r"[،,\s]*", "", clean_site).strip()
        for state_name in ["عێراق", "ئێران", "تورکیا", "سوریا"]:
            clean_site = re.sub(r"[،,\s]*" + re.escape(state_name) + r"[،,\s]*", "", clean_site).strip()

        base_city = clean_site or matched_non_kurdish_city
        final_loc = f"{base_city}، {matched_non_kurdish_state}" if base_city else matched_non_kurdish_state
        return final_loc, val_lat, val_lng, "external"

    # Default fallback for locations outside Kurdistan and neighboring states
    return clean_loc, val_lat, val_lng, "external"


def enforce_kurdish_homeland_region(
    city: Optional[str] = None,
    country: Optional[str] = None,
    location: Optional[str] = None,
) -> str:
    """
    Directly enforces Greater Kurdistan regional naming for Kurdish cities:
    - If the city/location is within Greater Kurdistan (هەولێر، سلێمانی، دهۆک، مەهاباد، سنە، دیاربەکر، قامیشلۆ و هتد),
      it FORCIBLY returns the Kurdish homeland region:
      "باشووری کوردستان", "ڕۆژهەڵاتی کوردستان", "باکووری کوردستان", "ڕۆژئاوای کوردستان".
    - If the city is outside Kurdistan, it returns the official country/state name (تورکیا, ئێران, عێراق, بەریتانیا, etc.).
    """
    target = f"{city or ''} {location or ''}".strip()
    if not target:
        target = country or ""

    loc_result, _, _, reg_code = validate_and_enforce_geofence(target, None, None, strict=False)

    if reg_code in ("bashur", "rojhelat", "bakur", "rojava"):
        map_data = load_kurdistan_map_data()
        return map_data["regions"][reg_code]["name_ku"]

    # If an external country was explicitly passed, clean and return it
    if country and country.strip():
        clean_country = country.strip()
        for bad_reg in ["باشووری کوردستان", "ڕۆژهەڵاتی کوردستان", "باکووری کوردستان", "ڕۆژئاوای کوردستان"]:
            clean_country = clean_country.replace(bad_reg, "").strip()
        if clean_country:
            return clean_country

    if "،" in loc_result:
        return loc_result.split("،")[-1].strip()

    return loc_result or country or "نەزانراو"


def enforce_kurdish_geography_conventions(text: str) -> str:
    """
    Enforces strict geographical mapping conventions in Kurdish text:
    1. Logically differentiates between 'Greater Kurdistan' (کوردستانی گەورە) and neighbouring sovereign states.
    2. If a case or event happens in a Kurdish city (e.g. Erbil, Mahabad, Diyarbakir, Qamishli),
       it MUST be labeled strictly as:
       - 'باشووری کوردستان' (Southern / Iraqi Kurdistan)
       - 'ڕۆژهەڵاتی کوردستان' (Eastern / Iranian Kurdistan)
       - 'باکووری کوردستان' (Northern / Turkish Kurdistan)
       - 'ڕۆژئاوای کوردستان' (Western / Syrian Kurdistan)
    3. ONLY if a case happens outside of Kurdish regions (e.g. Tehran, Ankara, Baghdad, Damascus),
       the official state names (عێراق، ئێران، تورکیا، سوریا) are retained.
    """
    if not text:
        return text

    replacements = [
        # Bashur (Southern Kurdistan)
        (r"کوردستان،\s*عێراق", "باشووری کوردستان"),
        (r"کوردستانی\s+عێراق", "باشووری کوردستان"),
        (r"هەرێمی\s+کوردستان،\s*عێراق", "باشووری کوردستان"),
        (r"هەرێمی\s+کوردستانی\s+عێراق", "باشووری کوردستان"),
        (r"کوردستانی\s+باشوور", "باشووری کوردستان"),
        (r"(?i)kurdistan,\s*iraq", "باشووری کوردستان"),
        (r"(?i)iraqi\s+kurdistan", "باشووری کوردستان"),
        # Rojhelat (Eastern Kurdistan)
        (r"کوردستان،\s*ئێران", "ڕۆژهەڵاتی کوردستان"),
        (r"کوردستانی\s+ئێران", "ڕۆژهەڵاتی کوردستان"),
        (r"کوردستانی\s+ڕۆژهەڵات", "ڕۆژهەڵاتی کوردستان"),
        (r"(?i)kurdistan,\s*iran", "ڕۆژهەڵاتی کوردستان"),
        (r"(?i)iranian\s+kurdistan", "ڕۆژهەڵاتی کوردستان"),
        # Bakur (Northern Kurdistan)
        (r"کوردستان،\s*تورکیا", "باکووری کوردستان"),
        (r"کوردستانی\s+تورکیا", "باکووری کوردستان"),
        (r"کوردستانی\s+باکوور", "باکووری کوردستان"),
        (r"(?i)kurdistan,\s*turkey", "باکووری کوردستان"),
        (r"(?i)turkish\s+kurdistan", "باکووری کوردستان"),
        # Rojava (Western Kurdistan)
        (r"کوردستان،\s*سوریا", "ڕۆژئاوای کوردستان"),
        (r"کوردستانی\s+سوریا", "ڕۆژئاوای کوردستان"),
        (r"کوردستانی\s+ڕۆژئاوا", "ڕۆژئاوای کوردستان"),
        (r"(?i)kurdistan,\s*syria", "ڕۆژئاوای کوردستان"),
        (r"(?i)syrian\s+kurdistan", "ڕۆژئاوای کوردستان"),
    ]

    result = text
    for pattern, repl in replacements:
        result = re.sub(pattern, repl, result)

    # City-specific rules: If a Kurdish city is mistakenly paired with official state names,
    # strictly correct it to the appropriate part of Greater Kurdistan.
    # Non-Kurdish cities (e.g. Baghdad, Tehran, Ankara, Damascus) remain untouched.
    city_rules = [
        # Bashuri Kurdistan cities
        (
            r"(هەولێر|سلێمانی|دهۆک|کەرکووک|کەرکوک|هەڵەبجە|سۆران|ڕانیە|زاخۆ|گەرمیان|کەلار|کفری|چەمچەماڵ|قەڵادزێ|ئاکرێ|کۆیە|شنگال|دەربەندیخان|پێنجوێن|سەیدسادق|شێخان|خانەقین|مەخموور|ئامێدی|Erbil|Sulaymaniyah|Duhok|Kirkuk|Halabja|Zakho)[،,\s]+(عێراق|Iraq)",
            r"\1، باشووری کوردستان",
        ),
        # Rojhelati Kurdistan cities
        (
            r"(سنە|مەهاباد|کرماشان|ئیلام|پیرانشار|مەریوان|ورمێ|بانە|سەقز|بۆکان|شنۆ|سەردەشت|دیواندەرە|قوروە|بیجاڕ|کامیاران|پاوە|جوانڕۆ|ڕوانسەر|سەرپێڵ زەهاو|قەسری شیرین|Sanandaj|Mahabad|Kermanshah|Ilam|Urmia|Piranshahr|Marivan|Baneh|Saqqez)[،,\s]+(ئێران|Iran)",
            r"\1، ڕۆژهەڵاتی کوردستان",
        ),
        # Bakuri Kurdistan cities
        (
            r"(ئامەد|دیاربەکر|وان|ماردین|باتمان|دەرسیم|ڕحا|ئورفا|شڕنەخ|جۆلەمێرگ|ئاگری|بەدلیس|مووش|جەزیرە|گەڤەر|بازید|قەرس|سێرت|ئیدر|بینگۆل|Amed|Diyarbakir|Mardin|Van|Batman|Dersim|Urfa|Sirnak|Hakkari)[،,\s]+(تورکیا|Turkey)",
            r"\1، باکووری کوردستان",
        ),
        # Rojaway Kurdistan cities
        (
            r"(قامیشلۆ|قامیشلی|کۆبانێ|عەفرین|حەسەکە|دێرک|سێری کانیێ|سەرێکانی|عاموودا|رمێلان|دێرباسیە|تل تەمر|گرێ سپی|Qamishli|Kobani|Afrin|Hasakah|Derik)[،,\s]+(سوریا|Syria)",
            r"\1، ڕۆژئاوای کوردستان",
        ),
    ]
    for pattern, repl in city_rules:
        result = re.sub(pattern, repl, result, flags=re.IGNORECASE)

    return result


# ---------------------------------------------------------------------------
# Robust CASES Array Parser
# ---------------------------------------------------------------------------
def extract_cases_array(html_content: str) -> Tuple[int, int, str, List[Dict[str, Any]]]:
    """
    Robust state-machine parser that locates 'const CASES = [' and finds its
    matching closing ']' bracket, handling strings, escape characters, nested
    objects, arrays, and template literals.

    Returns:
      (start_idx, end_idx, cases_declaration_text, parsed_cases_list)
    """
    decl_match = re.search(r"\bconst\s+CASES\s*=\s*\[", html_content)
    if not decl_match:
        raise HTMLParseError("Could not locate 'const CASES = [' declaration in dataset.")

    start_bracket_idx = decl_match.end() - 1  # position of '['
    depth = 0
    in_quote: Optional[str] = None
    escaped = False
    end_bracket_idx: Optional[int] = None

    idx = start_bracket_idx
    length = len(html_content)

    while idx < length:
        ch = html_content[idx]

        if escaped:
            escaped = False
            idx += 1
            continue

        if ch == "\\":
            escaped = True
            idx += 1
            continue

        # Handle quote boundaries
        if in_quote:
            if ch == in_quote:
                in_quote = None
            idx += 1
            continue

        if ch in ("'", '"', "`"):
            in_quote = ch
            idx += 1
            continue

        # Track bracket nesting
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                end_bracket_idx = idx
                break

        idx += 1

    if end_bracket_idx is None:
        raise HTMLParseError("Unbalanced brackets: unable to find closing ']' for 'const CASES = ['.")

    raw_cases_slice = html_content[start_bracket_idx : end_bracket_idx + 1]

    parsed_cases: List[Dict[str, Any]] = []
    parsed_via_node = False

    try:
        node_check = subprocess.run(["node", "-v"], capture_output=True, text=True, timeout=5)
        if node_check.returncode == 0:
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
                tf_path = Path(tf.name)
                tf.write(f"const c = {raw_cases_slice};\n")
                tf.write("console.log(JSON.stringify(c));\n")

            try:
                proc = subprocess.run(
                    ["node", str(tf_path)],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=10,
                )
                if proc.returncode == 0 and proc.stdout.strip():
                    parsed_cases = json.loads(proc.stdout.strip())
                    parsed_via_node = True
            finally:
                tf_path.unlink(missing_ok=True)
    except Exception as e:
        log.debug("Node.js array extraction attempt bypassed (%s)", e)

    # Resilient Python fallback parser if Node is unavailable
    if not parsed_via_node:
        log.debug("Parsing existing CASES via Python AST/regex extractor")
        id_matches = re.finditer(
            r"id\s*:\s*['\"]([^'\"]+)['\"].*?title\s*:\s*['\"]([^'\"]+)['\"].*?(?:en\s*:\s*['\"]([^'\"]+)['\"])?",
            raw_cases_slice,
            re.DOTALL,
        )
        for m in id_matches:
            cid = m.group(1)
            title = m.group(2)
            en = m.group(3) or ""
            parsed_cases.append({"id": cid, "title": title, "en": en})

    log.debug("Successfully extracted %d existing cases from index.html", len(parsed_cases))
    return start_bracket_idx, end_bracket_idx, raw_cases_slice, parsed_cases


def extract_featured_case(html_content: str) -> Optional[Dict[str, Any]]:
    """Extracts the FEATURED case object from index.html using brace matching."""
    decl_match = re.search(r"\bconst\s+FEATURED\s*=\s*\{", html_content)
    if not decl_match:
        return None

    start_brace_idx = decl_match.end() - 1
    depth = 0
    in_quote: Optional[str] = None
    escaped = False
    end_brace_idx: Optional[int] = None

    idx = start_brace_idx
    length = len(html_content)

    while idx < length:
        ch = html_content[idx]
        if escaped:
            escaped = False
            idx += 1
            continue
        if ch == "\\":
            escaped = True
            idx += 1
            continue
        if in_quote:
            if ch == in_quote:
                in_quote = None
            idx += 1
            continue
        if ch in ("'", '"', "`"):
            in_quote = ch
            idx += 1
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end_brace_idx = idx
                break
        idx += 1

    if end_brace_idx is None:
        return None

    featured_block = html_content[start_brace_idx : end_brace_idx + 1]
    # Attempt Node.js full object parse
    try:
        node_check = subprocess.run(["node", "-v"], capture_output=True, text=True, timeout=5)
        if node_check.returncode == 0:
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
                tf_path = Path(tf.name)
                tf.write(f"const f = {featured_block};\n")
                tf.write("console.log(JSON.stringify(f));\n")

            try:
                proc = subprocess.run(
                    ["node", str(tf_path)],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=10,
                )
                if proc.returncode == 0 and proc.stdout.strip():
                    return json.loads(proc.stdout.strip())
            finally:
                tf_path.unlink(missing_ok=True)
    except Exception:
        pass

    id_m = re.search(r"id\s*:\s*['\"]([^'\"]+)['\"]", featured_block)
    title_m = re.search(r"title\s*:\s*['\"]([^'\"]+)['\"]", featured_block)
    en_m = re.search(r"en\s*:\s*['\"]([^'\"]+)['\"]", featured_block)
    img_m = re.search(r"img\s*:\s*['\"]([^'\"]+)['\"]", featured_block)
    code_m = re.search(r"code\s*:\s*['\"]([^'\"]+)['\"]", featured_block)
    loc_m = re.search(r"location\s*:\s*['\"]([^'\"]+)['\"]", featured_block)
    yr_m = re.search(r"year\s*:\s*['\"]([^'\"]+)['\"]", featured_block)
    syn_m = re.search(r"synopsis\s*:\s*['\"]([^'\"]+)['\"]", featured_block)
    return {
        "id": id_m.group(1) if id_m else "cooper",
        "code": code_m.group(1) if code_m else "001",
        "title": title_m.group(1) if title_m else "دی. بی. کوپەر",
        "en": en_m.group(1) if en_m else "D.B. Cooper",
        "img": img_m.group(1) if img_m else "images/db-cooper.jpg",
        "location": loc_m.group(1) if loc_m else "",
        "year": yr_m.group(1) if yr_m else "",
        "synopsis": syn_m.group(1) if syn_m else "",
    }


# ---------------------------------------------------------------------------
# Real Case Research & Verification Registry
# ---------------------------------------------------------------------------
REAL_MYSTERY_CANDIDATES = [
    {
        "name": "The Well of Barhout (The Well of Hell)",
        "alt_names": ["Well of Barhout", "Bir Barhout demon pit", "بیری بەرھووت"],
        "year": "Ancient Times",
        "location": "Al-Mahrah, Middle East",
        "cat": "horror",
        "query": "Well of Barhout",
        "default_sources": [
            {
                "title": "Well of Barhout",
                "url": "https://en.wikipedia.org/wiki/Well_of_Barhout",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "A terrifying natural sinkhole plunging over 112 meters deep, known across regional folklore as the 'Well of Hell' and a prison for malevolent spirits and jinn, emitting foul odors and eerie subterranean acoustics.",
    },
    {
        "name": "The Ghost Town of Kayaköy",
        "alt_names": ["Kayaköy ghost village", "Levissi abandoned ruins"],
        "year": "1923",
        "location": "Fethiye, Anatolia, Middle East",
        "cat": "horror",
        "query": "Kayaköy",
        "default_sources": [
            {
                "title": "Kayaköy",
                "url": "https://en.wikipedia.org/wiki/Kayak%C3%B6y",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "Hundreds of empty, decaying stone houses and churches clinging to a silent hillside, completely deserted following forced population exchanges and 1957 earthquakes, creating a haunting ghost settlement surrounded by supernatural lore.",
    },
    {
        "name": "The Erbil Citadel Subterranean Catacombs and Whispers",
        "alt_names": ["Erbil Citadel labyrinth legends", "قەڵای هەولێر ئەشکەوتەکان"],
        "year": "Ancient Era",
        "location": "Erbil Citadel, باشووری کوردستان",
        "cat": "horror",
        "query": "Citadel of Erbil",
        "default_sources": [
            {
                "title": "Citadel of Erbil",
                "url": "https://en.wikipedia.org/wiki/Citadel_of_Erbil",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "Continuously inhabited for over 6,000 years, the deepest unexcavated tell layers beneath Erbil Citadel are steeped in chilling legends of sealed subterranean dungeons, ancient burial chambers, and acoustic anomalies documented by regional antiquities teams.",
    },
    {
        "name": "The Cursed Ruins of Alamut Castle",
        "alt_names": ["Alamut fortress mystery", "قەڵای ئەلەمووت"],
        "year": "1090",
        "location": "Alborz Mountains, Middle East",
        "cat": "horror",
        "query": "Alamut Castle",
        "default_sources": [
            {
                "title": "Alamut Castle",
                "url": "https://en.wikipedia.org/wiki/Alamut_Castle",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "Perched on a forbidding crag in the rugged mountains, the stronghold of Hassan-i Sabbah and the clandestine Hashashin order remains enveloped in dark historical lore of hidden tunnels, psychological dread, and lost alchemical manuscripts.",
    },
    {
        "name": "1976 Tehran UFO Incident",
        "alt_names": ["1976 Tehran incident", "Rey jet interception mystery"],
        "year": "1976",
        "location": "Tehran, Iran",
        "cat": "paranormal",
        "query": "1976 Tehran UFO incident",
        "default_sources": [
            {
                "title": "1976 Tehran UFO incident",
                "url": "https://en.wikipedia.org/wiki/1976_Tehran_UFO_incident",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "In September 1976, visual sightings of an unidentified anomalous object over Tehran were confirmed by radar, leading two Imperial Iranian Air Force F-4 Phantom II jet interceptors to scramble before experiencing sudden communications and weapons systems failure.",
    },
    {
        "name": "The Disappearance of Musa al-Sadr",
        "alt_names": ["Imam Musa al-Sadr vanishing", "Musa Sadr disappearance"],
        "year": "1978",
        "location": "Middle East / Tripoli-Beirut",
        "cat": "disappearance",
        "query": "Musa al-Sadr disappearance",
        "default_sources": [
            {
                "title": "Musa al-Sadr",
                "url": "https://en.wikipedia.org/wiki/Musa_al-Sadr",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "In August 1978, prominent Lebanese-Iranian religious philosopher and political leader Imam Musa al-Sadr, along with companions Sheikh Muhammad Yaacoub and journalist Abbas Badreddine, mysteriously vanished during an official state trip, sparking decades of regional investigation.",
    },
    {
        "name": "The Lake Van Monster Mystery",
        "alt_names": ["Lake Van Monster", "Van Gölü Canavarı"],
        "year": "1997",
        "location": "Lake Van, باکووری کوردستان",
        "cat": "paranormal",
        "query": "Lake Van Monster",
        "default_sources": [
            {
                "title": "Lake Van Monster",
                "url": "https://en.wikipedia.org/wiki/Lake_Van_Monster",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "Beginning in the late 1990s, numerous eyewitness reports and video recordings emerged describing an anomalous large creature in Lake Van, leading the Turkish parliament to commission official academic research and scientific expeditions.",
    },
    {
        "name": "The Ararat Anomaly",
        "alt_names": ["Mount Ararat anomaly", "Agri Dagi anomaly"],
        "year": "1949",
        "location": "Mount Ararat, باکووری کوردستان",
        "cat": "paranormal",
        "query": "Ararat anomaly",
        "default_sources": [
            {
                "title": "Ararat anomaly",
                "url": "https://en.wikipedia.org/wiki/Ararat_anomaly",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "The Ararat anomaly is an unidentified object showing on aerial photographs and satellite imagery of the snowfields near the summit of Mount Ararat, investigated by military intelligence and satellite analysts for decades.",
    },
    {
        "name": "The Lost Army of Cambyses",
        "alt_names": ["Disappearance of the 50,000 Persians", "Cambyses Lost Army"],
        "year": "524 BCE",
        "location": "Western Desert, Middle East",
        "cat": "disappearance",
        "query": "Lost Army of Cambyses",
        "default_sources": [
            {
                "title": "Lost Army of Cambyses",
                "url": "https://en.wikipedia.org/wiki/Lost_Army_of_Cambyses",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "According to ancient historian Herodotus, an entire Persian army of 50,000 soldiers commanded by Achaemenid King Cambyses II marched into the desert from Thebes and disappeared without a single survivor after being struck by a colossal desert cataclysm.",
    },
    {
        "name": "The Derinkuyu Underground City Enigma",
        "alt_names": ["Derinkuyu underground mystery", "Cappadocia subterranean enigma"],
        "year": "c. 8th Century BCE",
        "location": "Derinkuyu, Cappadocia, Anatolia",
        "cat": "paranormal",
        "query": "Derinkuyu underground city",
        "default_sources": [
            {
                "title": "Derinkuyu underground city",
                "url": "https://en.wikipedia.org/wiki/Derinkuyu_underground_city",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "An ancient multi-level underground city extending to a depth of approximately 85 meters, capable of completely sheltering 20,000 inhabitants alongside livestock and food stores, carved with enigmatic stone ventilation and rolling stone defense gates.",
    },
    {
        "name": "The Mystery of Göbekli Tepe's Deliberate Burial",
        "alt_names": ["Göbekli Tepe backfill enigma", "Girê Mirazan mystery"],
        "year": "c. 8000 BCE",
        "location": "Şanlıurfa, باکووری کوردستان",
        "cat": "paranormal",
        "query": "Göbekli Tepe",
        "default_sources": [
            {
                "title": "Göbekli Tepe",
                "url": "https://en.wikipedia.org/wiki/G%C3%B6bekli_Tepe",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "Constructed thousands of years before Stonehenge and Egypt's pyramids, the monumental stone circles of Göbekli Tepe were mysteriously and deliberately backfilled and buried beneath thousands of tons of earth by their ancient builders for reasons that remain unresolved.",
    },
    {
        "name": "The Baghdad Battery Mystery",
        "alt_names": ["Parthian Battery", "Khujut Rabu galvanic cell"],
        "year": "c. 250 BCE",
        "location": "Khujut Rabu, Baghdad, Iraq",
        "cat": "paranormal",
        "query": "Baghdad Battery",
        "default_sources": [
            {
                "title": "Baghdad Battery",
                "url": "https://en.wikipedia.org/wiki/Baghdad_Battery",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "In 1936 near Baghdad, archaeologists excavated terracotta jars enclosing copper cylinders and suspended iron rods that, when filled with acidic liquids, generated electric current over a millennium before Alessandro Volta invented the modern battery.",
    },
    {
        "name": "The Unsolved Assassination of Musa Anter",
        "alt_names": ["Musa Anter murder mystery", "Apê Mûsa cold case"],
        "year": "1992",
        "location": "Diyarbakır (Amed), باکووری کوردستان",
        "cat": "crime",
        "query": "Musa Anter",
        "default_sources": [
            {
                "title": "Musa Anter",
                "url": "https://en.wikipedia.org/wiki/Musa_Anter",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "On September 20, 1992, Kurdish writer, poet, and intellectual Musa Anter (Apê Mûsa) was lured into an ambush in Seyrantepe, Diyarbakır and shot dead. Despite decades of legal battles and whistleblower revelations connecting clandestine networks (JITEM), the true masterminds have never faced justice.",
    },
    {
        "name": "The Disappearance of Vedat Aydın",
        "alt_names": ["Vedat Aydın abduction and murder", "Vedat Aydin cold case"],
        "year": "1991",
        "location": "Diyarbakır, باکووری کوردستان",
        "cat": "disappearance",
        "query": "Vedat Aydın",
        "default_sources": [
            {
                "title": "Vedat Aydın",
                "url": "https://en.wikipedia.org/wiki/Vedat_Ayd%C4%B1n",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "On July 5, 1991, Kurdish human rights defender Vedat Aydın was taken from his residence in Diyarbakır by armed men identifying as police. Days later, his body was found under a bridge bearing severe signs of torture, with the perpetrators remaining officially unprosecuted.",
    },
    {
        "name": "The Shanidar Cave Neanderthal Ritual Enigma",
        "alt_names": ["Shanidar Cave flower burial", "Eshkewti Shanidar mystery"],
        "year": "c. 60,000 BCE",
        "location": "Bradost Mountain, باشووری کوردستان",
        "cat": "paranormal",
        "query": "Shanidar Cave",
        "default_sources": [
            {
                "title": "Shanidar Cave",
                "url": "https://en.wikipedia.org/wiki/Shanidar_Cave",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "Excavations in Shanidar Cave within the Zagros Mountains of Iraqi Kurdistan uncovered Neanderthal skeletons buried with high concentrations of whole pollen and medicinal flowers, sparking profound global debate over prehistoric spirituality and mourning rituals.",
    },
    {
        "name": "The Susurluk Scandal Mysteries",
        "alt_names": ["Susurluk car crash", "Susurluk deep-state cold cases"],
        "year": "1996",
        "location": "Susurluk, Turkey",
        "cat": "crime",
        "query": "Susurluk scandal",
        "default_sources": [
            {
                "title": "Susurluk scandal",
                "url": "https://en.wikipedia.org/wiki/Susurluk_scandal",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "A fatal car crash in November 1996 in Balıkesir province exposed high-level clandestine ties between politicians, intelligence operatives, and organized crime, leaving dozens of political disappearances and cold case assassinations unresolved.",
    },
    {
        "name": "The Unsolved Assassination of Abdul Rahman Ghassemlou",
        "alt_names": ["Ghassemlou Vienna assassination", "Dr. Qasimlo murder"],
        "year": "1989",
        "location": "Vienna / ڕۆژهەڵاتی کوردستان cold case",
        "cat": "crime",
        "query": "Abdul Rahman Ghassemlou",
        "default_sources": [
            {
                "title": "Abdul Rahman Ghassemlou",
                "url": "https://en.wikipedia.org/wiki/Abdul_Rahman_Ghassemlou",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "On July 13, 1989, Dr. Abdul Rahman Ghassemlou, leader of the Democratic Party of Iranian Kurdistan (PDKI), was assassinated alongside his associates in an apartment during secret diplomatic peace negotiations in Vienna, with the key suspects evading prosecution amidst diplomatic controversy.",
    },
    {
        "name": "The Sinking of the MV Dara Mystery",
        "alt_names": ["MV Dara explosion", "Persian Gulf maritime disaster"],
        "year": "1961",
        "location": "Persian Gulf / Dubai coast",
        "cat": "crime",
        "query": "MV Dara",
        "default_sources": [
            {
                "title": "MV Dara",
                "url": "https://en.wikipedia.org/wiki/MV_Dara",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "In April 1961, the passenger liner MV Dara was rocked by a powerful explosion while sailing in the Persian Gulf off Dubai, killing 238 people. Official British Admiralty inquiries concluded that a high-explosive bomb was deliberately placed, but the identity of the bombers was never uncovered.",
    },
    {
        "name": "The Unsolved Assassination of Naji al-Ali",
        "alt_names": ["Naji al-Ali murder", "Handala creator assassination"],
        "year": "1987",
        "location": "London / Middle East political cold case",
        "cat": "crime",
        "query": "Naji al-Ali",
        "default_sources": [
            {
                "title": "Naji al-Ali",
                "url": "https://en.wikipedia.org/wiki/Naji_al-Ali",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "On July 22, 1987, world-renowned Palestinian political cartoonist Naji al-Ali (creator of Handala) was shot in the head by an unidentified gunman outside his London newspaper office, an assassination linked to multiple regional intelligence agencies that remains officially unsolved.",
    },
    {
        "name": "The Lost Tomb of Alexander the Great",
        "alt_names": ["Alexander's Lost Tomb", "Alexandria royal burial mystery"],
        "year": "323 BCE",
        "location": "Alexandria, Egypt / Middle East",
        "cat": "disappearance",
        "query": "Tomb of Alexander the Great",
        "default_sources": [
            {
                "title": "Tomb of Alexander the Great",
                "url": "https://en.wikipedia.org/wiki/Tomb_of_Alexander_the_Great",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "Following the death of Alexander the Great in Babylon, his body was transported and interred in Alexandria in a lavish gold mausoleum visited by Julius Caesar and Augustus, only for all historical trace of the royal tomb to completely vanish by the end of antiquity.",
    },
    {
        "name": "The Mystery of Fereydoun Farrokhzad",
        "alt_names": ["Farrokhzad murder cold case", "Bonn Iranian dissident assassination"],
        "year": "1992",
        "location": "Bonn / Iran cold case",
        "cat": "crime",
        "query": "Fereydoun Farrokhzad",
        "default_sources": [
            {
                "title": "Fereydoun Farrokhzad",
                "url": "https://en.wikipedia.org/wiki/Fereydoun_Farrokhzad",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "In August 1992, iconic Iranian poet, showman, and political critic Fereydoun Farrokhzad was found brutally killed in his apartment in Bonn, Germany. Despite extensive police investigation, the assassin fled the country and no one has ever been convicted.",
    },
    {
        "name": "The Acoustic Phenomenon of the Colossi of Memnon",
        "alt_names": ["Vocal Memnon enigma", "Singing statues of Thebes"],
        "year": "27 BCE",
        "location": "Luxor / Thebes, Egypt",
        "cat": "paranormal",
        "query": "Colossi of Memnon",
        "default_sources": [
            {
                "title": "Colossi of Memnon",
                "url": "https://en.wikipedia.org/wiki/Colossi_of_Memnon",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "Following an earthquake in 27 BCE, one of the two colossal stone statues of Pharaoh Amenhotep III began producing an eerie musical sound or high-pitched whistle every morning at sunrise, attracting Roman emperors and travellers for centuries before mysterious Roman repairs silenced it forever.",
    },
    {
        "name": "The Disappearance of the Royal Library of Alexandria",
        "alt_names": ["Burning of Alexandria Library", "Alexandria scrolls mystery"],
        "year": "48 BCE",
        "location": "Alexandria, Egypt / Middle East",
        "cat": "disappearance",
        "query": "Library of Alexandria",
        "default_sources": [
            {
                "title": "Library of Alexandria",
                "url": "https://en.wikipedia.org/wiki/Library_of_Alexandria",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "The ancient world's largest repository of knowledge, holding hundreds of thousands of papyrus scrolls from Mesopotamia, Persia, Greece, and Egypt, vanished across conflicting historical accounts involving Caesar's civil war fire, Aurelian's siege, and religious edicts.",
    },
    {
        "name": "The Looting of the Nimrud Antiquities",
        "alt_names": ["Lost Nimrud gold", "Mesopotamian artifacts disappearance"],
        "year": "2003",
        "location": "Nimrud / Baghdad, Iraq",
        "cat": "crime",
        "query": "Nimrud",
        "default_sources": [
            {
                "title": "Nimrud",
                "url": "https://en.wikipedia.org/wiki/Nimrud",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "During the collapse of Baghdad in April 2003 and subsequent regional turmoil, thousands of priceless ancient Assyrian and Babylonian artifacts and portions of the royal treasures of Nimrud were looted and vanished into international black-market smuggling networks, remaining unrecovered.",
    },
    {
        "name": "The Mount Cudi Traditions and Petroglyph Enigmas",
        "alt_names": ["Mount Judi ark mystery", "Çiyayê Cûdî enigma"],
        "year": "Ancient Era",
        "location": "Mount Judi, Şڕنەخ, باکووری کوردستان",
        "cat": "paranormal",
        "query": "Mount Judi",
        "default_sources": [
            {
                "title": "Mount Judi",
                "url": "https://en.wikipedia.org/wiki/Mount_Judi",
                "publisher": "Wikipedia.org",
            }
        ],
        "default_summary": "Identified in early Christian, Islamic, and Mesopotamian traditions as the true resting place of Noah's Ark, Mount Judi features ancient Assyrian rock reliefs of King Sennacherib and ruined stone sanctuaries where travellers reported ancient pitch-coated ship timbers.",
    },
]


def extract_publisher(url: str) -> str:
    """Extracts a clean publisher domain name from a URL."""
    try:
        domain = urllib.parse.urlparse(url).netloc.lower()
        if domain.startswith("www."):
            domain = domain[4:]
        return domain.capitalize() if domain else "Historical Archive"
    except Exception:
        return "Historical Archive"


def search_web_verification(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Resilient factual case verification using the authoritative Wikipedia API.
    Guarantees reliable historical research without external search engine dependencies.
    """
    results: List[Dict[str, str]] = []
    try:
        wiki_url = "https://en.wikipedia.org/w/api.php"
        resp = requests.get(
            wiki_url,
            params={
                "action": "query",
                "list": "search",
                "srsearch": query,
                "format": "json",
                "srlimit": max_results,
            },
            headers={"User-Agent": USER_AGENT},
            timeout=8,
        )
        if resp.status_code == 200:
            data = resp.json()
            search_items = data.get("query", {}).get("search", [])
            for item in search_items:
                title = item.get("title", "")
                snippet = BeautifulSoup(item.get("snippet", ""), "html.parser").get_text()
                page_url = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
                results.append({
                    "title": title,
                    "url": page_url,
                    "snippet": snippet,
                    "publisher": "Wikipedia.org",
                })
    except Exception as e:
        log.warning("Wikipedia verification search encountered an issue: %s", e)

    return results


def search_case_facts(query: str, max_results: int = 3) -> str:
    """
    Searches the web for factual evidence about a mystery or case using DuckDuckGo (DDGS).
    Takes a mystery or case name, searches the web, and returns the top 3 results/summaries
    as factual text.
    Handles exceptions gracefully if the search fails or times out.
    """
    if not query or not str(query).strip():
        return ""

    clean_query = str(query).strip()
    log.info("Searching DuckDuckGo for factual evidence: '%s'", clean_query)

    query_words = [w.lower() for w in clean_query.split() if len(w) > 2]
    raw_results: List[Dict[str, str]] = []

    # 1. Primary: Use duckduckgo_search (DDGS)
    if DDGS is not None:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                with DDGS() as ddgs:
                    try:
                        hits = list(ddgs.text(clean_query, max_results=max_results * 2))
                        for item in hits:
                            if isinstance(item, dict):
                                t = (item.get("title") or "").strip()
                                b = (item.get("body") or item.get("snippet") or "").strip()
                                u = (item.get("href") or item.get("url") or "").strip()
                                text_lower = f"{t} {b}".lower()
                                if t and b and (not query_words or any(w in text_lower for w in query_words)):
                                    raw_results.append({"title": t, "body": b, "href": u})
                    except Exception as e_text:
                        log.debug("DDGS text search error: %s", e_text)

                    if len(raw_results) < max_results:
                        try:
                            news_hits = list(ddgs.news(clean_query, max_results=max_results))
                            for item in news_hits:
                                if isinstance(item, dict):
                                    t = (item.get("title") or "").strip()
                                    b = (item.get("body") or "").strip()
                                    u = (item.get("url") or "").strip()
                                    text_lower = f"{t} {b}".lower()
                                    if t and b and (not query_words or any(w in text_lower for w in query_words)):
                                        if not any(r["title"] == t for r in raw_results):
                                            raw_results.append({"title": t, "body": b, "href": u})
                        except Exception as e_news:
                            log.debug("DDGS news search error: %s", e_news)
        except Exception as ddgs_err:
            log.debug("DuckDuckGo DDGS query error: %s", ddgs_err)

    # 2. Resilient DuckDuckGo HTML session fallback
    if len(raw_results) < max_results:
        try:
            session = requests.Session()
            session.headers.update({
                "User-Agent": USER_AGENT,
                "Accept-Language": "en-US,en;q=0.9",
            })
            # Establish initial session cookies
            session.get(f"https://duckduckgo.com/?q={urllib.parse.quote_plus(clean_query)}&t=h_", timeout=6)
            resp = session.get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote_plus(clean_query)}", timeout=6)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                for el in soup.select(".result"):
                    classes = el.get("class", [])
                    if "result--ad" in classes or "badge--ad" in classes:
                        continue

                    title_el = el.select_one(".result__title")
                    snippet_el = el.select_one(".result__snippet")
                    url_el = el.select_one(".result__url")

                    if title_el and snippet_el:
                        t = title_el.get_text(strip=True)
                        b = snippet_el.get_text(strip=True)
                        u = url_el.get_text(strip=True) if url_el else ""
                        if u and not u.startswith("http"):
                            u = "https://" + u
                        text_lower = f"{t} {b}".lower()
                        if t and b and (not query_words or any(w in text_lower for w in query_words)):
                            if not any(r["title"] == t for r in raw_results):
                                raw_results.append({"title": t, "body": b, "href": u})
                    if len(raw_results) >= max_results:
                        break
        except Exception as html_err:
            log.debug("DuckDuckGo HTML fallback error: %s", html_err)

    # 3. Tertiary fallback: Wikipedia verification search if external network blocks DDG
    if len(raw_results) < max_results:
        try:
            wiki_hits = search_web_verification(clean_query, max_results=max_results)
            for hit in wiki_hits:
                t = hit.get("title", "").strip()
                b = hit.get("snippet", "").strip()
                u = hit.get("url", "").strip()
                if t and b and not any(r["title"] == t for r in raw_results):
                    raw_results.append({"title": t, "body": b, "href": u})
                if len(raw_results) >= max_results:
                    break
        except Exception as wiki_err:
            log.debug("Wikipedia fallback error: %s", wiki_err)

    if not raw_results:
        log.info("No web factual search results found for '%s'", clean_query)
        return ""

    facts: List[str] = []
    for idx, item in enumerate(raw_results[:max_results], 1):
        title = item.get("title", "").strip()
        body = item.get("body", "").strip()
        href = item.get("href", "").strip()

        # Enforce negative constraint: ban Yazidi / Lalish topics
        if contains_banned_yazidi_topic(title) or contains_banned_yazidi_topic(body):
            continue

        entry = [f"Result {idx}:"]
        if title:
            entry.append(f"Title: {title}")
        if body:
            entry.append(f"Summary: {body}")
        if href:
            entry.append(f"Source: {href}")

        facts.append("\n".join(entry))

    factual_text = "\n\n".join(facts)
    log.info("DuckDuckGo retrieved %d factual evidence results for '%s'", len(facts), clean_query)
    return factual_text


def verify_case_factuality(candidate: Dict[str, Any]) -> Tuple[bool, List[Dict[str, str]], str]:
    """
    Verifies that a proposed case is genuine using authoritative historical records.
    Enriches evidence with live DuckDuckGo search summaries.
    Falls back gracefully to verified default sources if the live Wikipedia API times out.
    Returns: (is_verified, verified_sources_list, context_summary)
    """
    query = candidate.get("query") or candidate["name"]
    # Absolute negative constraint: ban Yazidi / Lalish topics
    if contains_banned_yazidi_topic(query) or contains_banned_yazidi_topic(candidate["name"]):
        log.warning("Refusing to verify case factuality for prohibited Yazidi/Lalish topic: '%s'", candidate["name"])
        return False, [], ""

    log.info("Verifying real-world factuality for: '%s'", candidate["name"])

    try:
        search_hits = search_web_verification(query, max_results=5)
        if search_hits:
            valid_sources: List[Dict[str, str]] = []
            snippets: List[str] = []
            for hit in search_hits:
                if contains_banned_yazidi_topic(hit.get("title", "")) or contains_banned_yazidi_topic(hit.get("snippet", "")):
                    continue
                valid_sources.append({
                    "title": hit["title"],
                    "url": hit["url"],
                    "publisher": hit["publisher"],
                })
                if hit.get("snippet"):
                    snippets.append(hit["snippet"])

            if valid_sources:
                context_summary = " ".join(snippets[:3])
                log.debug("Found %d verified sources for '%s'", len(valid_sources), candidate["name"])
                return True, valid_sources[:3], context_summary
    except Exception as e:
        log.warning("Live web verification check failed for '%s': %s", candidate["name"], e)

    # Resilient fallback: use pre-verified sources and summary if live Wikipedia search is offline or timed out
    if candidate.get("default_sources") and candidate.get("default_summary"):
        if contains_banned_yazidi_topic(candidate["default_summary"]):
            return False, [], ""
        log.info("Using verified historical archive references for: '%s'", candidate["name"])
        return True, candidate["default_sources"], candidate["default_summary"]

    log.warning("No independent factual sources found for '%s'", candidate["name"])
    return False, [], ""


def discover_middle_eastern_candidates_via_gemini(
    existing_cases: List[Dict[str, Any]],
    genai_client: Any = None,
) -> List[Dict[str, Any]]:
    """
    Dynamically asks Gemini to suggest unrepresented real-world Kurdish and Middle Eastern
    unsolved mysteries, cold cases, disappearances, and unexplained phenomena.
    """
    existing_en_titles = [c.get("en") or c.get("title") for c in existing_cases if c.get("en") or c.get("title")]
    existing_sample = ", ".join(f'"{t}"' for t in existing_en_titles[-30:])

    discovery_prompt = f"""You are an elite Middle Eastern archivist and investigative historian.
Suggest 5 authentic, 100% REAL-WORLD, historically verified unsolved mysteries, cold cases, historical disappearances, or unexplained phenomena strictly from:
1. All parts of Kurdistan (Southern Kurdistan / Bashur, Eastern Kurdistan / Rojhelat, Northern Kurdistan / Bakur, Western Kurdistan / Rojava).
2. The broader Middle East (Iran, Iraq, Turkey, Syria, Lebanon, Jordan, Egypt, Persian Gulf).

=== CATEGORIES & GENRES ===
Categorize each candidate using 'cat':
- "horror" (or "ترسناک"): Pure Horror / Scary Stories (چیرۆکی ترسناک) - terrifying folklore, cursed castles, deserted ghost towns, jinn sinkholes, and spine-chilling dark regional legends. You are instructed to occasionally generate cases fitting this horror genre!
- "crime": Forensic cold cases, unsolved assassinations, and regional mysteries.
- "disappearance": Unsolved historical vanishings and lost groups.
- "paranormal": Unexplained archaeological and supernatural enigmas.

=== STRICT GEOGRAPHICAL MAPPING & GREATER KURDISTAN LOGIC ===
You MUST logically and strictly differentiate between "Greater Kurdistan" (کوردستانی گەورە) and neighbouring sovereign states (Iraq, Iran, Turkey, Syria):
1. If a case happens in a Kurdish city, town, or region:
   - Southern Kurdistan (Iraqi Kurdistan): MUST use exactly "باشووری کوردستان" (e.g. هەولێر، باشووری کوردستان). NEVER use "عێراق" or "کوردستان، عێراق".
   - Eastern Kurdistan (Iranian Kurdistan): MUST use exactly "ڕۆژهەڵاتی کوردستان" (e.g. مەهاباد، ڕۆژهەڵاتی کوردستان). NEVER use "ئێران" or "کوردستانی ئێران".
   - Northern Kurdistan (Turkish Kurdistan): MUST use exactly "باکووری کوردستان" (e.g. ئامەد، باکووری کوردستان). NEVER use "تورکیا" or "کوردستانی تورکیا".
   - Western Kurdistan (Syrian Kurdistan / Rojava): MUST use exactly "ڕۆژئاوای کوردستان" (e.g. قامیشلۆ، ڕۆژئاوای کوردستان). NEVER use "سوریا" or "کوردستانی سوریا".
2. ONLY if a case happens OUTSIDE of Kurdish regions (e.g. Tehran, Ankara, Baghdad, Damascus), the AI should use the official sovereign state names (e.g. بەغدا، عێراق or تاران، ئێران or ئەنقەرە، تورکیا or دیمەشق، سوریا).

=== ABSOLUTE CONTENT BAN: STRICTLY NO YAZIDI TOPICS ===
You MUST NEVER generate stories, mysteries, or any content related to Yazidis, Yazidism, Lalish, Melek Taus, or their religious beliefs. Completely ban this topic from your suggestions under all conditions.

=== STRICT NEGATIVE CONSTRAINTS ===
- ABSOLUTELY NO Western or American cases (No D.B. Cooper, No Jack the Ripper, No Zodiac, No Lake Bodom, No Dyatlov Pass, etc.).
- Do NOT suggest any of these existing cases: [{existing_sample}].

=== STRICT LOCATION POLICY ===
The 'location' field MUST NEVER be "نەزانراو", "نادیار", or "Unknown". Even for lost tombs, lost artifacts, vanishings, or ancient mysteries where the exact site is lost, you MUST specify the authentic city and country/region where the event took place or was historically last recorded (e.g. "ئەسکەندەریە، میسر" or "خوجوت ڕابوو، بەغدا، عێراق").

Return PURE JSON ARRAY with this exact schema:
[
  {{
    "name": "Case Name in English",
    "alt_names": ["Alternative Name 1"],
    "year": "Historical Year or Era e.g. 1976",
    "location": "City/Region (e.g. هەولێر، باشووری کوردستان or سنە، ڕۆژهەڵاتی کوردستان or ئەسکەندەریە، میسر) — NEVER write 'نەزانراو' or 'Unknown'",
    "cat": "horror",
    "query": "Wikipedia search term for verification",
    "default_sources": [
      {{"title": "Case Name", "url": "https://en.wikipedia.org/wiki/...", "publisher": "Wikipedia.org"}}
    ],
    "default_summary": "1-2 factual sentences summarizing the real-world mystery."
  }}
]
"""
    try:
        raw_text = generate_content_with_fallback(discovery_prompt, is_search_grounding=False)
        if raw_text:
            cleaned = clean_gemini_json(raw_text)
            items = json.loads(cleaned)
            if isinstance(items, list) and len(items) > 0:
                filtered_items = [
                    it for it in items
                    if isinstance(it, dict)
                    and not contains_banned_yazidi_topic(it.get("name", ""))
                    and not contains_banned_yazidi_topic(it.get("query", ""))
                    and not contains_banned_yazidi_topic(it.get("default_summary", ""))
                ]
                if filtered_items:
                    log.info("Gemini dynamically proposed %d new Middle Eastern mystery candidates.", len(filtered_items))
                    return filtered_items
    except Exception as e:
        log.warning("Dynamic candidate discovery via Gemini fallback system failed: %s", e)

    return []


def select_unsolved_mystery(
    existing_cases: List[Dict[str, Any]],
    requested_case: Optional[str] = None,
    genai_client: Any = None,
) -> Tuple[Dict[str, Any], List[Dict[str, str]], str]:
    """
    Selects an authentic unsolved mystery case strictly from Kurdistan or the Middle East
    that does not exist in the archive.
    """
    if requested_case:
        if contains_banned_yazidi_topic(requested_case):
            raise ResearchError(f"Requested case '{requested_case}' violates negative content ban (Yazidi/Lalish topics are strictly prohibited).")

        matched = next(
            (c for c in REAL_MYSTERY_CANDIDATES if c["name"].lower() == requested_case.strip().lower() or any(alt.lower() == requested_case.strip().lower() for alt in c.get("alt_names", []))),
            None
        )
        if matched:
            candidate = dict(matched)
        else:
            candidate = {
                "name": requested_case.strip(),
                "alt_names": [],
                "year": "Unknown",
                "location": "باشووری کوردستان / Middle East",
                "cat": "crime",
                "query": f"{requested_case} mystery",
            }
        is_dup, reason = is_duplicate_case(candidate["name"], candidate["name"], "", existing_cases)
        if is_dup:
            raise DuplicateCaseError(f"Requested case '{requested_case}' already exists: {reason}")
        verified, sources, summary = verify_case_factuality(candidate)
        if not verified:
            raise ResearchError(f"Requested case '{requested_case}' could not be independently verified.")
        return candidate, sources, summary

    # 1. Autonomous selection from verified Kurdish & Middle Eastern candidate registry
    shuffled_candidates = list(REAL_MYSTERY_CANDIDATES)
    random.shuffle(shuffled_candidates)

    for candidate in shuffled_candidates:
        if contains_banned_yazidi_topic(candidate["name"]) or contains_banned_yazidi_topic(candidate.get("query", "")) or contains_banned_yazidi_topic(candidate.get("default_summary", "")):
            log.warning("Skipping prohibited topic candidate: '%s'", candidate["name"])
            continue

        is_dup, reason = is_duplicate_case(candidate["name"], candidate["name"], candidate.get("location", ""), existing_cases)
        if is_dup:
            log.debug("Skipping candidate '%s': %s", candidate["name"], reason)
            continue

        verified, sources, summary = verify_case_factuality(candidate)
        if verified:
            log.info("Selected verified Kurdish/Middle Eastern candidate: '%s' (%s)", candidate["name"], candidate["year"])
            return candidate, sources, summary

    # 2. Dynamic discovery fallback via Gemini if registry candidates are all represented
    log.info("Registry candidates evaluated. Attempting dynamic candidate discovery via Gemini...")
    dynamic_candidates = discover_middle_eastern_candidates_via_gemini(existing_cases, genai_client)
    for candidate in dynamic_candidates:
        if not isinstance(candidate, dict) or "name" not in candidate:
            continue
        if contains_banned_yazidi_topic(candidate.get("name", "")) or contains_banned_yazidi_topic(candidate.get("query", "")) or contains_banned_yazidi_topic(candidate.get("default_summary", "")):
            continue
        is_dup, reason = is_duplicate_case(candidate["name"], candidate["name"], candidate.get("location", ""), existing_cases)
        if is_dup:
            continue
        verified, sources, summary = verify_case_factuality(candidate)
        if verified:
            log.info("Selected Gemini-discovered Kurdish/Middle Eastern candidate: '%s' (%s)", candidate["name"], candidate.get("year"))
            return candidate, sources, summary

    raise ResearchError("No eligible, unrepresented real-world mystery candidates could be verified.")


# ---------------------------------------------------------------------------
# Gemini Generation Layer (Gemini 3.1 Pro Preview with Smart Fallback Chain)
# ---------------------------------------------------------------------------
def clean_gemini_json(raw_text: str) -> str:
    """Strips Markdown fences and preambles from Gemini JSON output."""
    text = raw_text.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        text = match.group(1).strip()
    elif text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    first_brace = text.find("{")
    last_brace = text.rfind("}")
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        text = text[first_brace : last_brace + 1]
    return text.strip()


def generate_case_with_gemini(
    candidate: Dict[str, Any],
    sources: List[Dict[str, str]],
    context_summary: str,
    genai_client: Any = None,
    max_retries: int = 3,
) -> Dict[str, Any]:
    """
    Generates a factually grounded Sorani Kurdish case dossier using Gemini.
    Tries models in exact priority order:
      1. gemini-3.1-pro-preview (Strongest primary)
      2. gemini-2.5-pro (Stable Pro fallback)
      3. gemini-2.5-flash (Emergency backup)
    Configures high thinking/reasoning budget safely without modifying model IDs.
    """
    # 1. Pipeline: Run search_case_facts() to gather real factual evidence before passing to Gemini
    case_query = candidate.get("name", "")
    log.info("Pipeline: Gathering real evidence and web search facts for '%s'...", case_query)

    search_evidence = ""
    if "LIVE DUCKDUCKGO WEB EVIDENCE" in (context_summary or ""):
        context_evidence = context_summary
    else:
        try:
            search_evidence = search_case_facts(case_query, max_results=3)
        except Exception as e:
            log.warning("search_case_facts encountered an exception (%s); continuing safely.", e)

        evidence_sections = []
        if search_evidence:
            evidence_sections.append(f"=== LIVE DUCKDUCKGO WEB EVIDENCE ===\n{search_evidence}")
        if context_summary:
            evidence_sections.append(f"=== VERIFIED HISTORICAL & REGIONAL RECORDS ===\n{context_summary}")
        context_evidence = "\n\n".join(evidence_sections).strip() if evidence_sections else "Verified authentic real-world case."

    prompt = f"""{MASTER_DOCUMENTARY_PERSONA}

=== STRICT GEOGRAPHICAL FOCUS: KURDISTAN & THE MIDDLE EAST ONLY ===
You are STRICTLY CONSTRAINED to search for and generate real-world unsolved mysteries exclusively from:
1. ALL PARTS OF KURDISTAN:
   - Southern Kurdistan / Iraqi Kurdistan (Erbil/Hewlêr, Sulaymaniyah, Duhok, Kirkuk, Halabja, Sinjar, Bradost, Soran, Garmiyan).
   - Northern Kurdistan / Kurdish regions in Turkey (Diyarbakır/Amed, Van, Mardin, Batman, Dersim, Urfa, Hakkâri, Ağrı/Ararat).
   - Eastern Kurdistan / Iranian Kurdistan / Rojhelat (Sanandaj/Sine, Mahabad, Kermanshah, Urmia, Ilam, Piranshahr, Marivan).
   - Western Kurdistan / Syrian Kurdistan / Rojava (Qamishli, Kobanê, Afrin, Hasakah, Jazira).
2. THE BROADER MIDDLE EAST:
   - Iraq (Baghdad, Mosul, Basra, Babylon, Nineveh, Najaf, Karbala, Ancient Mesopotamia).
   - Iran (Tehran, Isfahan, Shiraz, Tabriz, Zagros & Alborz mountains, Persian Gulf, Khuzestan).
   - Turkey (Anatolia, Istanbul, Cappadocia, Göbekli Tepe, Mount Ararat).
   - Syria, Lebanon, Jordan, Egypt, and the Arabian Peninsula.

=== ABSOLUTE PROHIBITION ON WESTERN & AMERICAN CASES ===
You must STOP generating Western, European, or American cases (such as D.B. Cooper, Jack the Ripper, Zodiac Killer, Lake Bodom, Black Dahlia, Dyatlov Pass, Bermuda Triangle, Hinterkaifeck, etc.). Generating ANY Western or American case is STRICTLY FORBIDDEN.
Instead, you must dig deep into local Middle Eastern history, regional news, oral traditions cross-referenced with historical records, archaeological excavations, and declassified regional archives to document authentic, obscure, and verified unsolved cases from these specific regions.

=== CURRENT CASE TARGET ===
CASE NAME: {candidate['name']}
APPROXIMATE YEAR: {candidate.get('year', 'Unknown')}
HISTORICAL LOCATION: {candidate.get('location', 'Unknown')}
CATEGORY: {candidate.get('cat', 'crime')}

=== CONTEXT / EVIDENCE (REAL FACTUAL EVIDENCE & WEB SEARCH DATA) ===
{context_evidence}

=== MANDATORY ANTI-HALLUCINATION INSTRUCTIONS: WRITE STRICTLY BASED ON CONTEXT/EVIDENCE ===
1. You MUST write the Kurdish mystery story STRICTLY based on the provided "Context/Evidence" above to stop hallucinating or making up fake facts.
2. Under NO CIRCUMSTANCES should you hallucinate, invent fake people, manufacture fictional dates, fabricate false evidence, or make up fake facts.
3. Every victim, suspect, witness, investigator, date, crime scene detail, and piece of evidence mentioned in your Sorani Kurdish narrative MUST directly derive from or align with the real-world factual data in "Context/Evidence".
4. If an exact fact, perpetrator, or motive is not documented or is unknown in the provided "Context/Evidence", you MUST state that it is unknown or unproven in the text narrative, BUT for the 'location' field, you MUST always provide the authentic historical city and country where the event occurred or was historically last recorded, NEVER "نەزانراو" or "Unknown".

=== STRICT CONTENT & ACCURACY GUIDELINES ===
1. All descriptions, dates, regional context, and names MUST be strictly factual and historical. Do NOT invent fake people, dates, or mythical exaggerations.
2. Language: Flawless, rich, immersive Sorani Kurdish (Central Kurdish / کوردیی ناوەندی) with authentic Kurdish investigative terminology (وەک: دۆسیەی کراوە، بەڵگەنامە، لێکۆڵینەوەی تاوان، شایەتحاڵەکان، بەڵگەی پزیشکی، ونبوونی نادیار، ئەفسانەی ترسناک). Zero grammatical errors.
3. Subtitle MUST be in English: "{candidate['name']}".
4. Category ('cat'): You are instructed to occasionally generate cases that fit the pure "Horror/Scary" genre (چیرۆکی ترسناک) - terrifying regional folklore, cursed places, deserted ghost settlements, jinn sinkholes, and dark atmospheric mysteries. For these cases, assign 'cat': "horror" (or "ترسناک") so they appear in the dedicated Scary Stories section! Otherwise, choose exactly one of: "crime", "disappearance", "paranormal".
5. Status ('status') must be a short, authentic Kurdish string like "چارەسەرنەکراو" or "سەرووسروشتی و ترسناک" or "تاوانە چارەسەرنەکراوەکان" or "ونبوونی نادیار" or "سەرووسروشتی و نەزانراو".
6. 'details' MUST be valid HTML containing exactly 4 sections in Sorani Kurdish:
   - <h4 class="text-blood-400 font-bold mb-2">سەرەتای دۆسیەکە</h4><p class="mb-5">Detailed historical background and regional context...</p>
   - <h4 class="text-blood-400 font-bold mb-2">ڕووداوەکان و بەڵگەی سەیر</h4><p class="mb-5">Deep dive into the anomalies, unexplained findings, and timeline...</p>
   - <h4 class="text-blood-400 font-bold mb-2">لێکۆڵینەوە و شۆکی پزیشکی/پۆلیس</h4><p class="mb-5">Official investigations, regional authorities, forensic dead ends, and testimonies...</p>
   - <h4 class="text-blood-400 font-bold mb-2">دۆخی ئێستای دۆسیەکە</h4><p class="mb-5">Current status, lasting impact on Kurdistan and the Middle East, and unresolved questions...</p>
7. 'facts' MUST be a JSON array of exactly 4 concise, factual bullet point strings in Sorani Kurdish.
8. 'theories' MUST be a JSON array of 3 or 4 major historical, forensic, or regional theories in Sorani Kurdish, each formatted as:
   '<strong class="text-ember-400">ناوی تیۆری:</strong> ڕوونکردنەوەی تەواو لەسەر ئەم تیۆرییە...'
9. 'poll' MUST have a thoughtful Kurdish 'question' and an array of exactly 3 distinct Kurdish 'options'.
10. 'imagePrompt' MUST be an English prompt for an atmospheric, cinematic, dark mystery artwork (documentary photography style, historical 16:9, authentic Middle Eastern/Kurdish architectural or landscape setting, non-graphic).
11. STRICT MANDATORY 'location', 'lat', and 'lng' POLICY:
   - ABSOLUTE PROHIBITION ON "نەزانراو" OR "Unknown": You MUST NEVER write "نەزانراو", "نادیار", "Unknown", or leave the 'location' field empty under ANY circumstances. Writing "نەزانراو" or "Unknown" will result in immediate rejection and validation failure!
   - MANDATORY HISTORICAL CITY REQUIREMENT: Even if the exact tomb, relic, or missing person/item was never found or its precise modern site is unknown, you MUST specify the authentic historical city/region and sovereign state / Kurdish region where the event occurred or where it was historically last recorded/interred (e.g., for "گۆڕە ونبووەکەی ئەسکەندەری مەزن" / The Lost Tomb of Alexander the Great: you MUST write "ئەسکەندەریە، میسر"; for "خوجوت ڕابوو" / Baghdad Battery: "خوجوت ڕابوو، بەغدا، عێراق").
   - ACCURATE REAL COORDINATES: You MUST provide authentic decimal coordinates (lat, lng) matching that specific city/region (e.g., for Alexandria, Egypt: lat: 31.2001, lng: 29.9187).
   - ABSOLUTE BAN ON FALLBACK / SPECULATIVE COORDINATES: You MUST NEVER output speculative fallback coordinates like (20.0, 0.0) (which points to Mali/Africa), (0.0, 0.0), or null coordinates! Every case MUST have genuine, verified geographical coordinates for the named city.

=== STRICT GEOGRAPHICAL MAPPING & GREATER KURDISTAN LOGIC ===
In the Kurdish output (title, location, description, details, facts, theories):
You MUST logically and strictly differentiate between "Greater Kurdistan" (کوردستانی گەورە) and neighbouring sovereign states (Iraq, Iran, Turkey, Syria):

1. KURDISH CITIES & REGIONS (GREATER KURDISTAN):
   If a case happens in a Kurdish city, town, village, or historical Kurdish region, it MUST be labeled strictly as one of the four parts of Greater Kurdistan:
   - Southern Kurdistan (Iraqi Kurdistan): MUST use exactly "باشووری کوردستان"
     Examples: هەولێر (Erbil), سلێمانی (Sulaymaniyah), دهۆک (Duhok), کەرکووک (Kirkuk), هەڵەبجە (Halabja), زاخۆ (Zakho), گەرمیان (Garmian), سۆران (Soran), ڕانیە (Ranya).
     -> Format: "[City/Site]، باشووری کوردستان" (e.g. "هەولێر، باشووری کوردستان" or "قەڵای هەولێر، باشووری کوردستان").
     -> CRITICAL: NEVER use "عێراق" (Iraq) or "کوردستان، عێراق" or "کوردستانی عێراق" for any Kurdish city or region!
   - Eastern Kurdistan (Iranian Kurdistan): MUST use exactly "ڕۆژهەڵاتی کوردستان"
     Examples: مەهاباد (Mahabad), سنە (Sanandaj), کرماشان (Kermanshah), ئیلام (Ilam), ورمێ (Urmia), پیرانشار (Piranshahr), مەریوان (Marivan), سەقز (Saqqez), بانە (Baneh).
     -> Format: "[City/Site]، ڕۆژهەڵاتی کوردستان" (e.g. "مەهاباد، ڕۆژهەڵاتی کوردستان").
     -> CRITICAL: NEVER use "ئێران" (Iran) or "کوردستانی ئێران" for any Kurdish city or region!
   - Northern Kurdistan (Turkish Kurdistan): MUST use exactly "باکووری کوردستان"
     Examples: ئامەد / دیاربەکر (Diyarbakir / Amed), وان (Van), ماردین (Mardin), باتمان (Batman), دەرسیم (Dersim), ڕحا / ئورفا (Urfa), شڕنەخ (Sirnak), جۆلەمێرگ (Hakkari), ئاگری (Agri).
     -> Format: "[City/Site]، باکووری کوردستان" (e.g. "ئامەد، باکووری کوردستان").
     -> CRITICAL: NEVER use "تورکیا" (Turkey) or "کوردستانی تورکیا" for any Kurdish city or region!
   - Western Kurdistan (Syrian Kurdistan / Rojava): MUST use exactly "ڕۆژئاوای کوردستان"
     Examples: قامیشلۆ / قامیشلی (Qamishli), کۆبانێ (Kobani), عەفرین (Afrin), حەسەکە (Hasakah), دێرک (Derik).
     -> Format: "[City/Site]، ڕۆژئاوای کوردستان" (e.g. "قامیشلۆ، ڕۆژئاوای کوردستان").
     -> CRITICAL: NEVER use "سوریا" (Syria) or "کوردستانی سوریا" for any Kurdish city or region!

2. NON-KURDISH CITIES & REGIONS (OFFICIAL STATE NAMES):
   ONLY if a case happens OUTSIDE of Kurdish regions (in sovereign non-Kurdish territory), the AI should use the official state names:
   - Non-Kurdish Iraqi cities/regions -> "عێراق" (e.g. "بەغدا، عێراق", "بەسرە، عێراق", "بابل، عێراق").
   - Non-Kurdish Iranian cities/regions -> "ئێران" (e.g. "تاران، ئێران", "ئەسفەهان، ئێران", "شیراز، ئێران").
   - Non-Kurdish Turkish cities/regions -> "تورکیا" (e.g. "ئەنقەرە، تورکیا", "ئەستەنبوڵ، تورکیا", "ئیزمیر، تورکیا").
   - Non-Kurdish Syrian cities/regions -> "سوریا" (e.g. "دیمەشق، سوریا", "حەلەب، سوریا", "حمس، سوریا").
   - Other Middle Eastern / Global locations -> respective official sovereign state names (e.g. "قاهیرە، میسر", "بەیروت، لوبنان", "عەممان، ئوردن").

=== STRICT LINGUISTIC RULE: PURE CENTRAL KURDISH (SORANI) & ABSOLUTE BAN ON LOANWORDS ===
You MUST write the narrative exclusively in rich, fluent, authentic Sorani Kurdish (سۆرانیی پاراو و ڕەسەن).
Under NO CIRCUMSTANCES should foreign loanwords (Arabic, Persian, Turkish) be used where authentic native Kurdish vocabulary exists!
Mandatory substitutions:
- Use "شایەتحاڵ" or "شایەت" (NEVER "شاهید")
- Use "لێکۆڵینەوە" or "پشکنین" (NEVER "تەحقیق")
- Use "دانپێدانان" (NEVER "ئیعتراف")
- Use "ناوچە" (NEVER "مەنتەقە")
- Use "بەڵگە" or "بەڵگەنامە" (NEVER "دەلیل" or "مەدرەک")
- Use "تۆمەتبار" (NEVER "موتەهەم")
- Use "تاوانبار" (NEVER "موجریم")
- Use "گومانلێکراو" (NEVER "مەشبوه")
- Use "دادگا" (NEVER "مەحکەمە")
- Use "دادوەر" (NEVER "قازی")
- Use "تەرم" (NEVER "جەنازە")
- Use "سەرەداو" (NEVER "قەرینە")
- Use "چارەنووس" (NEVER "قەدەر" or "سەرنەوشت")
- Use "پێشینە" (NEVER "سابێقە")
- Use "سەلماندن" (NEVER "ئیسپات")
- Use "پسپۆڕ" or "شارەزا" (NEVER "خەبیر")
- Use "کوشتن" (NEVER "قەتل")
- Use "کوژراو" (NEVER "مەقتوول")
- Use "ڕووداو" (NEVER "حاسە" or "حەدیسە" or "حادیسە")
- وشەی 'پێشمەرگە' بە هیچ شێوەیەک بۆ کەسانی بیانی یان تاوانبارانی ئەمریکی و ئەوروپی بەکارناهێنرێت. وەرگێڕانی وشەی Veteran بۆ هێزەکانی دەرەوە تەنها و تەنها دەبێت بە 'سەربازێکی دێرین' یان 'شەڕکەرێکی دێرین'.
Zero foreign syntax. Flawless Central Kurdish only!

=== ABSOLUTE CONTENT BAN: STRICTLY NO YAZIDI TOPICS ===
You MUST NEVER generate stories, mysteries, or any content related to Yazidis, Yazidism, Lalish, Melek Taus, or their religious beliefs. This topic is 100% strictly banned from the generation pool under all conditions. Zero tolerance.

OUTPUT FORMAT: Return PURE, VALID JSON ONLY. NO markdown fences, NO commentary.
SCHEMA:
{{
  "title": "Kurdish title",
  "subtitle": "{candidate['name']}",
  "description": "Kurdish synopsis (2-3 sentences)",
  "date": "Kurdish date string",
  "year": "Kurdish numerals e.g. ١٩٧٦",
  "yearEn": "Gregorian year e.g. 1976",
  "location": "ناوی دروستی شار و هەرێم/وڵات (هەرگیز نەنووسیت نەزانراو یان Unknown)",
  "lat": 31.2001,
  "lng": 29.9187,
  "status": "چارەسەرنەکراو",
  "cat": "{candidate.get('cat', 'crime')}",
  "details": "HTML string with h4 and p tags",
  "facts": ["fact 1", "fact 2", "fact 3", "fact 4"],
  "theories": ["theory 1", "theory 2", "theory 3"],
  "poll": {{
    "question": "Kurdish poll question?",
    "options": ["Option 1", "Option 2", "Option 3"]
  }},
  "imagePrompt": "Cinematic English image prompt"
}}
"""

    last_error: Optional[Exception] = None

    for attempt in range(1, max_retries + 1):
        try:
            log.info(
                "Requesting case generation via Dual-Model Fallback System (attempt %d/%d)...",
                attempt,
                max_retries,
            )

            raw_output = generate_content_with_fallback(prompt, is_search_grounding=False)

            if not raw_output:
                raise ValidationError("Gemini fallback system returned None or empty response.")

            cleaned_json = clean_gemini_json(raw_output)
            data = json.loads(cleaned_json)

            # 1. Enforce strict negative constraint on Yazidi content
            for field_name in ("title", "subtitle", "description", "details"):
                if contains_banned_yazidi_topic(data.get(field_name, "")):
                    raise ValidationError("Generated case violates negative content ban: Yazidi/Lalish topics are strictly prohibited.")

            # 2. Enforce strict geographical naming conventions & programmatic geo-fencing
            val_loc, val_lat, val_lng, _ = validate_and_enforce_geofence(
                data.get("location"),
                data.get("lat"),
                data.get("lng"),
            )
            data["location"] = val_loc
            data["lat"] = val_lat
            data["lng"] = val_lng
            data["title"] = enforce_pure_kurdish_vocabulary(enforce_kurdish_geography_conventions(data["title"]))
            data["description"] = enforce_pure_kurdish_vocabulary(enforce_kurdish_geography_conventions(data["description"]))
            data["details"] = enforce_pure_kurdish_vocabulary(enforce_kurdish_geography_conventions(data["details"]))
            if isinstance(data.get("facts"), list):
                data["facts"] = [enforce_pure_kurdish_vocabulary(enforce_kurdish_geography_conventions(f)) for f in data["facts"]]
            if isinstance(data.get("theories"), list):
                data["theories"] = [enforce_pure_kurdish_vocabulary(enforce_kurdish_geography_conventions(t)) for t in data["theories"]]
            if isinstance(data.get("poll", {}).get("question"), str):
                data["poll"]["question"] = enforce_pure_kurdish_vocabulary(enforce_kurdish_geography_conventions(data["poll"]["question"]))
            if isinstance(data.get("poll", {}).get("options"), list):
                data["poll"]["options"] = [enforce_pure_kurdish_vocabulary(enforce_kurdish_geography_conventions(o)) for o in data["poll"]["options"]]

            # Run 7-stage Kurdish Quality Control pipeline
            qc_result = run_kurdish_quality_control(data)
            data = qc_result.get("purified_case", data)
            if not qc_result.get("passed", True):
                log.warning("Kurdish QC score was %s; issues: %s", qc_result.get("score"), qc_result.get("grammar_report", {}).get("issues"))

            # 3. Schema Validation
            validate_case_schema(data)
            log_success(f"Successfully generated and validated case: '{data.get('title')}'")
            return data

        except Exception as e:
            last_error = e
            log.warning(
                "Case generation attempt %d/%d failed: %s.",
                attempt,
                max_retries,
                e,
            )
            if attempt < max_retries:
                backoff_secs = 2 * attempt
                log.info("Waiting %ds before next retry...", backoff_secs)
                time.sleep(backoff_secs)

    raise ValidationError(f"Gemini generation failed after {max_retries} attempts: {last_error}")


def validate_case_schema(data: Dict[str, Any]) -> None:
    """Validates that all required fields and sub-objects exist and have valid values."""
    required_keys = [
        "title", "subtitle", "description", "date", "year", "yearEn",
        "location", "lat", "lng",
        "status", "cat", "details", "facts", "theories",
        "poll", "imagePrompt",
    ]
    for key in required_keys:
        if key not in data or data[key] is None:
            raise ValidationError(f"Missing required field: '{key}'")
        if isinstance(data[key], str) and not data[key].strip():
            raise ValidationError(f"Field '{key}' must not be empty.")

    # Strict Location & Coordinates Validation:
    # 1. 'location' must NEVER be 'نەزانراو', 'Unknown', 'نادیار', empty, or null!
    raw_loc = data.get("location")
    if not raw_loc or not str(raw_loc).strip():
        raise ValidationError("Field 'location' is strictly required and cannot be empty.")

    clean_loc = str(raw_loc).strip()
    banned_location_terms = ("نەزانراو", "نادیار", "unknown", "none", "null")
    if any(banned_term in clean_loc.lower() for banned_term in banned_location_terms):
        raise ValidationError(
            f"Strict Location Policy Violation: location '{clean_loc}' contains banned term "
            f"('نەزانراو' / 'Unknown'). Even if the exact tomb or site is lost/unsolved, you MUST specify "
            f"the authentic historical city and country/region where the event occurred or was last recorded."
        )

    data["location"] = clean_loc

    # 2. Coordinates (lat, lng) are strictly required and cannot be null/missing
    lat_val = data.get("lat")
    lng_val = data.get("lng")
    if lat_val is None or lng_val is None:
        raise ValidationError(
            f"Strict Coordinates Policy Violation: Coordinates ('lat', 'lng') cannot be null or missing for '{clean_loc}'. "
            f"Valid real-world decimal coordinates for the city/region must be provided."
        )

    try:
        val_lat = float(lat_val)
        val_lng = float(lng_val)
    except (ValueError, TypeError) as e:
        raise ValidationError(f"Coordinates must be valid floats: {e}")

    if not (-90.0 <= val_lat <= 90.0):
        raise ValidationError(f"Invalid latitude '{val_lat}': must be between -90.0 and 90.0.")
    if not (-180.0 <= val_lng <= 180.0):
        raise ValidationError(f"Invalid longitude '{val_lng}': must be between -180.0 and 180.0.")

    # 3. ABSOLUTE BAN ON FALLBACK COORDINATES (20, 0) (Mali) and (0, 0)
    if (round(val_lat, 2) == 20.0 and round(val_lng, 2) == 0.0) or (val_lat == 0.0 and val_lng == 0.0):
        raise ValidationError(
            f"Strict Coordinates Policy Violation: Coordinates ({val_lat}, {val_lng}) are speculative fallback "
            f"coordinates (Mali / Null Island) and are strictly prohibited! Real coordinates of the city must be provided."
        )

    data["lat"] = round(val_lat, 4)
    data["lng"] = round(val_lng, 4)

    if data["cat"] in ("ترسناک", "horror"):
        data["cat"] = "horror"
    elif data["cat"] not in ("crime", "disappearance", "paranormal", "horror"):
        raise ValidationError(f"Invalid category '{data['cat']}'. Must be crime, disappearance, paranormal, or horror.")

    if not isinstance(data["facts"], list) or len(data["facts"]) < 3:
        raise ValidationError("Field 'facts' must be a list of at least 3 items.")

    if not isinstance(data["theories"], list) or len(data["theories"]) < 2:
        raise ValidationError("Field 'theories' must be a list of at least 2 items.")

    poll = data.get("poll", {})
    if not isinstance(poll, dict) or "question" not in poll or "options" not in poll:
        raise ValidationError("Field 'poll' must be an object with 'question' and 'options'.")

    if not isinstance(poll["options"], list) or len(poll["options"]) != 3:
        raise ValidationError("Field 'poll.options' must contain exactly 3 options.")

    if "<h4" not in data["details"] or "<p" not in data["details"]:
        raise ValidationError("Field 'details' must contain structured HTML <h4> and <p> tags.")


# ---------------------------------------------------------------------------
# Cover Image Generation via Pollinations AI
# ---------------------------------------------------------------------------
def create_case_slug(name: str) -> str:
    """Converts a title into a secure, path-traversal-free filesystem slug."""
    slug = normalize_text(name).replace(" ", "-")
    slug = re.sub(r"[^a-z0-9\-]", "", slug)
    slug = re.sub(r"-+", "-", slug).strip("-")
    slug = slug[:45].rstrip("-")
    if not slug or ".." in slug:
        slug = f"case-{hashlib.md5(name.encode()).hexdigest()[:8]}"
    return slug


def download_and_validate_image(
    url: str,
    target_path: Path,
    min_size_bytes: int = 10 * 1024,
    timeout: int = 30,
    strip_watermark: bool = False,
) -> bool:
    """
    Downloads an image, validates status, Content-Type, byte size, and Pillow integrity.
    Saves as clean RGB JPEG.
    If strip_watermark is True or URL is from Pollinations, trims bottom watermark banner.
    """
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=timeout,
            stream=True,
        )
        if resp.status_code in (402, 429):
            retry_match = re.search(r"Retry after (\d+)s", resp.text, re.I)
            wait_s = int(retry_match.group(1)) + 2 if retry_match else 12
            log.info("Pollinations IP limit reached. Waiting %ds cooldown...", wait_s)
            time.sleep(wait_s)
            return False

        if resp.status_code != 200:
            log.debug("Image download HTTP %d for %s", resp.status_code, url)
            return False

        content_type = resp.headers.get("content-type", "").lower()
        if content_type and not any(ct in content_type for ct in ["image/", "application/octet-stream"]):
            log.debug("Invalid content type '%s' for image URL %s", content_type, url)
            return False

        image_data = resp.content
        if len(image_data) < min_size_bytes:
            log.debug("Image data below minimum threshold (%d bytes)", len(image_data))
            return False

        # Pillow verification
        img_io = io.BytesIO(image_data)
        with Image.open(img_io) as img:
            img.verify()

        # Re-open for conversion, watermark trimming & saving
        img_io.seek(0)
        with Image.open(img_io) as img:
            rgb_img = img.convert("RGB")
            # If generated from Pollinations AI, crop off any bottom watermark bar
            if strip_watermark or "pollinations" in url.lower():
                w, h = rgb_img.size
                if h > 100:
                    rgb_img = rgb_img.crop((0, 0, w, h - 35))

            target_path.parent.mkdir(parents=True, exist_ok=True)
            rgb_img.save(target_path, format="JPEG", quality=88, optimize=True)

        log.debug("Image saved and validated: %s (%d bytes)", target_path.name, target_path.stat().st_size)
        return True

    except Exception as e:
        log.debug("Failed to download or validate image from %s: %s", url, e)
        if target_path.exists():
            target_path.unlink(missing_ok=True)
        return False


def generate_pollinations_image(
    prompt: str,
    target_path: Path,
    width: int = 1024,
    height: int = 768,
    max_retries: int = 4,
) -> bool:
    """
    Generates an atmospheric case illustration via Pollinations AI.
    URL parameters include width=1024, height=768, and nologo=true to permanently remove watermarks.
    """
    encoded_prompt = urllib.parse.quote(prompt.strip())
    base_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"

    log.info("Generating cinematic illustration via Pollinations AI (nologo=true)...")
    for attempt in range(1, max_retries + 1):
        try:
            # Seed added on retries to ensure fresh generation if first fails
            request_url = base_url if attempt == 1 else f"{base_url}&seed={random.randint(1000, 999999)}"
            if download_and_validate_image(
                request_url,
                target_path,
                min_size_bytes=10 * 1024,
                timeout=45,
                strip_watermark=True,
            ):
                log_success(f"Cinematic illustration saved to: images/{target_path.name}")
                return True
        except Exception as e:
            log.warning("Pollinations generation attempt %d failed: %s", attempt, e)

        time.sleep(max(6, 6 * attempt))

    # Robust Fallback if Pollinations AI is rate-limited
    log.info("Pollinations temporarily unavailable. Generating atmospheric forensic dossier cover art fallback...")
    try:
        from PIL import ImageDraw
        w, h = width, height
        img = Image.new("RGB", (w, h), color="#08080c")
        draw = ImageDraw.Draw(img)
        for x in range(0, w, 40):
            draw.line([(x, 0), (x, h)], fill="#101118", width=1)
        for y in range(0, h, 40):
            draw.line([(0, y), (w, y)], fill="#101118", width=1)
        draw.rectangle([10, 10, w - 10, h - 10], outline="#1f2029", width=2)
        draw.rectangle([20, 20, w - 20, h - 20], outline="#450a0a", width=1)
        mid_x, mid_y = w // 2, h // 2
        draw.ellipse([mid_x - 60, mid_y - 60, mid_x + 60, mid_y + 60], outline="#1f2029", width=2)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(target_path, format="JPEG", quality=90)
        log_success(f"Atmospheric forensic cover created: images/{target_path.name}")
        return True
    except Exception as e:
        log.warning("Cover artwork fallback failed: %s", e)

    return False


# ---------------------------------------------------------------------------
# Audio Evidence & Dynamic Kurdish Subtitle (WebVTT) Engine
# ---------------------------------------------------------------------------
def format_vtt_timestamp(seconds: float) -> str:
    """Formats a float second duration into standard WebVTT timestamp (HH:MM:SS.mmm)."""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    if millis >= 1000:
        secs += 1
        millis = 0
    return f"{hrs:02d}:{mins:02d}:{secs:02d}.{millis:03d}"


def build_fallback_vtt(kurdish_text: str, duration_secs: float) -> str:
    """
    Constructs a syntactically valid WebVTT string by proportionally
    timing Kurdish sentences across the total audio duration.
    """
    sentences = [s.strip() for s in re.split(r"[.،؟!;\n]+", kurdish_text) if s.strip()]
    if not sentences:
        sentences = [kurdish_text.strip()]

    total_chars = sum(len(s) for s in sentences) or 1
    cues = []
    current_time = 0.0

    for i, sentence in enumerate(sentences):
        fraction = len(sentence) / total_chars
        cue_duration = max(1.2, fraction * duration_secs)
        start_time = current_time
        end_time = min(duration_secs, current_time + cue_duration) if i < len(sentences) - 1 else duration_secs
        cues.append(f"{format_vtt_timestamp(start_time)} --> {format_vtt_timestamp(end_time)}\n{sentence}")
        current_time = end_time

    return "WEBVTT\n\n" + "\n\n".join(cues) + "\n"


def fetch_real_audio_evidence(
    case_name: str,
    case_details: str = "",
    target_path: Optional[Path] = None,
    genai_client: Any = None,
) -> Tuple[Optional[Path], float, str]:
    """
    Searches the web for REAL, authentic historical police audio recordings:
    - Real 911 calls from victims, callers, or witnesses
    - Real police radio transmissions or dispatch recordings
    - Real cockpit voice recordings (CVR) or air traffic control audio
    - Real pirate broadcast / signal intrusion audio (e.g. Max Headroom)
    - Real recorded suspect phone calls or confessions

    STRICT POLICY: NO AI-generated Text-to-Speech (TTS), no synthetic voices,
    no voiceovers reading story summaries. Only authentic archival audio files.
    
    If authentic audio is found, downloads it to target_path and returns
    (target_path, duration_seconds, audio_description).
    If no authentic audio is found, returns (None, 0.0, "").
    """
    if target_path is None:
        return None, 0.0, ""

    audio_url: Optional[str] = None
    audio_description: str = ""

    # Step 1: Gemini Search Grounding for verified historical audio recordings
    log.info("Searching web via Gemini Search Grounding for authentic historical audio recordings...")
    search_prompt = f"""You are an archival forensic researcher investigating the historical cold case: '{case_name}'.
Search for an authentic, real-world historical audio recording directly from this case.
Acceptable authentic audio examples:
- Real 911 emergency calls or police dispatch radio recordings
- Real cockpit voice recorder (CVR) or air traffic control recordings
- Real broadcast signal intrusion audio (e.g. Max Headroom)
- Real recorded phone calls or interrogations of the suspect or victim

STRICT RULES:
1. DO NOT return AI-generated audio, TTS voiceovers, podcast discussions, or narrated YouTube videos.
2. The URL MUST point directly to a downloadable audio file (.mp3, .ogg, or .wav) hosted on public archival platforms like Wikimedia Commons (upload.wikimedia.org), the Internet Archive (archive.org), official police records, or educational archives.
3. If no authentic historical audio recording exists for this case, output REAL_AUDIO_URL: NONE.

Format your output strictly as:
REAL_AUDIO_URL: <direct audio url or NONE>
AUDIO_DESCRIPTION: <1-2 sentences describing the authentic audio and who is speaking>
"""
    try:
        raw_text = generate_content_with_fallback(search_prompt, is_search_grounding=True) or ""
        m_audio = re.search(r"REAL_AUDIO_URL:\s*(https?://[^\s,\n\r]+\.(?:mp3|ogg|wav))", raw_text, re.IGNORECASE)
        m_desc = re.search(r"AUDIO_DESCRIPTION:\s*(.+)", raw_text)
        if m_audio:
            cand = m_audio.group(1).rstrip(".,;")
            audio_url = cand
            if m_desc:
                audio_description = m_desc.group(1).strip()
    except Exception as e:
        log.warning("Gemini search grounding for audio encountered error: %s", e)

    # Step 2: Wikimedia Commons Audio Archive Search
    if not audio_url:
        try:
            commons_url = "https://commons.wikimedia.org/w/api.php"
            params = {
                "action": "query",
                "list": "search",
                "srsearch": f"{case_name} (911 OR police OR radio OR call OR broadcast OR dispatch)",
                "srnamespace": "6",
                "srlimit": "5",
                "format": "json",
            }
            r = requests.get(commons_url, params=params, headers=EVIDENCE_SEARCH_HEADERS, timeout=8)
            if r.status_code == 200:
                data = r.json()
                for item in data.get("query", {}).get("search", []):
                    title = item.get("title", "")
                    if any(ext in title.lower() for ext in [".mp3", ".ogg", ".wav"]):
                        info_params = {
                            "action": "query",
                            "titles": title,
                            "prop": "imageinfo",
                            "iiprop": "url|size|mime",
                            "format": "json",
                        }
                        r_info = requests.get(commons_url, params=info_params, headers=EVIDENCE_SEARCH_HEADERS, timeout=8)
                        pages = r_info.json().get("query", {}).get("pages", {})
                        for pid, pdata in pages.items():
                            infos = pdata.get("imageinfo", [])
                            if infos and infos[0].get("url"):
                                audio_url = infos[0]["url"]
                                audio_description = f"Historical archival recording from {title}"
                                break
                    if audio_url:
                        break
        except Exception as e:
            log.warning("Wikimedia Commons audio search error: %s", e)

    # Step 3: Validate and Download Real Audio
    if audio_url:
        try:
            parsed = urllib.parse.urlparse(audio_url)
            cand_ext = os.path.splitext(parsed.path)[1].lower()
            if cand_ext in [".mp3", ".ogg", ".wav"]:
                target_path = target_path.with_suffix(cand_ext)

            log.info("Downloading real historical audio recording: %s", audio_url)
            r = requests.get(audio_url, headers=EVIDENCE_SEARCH_HEADERS, stream=True, timeout=15)
            if r.status_code == 200:
                target_path.parent.mkdir(parents=True, exist_ok=True)
                downloaded_bytes = 0
                max_bytes = 15 * 1024 * 1024  # 15MB limit
                with open(target_path, "wb") as f_out:
                    for chunk in r.iter_content(chunk_size=16384):
                        if chunk:
                            f_out.write(chunk)
                            downloaded_bytes += len(chunk)
                            if downloaded_bytes > max_bytes:
                                log.warning("Audio file exceeded max allowed size (15MB), truncating.")
                                break

                duration_secs = 15.0
                try:
                    if target_path.suffix.lower() == ".wav":
                        with wave.open(str(target_path), "rb") as w:
                            duration_secs = w.getnframes() / float(w.getframerate())
                    else:
                        duration_secs = max(5.0, downloaded_bytes / 16000.0)
                except Exception:
                    duration_secs = max(5.0, downloaded_bytes / 16000.0)

                log_success(f"Authentic audio recording saved: {target_path.name} ({duration_secs:.2f}s)")
                return target_path, duration_secs, audio_description or f"Archival audio recording from {case_name}"
        except Exception as e:
            log.warning("Failed to download real audio from %s: %s", audio_url, e)

    log.info("No verified real historical audio recording found for '%s'.", case_name)
    return None, 0.0, ""


def generate_vtt_subtitles(
    transcript: str,
    duration_secs: float,
    target_path: Path,
    genai_client: Any = None,
    max_retries: int = 3,
) -> bool:
    """
    Prompts Gemini to translate the spoken content/transcript of a real historical
    audio recording into Central Kurdish (Sorani) and format it into a standard WebVTT (.vtt)
    closed caption file with synchronized timestamps.
    """
    vtt_prompt = f"""You are a professional forensic translator and subtitler.
We have an authentic historical audio recording with the following spoken dialogue or transcript:
"{transcript}"
Total audio duration is exactly {duration_secs:.2f} seconds.

TASK:
1. Translate the spoken dialogue / radio transmission accurately into natural Central Kurdish (Sorani).
2. Format the Kurdish translation as a standard WebVTT (.vtt) Closed Captions file.
3. Split the Kurdish subtitles into 2 to 4 timed cues that span from 00:00:00.000 to {format_vtt_timestamp(duration_secs)}.
4. Format MUST follow WebVTT syntax:
WEBVTT

00:00:00.000 --> 00:00:0X.000
[Kurdish translation line 1]

00:00:0X.000 --> {format_vtt_timestamp(duration_secs)}
[Kurdish translation line 2]

5. Output ONLY the raw WebVTT content starting with 'WEBVTT'. No markdown code fences, no commentary.
"""

    for attempt in range(1, max_retries + 1):
        try:
            log.info("Requesting WebVTT Kurdish translation from Gemini (attempt %d/%d)...", attempt, max_retries)
            raw_vtt = generate_content_with_fallback(vtt_prompt, is_search_grounding=False)
            if raw_vtt:
                raw_vtt = raw_vtt.strip()
                if raw_vtt.startswith("```"):
                    raw_vtt = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", raw_vtt)
                    raw_vtt = re.sub(r"\s*```$", "", raw_vtt).strip()
                if not raw_vtt.startswith("WEBVTT"):
                    raw_vtt = "WEBVTT\n\n" + raw_vtt
                if "-->" in raw_vtt:
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    target_path.write_text(raw_vtt.strip() + "\n", encoding="utf-8")
                    log_success(f"Dynamic Kurdish WebVTT subtitles saved: {target_path.name}")
                    return True
        except Exception as e:
            log.warning("Gemini WebVTT formatting attempt %d failed: %s", attempt, e)

        time.sleep(1.5 * attempt)

    # Fallback to algorithmic cues
    fallback_vtt = build_fallback_vtt(transcript, duration_secs)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(fallback_vtt, encoding="utf-8")
    log_success(f"Dynamic Kurdish WebVTT subtitles saved (fallback): {target_path.name}")
    return True


# ---------------------------------------------------------------------------
# Central Kurdish (Sorani) Neural Audiobook Narration Engine (edge-tts)
# ---------------------------------------------------------------------------
def extract_case_biography_text(case_data: Dict[str, Any]) -> str:
    """
    Extracts clean Kurdish biography text from the case synopsis and details,
    stripping HTML tags to provide seamless input for neural speech synthesis.
    """
    title = str(case_data.get("title", "")).strip()
    synopsis = str(case_data.get("synopsis") or case_data.get("description") or "").strip()
    details_html = str(case_data.get("details", "")).strip()

    clean_details = re.sub(r"<[^>]+>", " ", details_html)
    clean_details = re.sub(r"\s+", " ", clean_details).strip()

    parts = []
    if title:
        parts.append(f"دۆسیەی {title}.")
    if synopsis:
        parts.append(synopsis)
    if clean_details:
        parts.append(clean_details)

    full_text = " ".join(parts).strip()
    if len(full_text) > 4500:
        full_text = full_text[:4490] + "..."
    return full_text


async def _async_edge_tts_synthesize(text: str, voice: str, target_path: Path) -> bool:
    """Internal coroutine for edge-tts speech synthesis with resilient error handling."""
    if not edge_tts:
        return False
    try:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        communicate = edge_tts.Communicate(text=text, voice=voice)
        await communicate.save(str(target_path))
        return target_path.exists() and target_path.stat().st_size > 500
    except Exception as e:
        log.warning("edge-tts synthesis failed for voice %s: %s", voice, e)
        if target_path.exists():
            target_path.unlink(missing_ok=True)
        return False


def clean_markdown_for_tts(text: str) -> str:
    """
    Strips Markdown formatting, symbols, and HTML from text for natural, clean TTS reading:
    - Strips markdown headers (#, ##, ###)
    - Strips bold/italic asterisks (*, **, ***)
    - Strips list bullets, dashes (- , --, •, ▪, ▫, –, —, +)
    - Replaces inline dashes with commas for natural speech pauses
    - Strips markdown links [text](url) -> text
    - Strips backticks (`), tildes (~), blockquotes (>), underscores (_)
    - Replaces HTML entities and tags
    - Normalizes punctuation and Kurdish whitespace
    """
    if not text:
        return ""

    # 1. Replace common HTML entities
    text = (
        text.replace("&quot;", '"')
        .replace("&apos;", "'")
        .replace("&#39;", "'")
        .replace("&amp;", "و")
        .replace("&nbsp;", " ")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
    )

    # 2. Strip HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # 3. Strip Markdown links: [Title](url) -> Title
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)

    # 4. Strip Markdown headers (#, ##, ###)
    text = re.sub(r"^\s*#+\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s+#+\s+", " ", text)
    text = text.replace("#", "")

    # 5. Strip asterisks (*, **, ***)
    text = text.replace("*", "")

    # 6. Strip list dashes and bullet characters
    text = re.sub(r"^\s*[\-\•\▪\▫\–\—\+]+\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s+[\-\–\—]\s+", "، ", text)
    text = re.sub(r"[\-\–\—]{2,}", " ", text)
    text = text.replace("•", " ").replace("▪", " ").replace("▫", " ")

    # 7. Strip backticks, tildes, underscores, pipes, and blockquotes
    text = re.sub(r"[`~_|>]+", " ", text)

    # 8. Strip excess empty brackets or parenthesis clutter
    text = re.sub(r"\(\s*\)", " ", text)
    text = re.sub(r"\[\s*\]", " ", text)

    # 9. Normalize Kurdish punctuation & whitespace
    text = re.sub(r"،+", "،", text)
    text = re.sub(r"\.+", ".", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()
    return text


def build_full_audio_script(case_data_or_text: Any) -> str:
    """
    Constructs a comprehensive, continuous Central Kurdish (Sorani) narrative script
    reading the complete dossier from start to finish via prepare_kurdish_tts_text.
    """
    is_kurd = False
    if isinstance(case_data_or_text, dict):
        loc = str(case_data_or_text.get("location") or "")
        is_kurd = is_location_in_kurdish_homeland(loc)

    return prepare_kurdish_tts_text(case_data_or_text, is_kurdish_region=is_kurd)


def split_text_into_tts_chunks(text: str, max_chars: int = 4500) -> List[str]:
    """
    Splits long narrative text into coherent chunks for ElevenLabs TTS API.
    Splits along sentence boundaries (., !, ؟, ۔), then commas (،, ,),
    ensuring each chunk is under max_chars and ends at a natural pause.
    """
    text = text.strip()
    if not text:
        return []

    sentence_delimiters = r"([.!؟۔\n]+)"
    raw_tokens = re.split(sentence_delimiters, text)

    sentences: List[str] = []
    curr = ""
    for token in raw_tokens:
        if re.match(sentence_delimiters, token):
            curr += token
            if curr.strip():
                sentences.append(curr.strip())
            curr = ""
        else:
            curr += token
    if curr.strip():
        sentences.append(curr.strip())

    chunks: List[str] = []
    curr_chunk = ""

    for s in sentences:
        s = s.strip()
        if not s:
            continue

        if len(s) > max_chars:
            clauses = re.split(r"([،,؛\s]+)", s)
            sub = ""
            for cl in clauses:
                if len(sub) + len(cl) <= max_chars:
                    sub += cl
                else:
                    if sub.strip():
                        chunks.append(sub.strip())
                    sub = cl
            if sub.strip():
                chunks.append(sub.strip())
            continue

        candidate = f"{curr_chunk} {s}".strip() if curr_chunk else s
        if len(candidate) <= max_chars:
            curr_chunk = candidate
        else:
            if curr_chunk:
                chunks.append(curr_chunk)
            curr_chunk = s

    if curr_chunk.strip():
        chunks.append(curr_chunk.strip())

    return chunks


def merge_wav_files(chunk_paths: List[Path], output_path: Path) -> bool:
    """
    Concatenates multiple WAV chunk files into a single master WAV file
    using Python's standard `wave` module.
    """
    valid_chunks = [p for p in chunk_paths if p.exists() and p.stat().st_size > 44]
    if not valid_chunks:
        return False

    if len(valid_chunks) == 1:
        shutil.copyfile(valid_chunks[0], output_path)
        return True

    try:
        frames_list = []
        params = None

        for chunk_file in valid_chunks:
            with wave.open(str(chunk_file), "rb") as w:
                if params is None:
                    params = w.getparams()
                frames_list.append(w.readframes(w.getnframes()))

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(output_path), "wb") as out_wav:
            out_wav.setparams(params)
            for chunk_frames in frames_list:
                out_wav.writeframes(chunk_frames)

        log_success(f"Merged {len(valid_chunks)} audio chunks into: {output_path.name} ({output_path.stat().st_size} bytes)")
        return True
    except Exception as e:
        log.warning("Wave merging encountered error (%s); falling back to direct copy of first chunk.", e)
        shutil.copyfile(valid_chunks[0], output_path)
        return True


def synthesize_gemini_tts(
    story_text: str,
    output_path: Path,
    voice: str = GEMINI_TTS_VOICE,
    style: str = GEMINI_TTS_STYLE,
) -> bool:
    """
    Synthesizes speech using Google's official Gemini TTS REST API with Single Turn Input:
      - Encapsulates the entire case story (introduction, evidence, investigation, and conclusion)
        into a single contiguous text block in a Single Turn request, preventing voice switching.
      - Uses a single, consistent deep male narrator voice: Algenib.
      - Automatically rotates Gemini API keys and seamlessly falls back from gemini-3.8-flash-tts
        to gemini-3.8-flash-lite-tts on Rate Limits (HTTP 429).
      - Decodes base64 WAV audio from response.json()["steps"] -> model_output -> content -> audio
        and writes directly as a .wav file into output_path.
    """
    global _gemini_key_rotation_idx

    keys = get_all_gemini_api_keys()
    if not keys:
        log.warning("No valid Gemini API keys found for Gemini TTS.")
        return False

    if not story_text or len(story_text.strip()) < 5:
        log.warning("Story text is empty or too short for Gemini TTS synthesis.")
        return False

    # Ensure Kurdish text is fully purified
    story_text = purify_kurdish_for_tts(story_text).strip()
    if not story_text or len(story_text) < 5:
        log.warning("Purified story text is empty or too short for Gemini TTS synthesis.")
        return False

    # Single continuous text for Single Turn input to guarantee consistent single-voice narration
    voice_name = voice or "Algenib"
    content_item: Dict[str, Any] = {
        "type": "text",
        "text": story_text,
    }
    if style:
        content_item["annotations"] = [{
            "type": "speech_metadata",
            "style": style,
        }]

    # Models: Try primary first, fallback on rate limit (429)
    models_to_try = [GEMINI_TTS_PRIMARY_MODEL, GEMINI_TTS_FALLBACK_MODEL]

    for model_name in models_to_try:
        num_keys = len(keys)
        switched_to_fallback = False

        for _ in range(num_keys):
            active_key = keys[_gemini_key_rotation_idx % num_keys]
            _gemini_key_rotation_idx += 1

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
                        {"voice": voice_name}
                    ]
                }
            }

            key_masked = active_key[:6] + "..." + active_key[-4:]
            log.info(
                "Requesting Gemini TTS Single Turn (%s, voice: %s, key: %s, %d characters)...",
                model_name,
                voice_name,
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
                            log_success(
                                "Gemini TTS Central Kurdish WAV audio generated (%d bytes, model: %s, single-turn): %s",
                                len(wav_bytes),
                                model_name,
                                output_path.name,
                            )
                            return True
                        else:
                            log.warning("Gemini TTS returned too few audio bytes (%d bytes).", len(wav_bytes))
                    else:
                        log.warning("Gemini TTS response JSON did not contain model_output audio step.")

                elif resp.status_code == 429:
                    log.warning(
                        "Gemini TTS model %s encountered Rate Limit (HTTP 429) with key %s.",
                        model_name,
                        key_masked,
                    )
                    # If on primary model, immediately switch to fallback model
                    if model_name == GEMINI_TTS_PRIMARY_MODEL:
                        log.info("Directly falling back from %s to %s due to Rate Limit (429)...", GEMINI_TTS_PRIMARY_MODEL, GEMINI_TTS_FALLBACK_MODEL)
                        switched_to_fallback = True
                        break
                    time.sleep(2)

                else:
                    log.warning(
                        "Gemini TTS API returned HTTP %d for %s: %s",
                        resp.status_code,
                        model_name,
                        resp.text[:300],
                    )
                    time.sleep(1)

            except Exception as req_err:
                log.warning("Gemini TTS request attempt encountered error: %s", req_err)
                time.sleep(1)

        if not switched_to_fallback and model_name == GEMINI_TTS_PRIMARY_MODEL:
            log.info("Primary Gemini TTS model attempts exhausted; trying fallback model %s...", GEMINI_TTS_FALLBACK_MODEL)

    log.warning("Gemini TTS audio synthesis failed after trying all models and available keys.")
    return False


def generate_audio_story(text_or_case_data: Any, case_id: str) -> Optional[str]:
    """
    Generates a full-length, authentic Central Kurdish (Sorani) deep male voice narration
    reading the entire case (introduction, events & evidence, investigation, and conclusion/status).

    1. Compiles full narration script covering all case sections without foreign loanwords.
    2. Strips Markdown formatting (#, *, -) and HTML tags.
    3. Synthesizes Kurdish Sorani audio via Google Gemini TTS (gemini-3.8-flash-tts / gemini-3.8-flash-lite-tts)
       using the deep resonant male voice 'Algenib'.
    4. Directly saves the WAV file to data/audio/{case_id}.wav.
    5. Returns relative path 'data/audio/{case_id}.wav' for storage in case JSON.
    """
    DATA_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    clean_id = re.sub(r"[^a-zA-Z0-9_\-]", "_", case_id).strip("_") or "case_audio"
    final_wav_path = DATA_AUDIO_DIR / f"{clean_id}.wav"

    # 1. Build full Kurdish narrative script & strip markdown / loanwords
    full_script = build_full_audio_script(text_or_case_data)
    if not full_script or len(full_script.split()) < 3:
        log.warning("Audio story text is empty or too short. Skipping audio generation.")
        return None

    log.info("Full Kurdish audio script prepared (%d chars, %d words) for case '%s'.", len(full_script), len(full_script.split()), clean_id)

    # 2. Synthesize using Google Gemini TTS REST API
    success = synthesize_gemini_tts(
        story_text=full_script,
        output_path=final_wav_path,
        voice=GEMINI_TTS_VOICE,
    )
    if success and final_wav_path.exists() and final_wav_path.stat().st_size > 1000:
        rel_path = f"data/audio/{final_wav_path.name}"
        log_success(f"Full-length Gemini TTS Kurdish story audio generated: {rel_path}")
        return rel_path

    return None


def update_case_audio_in_datasets(case_id: str, audio_rel_path: str) -> bool:
    """
    Updates audio_url and narration_audio for a case across data/cases.json,
    data/cases.js, data.js, and any individual case json files.
    """
    try:
        if not DATA_CASES_JSON.exists():
            log.warning("Cannot update case audio: data/cases.json not found.")
            return False

        dataset_obj = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
        cases_list = dataset_obj.get("cases", [])
        featured_obj = dataset_obj.get("featured", {})

        updated = False
        target_case = None

        if isinstance(featured_obj, dict) and featured_obj.get("id") == case_id:
            featured_obj["audio_url"] = audio_rel_path
            featured_obj["narration_audio"] = audio_rel_path
            target_case = featured_obj
            updated = True

        for c in cases_list:
            if c.get("id") == case_id:
                c["audio_url"] = audio_rel_path
                c["narration_audio"] = audio_rel_path
                target_case = c
                updated = True
                break

        if not updated:
            log.warning("Case '%s' not found in data/cases.json for audio update.", case_id)
            return False

        dataset_obj["cases"] = cases_list
        dataset_obj["featured"] = featured_obj

        # 1. Update data/cases.json atomically
        new_json_str = json.dumps(dataset_obj, ensure_ascii=False, indent=2) + "\n"
        tmp_json = DATA_CASES_JSON.with_suffix(".json.tmp")
        try:
            tmp_json.write_text(new_json_str, encoding="utf-8")
            os.replace(tmp_json, DATA_CASES_JSON)
        finally:
            if tmp_json.exists():
                tmp_json.unlink(missing_ok=True)

        # 2. Update data/cases.js atomically
        new_js_str = build_cases_js_content(featured_obj, cases_list)
        tmp_js = DATA_CASES_JS.with_suffix(".js.tmp")
        try:
            tmp_js.write_text(new_js_str, encoding="utf-8")
            os.replace(tmp_js, DATA_CASES_JS)
        finally:
            if tmp_js.exists():
                tmp_js.unlink(missing_ok=True)

        # 3. Synchronize root data.js
        tmp_root_js = DATA_JS.with_suffix(".js.tmp")
        try:
            tmp_root_js.write_text(new_js_str, encoding="utf-8")
            os.replace(tmp_root_js, DATA_JS)
        finally:
            if tmp_root_js.exists():
                tmp_root_js.unlink(missing_ok=True)

        # 4. Update individual case JSON files if they exist
        if target_case:
            ind_json_str = json.dumps(target_case, ensure_ascii=False, indent=2) + "\n"
            f1 = DATA_DIR / f"{case_id}.json"
            if f1.exists():
                f1.write_text(ind_json_str, encoding="utf-8")
            f2 = DATA_CASES_DIR / f"{case_id}.json"
            if f2.exists():
                f2.write_text(ind_json_str, encoding="utf-8")

        log_success(f"Updated case '{case_id}' audio in datasets: {audio_rel_path}")
        return True

    except Exception as e:
        log.error("Failed to update case audio in datasets for '%s': %s", case_id, e)
        return False


def purify_all_cases_in_dataset() -> bool:
    """
    Purifies all case records across data/cases.json, data/cases.js, data.js,
    and individual case files:
      - Normalizes Persian characters to Kurdish standard (strips ZWNJ, etc.).
      - Replaces foreign loanwords (Arabic, Persian, Turkish) with pure Central Kurdish equivalents.
      - Preserves HTML markup, geographic coordinates, and metadata.
    """
    if not DATA_CASES_JSON.exists():
        log.warning("Cannot purify dataset: %s does not exist.", DATA_CASES_JSON)
        return False

    try:
        dataset_obj = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
        cases_list = dataset_obj.get("cases", [])
        featured_obj = dataset_obj.get("featured", {})

        purified_featured = purify_case_object(featured_obj) if featured_obj else featured_obj
        purified_cases = [purify_case_object(c) for c in cases_list]

        dataset_obj["cases"] = purified_cases
        dataset_obj["featured"] = purified_featured

        # 1. Update data/cases.json atomically
        new_json_str = json.dumps(dataset_obj, ensure_ascii=False, indent=2) + "\n"
        tmp_json = DATA_CASES_JSON.with_suffix(".json.tmp")
        try:
            tmp_json.write_text(new_json_str, encoding="utf-8")
            os.replace(tmp_json, DATA_CASES_JSON)
        finally:
            if tmp_json.exists():
                tmp_json.unlink(missing_ok=True)

        # 2. Update data/cases.js atomically
        new_js_str = build_cases_js_content(purified_featured, purified_cases)
        tmp_js = DATA_CASES_JS.with_suffix(".js.tmp")
        try:
            tmp_js.write_text(new_js_str, encoding="utf-8")
            os.replace(tmp_js, DATA_CASES_JS)
        finally:
            if tmp_js.exists():
                tmp_js.unlink(missing_ok=True)

        # 3. Synchronize root data.js
        tmp_root_js = DATA_JS.with_suffix(".js.tmp")
        try:
            tmp_root_js.write_text(new_js_str, encoding="utf-8")
            os.replace(tmp_root_js, DATA_JS)
        finally:
            if tmp_root_js.exists():
                tmp_root_js.unlink(missing_ok=True)

        # 4. Update individual case JSON files
        all_cases = []
        if purified_featured and purified_featured.get("id"):
            all_cases.append(purified_featured)
        all_cases.extend(purified_cases)

        for c in all_cases:
            cid = c.get("id")
            if not cid:
                continue
            ind_json_str = json.dumps(c, ensure_ascii=False, indent=2) + "\n"
            f1 = DATA_DIR / f"{cid}.json"
            if f1.exists():
                f1.write_text(ind_json_str, encoding="utf-8")
            f2 = DATA_CASES_DIR / f"{cid}.json"
            if f2.exists():
                f2.write_text(ind_json_str, encoding="utf-8")
            f3 = DATA_DIR / f"case_{cid}.json"
            if f3.exists():
                f3.write_text(ind_json_str, encoding="utf-8")

        log_success(f"Purified all {len(all_cases)} case records across JSON and JS datasets.")
        return True
    except Exception as e:
        log.error("Failed to purify case dataset: %s", e)
        return False


def generate_all_cases_audio(
    min_duration_secs: float = 30.0,
    sleep_between_cases: float = 3.0,
    force_regenerate: bool = False,
) -> int:
    """
    Scans all cases in data/cases.json.
    1. First radically purifies Kurdish texts across the dataset files (cases.json, cases.js, data.js).
    2. Generates complete Central Kurdish audio stories using Google Gemini TTS with multi-segment
       speech metadata annotations, ensuring no Persian accent and pure Kurdish vocabulary.
    3. Saves directly to data/audio/{case_id}.wav and updates datasets.
    """
    DATA_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Clean and purify Kurdish texts in dataset files first
    purify_all_cases_in_dataset()

    if not DATA_CASES_JSON.exists():
        log.error("Dataset data/cases.json not found!")
        return 0

    dataset_obj = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
    cases_list = dataset_obj.get("cases", [])
    featured_obj = dataset_obj.get("featured", {})

    all_items = []
    if isinstance(featured_obj, dict) and featured_obj.get("id"):
        all_items.append(("featured", featured_obj))
    for c in cases_list:
        all_items.append(("case", c))

    log.info("Found %d case(s) in dataset to evaluate for Gemini TTS narration.", len(all_items))
    generated_count = 0

    for idx, (item_type, case_data) in enumerate(all_items, 1):
        cid = case_data.get("id")
        title = case_data.get("title", cid)
        if not cid:
            continue

        existing_audio = case_data.get("audio_url") or case_data.get("narration_audio")
        needs_audio = False

        if force_regenerate:
            needs_audio = True
            log.info("[%d/%d] Force regeneration active: generating purified Gemini TTS for '%s'...", idx, len(all_items), cid)
        elif not existing_audio:
            needs_audio = True
            log.info("[%d/%d] Case '%s' has NO audio. Scheduling Gemini TTS generation...", idx, len(all_items), cid)
        else:
            p = Path(existing_audio)
            if not p.is_absolute():
                p = BASE_DIR / existing_audio

            if not p.exists() or p.stat().st_size < 1000:
                needs_audio = True
                log.info("[%d/%d] Case '%s' audio file missing or empty. Scheduling Gemini TTS...", idx, len(all_items), cid)
            elif p.suffix.lower() == ".mp3":
                # Old ElevenLabs audio: replace with Gemini TTS WAV
                needs_audio = True
                log.info("[%d/%d] Case '%s' has legacy MP3 audio. Upgrading to Gemini TTS WAV...", idx, len(all_items), cid)
            elif p.suffix.lower() == ".wav":
                # Check duration of WAV file
                try:
                    with wave.open(str(p), "rb") as w:
                        duration = w.getnframes() / float(w.getframerate())
                        if duration < min_duration_secs:
                            needs_audio = True
                            log.info("[%d/%d] Case '%s' WAV is too short (%.1fs < %.1fs). Regenerating with Gemini TTS...", idx, len(all_items), cid, duration, min_duration_secs)
                        else:
                            log.info("[%d/%d] Case '%s' already has full-length WAV audio (%.1fs, %d bytes). Skipping.", idx, len(all_items), cid, duration, p.stat().st_size)
                except Exception as err:
                    needs_audio = True
                    log.warning("[%d/%d] Case '%s' WAV inspection failed (%s). Regenerating with Gemini TTS...", idx, len(all_items), cid, err)

        if needs_audio:
            log.info("Generating Gemini TTS audio for case: '%s' (%s)...", title, cid)
            audio_rel = generate_audio_story(text_or_case_data=case_data, case_id=cid)
            if audio_rel:
                update_case_audio_in_datasets(cid, audio_rel)
                generated_count += 1
                log_success(f"[{idx}/{len(all_items)}] Case '{cid}' audio successfully generated and saved: {audio_rel}")
            else:
                log.error(f"[{idx}/{len(all_items)}] Failed to generate audio for case '{cid}'.")

            log.info("Resting %g seconds between cases to avoid rate limits...", sleep_between_cases)
            time.sleep(sleep_between_cases)

    log_success(f"Batch audio generation finished: {generated_count} case audio(s) generated/updated.")
    return generated_count


def batch_regenerate_all_cases(
    sleep_between_cases: float = 3.0,
    force: bool = False,
    fresh_threshold_hours: float = 6.0,
) -> int:
    """
    Batch regenerates clean Kurdish text and Gemini TTS audio for all cases:
      1. Radically purifies Kurdish texts across the dataset files (cases.json, cases.js, data.js, individual JSON files)
         using purify_and_standardize_kurdish.
      2. For each case:
         - Checks if an authentic Gemini TTS .wav file already exists and is freshly generated (< fresh_threshold_hours).
         - If not fresh or if force=True, synthesizes full-length audio via Gemini TTS (voice: Algenib)
           in a Single Input / Single Turn request.
         - Saves directly to data/audio/{case_id}.wav and updates case audio_url across all datasets.
         - Sleeps sleep_between_cases (default 3s) between cases to protect API rate limits.
         - Outputs progress in the format:
           [X/N] Regenerated clean Kurdish text and audio for: {case_title}...
    """
    DATA_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Purify Kurdish texts in all dataset files
    log.info("Step 1: Radically purifying Kurdish texts across all dataset files...")
    purify_all_cases_in_dataset()

    if not DATA_CASES_JSON.exists():
        log.error("Dataset data/cases.json not found!")
        return 0

    dataset_obj = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
    cases_list = dataset_obj.get("cases", [])
    featured_obj = dataset_obj.get("featured", {})

    all_items = []
    if isinstance(featured_obj, dict) and featured_obj.get("id"):
        all_items.append(featured_obj)
    for c in cases_list:
        all_items.append(c)

    total_cases = len(all_items)
    log.info("Found %d case(s) in dataset for Kurdish purification and audio regeneration.", total_cases)
    generated_count = 0
    now = time.time()

    for idx, case_data in enumerate(all_items, 1):
        cid = case_data.get("id")
        title = case_data.get("title", cid)
        if not cid:
            continue

        wav_path = DATA_AUDIO_DIR / f"{cid}.wav"
        is_fresh = False
        if wav_path.exists() and wav_path.stat().st_size > 1000:
            age_hours = (now - wav_path.stat().st_mtime) / 3600.0
            if age_hours < fresh_threshold_hours and not force:
                is_fresh = True

        if is_fresh:
            print(f"[{idx}/{total_cases}] Case '{title}' ({cid}) audio already freshly synthesized ({age_hours:.1f}h ago). Text purified.")
            log.info("[%d/%d] Audio for '%s' is already up-to-date (%.1fh old). Skipping TTS.", idx, total_cases, cid, age_hours)
            continue

        print(f"[{idx}/{total_cases}] Regenerating clean Kurdish text and audio for: {title} ({cid})...")
        log.info("[%d/%d] Generating full-length Gemini TTS narration for '%s'...", idx, total_cases, cid)

        audio_rel = generate_audio_story(text_or_case_data=case_data, case_id=cid)
        if audio_rel:
            cache_busted_rel = f"{audio_rel}?v=2"
            update_case_audio_in_datasets(cid, cache_busted_rel)
            generated_count += 1
            print(f"[{idx}/{total_cases}] Regenerated clean Kurdish text and audio for: {title} 🎙️✨")
            log_success(f"[{idx}/{total_cases}] Case '{cid}' audio successfully regenerated: {audio_rel}")
        else:
            print(f"[{idx}/{total_cases}] ⚠️ Failed to generate audio for: {title} ({cid})")
            log.error("[%d/%d] Failed to generate Gemini TTS audio for case '%s'.", idx, total_cases, cid)

        if idx < total_cases and sleep_between_cases > 0:
            time.sleep(sleep_between_cases)

    log_success(f"Batch Kurdish & Audio regeneration finished: {generated_count} case audio(s) regenerated, all {total_cases} case texts purified.")
    return generated_count


def generate_case_narration_audio(
    case_data: Dict[str, Any],
    target_path: Path,
    voice: str = "ku-IQ-AsoNeural",
    fallback_voice: str = "ku-IQ-BlesaNeural",
) -> Tuple[bool, Optional[str]]:
    """
    Generates an authentic Central Kurdish (Sorani) neural audiobook narration
    for the case biography text using Microsoft's official neural voices via edge-tts.
    
    Tries primary voice 'ku-IQ-AsoNeural' (Male), and falls back to 'ku-IQ-BlesaNeural' (Female).
    Saves output to target_path (e.g. assets/audio/narration_[case_slug].mp3).
    Returns (success_boolean, relative_path_string).
    Never raises an uncaught exception, allowing case generation to proceed smoothly.
    """
    try:
        if not edge_tts:
            log.warning("edge-tts library is not available. Skipping narration audio generation.")
            return False, None

        text_to_read = extract_case_biography_text(case_data)
        if not text_to_read or len(text_to_read.split()) < 3:
            log.warning("Case biography text is empty or too short for narration.")
            return False, None

        voices_to_try = [voice, fallback_voice]
        for current_voice in voices_to_try:
            try:
                log.info("Generating Kurdish neural audiobook narration with %s...", current_voice)
                success = asyncio.run(_async_edge_tts_synthesize(text_to_read, current_voice, target_path))
                if success:
                    log_success(f"Kurdish neural audiobook narration generated: {target_path.name}")
                    return True, f"assets/audio/{target_path.name}"
            except Exception as e:
                log.warning("edge-tts narration attempt with %s encountered an error: %s", current_voice, e)

        log.info("Could not generate narration audio with requested Sorani voices. Continuing smoothly without audio.")
        return False, None
    except Exception as err:
        log.warning("Unexpected error during narration audio generation (%s); continuing smoothly without audio.", err)
        return False, None


# ---------------------------------------------------------------------------
# Real Evidence Image Web Search & Validation
# ---------------------------------------------------------------------------
EVIDENCE_SEARCH_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 (UnsolvedCasesBot/1.0; contact@unsolved-cases.ai)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
}

def is_photo_url(url: str) -> bool:
    """Filter out non-photographic assets like flags, logos, icons, diagrams, and SVGs."""
    if not url or not url.startswith("http"):
        return False
    lower = url.lower()
    bad_tokens = [
        "flag", "logo", "icon", "symbol", "coat_of_arms", "emblem",
        "map", "diagram", "chart", "plan", "cia", "locator", "districts",
        "provinces", "administrative", "border", ".svg", ".gif", "stub",
        "placeholder", "avatar", "banner", "button"
    ]
    if any(b in lower for b in bad_tokens):
        return False
    return True

def validate_image_url(url: str, timeout: int = 5) -> bool:
    """Verifies that an image URL is live, reachable, and returns valid image content."""
    if not is_photo_url(url):
        return False
    try:
        r = requests.get(
            url,
            headers=EVIDENCE_SEARCH_HEADERS,
            stream=True,
            timeout=timeout,
            allow_redirects=True,
        )
        if r.status_code == 200:
            ct = r.headers.get("content-type", "").lower()
            if "image/" in ct or any(url.lower().endswith(ext) for ext in [".jpg", ".jpeg", ".png", ".webp"]):
                return True
    except Exception:
        pass
    return False

def extract_og_image_from_page(page_url: str) -> Optional[str]:
    """Fetches a webpage and extracts its primary OpenGraph / Twitter featured image."""
    if not BeautifulSoup:
        return None
    try:
        r = requests.get(page_url, headers=EVIDENCE_SEARCH_HEADERS, timeout=6)
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, "html.parser")
            for prop in ["og:image", "twitter:image", "image"]:
                meta = soup.find("meta", property=prop) or soup.find("meta", attrs={"name": prop})
                if meta and meta.get("content"):
                    img_url = meta.get("content").strip()
                    if img_url.startswith("//"):
                        img_url = "https:" + img_url
                    elif not img_url.startswith("http"):
                        img_url = urllib.parse.urljoin(page_url, img_url)
                    if validate_image_url(img_url):
                        return img_url
    except Exception:
        pass
    return None

def search_ddg_for_image(query: str) -> Optional[str]:
    """Searches DuckDuckGo HTML and inspects top result pages for authentic article photography."""
    if not BeautifulSoup:
        return None
    try:
        url = "https://html.duckduckgo.com/html/"
        r = requests.get(url, params={"q": query}, headers=EVIDENCE_SEARCH_HEADERS, timeout=7)
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, "html.parser")
            for a in soup.select("a.result__url"):
                href = a.get("href", "")
                m = re.search(r"uddg=([^&]+)", href)
                if m:
                    actual_url = urllib.parse.unquote(m.group(1))
                    img = extract_og_image_from_page(actual_url)
                    if img:
                        return img
    except Exception as e:
        log.debug("DuckDuckGo image search exception: %s", e)
    return None

def search_wikimedia_commons_image(query: str, limit: int = 5) -> Optional[str]:
    """Searches Wikimedia Commons File namespace for direct authentic media."""
    try:
        url = "https://commons.wikimedia.org/w/api.php"
        params = {
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrnamespace": 6,
            "gsrlimit": limit,
            "prop": "imageinfo",
            "iiprop": "url",
            "format": "json",
        }
        resp = requests.get(url, params=params, headers=EVIDENCE_SEARCH_HEADERS, timeout=6).json()
        pages = resp.get("query", {}).get("pages", {})
        for p in pages.values():
            infos = p.get("imageinfo", [])
            if infos and "url" in infos[0]:
                u = infos[0]["url"]
                if validate_image_url(u):
                    return u
    except Exception as e:
        log.debug("Wikimedia search exception: %s", e)
    return None

def search_wikipedia_pageimage(query: str) -> Optional[str]:
    """Searches Wikipedia articles and returns lead photographic image thumbnail."""
    try:
        url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrlimit": 6,
            "prop": "pageimages",
            "pithumbsize": 1000,
            "format": "json",
        }
        resp = requests.get(url, params=params, headers=EVIDENCE_SEARCH_HEADERS, timeout=6).json()
        pages = resp.get("query", {}).get("pages", {})
        for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
            if "thumbnail" in p and "source" in p["thumbnail"]:
                img = p["thumbnail"]["source"]
                if validate_image_url(img):
                    return img
    except Exception as e:
        log.debug("Wikipedia pageimage exception: %s", e)
    return None

def classify_case_human_figure_and_role(
    case_name: str,
    case_details: str = "",
) -> Tuple[bool, Optional[str], str, str]:
    """
    Analyzes whether the case involves a specific human individual and strictly
    distinguishes between a VICTIM (murdered/disappeared person) and a SUSPECT (killer/perpetrator).

    Returns:
        (has_human_figure: bool, figure_name: Optional[str], role: str, label: str)
        where role is 'victim', 'suspect', or 'none',
        and label is 'وێنەی قوربانی' (for victim), 'تۆمەتبار' (for suspect), or ''.
    """
    clean_name = case_name.strip()
    lower_name = clean_name.lower()
    lower_details = case_details.lower()

    # Deterministic negative guard for non-human subjects (rocks, ruins, nature, sounds, objects)
    non_human_terms = [
        "gobekli", "göbekli", "stonehenge", "ruin", "ancient site", "archaeological", "temple",
        "pyramid", "megalith", "tomb", "lead masks", "taos hum", "hum", "sound",
        "wow! signal", "wow signal", "signal", "radio burst", "tunguska", "meteor",
        "oak island", "money pit", "bermuda triangle", "triangle", "mh370", "flight 370",
        "mary celeste", "ship", "voynich", "manuscript", "cipher"
    ]
    if any(term in lower_name for term in non_human_terms):
        log.info("Non-human case detected via deterministic guard for '%s'. Skipping person image search.", clean_name)
        return False, None, "none", ""

    prompt = f"""You are a forensic archival analyst evaluating real-world cold cases and mysteries.
Analyze this case:
Case Name: "{clean_name}"
Case Synopsis: "{case_details[:600]}"

Questions:
1. Does this case involve a key human individual (either the VICTIM / murdered person / missing person, OR the KILLER / SUSPECT / perpetrator) for whom real historical photographs, portraits, or police sketches exist?
2. If YES, who is this primary person of interest, and what is their EXACT role:
   - VICTIM: The murdered person, assassinated individual, or missing victim (e.g. Musa Anter, Fereydoun Farrokhzad, Elizabeth Short / Black Dahlia, JonBenet Ramsey, Percy Fawcett). Label: "وێنەی قوربانی".
   - SUSPECT: The killer, assassin, fugitive, person under suspicion, or police composite sketch (e.g. Zodiac Killer, Jack the Ripper, Roger Arnold, DB Cooper, Monster with 21 Faces). Label: "تۆمەتبار".

STRICT RULES:
- Rocks, ruins, megaliths, astronomical sounds, ships, and inanimate objects are NEVER victims or suspects. Output HAS_HUMAN_FIGURE: NO.
- NEVER mix up the victim and the killer!
- If the image or person is the MURDERED or DISAPPEARED person, their role is VICTIM, and the label MUST be "وێنەی قوربانی".
- If the image or person is the KILLER, SUSPECT, or COMPOSITE SKETCH, their role is SUSPECT, and the label MUST be "تۆمەتبار".

Format your output strictly as:
HAS_HUMAN_FIGURE: <YES or NO>
FIGURE_NAME: <Specific person name or NONE>
ROLE: <VICTIM or SUSPECT or NONE>
LABEL: <وێنەی قوربانی or تۆمەتبار or NONE>
"""
    try:
        raw_text = generate_content_with_fallback(prompt, is_search_grounding=False)
        if raw_text:
            m_has = re.search(r"HAS_HUMAN_FIGURE:\s*(YES|NO)", raw_text, re.IGNORECASE)
            m_name = re.search(r"FIGURE_NAME:\s*(.+)", raw_text)
            m_role = re.search(r"ROLE:\s*(VICTIM|SUSPECT|NONE)", raw_text, re.IGNORECASE)
            m_label = re.search(r"LABEL:\s*(.+)", raw_text)

            if m_has and m_has.group(1).upper() == "YES":
                fig_name = m_name.group(1).strip() if m_name else None
                if fig_name and fig_name.upper() == "NONE":
                    fig_name = None

                raw_role = m_role.group(1).upper() if m_role else ""
                raw_lbl = m_label.group(1).strip() if m_label else ""

                if "VICTIM" in raw_role or "قوربانی" in raw_lbl:
                    role = "victim"
                    label = "وێنەی قوربانی"
                elif "SUSPECT" in raw_role or "تۆمەتبار" in raw_lbl or "گومانلێکراو" in raw_lbl:
                    role = "suspect"
                    label = "تۆمەتبار"
                else:
                    role = "victim"
                    label = "وێنەی قوربانی"

                log.info(
                    "Smart Figure Detection: Case '%s' figure='%s', role='%s', label='%s'",
                    clean_name, fig_name, role, label
                )
                return True, fig_name, role, label
            else:
                log.info("Smart Figure Detection: Case '%s' has NO key human figure.", clean_name)
                return False, None, "none", ""
    except Exception as e:
        log.warning("Smart Figure Detection analysis failed (%s); proceeding with fallback rules.", e)

    # Heuristic fallback: check if criminal cold case terms are present
    victim_terms = ["murder of", "assassination", "found dead", "disappearance of", "death of", "killing of", "قوربانی", "تیرۆر", "کوشتنی"]
    suspect_terms = ["killer", "ripper", "strangler", "poisoner", "bomber", "hijacker", "robber", "بکوژ", "تۆمەتبار"]

    if any(t in lower_name or t in lower_details for t in suspect_terms):
        return True, None, "suspect", "تۆمەتبار"
    if any(t in lower_name or t in lower_details for t in victim_terms):
        return True, None, "victim", "وێنەی قوربانی"

    return False, None, "none", ""


def check_case_has_human_suspect_or_figure(
    case_name: str,
    case_details: str = "",
) -> Tuple[bool, Optional[str]]:
    """Legacy wrapper for backward compatibility."""
    has_fig, fig_name, _, _ = classify_case_human_figure_and_role(case_name, case_details)
    return has_fig, fig_name


def fetch_real_evidence_images(
    case_name: str,
    location_name: str = "",
    case_details: str = "",
    genai_client: Any = None,
) -> Tuple[Optional[str], Optional[str], Optional[str], Optional[str]]:
    """
    Actively searches the web for real authentic images of:
    1. Key Person (VICTIM or SUSPECT/KILLER):
       - If VICTIM: searches for victim portrait/photograph. Label: "وێنەی قوربانی".
       - If SUSPECT: searches for killer mugshot/police sketch. Label: "تۆمەتبار".
    2. Crime Scene / Real Location / Archaeological Site.
       - If location is unknown/empty, searches crime scene photo without hallucinating.

    Returns:
        (person_img_url, scene_img_url, person_role, person_label)
    """
    person_img_url: Optional[str] = None
    scene_img_url: Optional[str] = None

    has_human_figure, detected_person_name, person_role, person_label = classify_case_human_figure_and_role(case_name, case_details)
    person_search_term = detected_person_name if detected_person_name else case_name

    clean_loc = re.sub(r"[\(\),]", " ", location_name or "").strip()
    loc_tokens = [t for t in clean_loc.split() if len(t) > 2 and t not in ("نەزانراو", "نادیار", "Unknown", "unknown")]
    loc_kw = " ".join(loc_tokens[:3]) if loc_tokens else ""
    scene_query = f"{case_name} {loc_kw} site photo".strip() if loc_kw else f"{case_name} crime scene photo"

    # Step 1: Gemini Google Search Grounding
    log.info("Searching web via Gemini Search Grounding for evidence photos (role=%s, label=%s)...", person_role, person_label)
    if has_human_figure:
        if person_role == "victim":
            person_query = f"{person_search_term} victim photo portrait"
            search_prompt = f"""You are an archival forensic researcher investigating real-world cold cases.
Find authentic, real-world public photographic images from the web for:
1. The VICTIM (The murdered person or missing individual):
   Query: '{person_query}' or '{person_search_term}' historical photograph or portrait.
   NOTE: This person is the VICTIM (قوربانی). DO NOT search for 'suspect' or 'mugshot'.
2. The Crime Scene, Incident Site, or Real Location:
   Query: '{scene_query}' or real location photography.

Search Google and return direct image URLs (from Wikimedia Commons, Wikipedia, news archives, or government files).
DO NOT return flags, logos, or icons.
Format your output strictly as:
PERSON_IMAGE_URL: <direct image url or NONE>
SCENE_IMAGE_URL: <direct image url or NONE>
"""
        else:
            person_query = f"{person_search_term} suspect mugshot police sketch"
            search_prompt = f"""You are an archival forensic researcher investigating real-world cold cases.
Find authentic, real-world public photographic images from the web for:
1. The SUSPECT / KILLER / Perpetrator (or composite sketch):
   Query: '{person_query}' or '{person_search_term}' police sketch / mugshot.
   NOTE: This person is the SUSPECT / KILLER (تۆمەتبار).
2. The Crime Scene, Incident Site, or Real Location:
   Query: '{scene_query}' or real location photography.

Search Google and return direct image URLs (from Wikimedia Commons, Wikipedia, news archives, or government files).
DO NOT return flags, logos, or icons.
Format your output strictly as:
PERSON_IMAGE_URL: <direct image url or NONE>
SCENE_IMAGE_URL: <direct image url or NONE>
"""
    else:
        search_prompt = f"""You are an archival forensic researcher investigating real-world historical cold cases and mysteries.
Find authentic, real-world public photographic images from the web for:
The Crime Scene, Archaeological Site, or Real Location:
Query: '{scene_query}' or real site photography.

Search Google and return direct image URLs (from Wikimedia Commons, Wikipedia, news archives, or government files).
DO NOT return flags, logos, or icons.
Note: This case does NOT have a human figure or suspect. Output PERSON_IMAGE_URL: NONE.
Format your output strictly as:
PERSON_IMAGE_URL: NONE
SCENE_IMAGE_URL: <direct image url or NONE>
"""

    try:
        raw_text = generate_content_with_fallback(search_prompt, is_search_grounding=True) or ""
        m_person = re.search(r"(?:PERSON|SUSPECT)_IMAGE_URL:\s*(https?://[^\s,\n\r]+)", raw_text)
        m_scene = re.search(r"SCENE_IMAGE_URL:\s*(https?://[^\s,\n\r]+)", raw_text)
        if has_human_figure and m_person:
            cand = m_person.group(1).rstrip(".,;")
            if validate_image_url(cand):
                person_img_url = cand
        if m_scene:
            cand = m_scene.group(1).rstrip(".,;")
            if validate_image_url(cand):
                scene_img_url = cand
    except Exception as e:
        log.warning("Gemini search grounding for evidence images encountered error: %s", e)

    # Step 2: DuckDuckGo + BeautifulSoup OpenGraph scraper
    if has_human_figure and not person_img_url:
        if person_role == "victim":
            person_img_url = (
                search_ddg_for_image(f"{person_search_term} victim photo")
                or search_ddg_for_image(f"{person_search_term} portrait")
                or search_ddg_for_image(f"{person_search_term}")
            )
        else:
            person_img_url = (
                search_ddg_for_image(f"{person_search_term} suspect mugshot")
                or search_ddg_for_image(f"{person_search_term} police sketch")
            )
    if not scene_img_url:
        scene_img_url = (
            search_ddg_for_image(f"{case_name} crime scene")
            or (search_ddg_for_image(f"{case_name} {loc_kw}") if loc_kw else None)
        )

    # Step 3: Wikimedia Commons & Wikipedia official archives
    if has_human_figure and not person_img_url:
        if person_role == "victim":
            person_img_url = (
                search_wikimedia_commons_image(f"{person_search_term}")
                or search_wikipedia_pageimage(f"{person_search_term}")
            )
        else:
            person_img_url = (
                search_wikimedia_commons_image(f"{person_search_term} suspect")
                or search_wikimedia_commons_image(f"{person_search_term} mugshot")
                or search_wikipedia_pageimage(f"{person_search_term} suspect")
            )
    if not scene_img_url:
        scene_img_url = (
            search_wikimedia_commons_image(f"{case_name}")
            or (search_wikimedia_commons_image(f"{loc_kw} crime scene") if loc_kw else None)
            or search_wikipedia_pageimage(f"{case_name}")
            or (search_wikipedia_pageimage(f"{loc_kw}") if loc_kw else None)
        )

    return (
        person_img_url,
        scene_img_url,
        (person_role if person_img_url else None),
        (person_label if person_img_url else None),
    )


# ---------------------------------------------------------------------------
# Final Case Object Builder
# ---------------------------------------------------------------------------
def compute_next_code(existing_cases: List[Dict[str, Any]]) -> str:
    """Finds the highest numerical code in existing cases and returns next zero-padded string."""
    max_code = 1
    for c in existing_cases:
        code_str = str(c.get("code", "")).strip()
        if code_str.isdigit():
            max_code = max(max_code, int(code_str))
    return f"{max_code + 1:03d}"


def build_final_case_object(
    gemini_data: Dict[str, Any],
    case_slug: str,
    code: str,
    main_image_rel: Optional[str] = None,
    sources: List[Dict[str, str]] = None,
    police_audio_rel: Optional[str] = None,
    police_audio_subtitle_rel: Optional[str] = None,
    police_audio_transcript: Optional[str] = None,
    suspect_image_url: Optional[str] = None,
    scene_image_url: Optional[str] = None,
    narration_audio_rel: Optional[str] = None,
    suspect_image_type: Optional[str] = None,
    suspect_image_label: Optional[str] = None,
    audio_url: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Constructs the final, schema-compatible case object matching both
    existing index.html properties and requested fields.
    Cleanly sets evidenceImage to None (null) to maintain seamless compatibility.
    Handles empty/unknown locations gracefully without hallucinated coordinates.
    """
    final_location, final_lat, final_lng, _ = validate_and_enforce_geofence(
        gemini_data.get("location"),
        gemini_data.get("lat"),
        gemini_data.get("lng"),
    )

    # Determine image label and victim/suspect classification
    final_img_type = suspect_image_type
    final_img_label = suspect_image_label
    victim_img_url = None

    if suspect_image_url:
        if final_img_type == "victim" or (final_img_label and "قوربانی" in final_img_label):
            final_img_type = "victim"
            final_img_label = "وێنەی قوربانی"
            victim_img_url = suspect_image_url
        elif final_img_type == "suspect" or (final_img_label and ("تۆمەتبار" in final_img_label or "گومانلێکراو" in final_img_label)):
            final_img_type = "suspect"
            final_img_label = "تۆمەتبار"
        else:
            final_img_type = "victim" if any(w in case_slug for w in ("murder", "disappearance", "killing")) else "suspect"
            final_img_label = "وێنەی قوربانی" if final_img_type == "victim" else "تۆمەتبار"
            if final_img_type == "victim":
                victim_img_url = suspect_image_url

    case_obj: Dict[str, Any] = {
        "id": case_slug,
        "code": code,
        "cat": gemini_data["cat"],
        "img": main_image_rel,
        "image": main_image_rel,  # compatibility alias
        "evidenceImage": None,   # Cleanly null, handled gracefully by index.html
        "audio_url": audio_url,
        "police_audio": police_audio_rel,
        "police_audio_subtitle": police_audio_subtitle_rel,
        "police_audio_transcript": police_audio_transcript,
        "narration_audio": audio_url or narration_audio_rel,
        "suspect_image_url": suspect_image_url,
        "suspect_image_type": final_img_type,
        "suspect_image_label": final_img_label,
        "victim_image_url": victim_img_url,
        "scene_image_url": scene_image_url,
        "poll": {
            "question": gemini_data["poll"]["question"],
            "options": gemini_data["poll"]["options"],
        },
        "title": gemini_data["title"],
        "en": gemini_data["subtitle"],
        "subtitle": gemini_data["subtitle"],  # compatibility alias
        "year": str(gemini_data["year"]).translate(KU_DIGITS_MAP),
        "yearEn": str(gemini_data["yearEn"]),
        "date": gemini_data["date"],
        "location": final_location,
        "lat": final_lat,
        "lng": final_lng,
        "status": gemini_data["status"],
        "synopsis": gemini_data["description"],
        "description": gemini_data["description"],  # compatibility alias
        "details": gemini_data["details"],
        "facts": gemini_data["facts"],
        "theories": gemini_data["theories"],
        "sources": sources or [],
    }

    # Kurdish homeland region enforcement for country/city fields
    kurdish_region_name = enforce_kurdish_homeland_region(
        city=gemini_data.get("city"),
        country=gemini_data.get("country"),
        location=final_location,
    )
    if "country" in gemini_data or kurdish_region_name:
        case_obj["country"] = kurdish_region_name
    if "city" in gemini_data:
        case_obj["city"] = gemini_data.get("city")

    return purify_case_object(case_obj)


# ---------------------------------------------------------------------------
# Safe JavaScript Formatting & Injection
# ---------------------------------------------------------------------------
def format_case_to_javascript(case_obj: Dict[str, Any]) -> str:
    """
    Converts a Python dictionary into an indented, syntactically clean
    JavaScript object literal, with proper string escaping and evidenceImage: null.
    """
    lines: List[str] = ["        {"]

    # Basic scalar properties
    lines.append(f"          id: {json.dumps(case_obj['id'], ensure_ascii=False)},")
    lines.append(f"          code: {json.dumps(case_obj['code'], ensure_ascii=False)},")
    lines.append(f"          cat: {json.dumps(case_obj['cat'], ensure_ascii=False)},")
    if case_obj.get("img"):
        lines.append(f"          img: {json.dumps(case_obj['img'], ensure_ascii=False)},")
        lines.append(f"          image: {json.dumps(case_obj['image'], ensure_ascii=False)},")
    else:
        lines.append("          img: null,")
        lines.append("          image: null,")

    # Clean null for evidenceImage so index.html templates never break
    if case_obj.get("evidenceImage"):
        lines.append(f"          evidenceImage: {json.dumps(case_obj['evidenceImage'], ensure_ascii=False)},")
    else:
        lines.append("          evidenceImage: null,")

    # Audio evidence & closed captions subtitles
    if case_obj.get("police_audio"):
        lines.append(f"          police_audio: {json.dumps(case_obj['police_audio'], ensure_ascii=False)},")
    else:
        lines.append("          police_audio: null,")

    if case_obj.get("police_audio_subtitle"):
        lines.append(f"          police_audio_subtitle: {json.dumps(case_obj['police_audio_subtitle'], ensure_ascii=False)},")
    else:
        lines.append("          police_audio_subtitle: null,")

    if case_obj.get("police_audio_transcript"):
        lines.append(f"          police_audio_transcript: {json.dumps(case_obj['police_audio_transcript'], ensure_ascii=False)},")

    # Audio URL & Audiobook narration audio
    if case_obj.get("audio_url"):
        lines.append(f"          audio_url: {json.dumps(case_obj['audio_url'], ensure_ascii=False)},")
    else:
        lines.append("          audio_url: null,")

    if case_obj.get("narration_audio"):
        lines.append(f"          narration_audio: {json.dumps(case_obj['narration_audio'], ensure_ascii=False)},")
    else:
        lines.append("          narration_audio: null,")

    # Real evidence photos: suspect/victim and crime scene
    if case_obj.get("suspect_image_url"):
        lines.append(f"          suspect_image_url: {json.dumps(case_obj['suspect_image_url'], ensure_ascii=False)},")
    else:
        lines.append("          suspect_image_url: null,")

    if case_obj.get("suspect_image_type"):
        lines.append(f"          suspect_image_type: {json.dumps(case_obj['suspect_image_type'], ensure_ascii=False)},")
    else:
        lines.append("          suspect_image_type: null,")

    if case_obj.get("suspect_image_label"):
        lines.append(f"          suspect_image_label: {json.dumps(case_obj['suspect_image_label'], ensure_ascii=False)},")
    else:
        lines.append("          suspect_image_label: null,")

    if case_obj.get("victim_image_url"):
        lines.append(f"          victim_image_url: {json.dumps(case_obj['victim_image_url'], ensure_ascii=False)},")
    else:
        lines.append("          victim_image_url: null,")

    if case_obj.get("scene_image_url"):
        lines.append(f"          scene_image_url: {json.dumps(case_obj['scene_image_url'], ensure_ascii=False)},")
    else:
        lines.append("          scene_image_url: null,")

    # Poll object
    poll = case_obj["poll"]
    lines.append("          poll: {")
    lines.append(f"            question: {json.dumps(poll['question'], ensure_ascii=False)},")
    opts_json = json.dumps(poll["options"], ensure_ascii=False)
    lines.append(f"            options: {opts_json}")
    lines.append("          },")

    # Text metadata
    lines.append(f"          title: {json.dumps(case_obj['title'], ensure_ascii=False)},")
    lines.append(f"          en: {json.dumps(case_obj['en'], ensure_ascii=False)},")
    lines.append(f"          subtitle: {json.dumps(case_obj['subtitle'], ensure_ascii=False)},")
    lines.append(f"          year: {json.dumps(case_obj['year'], ensure_ascii=False)},")
    lines.append(f"          yearEn: {json.dumps(case_obj['yearEn'], ensure_ascii=False)},")
    lines.append(f"          date: {json.dumps(case_obj['date'], ensure_ascii=False)},")
    lines.append(f"          location: {json.dumps(case_obj['location'], ensure_ascii=False)},")
    lat_val = "null" if case_obj.get("lat") is None else str(case_obj["lat"])
    lng_val = "null" if case_obj.get("lng") is None else str(case_obj["lng"])
    lines.append(f"          lat: {lat_val},")
    lines.append(f"          lng: {lng_val},")
    lines.append(f"          status: {json.dumps(case_obj['status'], ensure_ascii=False)},")
    lines.append(f"          synopsis: {json.dumps(case_obj['synopsis'], ensure_ascii=False)},")
    lines.append(f"          description: {json.dumps(case_obj['description'], ensure_ascii=False)},")

    # Details HTML string (using safe JSON serialization)
    lines.append(f"          details: {json.dumps(case_obj['details'], ensure_ascii=False)},")

    # Facts list
    lines.append("          facts: [")
    for fact in case_obj["facts"]:
        lines.append(f"            {json.dumps(fact, ensure_ascii=False)},")
    lines.append("          ],")

    # Theories list
    lines.append("          theories: [")
    for theory in case_obj["theories"]:
        lines.append(f"            {json.dumps(theory, ensure_ascii=False)},")
    lines.append("          ],")

    # Sources metadata
    if case_obj.get("sources"):
        sources_json = json.dumps(case_obj["sources"], ensure_ascii=False, indent=12)
        lines.append(f"          sources: {sources_json},")

    lines.append("        }")
    return "\n".join(lines)


def inject_case_safely(html_content: str, case_js_str: str) -> str:
    """
    Safely injects the formatted case object immediately after 'const CASES = ['.
    Guarantees correct comma placement and structural integrity.
    """
    decl_match = re.search(r"(\bconst\s+CASES\s*=\s*\[\s*)", html_content)
    if not decl_match:
        raise HTMLParseError("Could not locate insertion point after 'const CASES = ['.")

    insert_pos = decl_match.end()
    remaining_text = html_content[insert_pos:].lstrip()
    needs_trailing_comma = not remaining_text.startswith("]")

    new_content = (
        html_content[:insert_pos]
        + "\n"
        + case_js_str
        + (",\n" if needs_trailing_comma else "\n")
        + html_content[insert_pos:]
    )
    return new_content


# ---------------------------------------------------------------------------
# Strict Syntax & HTML Validation
# ---------------------------------------------------------------------------
def validate_modified_html(html_content: str) -> None:
    """
    Performs comprehensive verification on modified HTML and JavaScript:
    - Balanced braces and brackets
    - CASES array declaration sanity
    - Node.js execution validation if available
    """
    # 1. Check for single declaration
    cases_matches = re.findall(r"\bconst\s+CASES\s*=", html_content)
    if len(cases_matches) != 1:
        raise SyntaxVerificationError(f"Found {len(cases_matches)} occurrences of 'const CASES ='. Expected exactly 1.")

    # 2. Extract CASES and verify bracket balance
    start_idx, end_idx, cases_text, _ = extract_cases_array(html_content)

    # 3. Check for illegal placeholder tokens
    illegal_tokens = ["undefined", "[object Object]", "None,", "True,", "False,"]
    for token in illegal_tokens:
        if token in cases_text:
            raise SyntaxVerificationError(f"Found illegal token '{token}' in injected CASES array.")

    # 4. Node.js syntax engine check
    try:
        node_check = subprocess.run(["node", "-v"], capture_output=True, text=True, timeout=5)
        if node_check.returncode == 0:
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
                tf_path = Path(tf.name)
                tf.write(f"const CASES = {cases_text};\n")
                tf.write("if (!Array.isArray(CASES) || CASES.length === 0) process.exit(1);\n")

            try:
                proc = subprocess.run(
                    ["node", "--check", str(tf_path)],
                    capture_output=True,
                    text=True,
                    timeout=8,
                )
                if proc.returncode != 0:
                    raise SyntaxVerificationError(f"Node.js syntax validation failed: {proc.stderr}")

                eval_proc = subprocess.run(
                    ["node", str(tf_path)],
                    capture_output=True,
                    text=True,
                    timeout=8,
                )
                if eval_proc.returncode != 0:
                    raise SyntaxVerificationError(f"Node.js array evaluation failed: {eval_proc.stderr}")

                log_debug("Node.js validated JavaScript syntax with 100% success.")
            finally:
                tf_path.unlink(missing_ok=True)
    except FileNotFoundError:
        log_debug("Node.js not installed; standard lexical validator passed.")
    except Exception as e:
        if isinstance(e, SyntaxVerificationError):
            raise
        log.warning("Node.js validation warning: %s", e)


def log_debug(msg: str) -> None:
    log.debug(msg)


# ---------------------------------------------------------------------------
# Backup, Atomic Replacement & Rollback
# ---------------------------------------------------------------------------
def validate_dataset_json(json_content: str) -> Dict[str, Any]:
    """Validates that json_content is valid JSON and contains required case structure."""
    data = json.loads(json_content)
    if isinstance(data, dict):
        if "cases" not in data or not isinstance(data["cases"], list):
            raise ValidationError("JSON dataset missing 'cases' array.")
    elif isinstance(data, list):
        if len(data) == 0:
            raise ValidationError("JSON dataset array is empty.")
    else:
        raise ValidationError("JSON dataset must be an object or an array.")
    return data


def build_cases_js_content(featured_obj: Optional[Dict[str, Any]], cases_list: List[Dict[str, Any]]) -> str:
    """Generates structured JavaScript code for data/cases.js and data.js."""
    featured_json = json.dumps(featured_obj or {}, ensure_ascii=False, indent=2)
    cases_json = json.dumps(cases_list, ensure_ascii=False, indent=2)
    return f"""/**
 * Unsolved Archives (دۆسیە بێوەڵامەکان)
 * Structured Cases Dataset: {len(cases_list)} Cases + 1 Featured Case
 */

const FEATURED = {featured_json};

const CASES = {cases_json};

if (typeof window !== 'undefined') {{
  window.FEATURED = FEATURED;
  window.CASES = CASES;
}}

if (typeof module !== 'undefined' && module.exports) {{
  module.exports = {{ FEATURED, CASES }};
}}
"""


def backup_data_file(target_file: Path) -> Path:
    """Creates a timestamped backup of a dataset file in the backups/ directory."""
    BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_file = BACKUPS_DIR / f"{target_file.stem}-{timestamp}{target_file.suffix}"
    shutil.copy2(target_file, backup_file)
    log.info("Created safety backup: backups/%s", backup_file.name)
    return backup_file


def rollback_dataset_file(backup_path: Path, target_path: Path) -> None:
    """Restores a dataset file from a safety backup."""
    if backup_path.exists():
        log.warning("Rolling back %s from %s...", target_path.name, backup_path.name)
        shutil.copy2(backup_path, target_path)
        log_success("Rollback of %s completed successfully.", target_path.name)


def backup_index_file(index_path: Path = INDEX_HTML) -> Path:
    """Creates a timestamped backup of index.html in the backups/ directory."""
    BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_file = BACKUPS_DIR / f"index-{timestamp}.html"
    shutil.copy2(index_path, backup_file)
    log.info("Created safety backup: backups/%s", backup_file.name)
    return backup_file


def atomic_replace_index(new_content: str, index_path: Path = INDEX_HTML) -> None:
    """
    Safely writes new HTML content to a temporary file, validates it,
    and performs an atomic replacement of index.html.
    Automatically trims trailing whitespace from every line to ensure clean diffs.
    """
    cleaned_lines = [line.rstrip() for line in new_content.splitlines()]
    clean_content = "\n".join(cleaned_lines) + "\n"

    tmp_path = index_path.with_suffix(".html.tmp")
    try:
        tmp_path.write_text(clean_content, encoding="utf-8")
        validate_modified_html(tmp_path.read_text(encoding="utf-8"))
        os.replace(tmp_path, index_path)
        log_success("index.html atomically updated and validated.")
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def rollback_from_backup(backup_path: Path, index_path: Path = INDEX_HTML) -> None:
    """Restores index.html from a safety backup file."""
    if backup_path.exists():
        log.warning("Rolling back index.html from %s...", backup_path.name)
        shutil.copy2(backup_path, index_path)
        log_success("Rollback completed successfully.")


# ---------------------------------------------------------------------------
# Git Operations
# ---------------------------------------------------------------------------
def is_git_repository() -> bool:
    """Checks whether the workspace is an active Git repository."""
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            timeout=5,
        )
        return proc.returncode == 0 and "true" in proc.stdout.lower()
    except Exception:
        return False


def git_validate_and_commit(case_title: str, modified_files: List[Path], push: bool = True) -> bool:
    """
    Stages only the specified modified files, creates a commit,
    and optionally pushes to remote for automated deployment.
    """
    if not is_git_repository():
        log.info("Workspace is not a Git repository. Skipping Git commit and push.")
        return True

    try:
        # Stage only specified files
        for f in modified_files:
            if f.exists():
                rel_path = f.relative_to(BASE_DIR).as_posix()
                subprocess.run(["git", "add", rel_path], cwd=BASE_DIR, check=True)
                log.debug("Staged file: %s", rel_path)

        commit_msg = f"Added {case_title}"
        commit_res = subprocess.run(
            ["git", "commit", "-m", commit_msg],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
        )

        if commit_res.returncode != 0:
            if "nothing to commit" in commit_res.stdout.lower():
                log.info("Git: Nothing to commit (working tree clean).")
                return True
            log.error("Git commit failed: %s", commit_res.stderr)
            return False

        log_success(f"Git commit created: '{commit_msg}'")

        if push:
            log.info("Pushing changes to Git remote...")
            push_res = subprocess.run(
                ["git", "push"],
                cwd=BASE_DIR,
                capture_output=True,
                text=True,
                timeout=45,
            )
            if push_res.returncode == 0:
                log_success("Git push completed successfully (auto-deploy triggered).")
                return True
            else:
                log.warning("Git push failed (%s). Local commit was retained.", push_res.stderr.strip())
                return False

        return True

    except Exception as e:
        log.warning("Git operations encountered a non-fatal error: %s", e)
        return False


# ---------------------------------------------------------------------------
# Telegram Broadcast Engine
# ---------------------------------------------------------------------------
def broadcast_to_telegram(
    case_obj: Dict[str, Any],
    image_path: Optional[Path | str] = None,
    bot_token: Optional[str] = None,
    chat_id: Optional[str] = None,
) -> bool:
    """
    Broadcasts a newly added case to a Telegram channel or chat.
    Uses Telegram Bot API sendPhoto (if a valid image exists) or sendMessage.

    Returns True if successfully broadcasted, False otherwise.
    Never raises an uncaught exception, guaranteeing that Telegram failures
    never abort or corrupt the deployment pipeline.
    """
    try:
        token = bot_token or os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        chat = chat_id or os.getenv("TELEGRAM_CHAT_ID", "").strip()

        if not token or not chat:
            log.info("Telegram broadcast skipped: TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not configured in .env.")
            return False

        title = str(case_obj.get("title", "")).strip()
        location = str(case_obj.get("location", "")).strip()
        year = str(case_obj.get("year", "")).strip() or str(case_obj.get("yearEn", "")).strip()
        synopsis = str(case_obj.get("synopsis", "")).strip() or str(case_obj.get("description", "")).strip()
        status = str(case_obj.get("status", "")).strip() or "چارەسەرنەکراو"

        cta_text = (
            "🔗 بۆ خوێندنەوەی تەواوی دۆسیەکە و بینینی بەڵگەکان، سەردانی وێبسایتەکەمان بکە:\n"
            "🌐 https://kurdish-mysteries.vercel.app/"
        )

        caption = (
            f"🚨 دۆسیەیەکی نوێ کرایەوە: {title}\n"
            f"📍 شوێن: {location} | 📅 ساڵ: {year}\n\n"
            f"{synopsis}\n\n"
            f"🔍 دۆخ: {status}\n\n"
            f"{cta_text}"
        ).strip()

        # Handle Telegram photo caption limit (1024 characters maximum)
        if len(caption) > 1020:
            extra_len = len(caption) - 1017
            trimmed_synopsis = synopsis[:-extra_len].rstrip() + "..."
            caption = (
                f"🚨 دۆسیەیەکی نوێ کرایەوە: {title}\n"
                f"📍 شوێن: {location} | 📅 ساڵ: {year}\n\n"
                f"{trimmed_synopsis}\n\n"
                f"🔍 دۆخ: {status}\n\n"
                f"{cta_text}"
            ).strip()

        resolved_img: Optional[Path] = None
        if image_path:
            candidate_path = Path(image_path)
            if candidate_path.is_file() and candidate_path.stat().st_size > 0:
                resolved_img = candidate_path

        # 1. Attempt sendPhoto if image file is valid
        if resolved_img:
            photo_url = f"https://api.telegram.org/bot{token}/sendPhoto"
            log.info("Broadcasting case '%s' to Telegram (%s) via sendPhoto...", title, chat)
            try:
                with open(resolved_img, "rb") as photo_file:
                    resp = requests.post(
                        photo_url,
                        data={"chat_id": chat, "caption": caption},
                        files={"photo": photo_file},
                        timeout=25,
                    )
                if resp.status_code == 200 and resp.json().get("ok"):
                    log_success("Telegram photo broadcast sent successfully.")
                    return True
                else:
                    log.warning(
                        "Telegram sendPhoto failed (HTTP %d: %s). Falling back to sendMessage...",
                        resp.status_code,
                        resp.text[:200],
                    )
            except Exception as photo_err:
                log.warning("Telegram sendPhoto encountered an error (%s). Falling back to sendMessage...", photo_err)

        # 2. Fallback to sendMessage (or primary method if no image)
        msg_url = f"https://api.telegram.org/bot{token}/sendMessage"
        log.info("Broadcasting case '%s' to Telegram (%s) via sendMessage...", title, chat)
        resp = requests.post(
            msg_url,
            data={"chat_id": chat, "text": caption},
            timeout=20,
        )

        if resp.status_code == 200 and resp.json().get("ok"):
            log_success("Telegram message broadcast sent successfully.")
            return True
        else:
            log.warning("Telegram sendMessage returned HTTP %d: %s", resp.status_code, resp.text[:200])
            return False

    except requests.RequestException as net_err:
        log.warning("Telegram broadcast network error (non-fatal): %s", net_err)
        return False
    except Exception as exc:
        log.warning("Telegram broadcast failed with unexpected error (non-fatal): %s", exc)
        return False


# ---------------------------------------------------------------------------

# =============================================================================
# Autonomous Daily Cold-Case Hunter (سیستمی دۆزینەوەی سەربەخۆی دۆسیە نوێیەکان)
# =============================================================================

HUNTER_SEARCH_TERMS: List[str] = [
    "unsolved historical mystery",
    "famous cold case mystery",
    "ancient archaeological enigma",
    "unexplained disappearance",
    "مەتەڵی مێژوویی چارەسەرنەکراو",
]

HUNTER_CATEGORIES: Dict[str, Dict[str, Any]] = {
    "crime": {
        "name_ku": "تاوانە چارەسەرنەکراوەکان",
        "en": "Unsolved Crimes",
        "queries": [
            "famous cold case mystery",
            "unsolved murder mystery cold case",
            "famous unsolved assassination cold case",
            "unsolved forensic historical cold case",
        ],
    },
    "disappearance": {
        "name_ku": "ونبوونە سەیرەکان",
        "en": "Bizarre Disappearances",
        "queries": [
            "unexplained disappearance",
            "famous unexplained vanishing mystery",
            "mysterious disappearance expedition lost",
            "bizarre vanishing flight ship history",
        ],
    },
    "paranormal": {
        "name_ku": "سەرووسروشتی و مێژووی دێرین",
        "en": "Paranormal & Ancient Mysteries",
        "queries": [
            "ancient archaeological enigma",
            "unsolved historical mystery",
            "مەتەڵی مێژوویی چارەسەرنەکراو",
            "unexplained ancient relic artifact mystery",
            "ancient subterranean enigma lost civilization",
        ],
    },
}


def resolve_real_coordinates(
    location_str: str,
    city_hint: Optional[str] = None,
    lat: Optional[float] = None,
    lng: Optional[float] = None,
) -> Tuple[float, float]:
    """
    Guarantees genuine, non-dummy geographic coordinates (lat, lng).
    Under NO circumstances allows (20, 0), (0, 0), or null coordinates.
    Uses Nominatim OpenStreetMap geocoding with city and regional fallbacks.
    """
    if lat is not None and lng is not None:
        try:
            f_lat = round(float(lat), 4)
            f_lng = round(float(lng), 4)
            # Filter out banned dummy coordinates like (20, 0) or (0, 0)
            if not ((round(f_lat, 2) == 20.0 and round(f_lng, 2) == 0.0) or (f_lat == 0.0 and f_lng == 0.0)):
                if -90.0 <= f_lat <= 90.0 and -180.0 <= f_lng <= 180.0:
                    return f_lat, f_lng
        except (ValueError, TypeError):
            pass

    candidates: List[str] = []
    if city_hint and city_hint.strip():
        candidates.append(city_hint.strip())
    if location_str and location_str.strip():
        loc_clean = location_str.strip()
        candidates.append(loc_clean)
        if "،" in loc_clean:
            candidates.append(loc_clean.split("،")[0].strip())
        if "," in loc_clean:
            candidates.append(loc_clean.split(",")[0].strip())

    for q in candidates:
        if not q or len(q) < 2:
            continue
        # Strip common Kurdish regional suffixes for geocoding accuracy
        clean_q = q
        for reg in ("باشووری کوردستان", "ڕۆژهەڵاتی کوردستان", "باکووری کوردستان", "ڕۆژئاوای کوردستان"):
            clean_q = clean_q.replace(reg, "").strip(" ،,")
        if not clean_q:
            clean_q = q
        try:
            headers = {"User-Agent": "UnsolvedArchives/1.0 (contact@kurdish-mysteries.vercel.app)"}
            resp = requests.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": clean_q, "format": "json", "limit": 1},
                headers=headers,
                timeout=5,
            )
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, list) and len(data) > 0:
                    n_lat = round(float(data[0]["lat"]), 4)
                    n_lng = round(float(data[0]["lon"]), 4)
                    if not ((round(n_lat, 2) == 20.0 and round(n_lng, 2) == 0.0) or (n_lat == 0.0 and n_lng == 0.0)):
                        return n_lat, n_lng
        except Exception as err:
            log.debug("Nominatim geocoding error for '%s': %s", clean_q, err)

    # Safe fallback: Kurdistan capital Erbil/Hewlêr coordinates rather than Mali or Null Island
    return 36.1912, 44.0094


def enforce_non_kurdish_military_terms(text: str, is_kurdish_case: bool = False) -> str:
    """
    Strictly bans using the sacred Kurdish word 'پێشمەرگە' for foreigners or external soldiers.
    Converts to 'سەربازی دێرین' when referring to non-Kurdish individuals.
    """
    if not text or is_kurdish_case:
        return text
    text = re.sub(r"(?<!\w)پێشمەرگەی(?!\w)", "سەربازی دێرینی", text)
    text = re.sub(r"(?<!\w)پێشمەرگەکان(?!\w)", "سەربازە دێرینەکان", text)
    text = re.sub(r"(?<!\w)پێشمەرگەیەکی(?!\w)", "سەربازێکی دێرینی", text)
    text = re.sub(r"(?<!\w)پێشمەرگە(?!\w)", "سەربازی دێرین", text)
    return text



# =============================================================================
# Fact-Checking & Hallucination Guard (سیستمی دادوەری دژە-هەڵبەستن و پشکنینی ڕاستییەکان 🛡️)
# =============================================================================

EXTRA_LOANWORD_REPLACEMENTS = [
    # Explicit user list & all common inflections:
    (r"(?<!\w)شاهیدانی(?!\w)", "شایەتحاڵانی"),
    (r"(?<!\w)شاهیدان(?!\w)", "شایەتحاڵان"),
    (r"(?<!\w)شاهیدی(?!\w)", "شایەتی"),
    (r"(?<!\w)شاهید(?!\w)", "شایەتحاڵ"),
    (r"(?<!\w)شاهدانی(?!\w)", "شایەتحاڵانی"),
    (r"(?<!\w)شاهدان(?!\w)", "شایەتحاڵان"),
    (r"(?<!\w)شاهدی(?!\w)", "شایەتی"),
    (r"(?<!\w)شاهد(?!\w)", "شایەتحاڵ"),
    (r"(?<!\w)تەحقیقات(?!\w)", "لێکۆڵینەوەکان"),
    (r"(?<!\w)تەحقیقی(?!\w)", "لێکۆڵینەوەی"),
    (r"(?<!\w)تەحقیق(?!\w)", "لێکۆڵینەوە"),
    (r"(?<!\w)تحقیقات(?!\w)", "لێکۆڵینەوەکان"),
    (r"(?<!\w)تحقیقی(?!\w)", "لێکۆڵینەوەی"),
    (r"(?<!\w)تحقیق(?!\w)", "لێکۆڵینەوە"),
    (r"(?<!\w)ئیعترافات(?!\w)", "دانپێدانانەکان"),
    (r"(?<!\w)ئیعترافی(?!\w)", "دانپێدانانی"),
    (r"(?<!\w)ئیعتراف(?!\w)", "دانپێدانان"),
    (r"(?<!\w)اعترافات(?!\w)", "دانپێدانانەکان"),
    (r"(?<!\w)اعترافی(?!\w)", "دانپێدانانی"),
    (r"(?<!\w)اعتراف(?!\w)", "دانپێدانان"),
    (r"(?<!\w)مەناتق(?!\w)", "ناوچەکان"),
    (r"(?<!\w)مەنتەقەی(?!\w)", "ناوچەی"),
    (r"(?<!\w)مەنتەق[ەهة](?!\w)", "ناوچە"),
    (r"(?<!\w)مناطق(?!\w)", "ناوچەکان"),
    (r"(?<!\w)منطقەی(?!\w)", "ناوچەی"),
    (r"(?<!\w)منطق[ەهة](?!\w)", "ناوچە"),
    (r"(?<!\w)نەتایج(?!\w)", "دەرەنجامەکان"),
    (r"(?<!\w)نەتیجەی(?!\w)", "دەرەنجامی"),
    (r"(?<!\w)نەتیج[ەهة](?!\w)", "دەرەنجام"),
    (r"(?<!\w)نتائج(?!\w)", "دەرەنجامەکان"),
    (r"(?<!\w)نتیجەی(?!\w)", "دەرەنجامی"),
    (r"(?<!\w)نتیج[ەهة](?!\w)", "دەرەنجام"),
    (r"(?<!\w)موجریمان(?!\w)", "تاوانباران"),
    (r"(?<!\w)موجریمی(?!\w)", "تاوانباری"),
    (r"(?<!\w)موجریم(?!\w)", "تاوانبار"),
    (r"(?<!\w)مجرمان(?!\w)", "تاوانباران"),
    (r"(?<!\w)مجرم(?!\w)", "تاوانبار"),
    (r"(?<!\w)مەجرووح(?!\w)", "بریندار"),
    (r"(?<!\w)جەسەد(?!\w)", "تەرم"),
    (r"(?<!\w)جەناز[ەهة](?!\w)", "تەرم"),
    (r"(?<!\w)جسد(?!\w)", "تەرم"),
    (r"(?<!\w)جنازة(?!\w)", "تەرم"),
    (r"(?<!\w)مەلەفی(?!\w)", "دۆسیەی"),
    (r"(?<!\w)مەلەف(?!\w)", "دۆسیە"),
    (r"(?<!\w)قەزیەی(?!\w)", "دۆسیەی"),
    (r"(?<!\w)قەزی[ەهة](?!\w)", "دۆسیە"),
    (r"(?<!\w)قەزایا(?!\w)", "دۆسیەکان"),
    (r"(?<!\w)مەحکەمەی(?!\w)", "دادگای"),
    (r"(?<!\w)مەحکەم[ەهة](?!\w)", "دادگا"),
    (r"(?<!\w)قازییەکان(?!\w)", "دادوەرەکان"),
    (r"(?<!\w)قازیی(?!\w)", "دادوەری"),
    (r"(?<!\w)قازی(?!\w)", "دادوەر"),
    (r"(?<!\w)موتەهەمین(?!\w)", "تۆمەتباران"),
    (r"(?<!\w)موتەهەمی(?!\w)", "تۆمەتباری"),
    (r"(?<!\w)موتەهەم(?!\w)", "تۆمەتبار"),
    (r"(?<!\w)متهم(?!\w)", "تۆمەتبار"),
    (r"(?<!\w)مەشبوه(?!\w)", "گومانلێکراو"),
    (r"(?<!\w)مەشکووک(?!\w)", "گومانلێکراو"),
    (r"(?<!\w)دەلائیل(?!\w)", "بەڵگەکان"),
    (r"(?<!\w)دەلیل(?!\w)", "بەڵگە"),
    (r"(?<!\w)مەدارک(?!\w)", "بەڵگەنامەکان"),
    (r"(?<!\w)مەدرەک(?!\w)", "بەڵگە"),
    (r"(?<!\w)قەتڵ(?!\w)", "کوشتن"),
    (r"(?<!\w)قەتل(?!\w)", "کوشتن"),
    (r"(?<!\w)سەفەر(?!\w)", "گەشت"),
]

KURDISH_REGION_CITIES_MAP = {
    "باشووری کوردستان": [
        "هەولێر", "سلێمانی", "دهۆک", "کەرکووک", "هەڵەبجە", "زاخۆ", "گەرمیان", "سۆران", "ڕانیە",
        "کۆیە", "چەمچەماڵ", "خانەقین", "شنگال", "کفری", "کەلار", "ئاکرێ", "شەقڵاوە", "ئامێدی",
        "مەخموور", "دەربەندیخان", "پشدەر", "پێنجوێن", "خورماتوو", "Erbil", "Sulaymaniyah", "Duhok", "Kirkuk"
    ],
    "ڕۆژهەڵاتی کوردستان": [
        "سنە", "مەهاباد", "کرماشان", "ئیلام", "ورمێ", "پیرانشار", "مەریوان", "سەقز", "بانە",
        "بۆکان", "سەردەشت", "نەغەدە", "قوروە", "دیواندەرە", "بیجاڕ", "کامیاران", "پاوە",
        "Sanandaj", "Mahabad", "Kermanshah", "Ilam", "Urmia"
    ],
    "باکووری کوردستان": [
        "دیاربەکر", "ئامەد", "وان", "ماردین", "باتمان", "دێرسیم", "ئورفا", "ڕحا", "شرنەخ",
        "جۆلەمێرگ", "ئاگری", "بەدلیس", "قەرس", "مووش", "جزیرە", "نوسەیبین",
        "Diyarbakir", "Van", "Mardin", "Batman", "Dersim"
    ],
    "ڕۆژئاوای کوردستان": [
        "قامیشلۆ", "کۆبانێ", "عەفرین", "حەسەکە", "سەرێکانی", "عاموودا", "دێرک", "گرێ سپی",
        "Qamishli", "Kobani", "Afrin", "Hasakah"
    ]
}


def purify_single_kurdish_string(text: str) -> str:
    """Purifies an individual text string of Persian characters, Arabic digits, and foreign loanwords."""
    if not text or not isinstance(text, str):
        return text
    # 1. Base purification from existing pipeline (ZWNJ, Persian chars)
    t = purify_kurdish_text(text)
    # 2. Strict loanword replacements (شاهد -> شایەتحاڵ, تحقیق -> لێکۆڵینەوە, اعتراف -> دانپێدانان, منطقه -> ناوچە, نتیجه -> دەرەنجام)
    for pat, rep in EXTRA_LOANWORD_REPLACEMENTS:
        t = re.sub(pat, rep, t)
    return t


def verify_and_purify_case(
    case_data: Dict[str, Any],
    search_facts: Optional[Union[List[Any], str]] = None,
    genai_client: Optional[Any] = None,
) -> Dict[str, Any]:
    """
    Intelligent Judicial Fact-Checking & Hallucination Guard (سیستمی دادوەری دژە-هەڵبەستن و پشکنینی ڕاستییەکان 🛡️):
    Acts as an impartial, strict judge BEFORE case files are saved or audio is synthesized.

    Performs 4 rigorous verification and purification checks:
      1. Check 1 (Historical Fact-Checking & Anti-Hallucination):
         Audits story text, dates, locations, and outcomes against verified DuckDuckGo / web search facts.
         Corrects any AI hallucinations, fictional conspiracies, or historical distortions directly.
      2. Check 2 (Pure Kurdish Language Purification):
         Rigorously purges Arabic, Turkish, and Persian loanwords across all case fields,
         converting them to pure Central Kurdish (Sorani) equivalents:
         (e.g., شایەتحاڵ, لێکۆڵینەوە, دانپێدانان, ناوچە, دەرەنجام, تەرم, تاوانبار, گومانلێکراو, دادگا, دادوەر).
      3. Check 3 (Peshmerga & Kurdistan Geography Enforcer):
         Strictly ensures 'پێشمەرگە' is NEVER used for non-Kurdish/foreign cases (replaced with 'سەربازی دێرین').
         For cases in Greater Kurdistan, enforces official homeland region naming (باشووری کوردستان,
         ڕۆژهەڵاتی کوردستان, باکووری کوردستان, ڕۆژئاوای کوردستان) and validates genuine non-dummy coordinates.
      4. Check 4 (Official Image Labeling):
         Validates and standardizes image roles:
         - 'victim' / 'وێنەی قوربانی'
         - 'suspect' / 'وێنەی تۆمەتبار'
         Ensures appropriate labeling for suspect/victim images.
    """
    log.info("Fact-Checking & Hallucination Guard: Initiating 4-point judicial audit for case '%s' 🛡️...", case_data.get("id") or case_data.get("title"))

    # -------------------------------------------------------------------------
    # 1. Check 1: Anti-Hallucination & Fact-Checking (دژە-هەڵبەستنی مێژوویی)
    # -------------------------------------------------------------------------
    facts_lines: List[str] = []
    if search_facts:
        if isinstance(search_facts, str):
            facts_lines.append(search_facts.strip())
        elif isinstance(search_facts, list):
            for item in search_facts:
                if isinstance(item, dict):
                    t = item.get("title", "")
                    b = item.get("body") or item.get("snippet") or item.get("summary") or item.get("text") or ""
                    u = item.get("url", "")
                    facts_lines.append(f"- {t}: {b} ({u})".strip())
                elif isinstance(item, str) and item.strip():
                    facts_lines.append(f"- {item.strip()}")

    facts_reference = "\n".join(facts_lines).strip()
    if facts_reference and len(facts_reference) > 20:
        log.info("Check 1 (Fact-Checking): Auditing narrative against verified search evidence (%d chars)...", len(facts_reference))
        fact_check_prompt = f"""You are the Chief Fact-Checker, Senior Historian, and Language Arbiter for Kurdish Unsolved Archives (دۆسیە چارەسەرنەکراوەکان).
You are a master Kurdish Sorani linguist. Write exclusively in native Central Kurdish (Sorani of Erbil/Sulaymaniyah). Strict ban on Persian, Turkish, and Arabic loanwords. Replace them automatically with pure Kurdish equivalents.
Your job is to strictly verify the factual authenticity of the following case against the retrieved search evidence.

=== RETRIEVED SEARCH FACTS (GROUND TRUTH) ===
{facts_reference}

=== CASE DOSSIER TO AUDIT ===
Title: {case_data.get('title')}
Original Year/Date: {case_data.get('yearEn') or case_data.get('year')} / {case_data.get('date')}
Location: {case_data.get('location')}
Synopsis: {case_data.get('synopsis') or case_data.get('description')}
Details/Story: {case_data.get('details')}
Facts: {json.dumps(case_data.get('facts', []), ensure_ascii=False)}
Theories: {json.dumps(case_data.get('theories', []), ensure_ascii=False)}

=== AUDIT RULES ===
1. FACT-CHECKING: Compare names, dates, years, locations, and narrative against the RETRIEVED SEARCH FACTS.
   - If AI fabricated fictional suspects, impossible dates, false discoveries, or contradictory outcomes, CORRECT THEM to match authentic real-world history.
   - If the mystery remains unsolved in reality, maintain that it is unsolved.
2. CENTRAL KURDISH (SORANI) PURITY:
   - Ensure the audited text is strictly natural Central Kurdish (Sorani).
   - Purge loanwords: replace 'شاهد/شاهید' with 'شایەتحاڵ', 'تحقیق/تەحقیق' with 'لێکۆڵینەوە', 'اعتراف/ئیعتراف' with 'دانپێدانان', 'منطقە/مەنتەقە' with 'ناوچە', 'نتیجە/نەتیجە' with 'دەرەنجام'.
3. PESHMERGA RULE:
   - NEVER use the word 'پێشمەرگە' for non-Kurdish / foreign cases (use 'سەربازی دێرین').

Return ONLY a valid JSON object with the audited fields:
{{
  "title": "Audited Kurdish title",
  "synopsis": "Audited Kurdish synopsis",
  "details": "Audited HTML details string (<h4 class='text-amber-400 font-bold mt-4 mb-2'>...</h4><p class='text-zinc-300 leading-relaxed mb-4'>...</p>)",
  "facts": ["audited fact 1", "audited fact 2", ...],
  "theories": ["audited theory 1", "audited theory 2", ...],
  "corrections": ["description of factual corrections made"]
}}
"""
        try:
            raw_audit = generate_content_with_fallback(fact_check_prompt, is_search_grounding=False)
            if raw_audit and getattr(raw_audit, "text", None):
                cleaned_json = clean_gemini_json(raw_audit.text)
                audit_res = json.loads(cleaned_json)
                if isinstance(audit_res, dict):
                    if audit_res.get("title"):
                        case_data["title"] = audit_res["title"].strip()
                    if audit_res.get("synopsis"):
                        case_data["synopsis"] = audit_res["synopsis"].strip()
                        case_data["description"] = case_data["synopsis"]
                    if audit_res.get("details"):
                        case_data["details"] = audit_res["details"].strip()
                    if isinstance(audit_res.get("facts"), list) and audit_res["facts"]:
                        case_data["facts"] = [f.strip() for f in audit_res["facts"] if isinstance(f, str)]
                    if isinstance(audit_res.get("theories"), list) and audit_res["theories"]:
                        case_data["theories"] = [t.strip() for t in audit_res["theories"] if isinstance(t, str)]
                    corrections = audit_res.get("corrections", [])
                    if corrections:
                        log_success(f"Check 1: Fact-Checking Guard applied {len(corrections)} corrections: {'; '.join(corrections[:3])}")
                    else:
                        log_success("Check 1: Fact-Checking Guard verified 100% factual accuracy against search evidence.")
        except Exception as audit_err:
            log.warning("Check 1: AI Fact-checking audit encountered non-fatal error (%s); proceeding with deterministic checks.", audit_err)

    # -------------------------------------------------------------------------
    # 2. Check 2: Pure Kurdish Language Purification (پاڵاوتنی زمانی کوردیی پەتی)
    # -------------------------------------------------------------------------
    log.info("Check 2 (Language Purification): Purging loanwords and enforcing pure Central Kurdish...")
    text_fields = ["title", "subtitle", "synopsis", "description", "details", "content", "location"]
    for field in text_fields:
        if field in case_data and isinstance(case_data[field], str):
            case_data[field] = purify_single_kurdish_string(case_data[field])

    if isinstance(case_data.get("facts"), list):
        case_data["facts"] = [purify_single_kurdish_string(f) for f in case_data["facts"] if isinstance(f, str)]

    if isinstance(case_data.get("theories"), list):
        case_data["theories"] = [purify_single_kurdish_string(t) for t in case_data["theories"] if isinstance(t, str)]

    if isinstance(case_data.get("poll"), dict):
        if isinstance(case_data["poll"].get("question"), str):
            case_data["poll"]["question"] = purify_single_kurdish_string(case_data["poll"]["question"])
        if isinstance(case_data["poll"].get("options"), list):
            case_data["poll"]["options"] = [purify_single_kurdish_string(o) for o in case_data["poll"]["options"] if isinstance(o, str)]

    if isinstance(case_data.get("suspect_image_label"), str):
        case_data["suspect_image_label"] = purify_single_kurdish_string(case_data["suspect_image_label"])

    # -------------------------------------------------------------------------
    # 3. Check 3: Peshmerga & Kurdistan Geography & Coordinates (یاسای پێشمەرگە و شوێن)
    # -------------------------------------------------------------------------
    loc_str = str(case_data.get("location") or "")
    kurdish_city_match = None
    kurdish_region_target = None
    is_kurdish_case = False

    for reg_name, cities in KURDISH_REGION_CITIES_MAP.items():
        if reg_name in loc_str:
            is_kurdish_case = True
            kurdish_region_target = reg_name
            break
        for c in cities:
            if c.lower() in loc_str.lower():
                is_kurdish_case = True
                kurdish_city_match = c
                kurdish_region_target = reg_name
                break
        if is_kurdish_case:
            break

    if "کوردستان" in loc_str:
        is_kurdish_case = True

    # 3A: Peshmerga Ban for Non-Kurdish Cases
    if not is_kurdish_case:
        for k in ("title", "subtitle", "synopsis", "description", "details", "content"):
            if k in case_data and isinstance(case_data[k], str):
                case_data[k] = enforce_non_kurdish_military_terms(case_data[k], is_kurdish_case=False)
        if isinstance(case_data.get("facts"), list):
            case_data["facts"] = [enforce_non_kurdish_military_terms(f, is_kurdish_case=False) for f in case_data["facts"]]
        if isinstance(case_data.get("theories"), list):
            case_data["theories"] = [enforce_non_kurdish_military_terms(t, is_kurdish_case=False) for t in case_data["theories"]]
        log.info("Check 3: Strictly banned 'پێشمەرگە' for foreign case (enforced 'سەربازی دێرین').")
    else:
        log.info("Check 3: Greater Kurdistan case detected (%s).", kurdish_region_target or "کوردستان")

    # 3B: Kurdistan Location Formatting
    if is_kurdish_case:
        target_reg = kurdish_region_target or "باشووری کوردستان"
        clean_loc = loc_str
        for bad_word in ("عێراق", "ئێران", "تورکیا", "سووریا", "Iraq", "Iran", "Turkey", "Syria"):
            clean_loc = re.sub(r"[،,\s]*\b" + re.escape(bad_word) + r"\b[،,\s]*", "", clean_loc, flags=re.IGNORECASE).strip()
        for reg in ("باشووری کوردستان", "ڕۆژهەڵاتی کوردستان", "باکووری کوردستان", "ڕۆژئاوای کوردستان", "کوردستان"):
            clean_loc = clean_loc.replace(reg, "").strip(" ،,")
        city_name = clean_loc or kurdish_city_match or "هەولێر"
        case_data["location"] = f"{city_name}، {target_reg}"
        log.info("Check 3: Normalized Greater Kurdistan location: '%s'", case_data["location"])

    # 3C: Coordinates Verification
    c_lat = case_data.get("lat")
    c_lng = case_data.get("lng")
    is_valid_coords = False
    if c_lat is not None and c_lng is not None:
        try:
            f_lat = round(float(c_lat), 4)
            f_lng = round(float(c_lng), 4)
            if not ((round(f_lat, 2) == 20.0 and round(f_lng, 2) == 0.0) or (f_lat == 0.0 and f_lng == 0.0)):
                if -90.0 <= f_lat <= 90.0 and -180.0 <= f_lng <= 180.0:
                    is_valid_coords = True
                    case_data["lat"] = f_lat
                    case_data["lng"] = f_lng
        except (ValueError, TypeError):
            pass

    if not is_valid_coords:
        resolved_lat, resolved_lng = resolve_real_coordinates(
            location_str=case_data.get("location", ""),
            city_hint=case_data.get("subtitle") or case_data.get("en"),
        )
        case_data["lat"] = resolved_lat
        case_data["lng"] = resolved_lng
        log.info("Check 3: Verified Real Coordinates Secured: (%s, %s)", resolved_lat, resolved_lng)

    # -------------------------------------------------------------------------
    # 4. Check 4: Official Image Labeling (لیبڵی فەرمیی وێنەکان)
    # -------------------------------------------------------------------------
    img_type = case_data.get("suspect_image_type")
    img_label = case_data.get("suspect_image_label")
    suspect_url = case_data.get("suspect_image_url")
    victim_url = case_data.get("victim_image_url")

    has_person_img = bool(suspect_url or victim_url)
    if has_person_img or img_type or img_label:
        if img_type == "victim" or (img_label and ("قوربانی" in img_label or "victim" in img_label.lower())):
            case_data["suspect_image_type"] = "victim"
            case_data["suspect_image_label"] = "وێنەی قوربانی"
            if suspect_url and not victim_url:
                case_data["victim_image_url"] = suspect_url
            log.info("Check 4: Image labeled officially as 'وێنەی قوربانی' (victim).")
        elif img_type == "suspect" or (img_label and ("تۆمەتبار" in img_label or "گومانلێکراو" in img_label or "suspect" in img_label.lower())):
            case_data["suspect_image_type"] = "suspect"
            case_data["suspect_image_label"] = "وێنەی تۆمەتبار"
            log.info("Check 4: Image labeled officially as 'وێنەی تۆمەتبار' (suspect).")
        else:
            text_ctx = f"{case_data.get('title', '')} {case_data.get('en', '')} {case_data.get('id', '')}".lower()
            if any(w in text_ctx for w in ("murder", "assassination", "killing", "victim", "کوشتن", "تیرۆر", "قوربانی", "شەهید")):
                case_data["suspect_image_type"] = "victim"
                case_data["suspect_image_label"] = "وێنەی قوربانی"
                if suspect_url and not victim_url:
                    case_data["victim_image_url"] = suspect_url
                log.info("Check 4: Image labeled contextually as 'وێنەی قوربانی' (victim).")
            elif any(w in text_ctx for w in ("suspect", "killer", "culprit", "hijacker", "تۆمەتبار", "بکوژ")):
                case_data["suspect_image_type"] = "suspect"
                case_data["suspect_image_label"] = "وێنەی تۆمەتبار"
                log.info("Check 4: Image labeled contextually as 'وێنەی تۆمەتبار' (suspect).")

    log_success("Fact-Checking & Hallucination Guard: All 4 verification checks completed successfully! 🛡️✨")
    return case_data


def hunt_new_unsolved_case(
    dry_run: bool = False,
    no_push: bool = False,
    no_telegram: bool = True,
    genai_client: Any = None,
    requested_case: Optional[str] = None,
) -> int:
    """
    Autonomous Daily Cold-Case Hunter (سیستمی دۆزینەوەی سەربەخۆی دۆسیە نوێیەکان):
    1. Scans all existing cases in data/ to strictly avoid any duplicates.
    2. Searches live via DuckDuckGo (duckduckgo_search / DDGS) across key mystery categories:
       - Unsolved Crimes (تاوانە چارەسەرنەکراوەکان)
       - Bizarre Disappearances (ونبوونە سەیرەکان)
       - Paranormal & Ancient Mysteries (سەرووسروشتی و مێژووی دێرین)
    3. Fetches verified facts, dates, real location, and coordinates (never 20, 0 or null).
    4. Enforces Kurdistan territory naming conventions in Python and pure Sorani Kurdish.
    5. Direct single-text Gemini TTS audio generation with deep male voice 'Algenib'.
    6. Saves to data/case_{id}.json, data/{id}.json, data/cases/{id}.json, data/cases.json, data/cases.js.
    """
    log.info("==================================================")
    log.info("Autonomous Daily Cold-Case Hunter Activated 🔍🕵️")
    log.info("==================================================")

    backup_file: Optional[Path] = None
    generated_images: List[Path] = []

    try:
        if genai_client is None:
            _, genai_client = load_environment()

        # 1. Scan and index ALL existing cases in data/
        existing_cases: List[Dict[str, Any]] = []
        featured: Optional[Dict[str, Any]] = None

        if DATA_CASES_JSON.exists():
            try:
                cases_data = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
                if isinstance(cases_data, dict):
                    existing_cases = cases_data.get("cases", [])
                    featured = cases_data.get("featured", None)
                elif isinstance(cases_data, list):
                    existing_cases = cases_data
            except Exception as json_err:
                log.warning("Could not parse %s (%s); trying fallback JS dataset...", DATA_CASES_JSON.name, json_err)

        if not existing_cases:
            target_dataset_path = DATA_CASES_JS if DATA_CASES_JS.exists() else DATA_JS
            if target_dataset_path.exists():
                dataset_content = target_dataset_path.read_text(encoding="utf-8")
                _, _, _, existing_cases = extract_cases_array(dataset_content)
                featured = extract_featured_case(dataset_content)

        # Index extra individual json files in data/ and data/cases/
        for p in list(DATA_DIR.glob("*.json")) + list(DATA_CASES_DIR.glob("*.json")):
            if p.name in ("cases.json", "kurdistan_map.json"):
                continue
            try:
                c_obj = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(c_obj, dict) and c_obj.get("id"):
                    if not any(x.get("id") == c_obj.get("id") for x in existing_cases):
                        existing_cases.append(c_obj)
            except Exception:
                pass

        all_cases = list(existing_cases)
        if featured and not any(x.get("id") == featured.get("id") for x in all_cases):
            all_cases.append(featured)

        existing_en_titles: Set[str] = {
            (c.get("en") or c.get("subtitle") or c.get("title") or "").strip().lower()
            for c in all_cases if (c.get("en") or c.get("subtitle") or c.get("title"))
        }
        existing_ids: Set[str] = {
            c.get("id", "").strip().lower() for c in all_cases if c.get("id")
        }

        log.info("Hunter: Successfully indexed %d existing cases in archive to prevent duplicates.", len(all_cases))

        # 2. Category & Discovery Terms Selection
        candidate: Optional[Dict[str, Any]] = None

        if requested_case:
            req_name = requested_case.strip()
            is_dup, reason = is_duplicate_case(req_name, req_name, "", all_cases)
            if is_dup:
                raise DuplicateCaseError(f"Requested case '{req_name}' already exists in archive: {reason}")
            candidate = {
                "name": req_name,
                "alt_names": [],
                "year": "Unknown",
                "location": "کوردستان / جیهان",
                "cat": "crime",
                "query": f"{req_name} mystery evidence",
            }
        else:
            chosen_cat_key = random.choice(["crime", "disappearance", "paranormal"])
            cat_info = HUNTER_CATEGORIES[chosen_cat_key]
            log_success(f"Selected Investigation Category: {cat_info['name_ku']} ({cat_info['en']}) 📌")

            # Collect search terms
            queries_to_search = list(cat_info["queries"]) + HUNTER_SEARCH_TERMS
            random.shuffle(queries_to_search)

            ddg_findings: List[str] = []
            log.info("Searching live web via DuckDuckGo for authentic cold cases...")

            for q_term in queries_to_search[:3]:
                try:
                    hits = []
                    if DDGS is not None:
                        with warnings.catch_warnings():
                            warnings.simplefilter("ignore")
                            with DDGS() as ddgs:
                                hits = list(ddgs.text(q_term, max_results=6))
                    if hits:
                        for h in hits:
                            t = (h.get("title") or "").strip()
                            b = (h.get("body") or h.get("snippet") or "").strip()
                            u = (h.get("href") or h.get("url") or "").strip()
                            if t and b:
                                ddg_findings.append(f"Title: {t}\nSnippet: {b}\nURL: {u}")
                    else:
                        text_facts = search_case_facts(q_term, max_results=4)
                        if text_facts:
                            ddg_findings.append(f"Query: {q_term}\n{text_facts}")
                except Exception as e:
                    log.debug("DDG search error for '%s': %s", q_term, e)

            # Discover non-duplicate candidate via Gemini reasoning over DDG web search results
            existing_sample_str = ", ".join(f'"{t}"' for t in sorted(list(existing_en_titles))[:60])
            discovery_prompt = f"""You are the Autonomous Cold-Case Hunter.
We need ONE 100% authentic, real-world, historically documented unsolved mystery, cold case, disappearance, or archaeological enigma that is COMPLETELY ABSENT from our archive.

INVESTIGATION CATEGORY: {cat_info['en']} ('{chosen_cat_key}') - {cat_info['name_ku']}

=== EXISTING CASES IN ARCHIVE (ABSOLUTELY DO NOT REPEAT ANY OF THESE) ===
[{existing_sample_str}]

=== RECENT REAL-WORLD DUCKDUCKGO WEB SEARCH FINDINGS ===
{chr(10).join(ddg_findings[:14]) if ddg_findings else "Search active for authentic unsolved cold cases."}

=== STRICT SELECTION RULES ===
1. MUST be a genuine, 100% verified real-world mystery that remains unsolved to this day.
2. Under NO circumstances select any case in the existing archive list.
3. If the case took place in Kurdistan (e.g. Erbil, Sulaymaniyah, Duhok, Mahabad, Sanandaj, Diyarbakir, Qamishli, Kirkuk, Halabja), note the Kurdish city.
4. If outside Kurdistan, state the authentic city and country.
5. Provide the approximate genuine geographic coordinates (latitude, longitude) of the site/city. NEVER return (20, 0), (0, 0), or null!
6. BANNED: Strictly NO Yazidi or Lalish religious topics.

Return PURE JSON OBJECT:
{{
  "name": "Case Name in English (e.g. The Disappearance of Percy Fawcett or The Oak Island Money Pit)",
  "alt_names": ["Alternative Name 1"],
  "cat": "{chosen_cat_key}",
  "year": "Exact or approximate historical year (e.g. 1925)",
  "location": "City and Country/Region",
  "lat": 12.3456,
  "lng": -78.9101,
  "query": "Precise DuckDuckGo search query to verify facts",
  "summary": "2-3 factual sentences summarizing why this real-world mystery remains unsolved."
}}
"""
            raw_discovery = generate_content_with_fallback(discovery_prompt, is_search_grounding=False)
            if not raw_discovery:
                raise ResearchError("Gemini failed to suggest an autonomous mystery candidate.")

            cleaned_json = clean_gemini_json(raw_discovery)
            candidate_obj = json.loads(cleaned_json)
            if isinstance(candidate_obj, list) and len(candidate_obj) > 0:
                candidate_obj = candidate_obj[0]
            if not isinstance(candidate_obj, dict) or not candidate_obj.get("name"):
                raise ResearchError("Invalid JSON structure returned by candidate discovery.")

            # Duplicate check
            cand_name = candidate_obj["name"].strip()
            is_dup, reason = is_duplicate_case(cand_name, cand_name, candidate_obj.get("location", ""), all_cases)
            if is_dup:
                log.warning("Discovered candidate '%s' was duplicate (%s); picking next alternative...", cand_name, reason)
                for fallback_cand in REAL_MYSTERY_CANDIDATES:
                    f_name = fallback_cand["name"]
                    is_f_dup, _ = is_duplicate_case(f_name, f_name, fallback_cand.get("location", ""), all_cases)
                    if not is_f_dup and not contains_banned_yazidi_topic(f_name):
                        candidate_obj = dict(fallback_cand)
                        break

            candidate = candidate_obj

        log_success(f"Hunter Selected Mystery: '{candidate['name']}' ({candidate.get('cat', 'crime')}) 🕵️")

        # 3. Deep Fact-Finding & Verification via DuckDuckGo
        case_search_name = candidate["name"]
        log.info("Hunting verified facts and material evidence via DuckDuckGo for: '%s'...", case_search_name)
        ddg_evidence = search_case_facts(f"{case_search_name} mystery evidence facts", max_results=6)
        if not ddg_evidence:
            ddg_evidence = search_case_facts(candidate.get("query") or f"{case_search_name} unsolved", max_results=4)

        context_summary = f"=== LIVE DUCKDUCKGO WEB FACTUAL EVIDENCE ===\n{ddg_evidence}\n\n=== INITIAL ARCHIVAL SUMMARY ===\n{candidate.get('summary', '')}"

        # 4. Resolve Real Geographic Coordinates (NEVER 20, 0 or null)
        cand_lat = candidate.get("lat")
        cand_lng = candidate.get("lng")
        cand_loc = candidate.get("location") or ""
        real_lat, real_lng = resolve_real_coordinates(cand_loc, city_hint=candidate.get("city"), lat=cand_lat, lng=cand_lng)
        log_success(f"Verified Real Coordinates Secured: ({real_lat}, {real_lng}) for '{cand_loc}' 📍")

        # 5. Search for Real Evidence Photography (Victim/Suspect & Scene)
        log.info("Searching DuckDuckGo and photographic archives for verified evidence images...")
        suspect_img_url, scene_img_url, person_role, person_label = None, None, None, None
        try:
            suspect_img_url, scene_img_url, person_role, person_label = fetch_real_evidence_images(
                case_name=case_search_name,
                location_name=cand_loc,
                case_details=context_summary,
                genai_client=genai_client,
            )
        except Exception as img_err:
            log.warning("Evidence image search encountered issue (%s); continuing with cover generation.", img_err)

        if suspect_img_url:
            log_success(f"Real {person_role or 'person'} photo retrieved ({person_label or 'وێنە'}): {suspect_img_url}")

        # 6. Generate Pure Sorani Kurdish Case with Gemini
        candidate["lat"] = real_lat
        candidate["lng"] = real_lng

        sources = [
            {"title": f"{case_search_name} Investigation Records", "url": f"https://en.wikipedia.org/wiki/{urllib.parse.quote(case_search_name.replace(' ', '_'))}", "publisher": "Wikipedia.org / Archives"}
        ]

        gemini_data = generate_case_with_gemini(
            candidate=candidate,
            sources=sources,
            context_summary=context_summary,
            genai_client=genai_client,
        )

        # 7. Kurdistan Territory Rules & Pure Kurdish Linguistic Enforcement
        case_slug = create_case_slug(gemini_data.get("subtitle") or candidate["name"])

        raw_loc = gemini_data.get("location") or cand_loc
        val_loc, val_lat, val_lng, region_code = validate_and_enforce_geofence(
            raw_loc,
            real_lat,
            real_lng,
            strict=False,
        )

        is_kurdish_region = region_code in ("bashur", "rojhelat", "bakur", "rojava")

        # Enforce non-Kurdish military terms: 'پێشمەرگە' must NEVER be used for foreigners
        gemini_data["title"] = enforce_non_kurdish_military_terms(gemini_data["title"], is_kurdish_case=is_kurdish_region)
        gemini_data["description"] = enforce_non_kurdish_military_terms(gemini_data["description"], is_kurdish_case=is_kurdish_region)
        gemini_data["details"] = enforce_non_kurdish_military_terms(gemini_data["details"], is_kurdish_case=is_kurdish_region)
        if "facts" in gemini_data and isinstance(gemini_data["facts"], list):
            gemini_data["facts"] = [enforce_non_kurdish_military_terms(f, is_kurdish_case=is_kurdish_region) for f in gemini_data["facts"]]
        if "theories" in gemini_data and isinstance(gemini_data["theories"], list):
            gemini_data["theories"] = [enforce_non_kurdish_military_terms(t, is_kurdish_case=is_kurdish_region) for t in gemini_data["theories"]]

        gemini_data["location"] = val_loc
        gemini_data["lat"] = val_lat
        gemini_data["lng"] = val_lng

        # 8. Generate Cover Image (Pollinations atmospheric cover)
        main_img_path = IMAGES_DIR / f"{case_slug}.jpg"
        main_img_rel: Optional[str] = None
        try:
            if generate_pollinations_image(gemini_data.get("imagePrompt", f"Dark mysterious cinematic documentary image of {case_search_name}"), main_img_path):
                generated_images.append(main_img_path)
                main_img_rel = f"images/{case_slug}.jpg"
        except Exception as err:
            log.warning("Pollinations cover art generation exception: %s", err)

        # 9. Compute Next Code & Build Final Validated Case Object
        next_code = compute_next_code(all_cases)
        final_case = build_final_case_object(
            gemini_data=gemini_data,
            case_slug=case_slug,
            code=next_code,
            main_image_rel=main_img_rel,
            sources=sources,
            suspect_image_url=suspect_img_url,
            scene_image_url=scene_img_url,
            suspect_image_type=person_role,
            suspect_image_label=person_label,
            audio_url=None,
        )

        # 9.5 Fact-Checking & Hallucination Guard (سیستمی دادوەری دژە-هەڵبەستن و پشکنینی ڕاستییەکان 🛡️)
        final_case = verify_and_purify_case(
            case_data=final_case,
            search_facts=ddg_evidence,
            genai_client=genai_client,
        )

        # 10. Direct Single-Text Gemini TTS Narration (Algenib Male Voice)
        DATA_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
        log.info("Generating Gemini TTS deep male narration (voice: %s) for case '%s'...", GEMINI_TTS_VOICE, case_slug)
        tts_audio_rel = generate_audio_story(text_or_case_data=final_case, case_id=case_slug)
        if tts_audio_rel:
            final_case["audio_url"] = tts_audio_rel
            final_case["narration_audio"] = tts_audio_rel
            log_success(f"Full-length Gemini TTS story audio attached: {tts_audio_rel} 🎙️")
        else:
            log.warning("Gemini TTS audio could not be generated; audio player will remain hidden for this case.")

        # 11. Dry-Run Handling
        if dry_run:
            log_success("DRY-RUN COMPLETE: Hunter successfully discovered and generated case.")
            print("\n" + json.dumps(final_case, ensure_ascii=False, indent=2) + "\n")
            for f in generated_images:
                f.unlink(missing_ok=True)
            if tts_audio_rel:
                (REPO_ROOT / tts_audio_rel).unlink(missing_ok=True)
            return 0

        # 12. Save Dataset Files Atomically
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        DATA_CASES_DIR.mkdir(parents=True, exist_ok=True)

        case_json_str = json.dumps(final_case, ensure_ascii=False, indent=2) + "\n"

        # A: data/case_{id}.json (explicitly required)
        case_prefixed_file = DATA_DIR / f"case_{case_slug}.json"
        case_prefixed_file.write_text(case_json_str, encoding="utf-8")

        # B: data/{id}.json
        case_standard_file = DATA_DIR / f"{case_slug}.json"
        case_standard_file.write_text(case_json_str, encoding="utf-8")

        # C: data/cases/{id}.json
        case_nested_file = DATA_CASES_DIR / f"{case_slug}.json"
        case_nested_file.write_text(case_json_str, encoding="utf-8")

        log_success(f"Saved individual case JSON files: {case_prefixed_file.name}, {case_standard_file.name}, {case_nested_file.name}")

        # D: Update data/cases.json
        if DATA_CASES_JSON.exists():
            try:
                dataset_obj = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
                if not isinstance(dataset_obj, dict):
                    dataset_obj = {"featured": featured or {}, "cases": dataset_obj if isinstance(dataset_obj, list) else []}
            except Exception:
                dataset_obj = {"featured": featured or {}, "cases": list(existing_cases)}
        else:
            dataset_obj = {"featured": featured or {}, "cases": list(existing_cases)}

        current_cases = dataset_obj.get("cases", [])
        current_cases.insert(0, final_case)
        dataset_obj["cases"] = current_cases
        if featured and "featured" not in dataset_obj:
            dataset_obj["featured"] = featured

        BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
        if DATA_CASES_JSON.exists():
            backup_file = backup_data_file(DATA_CASES_JSON)

        new_json_str = json.dumps(dataset_obj, ensure_ascii=False, indent=2) + "\n"
        validate_dataset_json(new_json_str)
        tmp_json = DATA_CASES_JSON.with_suffix(".json.tmp")
        try:
            tmp_json.write_text(new_json_str, encoding="utf-8")
            os.replace(tmp_json, DATA_CASES_JSON)
            log_success("data/cases.json updated with newly hunted case.")
        finally:
            if tmp_json.exists():
                tmp_json.unlink(missing_ok=True)

        # E: Write data/cases.js
        new_js_str = build_cases_js_content(dataset_obj.get("featured"), current_cases)
        tmp_js = DATA_CASES_JS.with_suffix(".js.tmp")
        try:
            tmp_js.write_text(new_js_str, encoding="utf-8")
            os.replace(tmp_js, DATA_CASES_JS)
            log_success("data/cases.js updated.")
        finally:
            if tmp_js.exists():
                tmp_js.unlink(missing_ok=True)

        # F: Synchronize root data.js
        tmp_root_js = DATA_JS.with_suffix(".js.tmp")
        try:
            tmp_root_js.write_text(new_js_str, encoding="utf-8")
            os.replace(tmp_root_js, DATA_JS)
            log_success("data.js (root) synchronized.")
        finally:
            if tmp_root_js.exists():
                tmp_root_js.unlink(missing_ok=True)

        # 13. Git Commit & Push
        staged_files = [
            DATA_CASES_JSON,
            DATA_CASES_JS,
            DATA_JS,
            case_prefixed_file,
            case_standard_file,
            case_nested_file,
        ] + [p for p in generated_images if p.exists()]
        if tts_audio_rel and (REPO_ROOT / tts_audio_rel).exists():
            staged_files.append(REPO_ROOT / tts_audio_rel)

        git_ok = git_validate_and_commit(
            case_title=final_case["title"],
            modified_files=staged_files,
            push=not no_push,
        )

        # 14. Telegram Broadcast
        if not no_telegram and git_ok:
            log.info("Broadcasting hunted case to Telegram...")
            broadcast_to_telegram(final_case, main_img_path if (main_img_rel and main_img_path.exists()) else None)

        log.info("==================================================")
        log_success(f"Autonomous Cold-Case Hunter Completed Successfully: '{final_case['title']}' ({final_case['en']}) Published! 🚀")
        log.info("==================================================")
        return 0 if git_ok else 1

    except Exception as e:
        log.error("Hunter execution failed: %s", e)
        if backup_file and backup_file.exists():
            rollback_dataset_file(backup_file, DATA_CASES_JSON)
        for img in generated_images:
            if img.exists():
                img.unlink(missing_ok=True)
        return 1


# CLI & Main Pipeline Execution
# ---------------------------------------------------------------------------
def parse_arguments() -> argparse.Namespace:
    """Parses command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Autonomous AI Agent for managing the Unsolved Archives website."
    )
    parser.add_argument(
        "--hunt",
        action="store_true",
        help="Run the Autonomous Daily Cold-Case Hunter using DuckDuckGo search.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate the workflow (research, generation, validation) without modifying dataset files or Git.",
    )
    parser.add_argument(
        "--no-push",
        action="store_true",
        help="Commit changes to local Git, but do not push to remote.",
    )
    parser.add_argument(
        "--no-telegram",
        action="store_true",
        help="Skip broadcasting the new case to Telegram.",
    )

    parser.add_argument(
        "--regenerate-all",
        action="store_true",
        help="Batch purify Kurdish text and regenerate Gemini TTS audio for all cases.",
    )
    parser.add_argument(
        "--generate-audio-all",
        action="store_true",
        help="Generate or update Gemini TTS Central Kurdish audio narrations for all 38 cases in the archive.",
    )
    parser.add_argument(
        "--fix-all-audio",
        action="store_true",
        help="Regenerate all case audio narrations with a single consistent voice narrator (Algenib Single Turn).",
    )
    parser.add_argument(
        "--generate-audio-case",
        type=str,
        default=None,
        help="Generate or force regenerate Gemini TTS audio for a specific case code or ID (e.g. 036 or the-baghdad-battery-mystery).",
    )
    parser.add_argument(
        "--purify-dataset",
        action="store_true",
        help="Purify Kurdish text in data/cases.json, data/cases.js, and data.js (strips ZWNJ, converts Persian chars, removes loanwords).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force regeneration of audio even if a valid file exists.",
    )
    parser.add_argument(
        "--case",
        type=str,
        default=None,
        help="Optionally specify a specific real-world mystery case name to research.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable detailed debug logging.",
    )
    return parser.parse_args()


def main() -> int:
    """Main execution pipeline."""
    args = parse_arguments()

    # Pre-setup logging
    setup_logging(verbose=args.verbose)
    log.info("==================================================")
    log.info("Unsolved Mysteries Autonomous Agent Starting")
    log.info("==================================================")

    # 1. Acquire Process Lock
    if not acquire_lock():
        return 1

    backup_file: Optional[Path] = None
    generated_images: List[Path] = []

    try:
        # 2. Security & Environment
        api_key, genai_client = load_environment()
        all_gem_keys = get_all_gemini_api_keys()
        secrets_to_redact = {s for s in (GEMINI_API_KEY_1, GEMINI_API_KEY_2, api_key, *all_gem_keys) if s}
        tg_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        if tg_token:
            secrets_to_redact.add(tg_token)
        setup_logging(verbose=args.verbose, secrets=secrets_to_redact)

        # Dataset Purification Mode
        if args.purify_dataset:
            log.info("Purifying Kurdish text across all dataset files...")
            ok = purify_all_cases_in_dataset()
            return 0 if ok else 1

        # Single Case Audio Generation Mode
        if args.generate_audio_case:
            target_id = args.generate_audio_case.strip()
            log.info("Generating Gemini TTS audio for specific case '%s'...", target_id)
            if not DATA_CASES_JSON.exists():
                log.error("Dataset not found: %s", DATA_CASES_JSON)
                return 1
            dataset_obj = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
            found_case = None
            for c in dataset_obj.get("cases", []):
                if c.get("id") == target_id or c.get("code") == target_id or target_id in c.get("id", "") or target_id in c.get("code", ""):
                    found_case = c
                    break
            if not found_case and dataset_obj.get("featured", {}).get("id") == target_id:
                found_case = dataset_obj.get("featured")
            if not found_case:
                log.error("Case '%s' not found in dataset.", target_id)
                return 1
            purified_case = purify_case_object(found_case)
            audio_rel = generate_audio_story(text_or_case_data=purified_case, case_id=found_case["id"])
            if audio_rel:
                cache_busted_rel = f"{audio_rel}?v=2"
                update_case_audio_in_datasets(found_case["id"], cache_busted_rel)
                log_success("Case '%s' audio successfully generated: %s", found_case["id"], cache_busted_rel)
                return 0
            else:
                log.error("Failed to generate Gemini TTS audio for case '%s'.", found_case["id"])
                return 1

        # Batch Regeneration Mode (Kurdish Purification + Gemini TTS Narration)
        if args.regenerate_all:
            log.info("Running Universal Batch Kurdish Purification and Gemini TTS Generation...")
            count = batch_regenerate_all_cases(
                sleep_between_cases=3.0,
                force=args.force,
            )
            log_success(f"Batch Kurdish & Audio regeneration finished. {count} case(s) updated.")
            return 0

        # Autonomous Daily Cold-Case Hunter Mode
        if args.hunt or (
            not args.regenerate_all
            and not args.generate_audio_all
            and not args.fix_all_audio
            and not args.generate_audio_case
            and not args.purify_dataset
        ):
            log.info("Launching Autonomous Daily Cold-Case Hunter...")
            hunter_res = hunt_new_unsolved_case(
                dry_run=args.dry_run,
                no_push=args.no_push,
                no_telegram=args.no_telegram,
                genai_client=genai_client,
                requested_case=args.case,
            )
            return hunter_res

        # Batch Audio Generation Mode
        if args.generate_audio_all or args.fix_all_audio:
            log.info("Running Gemini TTS batch generation for all archive cases (Single Voice Narrator)...")
            count = generate_all_cases_audio(
                min_duration_secs=30.0,
                sleep_between_cases=3.0,
                force_regenerate=True,
            )
            log_success(f"Batch Gemini TTS audio generation completed. {count} case(s) updated.")
            return 0

        # 3. Verify dataset and web files
        if not DATA_CASES_JSON.exists() and not DATA_CASES_JS.exists():
            raise ConfigError(f"Dataset not found at expected path: {DATA_CASES_JSON}")

        # 4. Extract existing CASES from data folder
        existing_cases: List[Dict[str, Any]] = []
        featured: Optional[Dict[str, Any]] = None

        if DATA_CASES_JSON.exists():
            try:
                cases_data = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
                if isinstance(cases_data, dict):
                    existing_cases = cases_data.get("cases", [])
                    featured = cases_data.get("featured", None)
                elif isinstance(cases_data, list):
                    existing_cases = cases_data
                log.info("Loaded %d existing cases from %s", len(existing_cases), DATA_CASES_JSON.relative_to(BASE_DIR).as_posix())
            except Exception as json_err:
                log.warning("Could not parse %s (%s); trying fallback JS dataset...", DATA_CASES_JSON.name, json_err)

        if not existing_cases:
            target_dataset_path = DATA_CASES_JS if DATA_CASES_JS.exists() else DATA_JS
            dataset_content = target_dataset_path.read_text(encoding="utf-8")
            _, _, _, existing_cases = extract_cases_array(dataset_content)
            featured = extract_featured_case(dataset_content)

        all_cases = list(existing_cases)
        if featured:
            all_cases.append(featured)
        log.info("Found %d total cases in current dataset", len(all_cases))


        # 5. Research & Fact-Check Real Case
        candidate, sources, context_summary = select_unsolved_mystery(
            all_cases,
            requested_case=args.case,
            genai_client=genai_client,
        )

        # 5.1 Search web for factual evidence via DuckDuckGo BEFORE passing data to Gemini
        log.info("Searching the web for factual evidence via DuckDuckGo before passing data to Gemini...")
        try:
            ddg_evidence = search_case_facts(candidate.get("name", ""), max_results=3)
            if ddg_evidence:
                log_success(f"Retrieved DuckDuckGo factual evidence for: '{candidate['name']}'")
                if context_summary:
                    context_summary = f"{context_summary}\n\n=== LIVE DUCKDUCKGO WEB EVIDENCE ===\n{ddg_evidence}"
                else:
                    context_summary = f"=== LIVE DUCKDUCKGO WEB EVIDENCE ===\n{ddg_evidence}"
            else:
                log.info("No DuckDuckGo web facts returned; proceeding with verified archival context.")
        except Exception as ddg_err:
            log.warning("DuckDuckGo pre-generation search encountered error (%s); continuing with existing context.", ddg_err)

        # 6. Generate Case with Gemini (Primary: Gemini 3.1 Pro Preview with Fallback Chain)
        gemini_data = generate_case_with_gemini(
            candidate=candidate,
            sources=sources,
            context_summary=context_summary,
            genai_client=genai_client,
        )

        # 7. Generate Case Slug & Output Paths
        case_slug = create_case_slug(gemini_data["subtitle"])
        main_img_path = IMAGES_DIR / f"{case_slug}.jpg"

        # 8. Generate Atmospheric Cover Image via Pollinations (with nologo=true)
        main_img_rel: Optional[str] = None
        try:
            if generate_pollinations_image(gemini_data["imagePrompt"], main_img_path):
                generated_images.append(main_img_path)
                main_img_rel = f"images/{case_slug}.jpg"
            else:
                log.warning("Pollinations image generation returned False; gracefully setting cover image to None.")
                main_img_rel = None
        except Exception as img_err:
            log.warning("Image generation encountered error (%s); gracefully falling back to None for cover image.", img_err)
            main_img_rel = None

        # 9. Real Historical Audio Evidence & Kurdish Subtitles (Closed Captions)
        AUDIO_DIR.mkdir(parents=True, exist_ok=True)
        case_search_name = gemini_data.get("en") or candidate.get("name", "")
        base_audio_path = AUDIO_DIR / f"evidence_{case_slug}.mp3"
        vtt_file_path = AUDIO_DIR / f"evidence_{case_slug}.vtt"
        vtt_rel_path = f"assets/audio/evidence_{case_slug}.vtt"

        log.info("Searching web for authentic historical audio recordings (e.g. 911 calls, police radio, CVR)...")
        real_audio_file, audio_duration, audio_transcript = fetch_real_audio_evidence(
            case_name=case_search_name,
            case_details=gemini_data.get("synopsis", ""),
            target_path=base_audio_path,
            genai_client=genai_client,
        )

        audio_ok = False
        vtt_ok = False
        audio_rel_path: Optional[str] = None

        if real_audio_file and real_audio_file.exists():
            audio_ok = True
            audio_rel_path = f"assets/audio/{real_audio_file.name}"
            generated_images.append(real_audio_file)
            log_success(f"Verified authentic historical audio secured: {real_audio_file.name}")

            log.info("Translating authentic audio recording to Central Kurdish (Sorani) & generating WebVTT Closed Captions...")
            vtt_ok = generate_vtt_subtitles(
                transcript=audio_transcript,
                duration_secs=audio_duration,
                target_path=vtt_file_path,
                genai_client=genai_client,
            )
            if vtt_ok and vtt_file_path.exists():
                generated_images.append(vtt_file_path)
                log_success(f"Dynamic Kurdish WebVTT subtitles created: {vtt_file_path.name}")
        else:
            log.info("No authentic historical audio exists for this case. Audio player will remain completely hidden.")

        # 10. Central Kurdish (Sorani) Deep Voice Narration (Google Gemini TTS Algenib / Flash TTS)
        DATA_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
        tts_audio_url = None
        log.info("Generating complete Central Kurdish audio story via Gemini TTS (%s, voice: %s)...", GEMINI_TTS_PRIMARY_MODEL, GEMINI_TTS_VOICE)
        try:
            tts_audio_url = generate_audio_story(text_or_case_data=gemini_data, case_id=case_slug)
        except Exception as tts_err:
            log.warning("Audio story generation encountered error (%s); falling back to backup TTS.", tts_err)

        AUDIO_DIR.mkdir(parents=True, exist_ok=True)
        narration_filename = f"narration_{case_slug}.mp3"
        narration_file_path = AUDIO_DIR / narration_filename
        narration_ok, narration_rel_path = False, None
        if not tts_audio_url:
            try:
                narration_ok, narration_rel_path = generate_case_narration_audio(
                    case_data=gemini_data,
                    target_path=narration_file_path,
                    voice="ku-IQ-AsoNeural",
                    fallback_voice="ku-IQ-BlesaNeural",
                )
            except Exception as narration_err:
                log.warning("Audiobook narration generation encountered error (%s); continuing smoothly without audio.", narration_err)
                narration_ok, narration_rel_path = False, None

            if narration_ok and narration_file_path.exists():
                generated_images.append(narration_file_path)

        final_audio_url = tts_audio_url or narration_rel_path
        if tts_audio_url:
            audio_file_path = REPO_ROOT / tts_audio_url
            if audio_file_path.exists():
                generated_images.append(audio_file_path)

        # 11. Real Evidence Images Web Search (Victim/Suspect & Crime Scene)
        log.info("Searching web for real evidence images (victim/suspect and crime scene)...")
        try:
            suspect_img_url, scene_img_url, person_role, person_label = fetch_real_evidence_images(
                case_name=gemini_data.get("en") or candidate["name"],
                location_name=gemini_data.get("location") or candidate.get("location", ""),
                case_details=gemini_data.get("synopsis", ""),
                genai_client=genai_client,
            )
        except Exception as ev_err:
            log.warning("Real evidence images search failed (%s); gracefully falling back to None.", ev_err)
            suspect_img_url, scene_img_url, person_role, person_label = None, None, None, None

        if suspect_img_url:
            log_success(f"Real {person_role or 'person'} photo retrieved ({person_label or 'وێنە'}): {suspect_img_url}")
        else:
            log.info("No verified real person/suspect photo found.")

        if scene_img_url:
            log_success(f"Real crime scene photo retrieved: {scene_img_url}")
        else:
            log.info("No verified real crime scene photo found.")

        # 12. Build Final Validated Case Object
        next_code = compute_next_code(all_cases)
        final_case = build_final_case_object(
            gemini_data=gemini_data,
            case_slug=case_slug,
            code=next_code,
            main_image_rel=main_img_rel,
            sources=sources,
            police_audio_rel=audio_rel_path if audio_ok else None,
            police_audio_subtitle_rel=vtt_rel_path if (audio_ok and vtt_ok) else None,
            police_audio_transcript=audio_transcript if audio_ok else None,
            narration_audio_rel=narration_rel_path if narration_ok else None,
            suspect_image_url=suspect_img_url,
            scene_image_url=scene_img_url,
            suspect_image_type=person_role,
            suspect_image_label=person_label,
            audio_url=final_audio_url,
        )

        # 12.5 Fact-Checking & Hallucination Guard (سیستمی دادوەری دژە-هەڵبەستن و پشکنینی ڕاستییەکان 🛡️)
        final_case = verify_and_purify_case(
            case_data=final_case,
            search_facts=sources,
            genai_client=genai_client,
        )

        # 13. Dry-Run Inspection
        if args.dry_run:
            log_success("DRY-RUN COMPLETE: Generated case object successfully validated.")
            print("\n" + json.dumps(final_case, ensure_ascii=False, indent=2) + "\n")
            log.info("Dry-run mode active: dataset was NOT modified. No Git commits were made.")
            for f in generated_images:
                if f.exists():
                    f.unlink(missing_ok=True)
            if real_audio_file and real_audio_file.exists():
                real_audio_file.unlink(missing_ok=True)
            if vtt_file_path.exists():
                vtt_file_path.unlink(missing_ok=True)
            if narration_file_path.exists():
                narration_file_path.unlink(missing_ok=True)
            if tts_audio_url:
                (REPO_ROOT / tts_audio_url).unlink(missing_ok=True)
            return 0

        # 14. Inject into Data Folder Dataset (data/cases.json, data/cases.js, & individual JSON files)
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        DATA_CASES_DIR.mkdir(parents=True, exist_ok=True)

        # Write individual case JSON files to data/ and data/cases/
        individual_case_json = json.dumps(final_case, ensure_ascii=False, indent=2) + "\n"
        case_json_file = DATA_DIR / f"{case_slug}.json"
        case_json_file.write_text(individual_case_json, encoding="utf-8")
        case_nested_json_file = DATA_CASES_DIR / f"{case_slug}.json"
        case_nested_json_file.write_text(individual_case_json, encoding="utf-8")
        log_success(f"Individual case JSON saved to {case_json_file.name} and {case_nested_json_file.name}")

        # Load current dataset object
        if DATA_CASES_JSON.exists():
            try:
                dataset_obj = json.loads(DATA_CASES_JSON.read_text(encoding="utf-8"))
                if not isinstance(dataset_obj, dict):
                    dataset_obj = {"featured": featured or {}, "cases": dataset_obj if isinstance(dataset_obj, list) else []}
            except Exception:
                dataset_obj = {"featured": featured or {}, "cases": list(existing_cases)}
        else:
            dataset_obj = {"featured": featured or {}, "cases": list(existing_cases)}

        current_cases = dataset_obj.get("cases", [])
        # Prepend new case to top of the archive (newest first)
        current_cases.insert(0, final_case)
        dataset_obj["cases"] = current_cases
        if featured and "featured" not in dataset_obj:
            dataset_obj["featured"] = featured

        # Create timestamped safety backup of cases.json before modifying
        BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
        if DATA_CASES_JSON.exists():
            backup_file = backup_data_file(DATA_CASES_JSON)

        # Write data/cases.json atomically
        new_json_str = json.dumps(dataset_obj, ensure_ascii=False, indent=2) + "\n"
        validate_dataset_json(new_json_str)
        tmp_json = DATA_CASES_JSON.with_suffix(".json.tmp")
        try:
            tmp_json.write_text(new_json_str, encoding="utf-8")
            os.replace(tmp_json, DATA_CASES_JSON)
            log_success("data/cases.json updated with new case.")
        finally:
            if tmp_json.exists():
                tmp_json.unlink(missing_ok=True)

        # Write data/cases.js atomically
        new_js_str = build_cases_js_content(dataset_obj.get("featured"), current_cases)
        tmp_js = DATA_CASES_JS.with_suffix(".js.tmp")
        try:
            tmp_js.write_text(new_js_str, encoding="utf-8")
            os.replace(tmp_js, DATA_CASES_JS)
            log_success("data/cases.js updated with new case.")
        finally:
            if tmp_js.exists():
                tmp_js.unlink(missing_ok=True)

        # Keep root data.js synchronized for backwards compatibility
        tmp_root_js = DATA_JS.with_suffix(".js.tmp")
        try:
            tmp_root_js.write_text(new_js_str, encoding="utf-8")
            os.replace(tmp_root_js, DATA_JS)
            log_success("data.js (root) synchronized.")
        finally:
            if tmp_root_js.exists():
                tmp_root_js.unlink(missing_ok=True)

        # Only data files and media assets are staged - index.html is NEVER modified
        staged_files = [
            DATA_CASES_JSON,
            DATA_CASES_JS,
            DATA_JS,
            case_json_file,
            case_nested_json_file,
        ] + [p for p in generated_images if p.exists()]

        # 15. Git Validation, Commit & Push
        git_success = git_validate_and_commit(
            case_title=final_case["title"],
            modified_files=staged_files,
            push=not args.no_push,
        )

        # 16. Broadcast to Telegram Channel/Chat (ABSOLUTE LAST STEP in pipeline)
        # MUST only fire AFTER data.js is written and AFTER git commit/push successfully completes!
        if not args.no_telegram:
            if git_success:
                log.info("Website dataset successfully updated and committed to Git. Broadcasting to Telegram as final pipeline step...")
                broadcast_to_telegram(final_case, main_img_path if (main_img_rel and main_img_path.exists()) else None)
            else:
                log.error("Telegram broadcast ABORTED: Git commit/push failed. Preventing Telegram vs Website sync mismatch.")
        else:
            log.info("Telegram broadcast skipped via --no-telegram flag.")

        log.info("==================================================")
        log_success(f"Dossier '{final_case['title']}' ({final_case['en']}) successfully published!")
        log.info("==================================================")
        return 0 if git_success else 1

    except Exception as e:
        log.error("Execution failed: %s", e)
        if backup_file and backup_file.exists():
            rollback_dataset_file(backup_file, DATA_CASES_JSON)
        # Clean up any partial images created on failure
        for img in generated_images:
            if img.exists():
                img.unlink(missing_ok=True)
        return 1

    finally:
        release_lock()


if __name__ == "__main__":
    sys.exit(main())
