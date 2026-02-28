import os
import re
import json
from PyQt6.QtCore import QThread, pyqtSignal
# Note: Requires yt-dlp installed (pip install yt-dlp)
try:
    import yt_dlp
except ImportError:
    yt_dlp = None

import urllib.request

class MetadataThread(QThread):
    info_found = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, url):
        super().__init__()
        self.url = url

    def run(self):
        # Engine 1: Bilibili Custom API
        # Only trigger for Bilibili links to use high-performance API
        if "bilibili.com" in self.url:
            bili_data = self.check_bilibili()
            if bili_data:
                self.info_found.emit(bili_data)
                return

        # Engine 2: yt-dlp Generalist
        if not yt_dlp:
            self.error.emit("yt-dlp not installed.")
            return
        try:
            # extract_flat=True allows us to see playlist entries without fetching every single video's full metadata immediately
            ydl_opts = {
                'quiet': True, 
                'skip_download': True, 
                'extract_flat': 'in_playlist',
                'ignoreerrors': True  # Continue even if some videos are unavailable
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=False)
                
                # Check if it's a playlist or a single video
                if 'entries' in info:
                    entries = []
                    for entry in info['entries']:
                        if not entry: continue
                        # URL Normalization
                        v_url = entry.get('url') or entry.get('webpage_url')
                        v_id = entry.get('id')
                        if not v_url and v_id:
                            # Heuristic for YouTube if URL is missing but ID exists
                            if len(v_id) == 11 and not v_id.startswith('http'): 
                                v_url = f"https://www.youtube.com/watch?v={v_id}"
                        
                        if v_url:
                            entries.append({
                                'title': entry.get('title', 'No Title'),
                                'url': v_url,
                                'thumbnail': entry.get('thumbnail'),
                                'id': v_id
                            })
                            
                    data = {
                        'type': 'playlist',
                        'title': info.get('title', 'Playlist'),
                        'entries': entries,
                        'thumbnail': info.get('thumbnail')
                    }
                    # Fallback thumbnail from first entry
                    if not data['thumbnail'] and entries:
                         data['thumbnail'] = entries[0]['thumbnail']
                         
                else:
                    data = {
                        'type': 'video',
                        'title': info.get('title', 'Unknown Title'),
                        'thumbnail': info.get('thumbnail'),
                        'url': self.url
                    }
                self.info_found.emit(data)
        except Exception as e:
            self.error.emit(str(e))

    def check_bilibili(self):
        try:
            # Regex Identification
            match = re.search(r"(BV[a-zA-Z0-9]+)", self.url)
            if not match: return None
            
            bvid = match.group(1)
            api_url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
            
            req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                raw_json = response.read().decode('utf-8')
                data = json.loads(raw_json)
                
            if data['code'] != 0: return None
            
            info = data['data']
            entries = []
            
            # 1. The ugc_season Marker (Collections)
            if 'ugc_season' in info:
                season = info['ugc_season']
                for section in season.get('sections', []):
                    for ep in section.get('episodes', []):
                        entries.append({
                            'title': ep.get('title', 'Episode'),
                            'url': f"https://www.bilibili.com/video/{ep['bvid']}",
                            'thumbnail': ep.get('arc', {}).get('pic') or info['pic'],
                            'id': ep.get('bvid')
                        })

            # 2. The pages Marker (Multi-P)
            elif 'pages' in info and len(info['pages']) > 1:
                base_url = f"https://www.bilibili.com/video/{bvid}"
                for page in info['pages']:
                    entries.append({
                        'title': f"P{page['page']} - {page['part']}",
                        'url': f"{base_url}?p={page['page']}",
                        'thumbnail': info['pic'],
                        'id': f"{bvid}_p{page['page']}"
                    })
            
            # If recognized as a list
            if entries:
                return {
                    'type': 'playlist',
                    'title': info['title'],
                    'entries': entries,
                    'thumbnail': info['pic']
                }
            
            # If it is a single Bilibili video, we can return it directly to save time
            return {
                'type': 'video',
                'title': info['title'],
                'thumbnail': info['pic'],
                'url': f"https://www.bilibili.com/video/{bvid}"
            }
        except Exception:
            return None

class YdlLogger:
    def __init__(self, signal):
        self.signal = signal
    def debug(self, msg):
        if msg.startswith('[debug] '): pass
        else: self.info(msg)
    def info(self, msg): self.signal.emit(0, msg)
    def warning(self, msg): self.signal.emit(0, f"⚠️ {msg}")
    def error(self, msg): self.signal.emit(0, f"❌ {msg}")

class ScraperThread(QThread):
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, url, save_path):
        super().__init__()
        self.url = url
        self.save_path = save_path

    def run(self):
        if not yt_dlp:
            self.error.emit("yt-dlp not installed. Please install it to use the scraper.")
            return

        def progress_hook(d):
            if d['status'] == 'downloading':
                p = d.get('_percent_str', '0%').replace('%','')
                try:
                    self.progress.emit(int(float(p)), f"Downloading: {p}%")
                except: pass
            elif d['status'] == 'finished':
                self.progress.emit(100, "Download complete, processing...")

        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(self.save_path, '%(title)s.%(ext)s'),
            'progress_hooks': [progress_hook],
            'logger': YdlLogger(self.progress),
            'nocheckcertificate': True,
            'noplaylist': True,  # Ensure only the specific video is downloaded in workflow/scraper
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=True)
                filename = ydl.prepare_filename(info)
                self.finished.emit(filename)
        except Exception as e:
            self.error.emit(str(e))