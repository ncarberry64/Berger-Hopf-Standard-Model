"""Regenerate the visitor-facing cinema voice clips. Requires edge-tts and mutagen."""
import asyncio
import hashlib
import json
from pathlib import Path

import edge_tts
from mutagen.mp3 import MP3

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public/learn/cinema"
VOICE = "en-US-AndrewMultilingualNeural"


async def record(limit, path, text, available):
    async with limit:
        if not path.is_file() or not path.stat().st_size:
            for attempt in range(4):
                try:
                    speech = edge_tts.Communicate(text.replace("BHSM", "B H S M"), VOICE)
                    await speech.save(str(path))
                    break
                except Exception:
                    if attempt == 3:
                        raise
                    await asyncio.sleep(2 ** attempt)
    seconds = round(MP3(path).info.length, 3)
    if seconds >= available:
        raise ValueError(f"{path.name} takes {seconds} seconds of {available}")
    return {"file": path.name, "duration": seconds, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


async def main():
    script = json.loads((ROOT / "lib/cinema-script.json").read_text(encoding="utf8"))
    OUT.mkdir(parents=True, exist_ok=True)
    limit = asyncio.Semaphore(3)
    jobs = []
    for slide, chapter in script.items():
        lines = chapter["lines"]
        for i, line in enumerate(lines):
            end = lines[i + 1]["at"] if i + 1 < len(lines) else chapter["seconds"]
            jobs.append(record(limit, OUT / f"{slide}-{i}.mp3", line["text"], end - line["at"] - .5))
    clips = await asyncio.gather(*jobs)
    manifest = {"voice": VOICE, "source": "Microsoft synthetic speech via edge-tts", "clips": clips}
    (OUT / "credits.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")
    print(len(clips), "timed voice clips")


if __name__ == "__main__":
    asyncio.run(main())
