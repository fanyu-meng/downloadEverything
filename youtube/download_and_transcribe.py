import yt_dlp
import os
import subprocess
import json
import whisper
import time
import re

def download_video(url, output_path='.', format_type='video'):
    """
    Download YouTube video
    :param url: YouTube video URL
    :param output_path: Output directory
    :param format_type: 'video' or 'audio'
    :return: Path to downloaded file
    """
    try:
        print(f"Processing URL: {url}")
        
        # Create output directory if it doesn't exist
        if not os.path.exists(output_path):
            os.makedirs(output_path)
            print(f"Created output directory: {output_path}")
        
        # Configure yt-dlp options
        ydl_opts = {
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'quiet': False,
        }
        
        if format_type == 'audio':
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:  # video
            ydl_opts.update({
                'format': 'bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best',
            })
        
        # Download video and extract info
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            video_title = info['title']
            
            # Construct file path
            if format_type == 'video':
                file_path = os.path.join(output_path, f"{video_title}.mp4")
            else:
                file_path = os.path.join(output_path, f"{video_title}.mp3")
            
            return file_path
            
    except Exception as e:
        print(f"Error during download: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        return None

def extract_audio_from_video(video_path, output_path=None):
    """
    Extract audio from video file
    :param video_path: Path to video file
    :param output_path: Path for output audio file (optional)
    :return: Path to audio file
    """
    if not output_path:
        output_path = os.path.splitext(video_path)[0] + ".mp3"
    
    try:
        print(f"Extracting audio from: {os.path.basename(video_path)}")
        
        # Use FFmpeg to extract audio
        command = [
            "ffmpeg", 
            "-i", video_path, 
            "-q:a", "0", 
            "-map", "a", 
            output_path,
            "-y"  # Overwrite if exists
        ]
        
        subprocess.run(command, check=True, capture_output=True)
        print(f"Audio extracted to: {output_path}")
        return output_path
        
    except Exception as e:
        print(f"Error extracting audio: {str(e)}")
        return None

def transcribe_audio(audio_path, output_txt_path=None, model_size="base"):
    """
    Transcribe audio using Whisper
    :param audio_path: Path to audio file
    :param output_txt_path: Path for output text file (optional)
    :param model_size: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
    :return: Transcription text and path to saved text file
    """
    if not output_txt_path:
        output_txt_path = os.path.splitext(audio_path)[0] + "_transcript.txt"
    
    try:
        print(f"Transcribing audio: {os.path.basename(audio_path)}")
        print(f"Loading Whisper model ({model_size})...")
        
        # Load Whisper model
        start_time = time.time()
        model = whisper.load_model(model_size)
        print(f"Model loaded in {time.time() - start_time:.2f} seconds")
        
        # Transcribe audio
        print("Starting transcription (this may take a while)...")
        start_time = time.time()
        result = model.transcribe(audio_path)
        print(f"Transcription completed in {time.time() - start_time:.2f} seconds")
        
        # Get transcription text
        transcription = result["text"]
        
        # Write to file
        with open(output_txt_path, 'w', encoding='utf-8') as txt_file:
            txt_file.write(transcription)
        
        print(f"Transcript saved to: {output_txt_path}")
        return transcription, output_txt_path
        
    except Exception as e:
        print(f"Error transcribing audio: {str(e)}")
        return None, None

def format_transcript_as_markdown(transcript_text, output_md_path=None):
    """
    Format transcript with sentences on separate lines and save as markdown
    :param transcript_text: The transcribed text
    :param output_md_path: Path for output markdown file
    :return: Path to saved markdown file
    """
    try:
        print("Formatting transcript with sentences on separate lines...")
        
        # First, try to split by common punctuation
        sentence_endings = r'([。！？!?；;,，])'
        parts = re.split(sentence_endings, transcript_text)
        
        # Rebuild sentences with their punctuation
        sentences = []
        current_sentence = ""
        
        for i, part in enumerate(parts):
            if part is None or part == "":
                continue
            elif re.match(sentence_endings, part):
                # This is punctuation, add it to current sentence and complete it
                current_sentence += part
                if current_sentence.strip():
                    sentences.append(current_sentence.strip())
                current_sentence = ""
            else:
                # This is text content, add it to current sentence
                current_sentence += part
        
        # Add any remaining content
        if current_sentence.strip():
            sentences.append(current_sentence.strip())
        
        # For any sentences that are still too long, break them into chunks
        # but try to keep phrases together
        max_line_length = 100  # Maximum characters per line
        final_lines = []
        
        for sentence in sentences:
            if len(sentence) <= max_line_length:
                final_lines.append(sentence)
            else:
                # Break long sentences into smaller chunks
                chunks = []
                words = sentence.split()
                current_chunk = ""
                
                for word in words:
                    if len(current_chunk) + len(word) + 1 <= max_line_length:
                        if current_chunk:
                            current_chunk += " " + word
                        else:
                            current_chunk = word
                    else:
                        chunks.append(current_chunk)
                        current_chunk = word
                
                if current_chunk:
                    chunks.append(current_chunk)
                    
                final_lines.extend(chunks)
        
        # Create markdown content with lines separated by newlines
        formatted_text = "\n".join(final_lines)
        
        # Write to markdown file
        if output_md_path:
            with open(output_md_path, 'w', encoding='utf-8') as md_file:
                md_file.write(formatted_text)
            print(f"Formatted transcript saved to: {output_md_path}")
            
        return formatted_text, output_md_path
        
    except Exception as e:
        print(f"Error formatting transcript: {str(e)}")
        return None, None

if __name__ == "__main__":
    # YouTube video URL
    video_url = "https://www.youtube.com/watch?v=vhNujgPvIdw&list=RDvhNujgPvIdw&start_radio=1"
    
    # Create downloads directory
    output_dir = "downloads"
    
    print("=== YouTube Audio Downloader ===")
    print(f"Downloading audio from: {video_url}")
    
    # Download audio only
    audio_path = download_video(
        url=video_url,
        output_path=output_dir,
        format_type='audio'  # Changed to audio
    )
    
    if audio_path and os.path.exists(audio_path):
        print(f"\nAudio downloaded successfully: {os.path.basename(audio_path)}")
        print(f"File saved at: {audio_path}")
    else:
        print("\nAudio download failed.")
    
    print("\n=== Process completed ===") 