"""
SchoolBot Content Ingestion Pipeline

Handles:
- PDF extraction (text + images)
- Audio/Video transcription (via Whisper)
- Knowledge base updates

Usage:
    python scripts/ingest.py                    # Process all new files
    python scripts/ingest.py --course ML        # Process only ML course
    python scripts/ingest.py --file path/to/file.pdf
    python scripts/ingest.py --transcribe path/to/recording.mp4
"""

import argparse
import fitz  # PyMuPDF
import json
import hashlib
import os
from pathlib import Path
from datetime import datetime

# Optional: for transcription
try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

BASE_DIR = Path(__file__).parent.parent
MANIFEST_FILE = BASE_DIR / "manifest.json"

COURSES = {
    "AI": {
        "name": "CS 5804: Introduction to AI",
        "lectures_dir": BASE_DIR / "AI" / "lectures",
        "assignments_dir": BASE_DIR / "AI" / "assignments",
        "recordings_dir": BASE_DIR / "AI" / "recordings",
    },
    "ML": {
        "name": "CS 5805: Machine Learning",
        "lectures_dir": BASE_DIR / "ML" / "lectures",
        "assignments_dir": BASE_DIR / "ML" / "assignments",
        "recordings_dir": BASE_DIR / "ML" / "recordings",
    }
}


def load_manifest():
    """Load the processing manifest (tracks what's been processed)."""
    if MANIFEST_FILE.exists():
        with open(MANIFEST_FILE, "r") as f:
            return json.load(f)
    return {"processed_files": {}, "last_updated": None}


def save_manifest(manifest):
    """Save the processing manifest."""
    manifest["last_updated"] = datetime.now().isoformat()
    with open(MANIFEST_FILE, "w") as f:
        json.dump(manifest, f, indent=2)


def get_file_hash(filepath):
    """Get MD5 hash of a file to detect changes."""
    hasher = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def extract_pdf(pdf_path, output_dir):
    """Extract text and images from a PDF file."""
    doc = fitz.open(pdf_path)
    pdf_name = Path(pdf_path).stem

    # Create output directories
    text_dir = output_dir / "text"
    img_dir = output_dir / "images" / pdf_name
    text_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)

    full_text = []
    images_extracted = 0
    num_pages = doc.page_count

    for page_num, page in enumerate(doc):
        # Extract text
        text = page.get_text()
        if text.strip():
            full_text.append(f"\n--- Page {page_num + 1} ---\n{text}")

        # Extract images
        for img_idx, img in enumerate(page.get_images()):
            try:
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]

                img_filename = f"page{page_num + 1}_img{img_idx + 1}.{image_ext}"
                img_path = img_dir / img_filename

                with open(img_path, "wb") as f:
                    f.write(image_bytes)
                images_extracted += 1
            except Exception as e:
                print(f"  Warning: Could not extract image: {e}")

    doc.close()

    # Save text file
    txt_path = text_dir / f"{pdf_name}.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(full_text))

    return {
        "text_file": str(txt_path.relative_to(BASE_DIR)),
        "images_dir": str(img_dir.relative_to(BASE_DIR)) if images_extracted > 0 else None,
        "num_pages": num_pages,
        "num_images": images_extracted,
        "char_count": len("\n".join(full_text))
    }


def transcribe_audio(audio_path, output_dir, model_size="base"):
    """Transcribe audio/video file using Whisper."""
    if not WHISPER_AVAILABLE:
        print("Error: whisper not installed. Run: pip install openai-whisper")
        return None

    print(f"  Loading Whisper model ({model_size})...")
    model = whisper.load_model(model_size)

    print(f"  Transcribing {audio_path.name}...")
    result = model.transcribe(str(audio_path))

    # Save transcription
    text_dir = output_dir / "transcripts"
    text_dir.mkdir(parents=True, exist_ok=True)

    stem = audio_path.stem

    # Save plain text
    txt_path = text_dir / f"{stem}.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(result["text"])

    # Save with timestamps (SRT-like format)
    detailed_path = text_dir / f"{stem}_detailed.txt"
    with open(detailed_path, "w", encoding="utf-8") as f:
        for segment in result["segments"]:
            start = segment["start"]
            end = segment["end"]
            text = segment["text"]
            f.write(f"[{start:.2f} - {end:.2f}] {text}\n")

    return {
        "transcript_file": str(txt_path.relative_to(BASE_DIR)),
        "detailed_file": str(detailed_path.relative_to(BASE_DIR)),
        "duration_seconds": result["segments"][-1]["end"] if result["segments"] else 0,
        "char_count": len(result["text"])
    }


