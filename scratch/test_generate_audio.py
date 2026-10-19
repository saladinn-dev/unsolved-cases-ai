import asyncio
import edge_tts
from pathlib import Path
import re

def format_vtt_timestamp(total_seconds):
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    seconds = int(total_seconds % 60)
    millis = int(round((total_seconds - int(total_seconds)) * 1000))
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{millis:03d}"

async def generate_case_audio(case_id, text, output_dir):
    audio_path = output_dir / f"evidence_{case_id}.mp3"
    vtt_path = output_dir / f"evidence_{case_id}.vtt"
    
    # Clean text of quotes and special formatting if any
    clean_text = text.replace('"', '').replace("'", "").strip()
    
    communicate = edge_tts.Communicate(clean_text, voice="fa-IR-FaridNeural")
    
    audio_chunks = []
    cues = []
    
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_chunks.append(chunk["data"])
        elif chunk["type"] == "SentenceBoundary":
            # offset and duration in 100ns units
            start_sec = chunk["offset"] / 10_000_000.0
            dur_sec = chunk["duration"] / 10_000_000.0
            end_sec = start_sec + dur_sec
            sentence_text = chunk["text"].strip()
            if sentence_text:
                cues.append((start_sec, end_sec, sentence_text))
                
    # Write MP3
    audio_path.write_bytes(b"".join(audio_chunks))
    
    # If no cues yielded from SentenceBoundary, split text and calculate approximate cues
    if not cues:
        # Approximate: ~150 words per minute => ~2.5 words/sec
        words = clean_text.split()
        total_time = max(3.0, len(words) / 2.5)
        # 2 equal chunks
        mid = len(words) // 2
        chunk1 = " ".join(words[:mid])
        chunk2 = " ".join(words[mid:])
        cues = [
            (0.1, total_time / 2, chunk1),
            (total_time / 2, total_time, chunk2)
        ]
        
    # Write WebVTT
    vtt_lines = ["WEBVTT", ""]
    for i, (st, en, txt) in enumerate(cues, 1):
        vtt_lines.append(f"{format_vtt_timestamp(st)} --> {format_vtt_timestamp(en)}")
        vtt_lines.append(txt)
        vtt_lines.append("")
        
    vtt_path.write_text("\n".join(vtt_lines), encoding="utf-8")
    return audio_path, vtt_path, len(cues)

async def main():
    out_dir = Path("scratch/test_audio")
    out_dir.mkdir(parents=True, exist_ok=True)
    sample_syn = "موسا عەنتەر، ناسراو بە ئاپێ موسا، نووسەر و ڕۆژنامەنووسێکی دیاری کورد بوو کە لە ٢٠ی ئەیلوولی ١٩٩٢ لە دیاربەکر تیرۆر کرا. ئەم ڕووداوە شۆکێکی گەورەی دروست کرد و دۆسیەکەی بە چارەسەرنەکراوی مایەوە."
    a, v, c = await generate_case_audio("the-unsolved-assassination-of-musa-anter", sample_syn, out_dir)
    print(f"Generated {a.name} ({a.stat().st_size} bytes)")
    print(f"Generated {v.name} ({v.stat().st_size} bytes, {c} cues)")
    print("VTT Content:\n" + v.read_text(encoding="utf-8"))

if __name__ == "__main__":
    asyncio.run(main())
