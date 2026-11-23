#!/usr/bin/env python3
"""
主脚本：根据用户输入决定下载视频还是音频
"""
import sys
import subprocess
import re


def extract_url(text):
    """从文本中提取B站视频URL"""
    # 匹配B站视频URL模式
    pattern = r'https?://(?:www\.)?bilibili\.com/video/[^\s]+'
    match = re.search(pattern, text)
    if match:
        return match.group(0)
    return None


def determine_download_type(prompt):
    """根据prompt判断是下载视频还是音频"""
    prompt_lower = prompt.lower()
    
    # 音频关键词
    audio_keywords = ['音频', 'audio', '声音', 'sound', '音乐', 'music', 'wav', 'mp3', 'm4a']
    # 视频关键词
    video_keywords = ['视频', 'video', '完整', 'full', '全部']
    
    # 检查是否明确指定音频
    if any(keyword in prompt_lower for keyword in audio_keywords):
        return 'audio'
    
    # 检查是否明确指定视频
    if any(keyword in prompt_lower for keyword in video_keywords):
        return 'video'
    
    # 默认下载视频
    return 'video'


def main():
    if len(sys.argv) < 2:
        print("用法: python main.py <prompt>")
        print("\n示例:")
        print("  python main.py '下载这个视频 https://www.bilibili.com/video/BV1xxx'")
        print("  python main.py '下载音频 https://www.bilibili.com/video/BV1xxx'")
        print("  python main.py '下载这个视频的音频部分 https://www.bilibili.com/video/BV1xxx'")
        sys.exit(1)
    
    prompt = ' '.join(sys.argv[1:])
    
    # 提取URL
    url = extract_url(prompt)
    if not url:
        print("错误: 未找到B站视频URL")
        print("请在prompt中包含B站视频链接，例如: https://www.bilibili.com/video/BV1xxx")
        sys.exit(1)
    
    # 判断下载类型
    download_type = determine_download_type(prompt)
    
    print(f"检测到URL: {url}")
    print(f"下载类型: {'音频' if download_type == 'audio' else '视频'}")
    print("-" * 50)
    
    # 调用对应的脚本
    if download_type == 'audio':
        # 尝试从prompt中提取音频格式
        audio_format = 'wav'  # 默认格式
        if 'mp3' in prompt.lower():
            audio_format = 'mp3'
        elif 'm4a' in prompt.lower():
            audio_format = 'm4a'
        
        script = ['python3', 'download_audio.py', url, '.', audio_format]
    else:
        script = ['python3', 'download_video.py', url, '.']
    
    try:
        subprocess.run(script, check=True)
    except subprocess.CalledProcessError as e:
        print(f"错误: 下载失败 (退出码: {e.returncode})")
        sys.exit(1)
    except FileNotFoundError:
        print("错误: 找不到下载脚本文件")
        print("请确保 download_video.py 和 download_audio.py 文件存在")
        sys.exit(1)


if __name__ == "__main__":
    main()

