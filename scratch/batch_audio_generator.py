import asyncio
import edge_tts
from pathlib import Path
import re
import time
from gtts import gTTS

AUDIO_DIR = Path("assets/audio")
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

def format_vtt_timestamp(total_seconds):
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    seconds = int(total_seconds % 60)
    millis = int(round((total_seconds - int(total_seconds)) * 1000))
    if millis >= 1000:
        millis = 999
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{millis:03d}"

async def generate_single_audio(case_id, text):
    audio_path = AUDIO_DIR / f"evidence_{case_id}.mp3"
    vtt_path = AUDIO_DIR / f"evidence_{case_id}.vtt"
    
    clean_text = text.replace('"', '').replace("'", "").strip()
    # Limit length if synopsis is excessively long (around 40 words is optimal for 15-20s police audio)
    words = clean_text.split()
    if len(words) > 45:
        clean_text = " ".join(words[:45]) + "..."
        
    success = False
    cues = []
    
    # Try edge-tts first
    try:
        communicate = edge_tts.Communicate(clean_text, voice="fa-IR-FaridNeural")
        audio_chunks = []
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_chunks.append(chunk["data"])
            elif chunk["type"] == "SentenceBoundary":
                st = chunk["offset"] / 10_000_000.0
                dur = chunk["duration"] / 10_000_000.0
                cues.append((st, st + dur, chunk["text"].strip()))
                
        if audio_chunks:
            audio_path.write_bytes(b"".join(audio_chunks))
            success = True
    except Exception as e:
        print(f"[{case_id}] edge-tts error: {e}, attempting gTTS fallback...")

    # Fallback to gTTS if edge-tts failed
    if not success:
        try:
            tts = gTTS(text=clean_text, lang='ar', slow=False)
            tts.save(str(audio_path))
            success = True
        except Exception as e:
            print(f"[{case_id}] gTTS error: {e}")
            return False

    # If SentenceBoundary didn't yield cues, synthesize time cues
    if not cues:
        # Average reading speed ~2.2 words per second
        total_dur = max(4.0, len(words) / 2.2)
        half = total_dur / 2.0
        mid = len(words) // 2
        chunk1 = " ".join(words[:mid])
        chunk2 = " ".join(words[mid:])
        cues = [
            (0.1, half, chunk1),
            (half, total_dur, chunk2)
        ]

    # Write WebVTT
    vtt_lines = ["WEBVTT", ""]
    for st, en, cue_txt in cues:
        vtt_lines.append(f"{format_vtt_timestamp(st)} --> {format_vtt_timestamp(en)}")
        vtt_lines.append(cue_txt)
        vtt_lines.append("")

    vtt_path.write_text("\n".join(vtt_lines), encoding="utf-8")
    return True

async def main():
    content = Path("data.js").read_text(encoding="utf-8")
    cases_match = re.search(r"const\s+CASES\s*=\s*\[", content)
    cases_text = content[cases_match.start():]
    pattern = re.compile(r"\{\s*id:\s*['\"]([^'\"]+)['\"]")
    matches = list(pattern.finditer(cases_text))

    print(f"Starting batch audio generation for {len(matches)} cases...")
    generated_count = 0
    for i, m in enumerate(matches):
        start = m.start()
        cid = m.group(1)
        next_start = matches[i+1].start() if i + 1 < len(matches) else cases_text.rfind("]")
        chunk = cases_text[start:next_start]
        
        syn = (re.search(r"synopsis:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
        if not syn:
            title = (re.search(r"title:\s*['\"]([^'\"]+)['\"]", chunk) or [None, ""])[1]
            syn = f"ڕاپۆرتی بەڵگەی دەنگیی پۆلیس دەربارەی {title}."
            
        ok = await generate_single_audio(cid, syn)
        if ok:
            generated_count += 1
            print(f"[{i+1:02d}/{len(matches)}] Generated audio and VTT for: {cid}")
        else:
            print(f"[{i+1:02d}/{len(matches)}] FAILED: {cid}")
            
        # Brief pause between calls to be gentle on TTS service
        await asyncio.sleep(0.3)

    print(f"\nCompleted! Successfully generated {generated_count}/{len(matches)} audio/vtt files.")

if __name__ == "__main__":
    asyncio.run(main())
