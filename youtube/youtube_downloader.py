import yt_dlp
import os
import argparse

def download_video(url, output_path='.', format='video'):
    """
    下载YouTube视频到指定目录
    format: 'video' - 下载视频, 'audio' - 仅下载音频
    """
    try:
        print(f"正在处理URL: {url}")
        
        # 配置yt-dlp选项
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best' if format == 'video' else 'bestaudio/best',
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'progress_hooks': [progress_hook],
            'noplaylist': True,
        }
        
        if format == 'audio':
            ydl_opts.update({
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        
        # 获取视频信息
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            print(f"\n标题: {info['title']}")
            print(f"时长: {info['duration']} 秒")
            
            # 显示可用格式
            print("\n可用的格式:")
            for f in info['formats']:
                format_note = f.get('format_note', '')
                resolution = f.get('resolution', 'N/A')
                ext = f.get('ext', '')
                print(f"- {format_note} ({ext}) - {resolution}")
            
            print(f"\n开始下载到: {output_path}")
            ydl.download([url])
        
        print(f"\n下载完成！文件已保存到: {output_path}")
        
    except Exception as e:
        print(f"下载出错: {str(e)}")
        print(f"错误类型: {type(e).__name__}")

def progress_hook(d):
    if d['status'] == 'downloading':
        if 'total_bytes' in d:
            percentage = (d['downloaded_bytes'] / d['total_bytes']) * 100
            print(f"下载进度: {percentage:.1f}%", end='\r')
    elif d['status'] == 'finished':
        print("\n文件下载完成，正在处理...")

def download_playlist(url, output_path='downloads'):
    """
    下载整个播放列表
    """
    try:
        # 创建输出目录
        if not os.path.exists(output_path):
            os.makedirs(output_path)
            
        # 配置yt-dlp选项
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(output_path, '%(playlist_title)s/%(title)s.%(ext)s'),
            'progress_hooks': [progress_hook],
        }
        
        # 下载播放列表
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            print(f"开始下载播放列表: {info['title']}")
            print(f"共有 {len(info['entries'])} 个视频")
            
            ydl.download([url])
            
        print("播放列表下载完成！")
        
    except Exception as e:
        print(f"下载播放列表出错: {str(e)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='下载YouTube视频或播放列表')
    parser.add_argument('url', help='YouTube视频或播放列表的URL')
    parser.add_argument('--playlist', action='store_true', help='是否下载整个播放列表')
    parser.add_argument('--output', '-o', default='.', help='输出目录路径')
    parser.add_argument('--format', '-f', choices=['video', 'audio'], default='video',
                      help='下载格式：video-视频，audio-仅音频(MP3)')
    
    args = parser.parse_args()
    
    if args.playlist:
        download_playlist(args.url, args.output)
    else:
        download_video(args.url, args.output, args.format) 