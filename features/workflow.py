import os
import shutil
from PyQt6.QtCore import QThread, pyqtSignal
from .scraper import ScraperThread
from .transcription import TranscriptionThread

class WorkflowThread(QThread):
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, url, model_path, output_format, language, device, combine_output=False, keep_video=False, keep_audio=False, output_path=None):
        super().__init__()
        self.url = url
        self.model_path = model_path
        self.output_format = output_format
        self.language = language
        self.device = device
        self.combine_output = combine_output
        self.keep_video = keep_video
        self.keep_audio = keep_audio
        self.output_path = output_path
        self.temp_dir = "Workflow_Temp"

    def run(self):
        urls = [self.url] if isinstance(self.url, str) else self.url
        total_tasks = len(urls)
        master_output_path = None
        
        try:
            if not os.path.exists(self.temp_dir):
                os.makedirs(self.temp_dir)

            for i, current_url in enumerate(urls):
                task_prefix = f"🚀 [Task {i+1}/{total_tasks}] "
                task_base = (i / total_tasks) * 100
                task_weight = 100 / total_tasks
                
                # Phase 1: Scraping
                scraper = ScraperThread(current_url, self.temp_dir)
                downloaded_file = None
                def on_scrape_done(path):
                    nonlocal downloaded_file
                    downloaded_file = path
                
                scraper.finished.connect(on_scrape_done)
                def handle_scrape_prog(p, m):
                    global_p = int(task_base + (p * 0.3 * task_weight / 100))
                    self.progress.emit(global_p, f"PROGRESS_UPDATE:{task_prefix}[{p}%] {m}")
                
                scraper.progress.connect(handle_scrape_prog)
                scraper.run()
                
                if not downloaded_file or not os.path.exists(downloaded_file):
                    raise Exception(f"Download failed for {current_url}")

                # Phase 2: Transcription
                transcriber = TranscriptionThread(
                    [downloaded_file], 
                    self.model_path, 
                    self.output_format, 
                    self.language, 
                    False, 
                    self.device,
                    keep_audio=self.keep_audio
                )
                
                last_output_file = None
                def on_trans_done(path):
                    nonlocal last_output_file
                    last_output_file = path

                def handle_trans_prog(p, m):
                    global_p = int(task_base + (30 * task_weight / 100) + (p * 0.6 * task_weight / 100))
                    if m.startswith("PROGRESS_UPDATE:"):
                        clean_m = m.replace("PROGRESS_UPDATE:", "").replace(f"[{i+1}/{total_tasks}]:", "").strip()
                        self.progress.emit(global_p, f"PROGRESS_UPDATE:{task_prefix}[{p}%] {clean_m}")
                    else:
                        self.progress.emit(global_p, f"{task_prefix}[{p}%] {m}")

                transcriber.progress.connect(handle_trans_prog)
                transcriber.finished.connect(on_trans_done)
                transcriber.run()

                # Handle Content Merging if Combined mode is on
                if self.combine_output and last_output_file and os.path.exists(last_output_file):
                    if not master_output_path:
                        if self.output_path:
                            master_output_path = self.output_path
                        else:
                            file_name = os.path.basename(last_output_file)
                            base, ext = os.path.splitext(file_name)
                            master_output_path = f"{base}_combined{ext}"
                        shutil.copy2(last_output_file, master_output_path)
                    else:
                        with open(master_output_path, "a", encoding="utf-8") as master_f:
                            if self.output_format.lower() == "md":
                                master_f.write("\n\n---\n\n")
                            elif self.output_format.lower() == "srt":
                                master_f.write("\n")
                            
                            with open(last_output_file, "r", encoding="utf-8") as slave_f:
                                master_f.write(slave_f.read())
                    
                    # Remove the individual transcription file as it's now in master
                    os.remove(last_output_file)

                # Phase 3: Cleanup
                self.progress.emit(int((i/total_tasks)*100 + 95), task_prefix + "Cleaning up...")
                if not self.keep_video and os.path.exists(downloaded_file):
                    os.remove(downloaded_file)
            
            self.progress.emit(100, "Workflow Complete!")
            self.finished.emit(f"Success: Processed {total_tasks} videos.")

        except Exception as e:
            self.error.emit(str(e))
        finally:
            if os.path.exists(self.temp_dir) and not os.listdir(self.temp_dir):
                os.rmdir(self.temp_dir)