import yt_dlp


def download_bilibili_video(url, output_path, audio_only=False, audio_format='wav'):
    ydl_opts = {
        'format': 'bestaudio/best' if audio_only else 'bestvideo+bestaudio/best',
        'outtmpl': f'{output_path}/%(title)s.%(ext)s',
        'logger': MyLogger(),
        'progress_hooks': [my_hook],
    }

    # Add postprocessors for audio extraction and conversion when audio_only is True
    if audio_only:
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': audio_format,
            'preferredquality': '192',
        }]

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info_dict = ydl.extract_info(url, download=False)
        formats = info_dict.get('formats', [info_dict])
        print("Available formats:")
        for f in formats:
            format_note = f.get('format_note', 'No note')
            print(f"{f['format_id']}: {f['ext']} - {format_note}")
        ydl.download([url])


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


if __name__ == "__main__":
    video_url = "https://www.bilibili.com/video/BV1oNCPBmESU/?spm_id_from=333.1391.0.0"
    output_directory = "."  # 当前目录
    download_bilibili_video(video_url, output_directory, audio_only=False) 