import argparse
import json
import re
import subprocess
import tempfile
from difflib import SequenceMatcher
from pathlib import Path

import cv2
import numpy as np
from Foundation import NSURL
from Vision import (
    VNImageRequestHandler,
    VNRecognizeTextRequest,
    VNRequestTextRecognitionLevelAccurate,
)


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
    return re.sub(r"[^\w\u4e00-\u9fff]+", "", text)


def similar(a: str, b: str) -> float:
    a_norm = norm_for_compare(a)
    b_norm = norm_for_compare(b)
    if not a_norm and not b_norm:
        return 1.0
    if not a_norm or not b_norm:
        return 0.0
    return SequenceMatcher(None, a_norm, b_norm).ratio()


def subtitle_signature(frame: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    mask = (gray > 165).astype(np.uint8) * 255
    return cv2.resize(mask, (180, 30), interpolation=cv2.INTER_AREA)


def signature_diff(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.mean(np.abs(a.astype(np.int16) - b.astype(np.int16))) / 255.0)


def vision_ocr(image_path: Path) -> dict:
    url = NSURL.fileURLWithPath_(str(image_path.resolve()))
    observations = []

    def completion(request, error):
        if error:
            return
        for obs in request.results() or []:
            candidates = obs.topCandidates_(1)
            if not candidates:
                continue
            candidate = candidates[0]
            observations.append(
                {
                    "text": clean_text(str(candidate.string())),
                    "confidence": float(candidate.confidence()),
                    # Vision bounding boxes are normalized with the origin at bottom-left.
                    "y": float(obs.boundingBox().origin.y),
                }
            )

    request = VNRecognizeTextRequest.alloc().initWithCompletionHandler_(completion)
    request.setRecognitionLevel_(VNRequestTextRecognitionLevelAccurate)
    request.setUsesLanguageCorrection_(True)
    request.setRecognitionLanguages_(["zh-Hans", "en-US"])

    handler = VNImageRequestHandler.alloc().initWithURL_options_(url, None)
    ok, error = handler.performRequests_error_([request], None)
    if not ok:
        raise RuntimeError(f"Vision OCR failed: {error}")

    # Top subtitle line first, then bottom line.
    observations.sort(key=lambda item: item["y"], reverse=True)
    zh_lines = []
    en_lines = []
    other_lines = []
    for item in observations:
        text = item["text"]
        if not text or item["confidence"] < 0.35:
            continue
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
        "lines": observations,
    }


def should_merge(current: dict, candidate: dict) -> bool:
    if not current:
        return False
    if current.get("zh") and candidate.get("zh") and similar(current["zh"], candidate["zh"]) >= 0.88:
        return True
    if current.get("en") and candidate.get("en") and similar(current["en"], candidate["en"]) >= 0.90:
        return True
    return False


def better_text(old: str, new: str) -> str:
    if not old:
        return new
    if not new:
        return old
    return new if len(norm_for_compare(new)) > len(norm_for_compare(old)) else old


def run(video: Path, out_dir: Path, fps: float, crop_height: int, scale: float) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = out_dir / "vision_ocr_raw_frames.jsonl"
    json_path = out_dir / "bilingual_subtitles_vision_ocr.json"
    md_path = out_dir / "bilingual_subtitles_vision_ocr.md"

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

    with tempfile.TemporaryDirectory() as tmp, subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc, raw_path.open(
        "w", encoding="utf-8"
    ) as raw:
        assert proc.stdout is not None
        temp_image = Path(tmp) / "subtitle.png"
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
                cv2.imwrite(str(temp_image), frame)
                text = vision_ocr(temp_image)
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
        f.write("# Vision OCR 双语字幕初稿\n\n")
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
