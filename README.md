# downloadEverything

Download video and audio from Bilibili and YouTube, plus a Spotify podcast attempt. Each platform has its own scripts.

## Setup

Install Python 3 and FFmpeg, then create a virtual environment from the repository root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U 'yt-dlp[default]'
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

### Authentication and JavaScript runtime troubleshooting

Both CLI scripts accept `--cookies-from-browser BROWSER`, `--browser-profile PROFILE`,
`--cookies FILE`, and `--js-runtimes RUNTIME[:PATH]`. A browser name is required after
`--cookies-from-browser`. Keep a space between the quoted URL and each option.

For your own videos and other content you are permitted to download, for example:

```sh
python download_video.py 'https://www.youtube.com/watch?v=VIDEO_ID' --cookies-from-browser chrome --browser-profile 'Default'
```

`Default` is an example, not necessarily your profile. In the Chrome profile signed
in to YouTube, open `chrome://version` and look for **Profile Path**. Pass that full
directory path or its final directory name (such as `Default` or `Profile 1`).
`PROFILE_PATH` is a placeholder, not a real profile directory. If you omit
`--browser-profile`, yt-dlp selects a profile, which might not be the one signed in.
An existing Netscape-format cookie file can instead be supplied with
`--cookies '/absolute/path/to/cookies.txt'`; it cannot be combined with browser cookies.

“Extracted cookies” only confirms that cookies were read. It does not confirm that
the YouTube session is valid. If cookies are expired or rotated, check the selected
profile's login in the browser and retry. See the
[official cookie guidance](https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies).
The scripts cannot refresh a browser login or guarantee that YouTube will accept it.

The scripts automatically enable Deno and Node when available on `PATH`. Install
Deno (recommended by yt-dlp) or Node 22+, and update `yt-dlp[default]` in the same
Python environment used to run the scripts. You can explicitly select a runtime
with `--js-runtimes node` or `--js-runtimes 'deno:/absolute/path/to/deno'`.
The `default` dependency group installs the companion EJS scripts; see the
[official runtime setup guide](https://github.com/yt-dlp/yt-dlp/wiki/EJS).
Fixing a missing runtime does not fix expired cookies.

Run `python youtube_downloader_app.py` to open the Tkinter app. The optional `download_and_transcribe.py` workflow uses the `openai-whisper` package.

## Spotify

Spotify podcasts are DRM-protected, so direct downloads usually fail. See [spotify/README.md](spotify/README.md).
