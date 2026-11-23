import yt_dlp
import sys


class MyLogger:
    def debug(self, msg):
        print(msg)

    def warning(self, msg):
        print(msg)

    def error(self, msg):
        print(msg)


def my_hook(d):
    if d['status'] == 'finished':
        print('Done downloading!')


def download_bilibili_video(url, output_path='.'):
    """下载B站视频（完整视频文件）"""
    ydl_opts = {
        'format': 'bv*+ba/bestvideo*+bestaudio/best',
        'merge_output_format': 'mkv',
        'outtmpl': f'{output_path}/%(title)s.%(ext)s',
        'logger': MyLogger(),
        'progress_hooks': [my_hook],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info_dict = ydl.extract_info(url, download=False)
        formats = info_dict.get('formats', [info_dict])
        print("Available formats:")
        for f in formats:
            format_note = f.get('format_note', 'No note')
            print(f"{f['format_id']}: {f['ext']} - {format_note}")
        ydl.download([url])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python download_video.py <bilibili_url> [output_directory]")
        sys.exit(1)
    
    video_url = sys.argv[1]
    output_directory = sys.argv[2] if len(sys.argv) > 2 else "."
    
    print(f"开始下载视频: {video_url}")
    download_bilibili_video(video_url, output_directory)

