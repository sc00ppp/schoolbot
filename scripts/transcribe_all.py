"""
Batch transcribe all lecture recordings
Run this in the background - it will take a while!
"""
import os
import whisper
from pathlib import Path
from datetime import datetime
import json

# Add ffmpeg to PATH
os.environ["PATH"] = r"C:\tools\ffmpeg-8.0.1-essentials_build\bin;" + os.environ.get("PATH", "")

BASE_DIR = Path(__file__).parent.parent
RECORDINGS_DIR = BASE_DIR / "ML" / "recordings"
OUTPUT_DIR = BASE_DIR / "ML" / "extracted" / "transcripts"
MANIFEST_FILE = BASE_DIR / "manifest.json"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load model once
print(f"[{datetime.now().strftime('%H:%M:%S')}] Loading Whisper model (base)...")
model = whisper.load_model("base")

# Load manifest
with open(MANIFEST_FILE, "r") as f:
    manifest = json.load(f)

videos = sorted(RECORDINGS_DIR.glob("*.mp4"))
print(f"Found {len(videos)} videos to transcribe\n")

for i, video in enumerate(videos, 1):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] ({i}/{len(videos)}) Transcribing {video.name}...")

    try:
        result = model.transcribe(str(video))

        # Save plain text
        txt_path = OUTPUT_DIR / f"{video.stem}.txt"
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(result["text"])

        # Save with timestamps
        detailed_path = OUTPUT_DIR / f"{video.stem}_timestamps.txt"
        with open(detailed_path, "w", encoding="utf-8") as f:
            for seg in result["segments"]:
                mins, secs = divmod(int(seg["start"]), 60)
                f.write(f"[{mins:02d}:{secs:02d}] {seg['text'].strip()}\n")

        # Update manifest
        duration = result["segments"][-1]["end"] if result["segments"] else 0
        manifest["processed_files"][f"ML\\recordings\\{video.name}"] = {
            "processed_at": datetime.now().isoformat(),
            "course": "ML",
            "category": "recording",
            "file_type": "video",
            "transcript_file": f"ML\\extracted\\transcripts\\{video.stem}.txt",
            "detailed_file": f"ML\\extracted\\transcripts\\{video.stem}_timestamps.txt",
            "duration_seconds": duration,
            "char_count": len(result["text"])
        }

        print(f"    -> Done! {len(result['text'])} chars, {duration/60:.1f} minutes")

    except Exception as e:
        print(f"    -> Error: {e}")

# Save manifest
manifest["last_updated"] = datetime.now().isoformat()
with open(MANIFEST_FILE, "w") as f:
    json.dump(manifest, f, indent=2)

print(f"\n[{datetime.now().strftime('%H:%M:%S')}] All done! Transcripts saved to {OUTPUT_DIR}")