def categorize_file(filepath):
    """Determine the type and category of a file."""
    ext = filepath.suffix.lower()
    name = filepath.name.lower()

    if ext == ".pdf":
        if any(x in name for x in ["assignment", "hw", "homework", "problem"]):
            return "assignment", "pdf"
        elif any(x in name for x in ["lecture", "slide", "ln", "lec"]):
            return "lecture", "pdf"
        else:
            return "other", "pdf"
    elif ext in [".mp4", ".mkv", ".avi", ".mov", ".webm"]:
        return "recording", "video"
    elif ext in [".mp3", ".wav", ".m4a", ".ogg", ".flac"]:
        return "recording", "audio"
    else:
        return "other", ext[1:] if ext else "unknown"


def process_file(filepath, course, manifest, force=False):
    """Process a single file."""
    filepath = Path(filepath)
    file_hash = get_file_hash(filepath)
    file_key = str(filepath.relative_to(BASE_DIR))

    # Check if already processed
    if not force and file_key in manifest["processed_files"]:
        if manifest["processed_files"][file_key].get("hash") == file_hash:
            print(f"  Skipping {filepath.name} (unchanged)")
            return False

    category, file_type = categorize_file(filepath)
    output_dir = BASE_DIR / course / "extracted" / category

    print(f"  Processing {filepath.name}...")

    if file_type == "pdf":
        result = extract_pdf(filepath, output_dir)
    elif file_type in ["video", "audio"]:
        result = transcribe_audio(filepath, output_dir)
        if result is None:
            return False
    else:
        print(f"  Skipping unsupported file type: {file_type}")
        return False

    # Update manifest
    manifest["processed_files"][file_key] = {
        "hash": file_hash,
        "processed_at": datetime.now().isoformat(),
        "course": course,
        "category": category,
        "file_type": file_type,
        **result
    }

    print(f"    -> Extracted: {result.get('char_count', 0)} chars, {result.get('num_images', 0)} images")
    return True


def process_course(course_id, manifest, force=False):
    """Process all files for a course."""
    if course_id not in COURSES:
        print(f"Unknown course: {course_id}")
        return

    course = COURSES[course_id]
    print(f"\nProcessing {course['name']}...")

    # Process lectures
    if course["lectures_dir"].exists():
        for pdf in sorted(course["lectures_dir"].glob("*.pdf")):
            process_file(pdf, course_id, manifest, force)

    # Process assignments
    if course["assignments_dir"].exists():
        for pdf in sorted(course["assignments_dir"].rglob("*.pdf")):
            process_file(pdf, course_id, manifest, force)

    # Process recordings
    if course["recordings_dir"].exists():
        for media in sorted(course["recordings_dir"].glob("*")):
            if media.suffix.lower() in [".mp4", ".mkv", ".avi", ".mov", ".webm", ".mp3", ".wav", ".m4a"]:
                process_file(media, course_id, manifest, force)


def update_summary():
    """Regenerate the course summary document."""
    # This would regenerate COURSE_SUMMARY.md based on the manifest
    # For now, we'll leave the manually created one
    print("\nNote: Run manually to update COURSE_SUMMARY.md with new content")


def main():
    parser = argparse.ArgumentParser(description="SchoolBot Content Ingestion")
    parser.add_argument("--course", choices=["AI", "ML"], help="Process only this course")
    parser.add_argument("--file", type=str, help="Process a specific file")
    parser.add_argument("--transcribe", type=str, help="Transcribe a specific audio/video file")
    parser.add_argument("--force", action="store_true", help="Reprocess even if unchanged")
    parser.add_argument("--whisper-model", default="base",
                       choices=["tiny", "base", "small", "medium", "large"],
                       help="Whisper model size for transcription")
    args = parser.parse_args()

    manifest = load_manifest()

    if args.file:
        # Process specific file
        filepath = Path(args.file)
        if not filepath.exists():
            print(f"File not found: {filepath}")
            return
        # Determine course from path
        course = None
        for cid in COURSES:
            if cid.lower() in str(filepath).lower():
                course = cid
                break
        if not course:
            course = input("Enter course (AI/ML): ").upper()
        process_file(filepath, course, manifest, args.force)

    elif args.transcribe:
        # Transcribe specific file
        filepath = Path(args.transcribe)
        if not filepath.exists():
            print(f"File not found: {filepath}")
            return
        course = None
        for cid in COURSES:
            if cid.lower() in str(filepath).lower():
                course = cid
                break
        if not course:
            course = input("Enter course (AI/ML): ").upper()

        output_dir = BASE_DIR / course / "extracted" / "recording"
        result = transcribe_audio(filepath, output_dir, args.whisper_model)
        if result:
            manifest["processed_files"][str(filepath)] = {
                "processed_at": datetime.now().isoformat(),
                "course": course,
                "category": "recording",
                **result
            }

    elif args.course:
        # Process specific course
        process_course(args.course, manifest, args.force)

    else:
        # Process all courses
        for course_id in COURSES:
            process_course(course_id, manifest, args.force)

    save_manifest(manifest)
    print(f"\nManifest saved to {MANIFEST_FILE}")
    print(f"Total files tracked: {len(manifest['processed_files'])}")


if __name__ == "__main__":
    main()
