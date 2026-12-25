# downloadEverything

Download video and audio from Bilibili and YouTube, plus a Spotify podcast attempt. Each platform has its own scripts.

## Setup

Install Python 3 and FFmpeg, then create a virtual environment from the repository root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U yt-dlp
```

## Bilibili

Run these commands from the repository root.

```sh
cd bilibili
python main.py '下载视频 https://www.bilibili.com/video/BV...'
python main.py '下载音频 mp3 https://www.bilibili.com/video/BV...'
```

For optional transcription, install `faster-whisper`. For subtitle OCR, install `numpy`, `opencv-python`, and `rapidocr-onnxruntime`. The macOS Vision OCR script uses `numpy`, `opencv-python`, and `pyobjc-framework-Vision`.

## YouTube

Run these commands from the repository root.

```sh
cd youtube
python download_video.py 'https://www.youtube.com/watch?v=VIDEO_ID'
python download_audio.py 'https://www.youtube.com/watch?v=VIDEO_ID'
```

Run `python youtube_downloader_app.py` to open the Tkinter app. The optional `download_and_transcribe.py` workflow uses the `openai-whisper` package.

## Spotify

Spotify podcasts are DRM-protected, so direct downloads usually fail. See [spotify/README.md](spotify/README.md).
