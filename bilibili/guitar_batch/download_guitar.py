#!/usr/bin/env python3
"""Download the guitar videos listed in guitar_urls.txt, skipping the archive."""

import socket
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URLS = [line.strip() for line in (ROOT / "guitar_urls.txt").read_text().splitlines() if line.strip()]
ARCHIVE = ROOT / "archive.txt"
OUT = ROOT / "videos"
OUT.mkdir(exist_ok=True)


def archived():
    if not ARCHIVE.exists():
        return set()
    ids = set()
    for line in ARCHIVE.read_text().splitlines():
        parts = line.split()
        if parts:
            ids.add(parts[-1])
    return ids


def dns_ok():
    try:
        socket.getaddrinfo("www.bilibili.com", 443, type=socket.SOCK_STREAM)
        return True
    except OSError:
        return False


def wait_for_dns():
    delay = 5
    while not dns_ok():
        print(f"DNS down, waiting {delay}s", flush=True)
        time.sleep(delay)
        delay = min(delay * 2, 60)


def download(url):
    ytdlp = ROOT.parents[1] / ".venv" / "bin" / "yt-dlp"
    cmd = [
        str(ytdlp),
        "--cookies-from-browser",
        "firefox",
        "--no-update",
        "--no-overwrites",
        "--continue",
        "--retries",
        "3",
        "--fragment-retries",
        "3",
        "--retry-sleep",
        "http:linear=1::2",
        "-f",
        "bv*[vcodec^=avc1]+ba/b",
        "--merge-output-format",
        "mp4",
        "-o",
        str(OUT / "%(title)s [%(id)s].%(ext)s"),
        "--download-archive",
        str(ARCHIVE),
        url,
    ]
    return subprocess.run(cmd).returncode


def main():
    pending = [url for url in URLS if url.rstrip("/").split("/")[-1] not in archived()]
    print(f"pending {len(pending)}", flush=True)
    failed = []
    for index, url in enumerate(pending, 1):
        bv = url.rstrip("/").split("/")[-1]
        print(f"\n=== {index}/{len(pending)} {bv} ===", flush=True)
        wait_for_dns()
        download(url)
        if bv not in archived():
            print(f"retry {bv}", flush=True)
            time.sleep(8)
            wait_for_dns()
            download(url)
        if bv not in archived():
            failed.append(bv)
            print(f"STILL FAILED {bv}", flush=True)
        else:
            print(f"OK {bv}", flush=True)
        time.sleep(1)
    print("FAILED", failed, flush=True)


if __name__ == "__main__":
    main()
