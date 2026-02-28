import os
import whisper
import torch
import tqdm
import time
from moviepy import VideoFileClip
from datetime import timedelta
from PyQt6.QtCore import QThread, pyqtSignal

def format_time(seconds, format_type="srt"):
    """Format time for transcription output"""
    td = timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    millis = int(td.microseconds / 1000)
    
    if format_type == "srt":
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    else:
        total_mins = hours * 60 + minutes
        return f"[{total_mins:02d}:{secs:02d}]"

class TranscriptionThread(QThread):
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, video_paths, model_path, output_format, language, combine_output, device, keep_audio=False, output_path=None):
        super().__init__()
        self.video_paths = video_paths
        self.model_path = model_path
        self.output_format = output_format
        self.language = language if language != "Auto" else None
        self.combine_output = combine_output
        self.device = device
        self.keep_audio = keep_audio
        self.output_path = output_path
        self.is_running = True

    def run(self):
        try:
            total_videos = len(self.video_paths)
            temp_dir = "Audio_Output"
            if not os.path.exists(temp_dir):
                os.makedirs(temp_dir)
            
            self.progress.emit(0, f"Loading Whisper model ({self.device.upper()})...")
            model = whisper.load_model(self.model_path, device=self.device)

            combined_file = None
            if self.combine_output and self.video_paths:
                if self.output_path:
                    output_file = self.output_path
                else:
                    base_name = os.path.splitext(self.video_paths[0])[0]
                    output_file = f"{base_name}_combined.{self.output_format.lower()}"
                combined_file = open(output_file, "w", encoding="utf-8")

            original_tqdm = tqdm.tqdm

            for idx, video_path in enumerate(self.video_paths):
                if not self.is_running: break

                base_prog = (idx / total_videos) * 100
                vid_prog_scale = 100 / total_videos
                
                def emit_prog(p, msg):
                    self.progress.emit(int(base_prog + (p * vid_prog_scale / 100)), msg)

                temp_audio_path = os.path.join(temp_dir, f"temp_cache_{idx}.mp3")
                
                # Extract Audio
                emit_prog(10, f"Extracting audio: {os.path.basename(video_path)}")
                video = VideoFileClip(video_path)
                video.audio.write_audiofile(temp_audio_path, bitrate="192k", logger=None)
                video.close()

                # Transcribe
                emit_prog(35, f"Transcribing: {os.path.basename(video_path)}")
                
                _parent = self
                class ProgressProxy(original_tqdm):
                    def __init__(self, *args, **kwargs):
                        super().__init__(*args, **kwargs)
                        self.last_emit_time = 0

                    def update(self, n=1):
                        super().update(n)
                        current_time = time.time()
                        # Throttle updates to 10Hz
                        if self.total and (current_time - self.last_emit_time > 0.1 or self.n == self.total):
                            self.last_emit_time = current_time
                            percentage = 35 + (self.n / self.total) * 55
                            d = self.format_dict
                            meter = self.format_meter(**d)
                            detail = meter.split('|')[-1].strip() if '|' in meter else meter
                            overall_p = int(base_prog + (percentage * vid_prog_scale / 100))
                            _parent.progress.emit(overall_p, f"PROGRESS_UPDATE:Transcribing [{idx+1}/{total_videos}]: {detail}")

                # Implementation of Monkey Patching: Divert tqdm to our proxy
                tqdm.tqdm = ProgressProxy
                try:
                    result = model.transcribe(
                        temp_audio_path,
                        language=self.language,
                        initial_prompt="这是一段技术教程视频，包含中英文术语。",
                        verbose=False
                    )
                finally:
                    tqdm.tqdm = original_tqdm
                
                # Write Output
                emit_prog(90, f"Saving output: {os.path.basename(video_path)}")
                
                out_f = combined_file if self.combine_output else None
                if not self.combine_output:
                    file_ext = self.output_format.lower()
                    video_filename = os.path.basename(video_path)
                    name_no_ext = os.path.splitext(video_filename)[0]
                    
                    if self.output_path and os.path.isdir(self.output_path):
                        output_file = os.path.join(self.output_path, f"{name_no_ext}.{file_ext}")
                    else:
                        output_file = os.path.splitext(video_path)[0] + f".{file_ext}"
                        
                    out_f = open(output_file, "w", encoding="utf-8")

                try:
                    # Use the actual filename on disk to ensure the title matches the processed content
                    video_filename = os.path.basename(video_path)
                    video_title = os.path.splitext(video_filename)[0]

                    if self.output_format.lower() == "md":
                        # 如果是合并输出模式且不是第一个视频，添加双换行分隔 
                        if self.combine_output and idx > 0:
                            out_f.write("\n\n---\n\n") 
                        # 写入一级标题 
                        out_f.write(f"# {video_title}\n\n")

                    for i, segment in enumerate(result['segments'], start=1):
                        start_time = segment['start']
                        text = segment['text'].strip()
                        
                        if self.output_format.lower() == "srt":
                            out_f.write(f"{i}\n")
                            out_f.write(f"{format_time(start_time, 'srt')} --> {format_time(segment['end'], 'srt')}\n")
                            out_f.write(f"{text}\n\n")
                        elif self.output_format.lower() == "md":
                            # Markdown 格式：加粗时间戳并分段 
                            out_f.write(f"**{format_time(start_time, 'txt')}** {text}\n\n")
                        else:
                            out_f.write(f"{format_time(start_time, 'txt')} {text}\n")
                finally:
                    if not self.combine_output:
                        out_f.close()

                if not self.keep_audio and os.path.exists(temp_audio_path):
                    os.remove(temp_audio_path)

            if self.combine_output and combined_file:
                combined_file.close()

            self.progress.emit(100, "Done!")
            # 无论是否合并模式，如果只处理了一个视频，则返回该文件路径以供 Workflow 模式合并使用
            if self.combine_output or len(self.video_paths) == 1:
                self.finished.emit(output_file)
            else:
                self.finished.emit("Multiple files saved in their respective directories.")

        except Exception as e:
            self.error.emit(str(e))
            if 'original_tqdm' in locals():
                tqdm.tqdm = original_tqdm