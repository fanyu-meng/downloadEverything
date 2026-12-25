# Spotify Podcast Downloader

This project attempts to download Spotify podcast episodes. However, **Spotify uses DRM (Digital Rights Management) protection**, which prevents direct downloading of podcast episodes using standard tools.

## ⚠️ Important Limitations

- **Spotify podcasts are DRM-protected** - Direct downloads are not possible with standard tools like `spotdl` or `yt-dlp`
- Standard download tools will fail or download incorrect content
- The only official way to download is through Spotify Premium's offline feature (files remain DRM-protected)

## Setup

1. From this `spotify/` folder, create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Attempt Download (will likely fail due to DRM):
```bash
python download_spotify_episode.py
```

## Alternative Solutions

### 1. Spotify Premium Offline Download (Official)
- Requires Spotify Premium subscription
- Open Spotify app → Find episode → Click download button
- Files are DRM-protected and only playable in Spotify app
- Available offline for 30 days (requires online check-in)

### 2. Check Other Platforms
Many podcasts are available on multiple platforms:
- **Apple Podcasts** - Often provides RSS feeds
- **Google Podcasts**
- **Podcast RSS Feeds** - Direct download possible
- **YouTube** - If available, can use `yt-dlp` to download

### 3. Third-Party Services (Use at Your Own Risk)
- **PodYap**: https://www.podyap.com/spotify-podcast-to-mp3
- ⚠️ **Warning**: May violate Spotify's Terms of Service
- Check legal implications before using

## For This Specific Episode

**Podcast**: Across Acoustics  
**Episode**: The Eras of Taylor Swift's Changing Dialect  
**Spotify URL**: https://open.spotify.com/episode/7MdfGtRtDxl23ccvVP7KLN

### Recommended Approach:
1. Check if "Across Acoustics" has an official website or RSS feed
2. Search for the episode on Apple Podcasts or Google Podcasts
3. Check if the episode is available on YouTube
4. If found elsewhere, use appropriate download tools (e.g., `yt-dlp` for YouTube)

## Tools Included

- `spotdl` - Attempts Spotify downloads (limited success with podcasts)
- `yt-dlp` - Can download from YouTube and other platforms (if podcast is available there)

## Legal Notice

Downloading copyrighted content may violate terms of service and copyright laws. Always ensure you have the right to download content before proceeding. This tool is for educational purposes.



