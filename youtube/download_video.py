#!/usr/bin/env python3
"""
YouTube Video Downloader
Downloads video files from YouTube URLs
"""

import yt_dlp
import os
import argparse
import sys

def download_video(url, output_path='downloads', quality='best'):
    """
    Download YouTube video to specified directory
    
    Args:
        url: YouTube video URL
        output_path: Output directory path (default: 'downloads')
        quality: Video quality ('best', '720p', '480p', '360p')
    """
    try:
        # Create output directory if it doesn't exist
        if not os.path.exists(output_path):
            os.makedirs(output_path)
            print(f"Created output directory: {output_path}")
        
        print(f"Processing URL: {url}")
        
        # Configure format based on quality preference
        if quality == 'best':
            format_spec = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
        elif quality == '720p':
            format_spec = 'bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720][ext=mp4]/best[height<=720]'
        elif quality == '480p':
            format_spec = 'bv*[height<=480][ext=mp4]+ba[ext=m4a]/b[height<=480][ext=mp4]/best[height<=480]'
        elif quality == '360p':
            format_spec = 'bv*[height<=360][ext=mp4]+ba[ext=m4a]/b[height<=360][ext=mp4]/best[height<=360]'
        else:
            format_spec = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
        
        # Configure yt-dlp options
        ydl_opts = {
            'format': format_spec,
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'progress_hooks': [progress_hook],
            'noplaylist': True,
        }
        
        # Get video info and download
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            print(f"\nTitle: {info['title']}")
            print(f"Duration: {info['duration']} seconds")
            print(f"Quality: {quality}")
            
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
        print("\n✓ File downloaded, processing...")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Download YouTube videos',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python download_video.py https://www.youtube.com/watch?v=VIDEO_ID
  python download_video.py https://www.youtube.com/watch?v=VIDEO_ID --quality 720p
  python download_video.py https://www.youtube.com/watch?v=VIDEO_ID --output ~/Videos
        """
    )
    parser.add_argument('url', help='YouTube video URL')
    parser.add_argument('--output', '-o', default='downloads', 
                       help='Output directory path (default: downloads)')
    parser.add_argument('--quality', '-q', 
                       choices=['best', '720p', '480p', '360p'],
                       default='best',
                       help='Video quality preference (default: best)')
    
    args = parser.parse_args()
    
    success = download_video(args.url, args.output, args.quality)
    sys.exit(0 if success else 1)
