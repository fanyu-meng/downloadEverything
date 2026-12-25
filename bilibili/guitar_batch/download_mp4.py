#!/usr/bin/env python3
"""Download the direct MP4 links collected from Bilibili."""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = Path(sys.argv[1])
OUT = ROOT / "videos"
OUT.mkdir(exist_ok=True)
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def safe_name(title, bvid):
    cleaned = "".join(ch for ch in title if ch not in '/\\:\0')
    cleaned = " ".join(cleaned.split()).strip().rstrip(".")
    return f"{cleaned} [{bvid}].mp4"


def load_items():
    data = json.loads(SOURCE.read_text())
    items = data["result"]["value"]
    good, bad = [], []
    for item in items:
        if item.get("url") and not item.get("error"):
            good.append(item)
        else:
            bad.append(item)
    return good, bad


def download_one(item):
    dest = OUT / safe_name(item["title"], item["bvid"])
    expected = int(item["size"])
    if dest.exists() and dest.stat().st_size == expected:
        return item["bvid"], "skip", dest.name
    urls = [item["url"]]
    if item.get("backup"):
        urls.append(item["backup"])
    referer = f"https://www.bilibili.com/video/{item['bvid']}"
    last_error = "no url worked"
    for index, url in enumerate(urls):
        partial = dest.with_suffix(dest.suffix + f".part{index}")
        cmd = [
            "curl",
            "-L",
            "--fail",
            "--retry",
            "3",
            "--retry-delay",
            "2",
            "-A",
            UA,
            "-H",
            f"Referer: {referer}",
            "-o",
            str(partial),
            url,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0 and partial.exists() and partial.stat().st_size == expected:
            partial.replace(dest)
            return item["bvid"], "ok", dest.name
        last_error = (result.stderr or result.stdout or f"exit {result.returncode}")[-300:]
        if partial.exists() and partial.stat().st_size != expected:
            partial.unlink()
    return item["bvid"], "fail", last_error


def main():
    items, bad = load_items()
    total = sum(int(item["size"]) for item in items)
    print(f"videos {len(items)} bad {len(bad)} bytes {total}", flush=True)
    for item in bad:
        print(f"NO URL {item.get('bvid')} {item.get('error')}", flush=True)
    failed = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(download_one, item) for item in items]
        done = 0
        for future in as_completed(futures):
            bvid, status, detail = future.result()
            done += 1
            print(f"[{done}/{len(items)}] {status} {bvid} {detail}", flush=True)
            if status == "fail":
                failed.append(bvid)
    print("FAILED", failed, flush=True)


if __name__ == "__main__":
    main()
