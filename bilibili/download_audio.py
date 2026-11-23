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
        print('Done downloading, now converting ...')


def download_bilibili_audio(url, output_path='.', audio_format='wav'):
    """下载B站视频的音频部分"""
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': f'{output_path}/%(title)s.%(ext)s',
        'logger': MyLogger(),
        'progress_hooks': [my_hook],
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': audio_format,
            'preferredquality': '192',
        }]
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
        print("Usage: python download_audio.py <bilibili_url> [output_directory] [audio_format]")
        print("Supported audio formats: wav, mp3, m4a, etc.")
        sys.exit(1)
    
    video_url = sys.argv[1]
    output_directory = sys.argv[2] if len(sys.argv) > 2 else "."
    audio_format = sys.argv[3] if len(sys.argv) > 3 else "wav"
    
    print(f"开始下载音频: {video_url}")
    download_bilibili_audio(video_url, output_directory, audio_format)

