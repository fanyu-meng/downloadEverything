#!/usr/bin/env python3
"""
Script to download Spotify podcast episodes

Note: Spotify uses DRM protection, so direct downloading may not be possible.
This script attempts multiple methods to download the episode.
"""

import subprocess
import sys
import os

def try_spotdl(episode_url):
    """Try downloading using spotdl"""
    print("\n" + "="*60)
    print("Method 1: Attempting download with spotdl...")
    print("="*60)
    try:
        result = subprocess.run(
            ["spotdl", episode_url, "--format", "mp3"],
            capture_output=True,
            text=True,
            check=True
        )
        print("✓ Download successful with spotdl!")
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print("✗ spotdl failed:")
        if e.stdout:
            print(e.stdout)
        if e.stderr:
            print(e.stderr)
        return False
    except FileNotFoundError:
        print("✗ spotdl not found")
        return False

def try_ytdlp(episode_url):
    """Try downloading using yt-dlp"""
    print("\n" + "="*60)
    print("Method 2: Attempting download with yt-dlp...")
    print("="*60)
    try:
        result = subprocess.run(
            ["yt-dlp", episode_url, "-x", "--audio-format", "mp3", "-o", "%(title)s.%(ext)s"],
            capture_output=True,
            text=True,
            check=True
        )
        print("✓ Download successful with yt-dlp!")
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print("✗ yt-dlp failed:")
        if "DRM" in e.stderr or "DRM" in e.stdout:
            print("  Spotify uses DRM protection - direct download not supported")
        else:
            if e.stdout:
                print(e.stdout)
            if e.stderr:
                print(e.stderr)
        return False
    except FileNotFoundError:
        print("✗ yt-dlp not found")
        return False

def download_spotify_episode(episode_url):
    """
    Download a Spotify podcast episode using multiple methods
    
    Args:
        episode_url: The Spotify episode URL
    """
    print(f"\nAttempting to download Spotify episode:")
    print(f"URL: {episode_url}")
    print("\nNote: Spotify podcasts are DRM-protected, which may prevent direct downloads.")
    print("This script will try multiple methods...\n")
    
    # Try spotdl first
    if try_spotdl(episode_url):
        return
    
    # Try yt-dlp
    if try_ytdlp(episode_url):
        return
    
    # If both methods failed
    print("\n" + "="*60)
    print("All download methods failed.")
    print("="*60)
    print("\nAlternative options:")
    print("1. Use Spotify Premium's offline download feature:")
    print("   - Open Spotify app")
    print("   - Find the episode")
    print("   - Click the download button")
    print("   - Note: Downloads are only accessible within Spotify app")
    print("\n2. Check if the podcast is available on other platforms:")
    print("   - YouTube (if available)")
    print("   - Podcast RSS feeds")
    print("   - Other podcast platforms")
    print("\n3. Use third-party services (may violate ToS):")
    print("   - PodYap: https://www.podyap.com/spotify-podcast-to-mp3")
    print("   - Note: Check terms of service before using")
    sys.exit(1)

if __name__ == "__main__":
    # Spotify episode URL
    episode_url = "https://open.spotify.com/episode/7MdfGtRtDxl23ccvVP7KLN?si=eXtWi7Y8QuWPkP_vvzF7FA"
    
    # You can also pass URL as command line argument
    if len(sys.argv) > 1:
        episode_url = sys.argv[1]
    
    download_spotify_episode(episode_url)

