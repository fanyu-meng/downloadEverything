import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import yt_dlp
import os
import threading
import queue
import time

class YouTubeDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube 下载器")
        self.root.geometry("500x350")
        
        # 创建更新队列
        self.update_queue = queue.Queue()
        
        # 创建主框架
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # URL输入
        url_frame = ttk.Frame(main_frame)
        url_frame.pack(fill=tk.X, pady=5)
        ttk.Label(url_frame, text="YouTube URL:").pack(side=tk.LEFT)
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(url_frame, textvariable=self.url_var)
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # 下载格式选择
        format_frame = ttk.Frame(main_frame)
        format_frame.pack(fill=tk.X, pady=5)
        ttk.Label(format_frame, text="下载格式:").pack(side=tk.LEFT)
        self.format_var = tk.StringVar(value="video")
        ttk.Radiobutton(format_frame, text="视频", variable=self.format_var, value="video").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(format_frame, text="音频", variable=self.format_var, value="audio").pack(side=tk.LEFT)
        
        # 输出路径
        path_frame = ttk.Frame(main_frame)
        path_frame.pack(fill=tk.X, pady=5)
        ttk.Label(path_frame, text="保存位置:").pack(side=tk.LEFT)
        self.output_var = tk.StringVar(value=os.path.expanduser("~/Downloads"))
        self.output_entry = ttk.Entry(path_frame, textvariable=self.output_var)
        self.output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(path_frame, text="浏览", command=self.browse_output).pack(side=tk.LEFT)
        
        # 进度显示框架
        progress_frame = ttk.LabelFrame(main_frame, text="下载进度", padding="5")
        progress_frame.pack(fill=tk.X, pady=10)
        
        # 状态显示
        self.status_var = tk.StringVar(value="准备就绪")
        ttk.Label(progress_frame, textvariable=self.status_var).pack(fill=tk.X)
        
        # 进度条
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            length=300,
            mode='determinate'
        )
        self.progress_bar.pack(fill=tk.X, pady=5)
        
        # 下载速度和大小信息
        self.speed_var = tk.StringVar(value="")
        ttk.Label(progress_frame, textvariable=self.speed_var).pack(fill=tk.X)
        
        # 下载按钮
        self.download_btn = ttk.Button(main_frame, text="开始下载", command=self.start_download)
        self.download_btn.pack(pady=10)
        
        # 开始GUI更新检查
        self.check_queue()
    
    def check_queue(self):
        """检查更新队列并更新GUI"""
        try:
            while True:  # 处理队列中的所有更新
                update = self.update_queue.get_nowait()
                if isinstance(update, dict):
                    self.progress_bar['value'] = update.get('progress', 0)
                    self.status_var.set(update.get('status', ''))
                    self.speed_var.set(update.get('speed', ''))
                self.update_queue.task_done()
        except queue.Empty:
            pass
        finally:
            # 每100ms检查一次队列
            self.root.after(100, self.check_queue)
    
    def browse_output(self):
        directory = filedialog.askdirectory(initialdir=self.output_var.get())
        if directory:
            self.output_var.set(directory)
    
    def show_message(self, title, message, is_error=False):
        """在主线程中显示消息框"""
        self.update_queue.put({
            'status': message,
            'progress': 0 if is_error else 100
        })
        self.root.after(0, lambda: messagebox.showerror(title, message) if is_error else messagebox.showinfo(title, message))

    def update_progress(self, d):
        """更新下载进度"""
        try:
            if d['status'] == 'downloading':
                # 计算下载进度
                total = d.get('total_bytes', 0) or d.get('total_bytes_estimate', 0)
                downloaded = d.get('downloaded_bytes', 0)
                
                if total > 0:
                    # 计算进度和速度信息
                    progress = (downloaded / total) * 100
                    speed = d.get('speed', 0)
                    
                    # 准备显示文本
                    status_text = f"正在下载... {progress:.1f}%"
                    if speed:
                        speed_str = f"{speed/1024/1024:.1f} MB/s"
                        size_str = f"{downloaded/1024/1024:.1f}MB / {total/1024/1024:.1f}MB"
                        speed_text = f"下载速度: {speed_str} | 大小: {size_str}"
                    else:
                        speed_text = f"已下载: {downloaded/1024/1024:.1f}MB / {total/1024/1024:.1f}MB"
                    
                    # 将更新放入队列
                    self.update_queue.put({
                        'progress': progress,
                        'status': status_text,
                        'speed': speed_text
                    })
            
            elif d['status'] == 'finished':
                self.update_queue.put({
                    'progress': 100,
                    'status': "处理中...",
                    'speed': ""
                })
                
        except Exception as e:
            print(f"进度更新错误: {str(e)}")

    def download(self):
        try:
            url = self.url_var.get()
            output_path = self.output_var.get()
            format_type = self.format_var.get()
            
            if not url:
                self.show_message("错误", "请输入YouTube URL", True)
                return
            
            # 重置进度
            self.update_queue.put({
                'progress': 0,
                'status': "准备下载...",
                'speed': ""
            })
            
            # 配置yt-dlp选项
            ydl_opts = {
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best' if format_type == 'video' else 'bestaudio[ext=m4a]',
                'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
                'progress_hooks': [self.update_progress],
                'quiet': True,
            }
            
            if format_type == 'audio':
                ydl_opts.update({
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                })
            
            # 下载视频
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            self.update_queue.put({
                'progress': 100,
                'status': "下载完成！",
                'speed': ""
            })
            self.show_message("成功", "下载完成！")
            
        except Exception as e:
            self.show_message("错误", str(e), True)
        
        finally:
            self.root.after(0, lambda: self.download_btn.configure(state='normal'))
    
    def start_download(self):
        self.download_btn['state'] = 'disabled'
        thread = threading.Thread(target=self.download)
        thread.daemon = True
        thread.start()

if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeDownloaderApp(root)
    root.mainloop() 