import yt_dlp
import os
import subprocess
import json

def embed_subtitles(video_path, subtitle_paths, output_path):
    """
    将字幕嵌入到视频中
    :param video_path: 视频文件路径
    :param subtitle_paths: 字幕文件路径字典 {'en': 'path.en.vtt', 'zh-Hans': 'path.zh-Hans.vtt'}
    :param output_path: 输出文件路径
    """
    try:
        # 构建 FFmpeg 命令
        command = ['ffmpeg', '-i', video_path]
        
        print("\n开始处理字幕...")
        print(f"- 视频文件: {os.path.basename(video_path)}")
        
        # 添加字幕输入
        map_options = []
        metadata_options = []
        for idx, (lang, sub_path) in enumerate(subtitle_paths.items(), start=1):
            print(f"- 添加{lang}字幕: {os.path.basename(sub_path)}")
            command.extend(['-i', sub_path])
            map_options.extend(['-map', f'{idx}:s'])
            metadata_options.extend(['-metadata:s:s:' + str(idx-1), f'language={lang}'])
        
        # 添加原始视频流
        command.extend(['-map', '0:v', '-map', '0:a'])
        # 添加字幕映射和元数据
        command.extend(map_options)
        command.extend(metadata_options)
        # 设置编码器和其他选项
        command.extend([
            '-c:v', 'copy',  # 复制视频流
            '-c:a', 'copy',  # 复制音频流
            '-c:s', 'mov_text',  # 使用 MOV text 格式的字幕
            output_path
        ])
        
        print("\n正在合并视频和字幕...")
        result = subprocess.run(command, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ 字幕嵌入成功！")
            return True
        else:
            print(f"✗ 字幕嵌入失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"✗ 字幕嵌入过程出错: {str(e)}")
        return False

def download_video_with_subs(url, output_path='.', format_type='video', format_spec=None, langs=['en', 'zh-Hans']):
    """
    下载YouTube视频和字幕
    :param url: YouTube视频URL
    :param output_path: 输出路径
    :param format_type: 'video' 或 'audio'
    :param format_spec: 视频格式规格
    :param langs: 字幕语言代码列表
    """
    try:
        print(f"正在处理URL: {url}")
        
        # 配置yt-dlp选项
        ydl_opts = {
            'format': format_spec if format_spec else 'bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best',
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': langs,
            'subtitlesformat': 'vtt',
            'progress_hooks': [on_progress],
            'quiet': True,  # 减少不必要的输出
            'no_warnings': True,  # 减少警告信息
        }
        
        if format_type == 'audio':
            ydl_opts.update({
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        
        # 获取视频信息和下载
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            video_title = info['title']
            
            # 构建文件路径
            video_path = os.path.join(output_path, f"{video_title}.mp4")
            subtitle_paths = {}
            for lang in langs:
                sub_path = os.path.join(output_path, f"{video_title}.{lang}.vtt")
                if os.path.exists(sub_path):
                    subtitle_paths[lang] = sub_path
            
            # 构建带字幕的输出文件路径
            output_video_path = os.path.join(output_path, f"{video_title}_with_subs.mp4")
            
            # 嵌入字幕
            if subtitle_paths:
                if embed_subtitles(video_path, subtitle_paths, output_video_path):
                    print(f"\n处理完成！最终文件已保存到: {output_video_path}")
                    print("该文件包含以下字幕轨道：")
                    for lang in subtitle_paths.keys():
                        print(f"- {lang}")
                else:
                    print("\n字幕嵌入失败，但原始文件仍然可用。")
            else:
                print("\n未找到字幕文件，跳过字幕嵌入步骤。")
        
    except Exception as e:
        print(f"下载出错: {str(e)}")
        print(f"错误类型: {type(e).__name__}")

def on_progress(d):
    """显示下载进度"""
    if d['status'] == 'downloading':
        total = d.get('total_bytes', 0) or d.get('total_bytes_estimate', 0)
        downloaded = d.get('downloaded_bytes', 0)
        
        if total > 0:
            percentage = (downloaded / total) * 100
            speed = d.get('speed', 0)
            
            # 计算进度条
            bar_length = 30
            filled_length = int(bar_length * downloaded // total)
            bar = '=' * filled_length + '-' * (bar_length - filled_length)
            
            # 计算剩余时间
            if speed:
                eta = (total - downloaded) / speed
                eta_str = f"{int(eta//60)}分{int(eta%60)}秒"
                speed_str = f"{speed/1024/1024:.1f}MB/s"
                print(f"\r下载进度: [{bar}] {percentage:.1f}% | {speed_str} | 预计剩余: {eta_str}", end='')
            else:
                print(f"\r下载进度: [{bar}] {percentage:.1f}%", end='')
        else:
            downloaded_mb = downloaded/1024/1024
            print(f"\r已下载: {downloaded_mb:.1f}MB", end='')
            
    elif d['status'] == 'finished':
        print("\n文件下载完成，正在处理...")

if __name__ == "__main__":
    print("=== YouTube 视频下载器启动 ===")
    print("支持下载视频和自动字幕")
    
    # 让用户输入视频URL
    video_url = input("\n请输入YouTube视频URL: ").strip()
    if not video_url:
        video_url = "https://www.youtube.com/watch?v=gY4Z-9QlZ64"  # 默认视频
        print(f"使用默认视频URL: {video_url}")
    
    # 选择视频质量
    print("\n请选择视频质量:")
    print("1. 最高质量 (耗时最长)")
    print("2. 中等质量 (推荐)")
    print("3. 较低质量 (最快)")
    quality = input("请选择 (1-3，默认2): ").strip() or "2"
    
    # 根据选择设置视频格式
    if quality == "1":
        format_spec = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
    elif quality == "2":
        format_spec = 'bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720][ext=mp4]/best[height<=720]'
    else:
        format_spec = 'bv*[height<=480][ext=mp4]+ba[ext=m4a]/b[height<=480][ext=mp4]/best[height<=480]'
    
    # 创建下载目录
    output_dir = "downloads"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"\n创建下载目录: {output_dir}")
    
    print("\n开始下载过程...")
    # 下载视频和字幕
    download_video_with_subs(
        url=video_url,
        output_path=output_dir,
        format_type='video',
        format_spec=format_spec,  # 传入选择的格式
        langs=['en', 'zh-Hans']
    )
    
    print("\n=== 程序运行结束 ===") 
