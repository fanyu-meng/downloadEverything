#!/usr/bin/env python3
"""
YouTube Audio Downloader
Downloads audio files (MP3) from YouTube URLs
"""

import yt_dlp
import os
import argparse
import sys

def download_audio(url, output_path='downloads', quality='192'):
    """
    Download YouTube audio to specified directory
    
    Args:
        url: YouTube video URL
        output_path: Output directory path (default: 'downloads')
        quality: Audio quality in kbps ('192', '256', '320', 'best')
    """
    try:
        # Create output directory if it doesn't exist
        if not os.path.exists(output_path):
            os.makedirs(output_path)
            print(f"Created output directory: {output_path}")
        
        print(f"Processing URL: {url}")
        
        # Configure yt-dlp options for audio only
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': quality if quality != 'best' else '192',
            }],
            'progress_hooks': [progress_hook],
            'noplaylist': True,
        }
        
        # Get video info and download
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            print(f"\nTitle: {info['title']}")
            print(f"Duration: {info['duration']} seconds")
            print(f"Audio quality: {quality} kbps")
            
            print(f"\nStarting download to: {output_path}")
            ydl.download([url])
        
        print(f"\n✓ Download completed! File saved to: {output_path}")
        return True
        
    except Exception as e:
        print(f"✗ Download error: {str(e)}", file=sys.stderr)
        print(f"Error type: {type(e).__name__}", file=sys.stderr)
        return False

def progress_hook(d):
    """Display download progress"""
    if d['status'] == 'downloading':
        total = d.get('total_bytes', 0) or d.get('total_bytes_estimate', 0)
        downloaded = d.get('downloaded_bytes', 0)
        
        if total > 0:
            percentage = (downloaded / total) * 100
            speed = d.get('speed', 0)
            
            if speed:
                speed_str = f"{speed/1024/1024:.1f} MB/s"
                eta = (total - downloaded) / speed if speed > 0 else 0
                eta_str = f"{int(eta//60)}m {int(eta%60)}s" if eta > 0 else "calculating..."
                print(f"\rProgress: {percentage:.1f}% | Speed: {speed_str} | ETA: {eta_str}", end='', flush=True)
            else:
                print(f"\rProgress: {percentage:.1f}%", end='', flush=True)
        else:
            downloaded_mb = downloaded/1024/1024
            print(f"\rDownloaded: {downloaded_mb:.1f} MB", end='', flush=True)
    elif d['status'] == 'finished':
        print("\n✓ File downloaded, converting to MP3...")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Download YouTube audio as MP3',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python download_audio.py https://www.youtube.com/watch?v=VIDEO_ID
  python download_audio.py https://www.youtube.com/watch?v=VIDEO_ID --quality 320
  python download_audio.py https://www.youtube.com/watch?v=VIDEO_ID --output ~/Music
        """
    )
    parser.add_argument('url', help='YouTube video URL')
    parser.add_argument('--output', '-o', default='downloads', 
                       help='Output directory path (default: downloads)')
    parser.add_argument('--quality', '-q', 
                       choices=['192', '256', '320', 'best'],
                       default='192',
                       help='Audio quality in kbps (default: 192)')
    
    args = parser.parse_args()
    
    success = download_audio(args.url, args.output, args.quality)
    sys.exit(0 if success else 1)
