import argparse
import json
from pathlib import Path

from faster_whisper import WhisperModel


def fmt_time(seconds: float) -> str:
    total = int(round(seconds))
    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("audio", type=Path)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--model", default="base.en")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.out_dir / "english_asr_faster_whisper.json"
    md_path = args.out_dir / "english_asr_faster_whisper.md"

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        str(args.audio),
        language="en",
        beam_size=5,
        vad_filter=True,
        word_timestamps=False,
    )

    rows = []
    for segment in segments:
        row = {
            "start": float(segment.start),
            "end": float(segment.end),
            "text": segment.text.strip(),
        }
        rows.append(row)
        print(f"{fmt_time(row['start'])}-{fmt_time(row['end'])} {row['text']}", flush=True)

    with json_path.open("w", encoding="utf-8") as f:
        json.dump(
            {
                "model": args.model,
                "language": info.language,
                "language_probability": info.language_probability,
                "duration": info.duration,
                "segments": rows,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    with md_path.open("w", encoding="utf-8") as f:
        f.write("# English ASR Draft\n\n")
        f.write(f"Model: `{args.model}`\n\n")
        for row in rows:
            f.write(f"**[{fmt_time(row['start'])}-{fmt_time(row['end'])}]** {row['text']}\n\n")

    print(f"segments: {len(rows)}")
    print(f"wrote: {json_path}")
    print(f"wrote: {md_path}")


if __name__ == "__main__":
    main()
