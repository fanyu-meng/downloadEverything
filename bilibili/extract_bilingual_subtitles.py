import argparse
import json
import re
import subprocess
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import cv2
from rapidocr_onnxruntime import RapidOCR


def fmt_time(seconds: float) -> str:
    total = int(round(seconds))
    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def clean_text(text: str) -> str:
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s+([,.!?;:])", r"\1", text)
    return text


def has_cjk(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", text))


def has_latin(text: str) -> bool:
    return bool(re.search(r"[A-Za-z]", text))


def norm_for_compare(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\s+", "", text)
    text = re.sub(r"[^\w\u4e00-\u9fff]+", "", text)
    return text


def similar(a: str, b: str) -> float:
    a_norm = norm_for_compare(a)
    b_norm = norm_for_compare(b)
    if not a_norm and not b_norm:
        return 1.0
    if not a_norm or not b_norm:
        return 0.0
    return SequenceMatcher(None, a_norm, b_norm).ratio()


def extract_frame_text(ocr: RapidOCR, frame: np.ndarray) -> dict:
    result, _ = ocr(frame)
    lines = []
    for item in result or []:
        box, text, score = item
        text = clean_text(text)
        if not text or score < 0.55:
            continue
        y_center = sum(point[1] for point in box) / len(box)
        lines.append({"text": text, "score": float(score), "y": float(y_center)})

    lines.sort(key=lambda line: line["y"])
    zh_lines = []
    en_lines = []
    other_lines = []
    for line in lines:
        text = line["text"]
        if has_cjk(text):
            zh_lines.append(text)
        elif has_latin(text):
            en_lines.append(text)
        else:
            other_lines.append(text)

    return {
        "zh": " ".join(zh_lines).strip(),
        "en": " ".join(en_lines).strip(),
        "other": " ".join(other_lines).strip(),
        "lines": lines,
    }


def subtitle_signature(frame: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # The captions are white with a dark outline. Keeping only bright pixels makes
    # repeated subtitles compare more reliably than raw video backgrounds.
    mask = (gray > 165).astype(np.uint8) * 255
    return cv2.resize(mask, (180, 30), interpolation=cv2.INTER_AREA)


def signature_diff(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.mean(np.abs(a.astype(np.int16) - b.astype(np.int16))) / 255.0)


def should_merge(current: dict, candidate: dict) -> bool:
    if not current:
        return False
    zh_sim = similar(current.get("zh", ""), candidate.get("zh", ""))
    en_sim = similar(current.get("en", ""), candidate.get("en", ""))
    if current.get("zh") and candidate.get("zh") and zh_sim >= 0.88:
        return True
    if current.get("en") and candidate.get("en") and en_sim >= 0.90:
        return True
    return False


def better_text(old: str, new: str) -> str:
    if not old:
        return new
    if not new:
        return old
    # Prefer the longer OCR result when two adjacent frames represent the same subtitle.
    return new if len(norm_for_compare(new)) > len(norm_for_compare(old)) else old


def run(video: Path, out_dir: Path, fps: float, crop_height: int, scale: float) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = out_dir / "ocr_raw_frames.jsonl"
    json_path = out_dir / "bilingual_subtitles_ocr.json"
    md_path = out_dir / "bilingual_subtitles_ocr.md"

    ocr = RapidOCR()
    width = 852
    height = crop_height
    out_width = int(width * scale)
    out_height = int(height * scale)

    vf = f"fps={fps},crop=iw:{crop_height}:0:ih-{crop_height},scale={out_width}:{out_height}"
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(video),
        "-vf",
        vf,
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "pipe:1",
    ]

    frame_size = out_width * out_height * 3
    entries = []
    current = None
    previous_signature = None
    previous_text = None
    frame_index = 0
    ocr_calls = 0
    reused_frames = 0

    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc, raw_path.open("w", encoding="utf-8") as raw:
        assert proc.stdout is not None
        while True:
            chunk = proc.stdout.read(frame_size)
            if not chunk:
                break
            if len(chunk) != frame_size:
                break

            timestamp = frame_index / fps
            frame = np.frombuffer(chunk, dtype=np.uint8).reshape((out_height, out_width, 3))
            signature = subtitle_signature(frame)
            if (
                previous_signature is not None
                and previous_text is not None
                and signature_diff(previous_signature, signature) < 0.012
            ):
                text = previous_text
                reused_frames += 1
            else:
                text = extract_frame_text(ocr, frame)
                previous_signature = signature
                previous_text = text
                ocr_calls += 1
            record = {"time": timestamp, **text}
            raw.write(json.dumps(record, ensure_ascii=False) + "\n")

            has_text = bool(text["zh"] or text["en"])
            if has_text:
                candidate = {
                    "start": timestamp,
                    "end": timestamp + (1 / fps),
                    "zh": text["zh"],
                    "en": text["en"],
                    "samples": 1,
                }
                if should_merge(current, candidate):
                    current["end"] = candidate["end"]
                    current["zh"] = better_text(current["zh"], candidate["zh"])
                    current["en"] = better_text(current["en"], candidate["en"])
                    current["samples"] += 1
                else:
                    if current:
                        entries.append(current)
                    current = candidate
            elif current:
                entries.append(current)
                current = None

            frame_index += 1
            if frame_index % max(int(fps * 60), 1) == 0:
                print(
                    f"processed {fmt_time(timestamp)} "
                    f"(ocr_calls={ocr_calls}, reused={reused_frames})",
                    flush=True,
                )

        if current:
            entries.append(current)

        return_code = proc.wait()
        if return_code != 0:
            raise RuntimeError(f"ffmpeg exited with code {return_code}")

    with json_path.open("w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)

    with md_path.open("w", encoding="utf-8") as f:
        f.write("# OCR 双语字幕初稿\n\n")
        f.write("说明：由视频烧录字幕 OCR 生成，仍需人工校对专有名词、笑点和少量识别错误。\n\n")
        for item in entries:
            f.write(f"**[{fmt_time(item['start'])}-{fmt_time(item['end'])}]**\n\n")
            if item["zh"]:
                f.write(f"中文：{item['zh']}\n\n")
            if item["en"]:
                f.write(f"英文：{item['en']}\n\n")

    print(f"frames: {frame_index}")
    print(f"ocr calls: {ocr_calls}")
    print(f"reused frames: {reused_frames}")
    print(f"subtitle entries: {len(entries)}")
    print(f"wrote: {json_path}")
    print(f"wrote: {md_path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--fps", type=float, default=2.0)
    parser.add_argument("--crop-height", type=int, default=140)
    parser.add_argument("--scale", type=float, default=2.0)
    args = parser.parse_args()
    run(args.video, args.out_dir, args.fps, args.crop_height, args.scale)


if __name__ == "__main__":
    main()
