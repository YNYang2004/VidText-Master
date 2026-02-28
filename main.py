import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFileDialog, QComboBox, 
                             QProgressBar, QTextEdit, QMessageBox, QListWidget, QListWidgetItem,
                             QAbstractItemView)
from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtGui import QPalette, QColor, QFont, QTextCursor, QPixmap
import urllib.request
from features.scraper import MetadataThread

from features.transcription import TranscriptionThread
from features.scraper import ScraperThread
from features.workflow import WorkflowThread

class VideoToolbox(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Video Scraper & Transcriber Pro")
        self.setMinimumSize(800, 650)
        self.settings = QSettings("SoftZ", "VideoToolbox")
        
        self.init_ui()
        self.apply_theme()
        self.load_saved_settings()
        
    def init_ui(self):
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        
        # Tab 1: Scraper
        self.tab_scraper = QWidget()
        self.setup_scraper_tab()
        self.tabs.addTab(self.tab_scraper, "🌐 Video Scraper")
        
        # Tab 2: Transcriber
        self.tab_transcriber = QWidget()
        self.setup_transcriber_tab()
        self.tabs.addTab(self.tab_transcriber, "📝 Video to Text")
        
        # Tab 3: Workflow
        self.tab_workflow = QWidget()
        self.setup_workflow_tab()
        self.tabs.addTab(self.tab_workflow, "⚡ Auto Workflow")

    def setup_scraper_tab(self):
        layout = QVBoxLayout(self.tab_scraper)
        
        # URL Input and Analysis
        url_input_layout = QVBoxLayout()
        url_input_layout.addWidget(QLabel("Paste Video URL (YouTube, Twitter, etc.):"))
        self.scraper_url = QTextEdit()
        self.scraper_url.setFixedHeight(60)
        url_input_layout.addWidget(self.scraper_url)
        
        btn_analyze = QPushButton("🔍 Analyze Link")
        btn_analyze.clicked.connect(lambda: self.analyze_link("scraper"))
        url_input_layout.addWidget(btn_analyze)
        
        self.scraper_analysis_prog = QProgressBar()
        self.scraper_analysis_prog.setRange(0, 0)
        self.scraper_analysis_prog.setVisible(False)
        url_input_layout.addWidget(self.scraper_analysis_prog)
        layout.addLayout(url_input_layout)

        # Preview Area
        self.scraper_preview_box = QWidget()
        self.scraper_preview_box.setVisible(False)
        preview_layout = QHBoxLayout(self.scraper_preview_box)
        self.scraper_cover = QLabel()
        self.scraper_cover.setFixedSize(160, 90)
        self.scraper_cover.setScaledContents(True)
        self.scraper_cover.setStyleSheet("border: 2px solid #555; background: #000;")
        
        self.scraper_title = QLabel("Video Title")
        self.scraper_title.setWordWrap(True)
        self.scraper_title.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        
        preview_layout.addWidget(self.scraper_cover)
        preview_layout.addWidget(self.scraper_title, 1)
        layout.addWidget(self.scraper_preview_box)

        # Playlist Selection Area (Scraper)
        scraper_list_header = QHBoxLayout()
        self.scraper_list_label = QLabel("Select Videos to Download:")
        self.scraper_list_label.setVisible(False)
        self.btn_scraper_sel = QPushButton("Select"); self.btn_scraper_sel.setFixedWidth(70); self.btn_scraper_sel.setVisible(False)
        self.btn_scraper_unsel = QPushButton("Deselect"); self.btn_scraper_unsel.setFixedWidth(70); self.btn_scraper_unsel.setVisible(False)
        self.btn_scraper_sel.clicked.connect(lambda: self.bulk_set_check_state(self.scraper_playlist, Qt.CheckState.Checked))
        self.btn_scraper_unsel.clicked.connect(lambda: self.bulk_set_check_state(self.scraper_playlist, Qt.CheckState.Unchecked))
        
        scraper_list_header.addWidget(self.scraper_list_label)
        scraper_list_header.addWidget(self.btn_scraper_sel)
        scraper_list_header.addWidget(self.btn_scraper_unsel)
        scraper_list_header.addStretch()
        layout.addLayout(scraper_list_header)
        
        self.scraper_playlist = QListWidget()
        self.scraper_playlist.setVisible(False)
        self.scraper_playlist.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.scraper_playlist.itemClicked.connect(self.sync_list_checkbox)
        layout.addWidget(self.scraper_playlist, 1) # Set stretch to 1 to occupy space
        
        path_layout = QHBoxLayout()
        self.scraper_path_label = QLabel("Save to: " + os.getcwd())
        btn_path = QPushButton("Change Directory")
        btn_path.clicked.connect(self.select_scraper_dir)
        path_layout.addWidget(self.scraper_path_label)
        path_layout.addWidget(btn_path)
        layout.addLayout(path_layout)
        
        self.scraper_log = QTextEdit()
        self.scraper_log.setReadOnly(True)
        layout.addWidget(self.scraper_log)
        
        self.scraper_prog = QProgressBar()
        layout.addWidget(self.scraper_prog)
        
        self.btn_run_scraper = QPushButton("Download Video")
        self.btn_run_scraper.setFixedHeight(40)
        self.btn_run_scraper.clicked.connect(self.run_scraper)
        layout.addWidget(self.btn_run_scraper)
        self.scraper_dir = os.getcwd()

    def setup_transcriber_tab(self):
        layout = QVBoxLayout(self.tab_transcriber)
        
        btns = QHBoxLayout()
        btn_add = QPushButton("Add Videos")
        btn_add.clicked.connect(self.add_videos)
        btn_rem = QPushButton("Remove Selected")
        btn_rem.clicked.connect(self.remove_videos)
        btns.addWidget(btn_add)
        btns.addWidget(btn_rem)
        layout.addLayout(btns)
        
        self.video_list = QListWidget()
        self.video_list.setFixedHeight(150)
        self.video_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.video_list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        layout.addWidget(self.video_list)
        
        self.model_label = QLabel("Model: " + os.path.basename(self.settings.value("last_model", "Not selected")))
        btn_model = QPushButton("Select Whisper Model (.pt)")
        btn_model.clicked.connect(self.select_model)
        layout.addWidget(btn_model)
        layout.addWidget(self.model_label)
        
        # Settings
        sets = QHBoxLayout()
        self.combo_fmt = QComboBox(); self.combo_fmt.addItems(["SRT", "TXT", "MD"])
        self.combo_lang = QComboBox(); self.combo_lang.addItems(["Auto", "zh", "en"])
        self.combo_dev = QComboBox(); self.combo_dev.addItems(["CPU", "GPU (CUDA)"])
        
        sets.addWidget(QLabel("Format:")); sets.addWidget(self.combo_fmt)
        sets.addWidget(QLabel("Language:")); sets.addWidget(self.combo_lang)
        sets.addWidget(QLabel("Device:")); sets.addWidget(self.combo_dev)
        layout.addLayout(sets)
        
        out_mode = QHBoxLayout()
        self.combo_output_mode = QComboBox()
        self.combo_output_mode.addItems(["Separate files per video", "Combined into single file"])
        out_mode.addWidget(QLabel("Output Mode:")); out_mode.addWidget(self.combo_output_mode)
        layout.addLayout(out_mode)

        self.trans_out_path = None
        out_path_layout = QHBoxLayout()
        self.label_trans_path = QLabel("Output: Auto (Same as video)")
        self.label_trans_path.setStyleSheet("color: #888; font-size: 11px;")
        btn_trans_path = QPushButton("📁 Set Destination")
        btn_trans_path.setFixedWidth(120)
        btn_trans_path.clicked.connect(lambda: self.select_output_path("trans"))
        out_path_layout.addWidget(self.label_trans_path, 1)
        out_path_layout.addWidget(btn_trans_path)
        layout.addLayout(out_path_layout)

        # Syncing Logic
        self.combo_fmt.currentIndexChanged.connect(lambda i: self.combo_fmt_work.setCurrentIndex(i))
        self.combo_dev.currentIndexChanged.connect(lambda i: self.combo_dev_work.setCurrentIndex(i))
        self.combo_lang.currentIndexChanged.connect(lambda i: self.combo_lang_work.setCurrentIndex(i))

        self.trans_log = QTextEdit(); self.trans_log.setReadOnly(True)
        layout.addWidget(self.trans_log)
        self.trans_prog = QProgressBar()
        layout.addWidget(self.trans_prog)
        
        self.btn_run_trans = QPushButton("Start Transcription")
        self.btn_run_trans.setFixedHeight(40)
        self.btn_run_trans.clicked.connect(self.run_transcription)
        layout.addWidget(self.btn_run_trans)

    def setup_workflow_tab(self):
        layout = QVBoxLayout(self.tab_workflow)
        layout.addWidget(QLabel("Full Automation: Scrape -> Transcribe -> Cleanup"))
        self.work_url = QTextEdit()
        self.work_url.setPlaceholderText("Paste URL here...")
        self.work_url.setFixedHeight(60)
        layout.addWidget(self.work_url)

        btn_analyze_work = QPushButton("🔍 Analyze Link")
        btn_analyze_work.clicked.connect(lambda: self.analyze_link("workflow"))
        layout.addWidget(btn_analyze_work)
        
        self.work_analysis_prog = QProgressBar()
        self.work_analysis_prog.setRange(0, 0)
        self.work_analysis_prog.setVisible(False)
        layout.addWidget(self.work_analysis_prog)

        model_layout_work = QHBoxLayout()
        self.model_label_work = QLabel("Model: " + os.path.basename(self.settings.value("last_model", "Not selected")))
        btn_model_work = QPushButton("Select Whisper Model (.pt)")
        btn_model_work.clicked.connect(self.select_model)
        model_layout_work.addWidget(btn_model_work)
        model_layout_work.addWidget(self.model_label_work, 1)
        layout.addLayout(model_layout_work)

        # Preview Area Workflow
        self.work_preview_box = QWidget()
        self.work_preview_box.setVisible(False)
        w_preview_layout = QHBoxLayout(self.work_preview_box)
        self.work_cover = QLabel()
        self.work_cover.setFixedSize(160, 90)
        self.work_cover.setScaledContents(True)
        self.work_cover.setStyleSheet("border: 2px solid #555; background: #000;")
        self.work_title = QLabel("Video Title")
        self.work_title.setWordWrap(True)
        
        w_preview_layout.addWidget(self.work_cover)
        w_preview_layout.addWidget(self.work_title, 1)
        layout.addWidget(self.work_preview_box)

        # Playlist Selection Area (Workflow)
        work_list_header = QHBoxLayout()
        self.work_list_label = QLabel("Select Videos for Automation:")
        self.work_list_label.setVisible(False)
        self.btn_work_sel = QPushButton("Select"); self.btn_work_sel.setFixedWidth(70); self.btn_work_sel.setVisible(False)
        self.btn_work_unsel = QPushButton("Deselect"); self.btn_work_unsel.setFixedWidth(70); self.btn_work_unsel.setVisible(False)
        self.btn_work_sel.clicked.connect(lambda: self.bulk_set_check_state(self.work_playlist, Qt.CheckState.Checked))
        self.btn_work_unsel.clicked.connect(lambda: self.bulk_set_check_state(self.work_playlist, Qt.CheckState.Unchecked))
        
        work_list_header.addWidget(self.work_list_label)
        work_list_header.addWidget(self.btn_work_sel)
        work_list_header.addWidget(self.btn_work_unsel)
        work_list_header.addStretch()
        layout.addLayout(work_list_header)
        
        self.work_playlist = QListWidget()
        self.work_playlist.setVisible(False)
        self.work_playlist.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.work_playlist.itemClicked.connect(self.sync_list_checkbox)
        layout.addWidget(self.work_playlist, 1) # Set stretch to 1
        
        # Shared Settings in Workflow
        work_sets = QHBoxLayout()
        self.combo_fmt_work = QComboBox(); self.combo_fmt_work.addItems(["SRT", "TXT", "MD"])
        self.combo_lang_work = QComboBox(); self.combo_lang_work.addItems(["Auto", "zh", "en"])
        self.combo_dev_work = QComboBox(); self.combo_dev_work.addItems(["CPU", "GPU (CUDA)"])
        
        # Syncing Logic Back to Transcriber
        self.combo_fmt_work.currentIndexChanged.connect(lambda i: self.combo_fmt.setCurrentIndex(i))
        self.combo_dev_work.currentIndexChanged.connect(lambda i: self.combo_dev.setCurrentIndex(i))
        self.combo_lang_work.currentIndexChanged.connect(lambda i: self.combo_lang.setCurrentIndex(i))

        work_sets.addWidget(QLabel("Format:")); work_sets.addWidget(self.combo_fmt_work)
        work_sets.addWidget(QLabel("Language:")); work_sets.addWidget(self.combo_lang_work)
        work_sets.addWidget(QLabel("Device:")); work_sets.addWidget(self.combo_dev_work)
        layout.addLayout(work_sets)

        work_out_mode = QHBoxLayout()
        self.combo_output_mode_work = QComboBox()
        self.combo_output_mode_work.addItems(["Separate files per video", "Combined into single file"])
        work_out_mode.addWidget(QLabel("Output Mode:")); work_out_mode.addWidget(self.combo_output_mode_work)
        layout.addLayout(work_out_mode)

        self.work_out_path = None
        w_out_path_layout = QHBoxLayout()
        self.label_work_path = QLabel("Output: Auto (Workflow Root)")
        self.label_work_path.setStyleSheet("color: #888; font-size: 11px;")
        btn_work_path = QPushButton("📁 Set Destination")
        btn_work_path.setFixedWidth(120)
        btn_work_path.clicked.connect(lambda: self.select_output_path("work"))
        w_out_path_layout.addWidget(self.label_work_path, 1)
        w_out_path_layout.addWidget(btn_work_path)
        layout.addLayout(w_out_path_layout)

        keep_layout = QHBoxLayout()
        from PyQt6.QtWidgets import QCheckBox
        self.check_keep_video = QCheckBox("Keep Downloaded Video")
        self.check_keep_audio = QCheckBox("Keep Extracted Audio")
        keep_layout.addWidget(self.check_keep_video)
        keep_layout.addWidget(self.check_keep_audio)
        layout.addLayout(keep_layout)

        # Sync Output Mode
        self.combo_output_mode.currentIndexChanged.connect(lambda i: self.combo_output_mode_work.setCurrentIndex(i))
        self.combo_output_mode_work.currentIndexChanged.connect(lambda i: self.combo_output_mode.setCurrentIndex(i))

        self.work_log = QTextEdit(); self.work_log.setReadOnly(True)
        layout.addWidget(self.work_log)
        self.work_prog = QProgressBar()
        layout.addWidget(self.work_prog)
        
        self.btn_run_work = QPushButton("⚡ Launch Automation")
        self.btn_run_work.setFixedHeight(50)
        self.btn_run_work.clicked.connect(self.run_workflow)
        layout.addWidget(self.btn_run_work)

    def run_workflow(self):
        import torch
        model = self.settings.value("last_model", "")
        selected_urls = []
        fmt = self.combo_fmt_work.currentText()
        lang = self.combo_lang_work.currentText()
        
        # Save device setting and check availability
        selected_device = self.combo_dev_work.currentText()
        self.settings.setValue("last_device", selected_device)
        dev = "cuda" if "GPU" in selected_device else "cpu"
        
        if dev == "cuda" and not torch.cuda.is_available():
            QMessageBox.warning(self, "Hardware Warning", "CUDA is not available. Falling back to CPU.")
            dev = "cpu"
        
        if self.work_playlist.isVisible():
            for i in range(self.work_playlist.count()):
                item = self.work_playlist.item(i)
                if item.checkState() == Qt.CheckState.Checked:
                    selected_urls.append(item.data(Qt.ItemDataRole.UserRole))
        else:
            raw_url = self.work_url.toPlainText().strip()
            if raw_url: selected_urls.append(raw_url)

        if not selected_urls or not model:
            QMessageBox.warning(self, "Incomplete Settings", "Please ensure a Whisper model is selected and video links are provided.")
            return
            
        self.btn_run_work.setEnabled(False)
        self.work_log.clear()
        
        combine = self.combo_output_mode_work.currentText() == "Combined into single file"
        keep_v = self.check_keep_video.isChecked()
        keep_a = self.check_keep_audio.isChecked()
        self.wf_thread = WorkflowThread(selected_urls, model, fmt, lang, dev, combine, keep_v, keep_a, output_path=self.work_out_path)
        self.wf_thread.progress.connect(self.update_workflow_ui)
        self.wf_thread.finished.connect(self.on_workflow_finished)
        self.wf_thread.error.connect(self.on_workflow_error)
        self.wf_thread.start()

    def on_workflow_finished(self, msg):
        self.btn_run_work.setEnabled(True)
        QMessageBox.information(self, "Success", msg)

    def on_workflow_error(self, err):
        self.btn_run_work.setEnabled(True)
        self.work_log.append(f"❌ Error: {err}")
        QMessageBox.critical(self, "Workflow Failed", err)

    def update_workflow_ui(self, p, m):
        self.work_prog.setValue(p)
        if m.startswith("PROGRESS_UPDATE:"):
            display_msg = m.replace("PROGRESS_UPDATE:", "")
            cursor = self.work_log.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.End)
            cursor.movePosition(QTextCursor.MoveOperation.StartOfLine, QTextCursor.MoveMode.KeepAnchor)
            cursor.insertText(display_msg)
        else:
            self.work_log.append(m)

    # --- Shared Metadata Logic ---
    def analyze_link(self, tab_type):
        url = ""
        if tab_type == "scraper":
            url = self.scraper_url.toPlainText().strip()
            self.scraper_analysis_prog.setVisible(True)
        else:
            url = self.work_url.toPlainText().strip()
            self.work_analysis_prog.setVisible(True)
            
        if not url: return
        
        self.meta_thread = MetadataThread(url)
        self.meta_thread.info_found.connect(lambda data: self.display_preview(data, tab_type))
        self.meta_thread.error.connect(lambda e: [self.stop_analysis_prog(tab_type), QMessageBox.warning(self, "Analysis Error", e)])
        self.meta_thread.finished.connect(lambda: self.stop_analysis_prog(tab_type))
        self.meta_thread.start()

    def stop_analysis_prog(self, tab_type):
        if tab_type == "scraper": self.scraper_analysis_prog.setVisible(False)
        else: self.work_analysis_prog.setVisible(False)

    def display_preview(self, data, tab_type):
        try:
            # Reset lists
            target_list = self.scraper_playlist if tab_type == "scraper" else self.work_playlist
            target_label = self.scraper_list_label if tab_type == "scraper" else self.work_list_label
            target_list.clear()
            
            if data.get('type') == 'playlist':
                target_list.setVisible(True)
                target_label.setVisible(True)
                if tab_type == "scraper":
                    self.btn_scraper_sel.setVisible(True); self.btn_scraper_unsel.setVisible(True)
                else:
                    self.btn_work_sel.setVisible(True); self.btn_work_unsel.setVisible(True)
                for i, entry in enumerate(data['entries'], 1):
                    # Add Numbering [01]
                    display_text = f"[{i:02d}] {entry['title']}"
                    item = QListWidgetItem(display_text)
                    item.setData(Qt.ItemDataRole.UserRole, entry['url'])
                    # Add Checkbox support
                    item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
                    item.setCheckState(Qt.CheckState.Checked)
                    target_list.addItem(item)
            else:
                target_list.setVisible(False)
                target_label.setVisible(False)
                if tab_type == "scraper":
                    self.btn_scraper_sel.setVisible(False); self.btn_scraper_unsel.setVisible(False)
                else:
                    self.btn_work_sel.setVisible(False); self.btn_work_unsel.setVisible(False)

            # Download thumbnail
            req = urllib.request.Request(data['thumbnail'], headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                img_data = response.read()
                pixmap = QPixmap()
                pixmap.loadFromData(img_data)
                
            if tab_type == "scraper":
                self.scraper_cover.setPixmap(pixmap)
                self.scraper_title.setText(data['title'])
                self.scraper_preview_box.setVisible(True)
            else:
                self.work_cover.setPixmap(pixmap)
                self.work_title.setText(data['title'])
                self.work_preview_box.setVisible(True)
        except Exception as e:
            print(f"Thumbnail load error: {e}")

    # --- Logic for Scraper ---
    def select_scraper_dir(self):
        path = QFileDialog.getExistingDirectory(self, "Select Save Folder")
        if path:
            self.scraper_dir = path
            self.scraper_path_label.setText("Save to: " + path)

    def run_scraper(self):
        # Determine if we use the list selection or the direct URL
        urls = []
        if self.scraper_playlist.isVisible():
            for i in range(self.scraper_playlist.count()):
                item = self.scraper_playlist.item(i)
                if item.checkState() == Qt.CheckState.Checked:
                    urls.append(item.data(Qt.ItemDataRole.UserRole))
        else:
            url = self.scraper_url.toPlainText().strip()
            if url: urls.append(url)
            
        if not urls: return
        
        self.btn_run_scraper.setEnabled(False)
        # Note: ScraperThread currently takes one URL. For simplicity in UI, we download the first/current for now
        # but in a real "List" mode, we'd loop. Here we update to process the first selected.
        self.scraper_thread = ScraperThread(urls[0], self.scraper_dir)
        self.scraper_thread.progress.connect(lambda p, m: [self.scraper_prog.setValue(p), self.scraper_log.append(m)])
        self.scraper_thread.finished.connect(self.on_scraper_finished)
        self.scraper_thread.error.connect(lambda e: QMessageBox.critical(self, "Error", e))
        self.scraper_thread.start()

    def on_scraper_finished(self, path):
        self.btn_run_scraper.setEnabled(True)
        self.scraper_log.append(f"✅ Downloaded: {path}")

    # --- Logic for Transcription ---
    def add_videos(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Select Videos", "", "Videos (*.mp4 *.mkv *.avi)")
        for f in files:
            item = QListWidgetItem(os.path.basename(f))
            item.setData(Qt.ItemDataRole.UserRole, f)
            self.video_list.addItem(item)

    def remove_videos(self):
        for item in self.video_list.selectedItems():
            self.video_list.takeItem(self.video_list.row(item))

    def select_model(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Model", "", "*.pt")
        if path:
            self.settings.setValue("last_model", path)
            model_name = os.path.basename(path)
            self.model_label.setText("Model: " + model_name)
            self.model_label_work.setText("Model: " + model_name)

    def select_output_path(self, tab):
        is_combined = False
        if tab == "trans":
            is_combined = self.combo_output_mode.currentIndex() == 1
        else:
            is_combined = self.combo_output_mode_work.currentIndex() == 1
        
        fmt = self.combo_fmt.currentText().lower()
        
        if is_combined:
            # 文件保存对话框
            path, _ = QFileDialog.getSaveFileName(self, "Save Combined File", f"combined_output.{fmt}", f"Text Files (*.{fmt})")
            if path:
                if tab == "trans":
                    self.trans_out_path = path
                    self.label_trans_path.setText(f"File: {os.path.basename(path)}")
                else:
                    self.work_out_path = path
                    self.label_work_path.setText(f"File: {os.path.basename(path)}")
        else:
            # 文件夹选择对话框
            path = QFileDialog.getExistingDirectory(self, "Select Output Directory")
            if path:
                if tab == "trans":
                    self.trans_out_path = path
                    self.label_trans_path.setText(f"Folder: {os.path.basename(path)}")
                else:
                    self.work_out_path = path
                    self.label_work_path.setText(f"Folder: {os.path.basename(path)}")

    def run_transcription(self):
        import torch
        model = self.settings.value("last_model", "")
        if not model or self.video_list.count() == 0:
            QMessageBox.warning(self, "Error", "Please add videos and select a model.")
            return
        
        videos = [self.video_list.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.video_list.count())]
        
        # Save device setting and check availability
        selected_device = self.combo_dev.currentText()
        self.settings.setValue("last_device", selected_device)
        dev = "cuda" if "GPU" in selected_device else "cpu"
        
        if dev == "cuda" and not torch.cuda.is_available():
            QMessageBox.warning(self, "Hardware Warning", "CUDA is not available. Falling back to CPU.")
            dev = "cpu"
            
        combine = self.combo_output_mode.currentText() == "Combined into single file"
        lang = self.combo_lang.currentText()
        
        self.btn_run_trans.setEnabled(False)
        self.trans_thread = TranscriptionThread(videos, model, self.combo_fmt.currentText(), lang, combine, dev, output_path=self.trans_out_path)
        self.trans_thread.progress.connect(self.update_trans_ui)
        self.trans_thread.finished.connect(lambda msg: [self.btn_run_trans.setEnabled(True), QMessageBox.information(self, "Success", msg)])
        self.trans_thread.error.connect(lambda e: [self.btn_run_trans.setEnabled(True), QMessageBox.critical(self, "Error", e)])
        self.trans_thread.start()

    def update_trans_ui(self, p, m):
        self.trans_prog.setValue(p)
        if m.startswith("PROGRESS_UPDATE:"):
            display_msg = m.replace("PROGRESS_UPDATE:", "")
            cursor = self.trans_log.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.End)
            cursor.movePosition(QTextCursor.MoveOperation.StartOfLine, QTextCursor.MoveMode.KeepAnchor)
            cursor.insertText(f"[{p}%] {display_msg}")
        else:
            self.trans_log.append(f"[{p}%] {m}")

    def bulk_set_check_state(self, target_list, state):
        selected_items = target_list.selectedItems()
        if not selected_items:
            return
        target_list.blockSignals(True)
        for item in selected_items:
            item.setCheckState(state)
        target_list.blockSignals(False)

    def sync_list_checkbox(self, clicked_item):
        """Sync checkbox state across all selected items (Ctrl/Shift multi-select)"""
        target_list = self.sender()
        selected_items = target_list.selectedItems()
        if clicked_item in selected_items:
            new_state = clicked_item.checkState()
            target_list.blockSignals(True)
            for item in selected_items:
                item.setCheckState(new_state)
            target_list.blockSignals(False)

    # The redundant manual run_workflow has been removed to use the WorkflowThread implementation

    def load_saved_settings(self):
        saved_device = self.settings.value("last_device", "CPU")
        idx = self.combo_dev.findText(saved_device)
        if idx >= 0:
            self.combo_dev.setCurrentIndex(idx)
            self.combo_dev_work.setCurrentIndex(idx)

    def apply_theme(self):
        is_dark = self.palette().color(QPalette.ColorRole.Window).lightness() < 128
        if is_dark:
            self.setStyleSheet("""
                QMainWindow, QTabWidget::pane { background-color: #1e1e1e; }
                QLabel { color: #ffffff; font-weight: bold; font-size: 13px; }
                QPushButton { background-color: #3d3d3d; color: #ffffff; border: 1px solid #555; padding: 8px; border-radius: 4px; }
                QPushButton:hover { background-color: #505050; }
                QComboBox { background-color: #3d3d3d; color: #ffffff; border: 1px solid #555; padding: 3px; }
                QTextEdit, QListWidget { background-color: #2d2d2d; color: #00ff00; border: 1px solid #555; font-family: 'Consolas'; }
                QProgressBar { border: 1px solid #555; border-radius: 5px; text-align: center; color: #ffffff; background: #1e1e1e; }
                QProgressBar::chunk { background-color: #05b8ff; }
                QTabBar::tab { background: #2d2d2d; color: #AAA; padding: 10px; }
                QTabBar::tab:selected { background: #1e1e1e; color: #05b8ff; border-top: 2px solid #05b8ff; }
            """)
        else:
            self.setStyleSheet("""
                QMainWindow, QTabWidget::pane { background-color: #f5f5f5; }
                QLabel { color: #000000; font-weight: bold; font-size: 13px; }
                QPushButton { background-color: #e0e0e0; color: #000000; border: 1px solid #bcbcbc; padding: 8px; border-radius: 4px; }
                QPushButton:hover { background-color: #d0d0d0; }
                QComboBox { background-color: #ffffff; color: #000000; border: 1px solid #bcbcbc; }
                QTextEdit, QListWidget { background-color: #ffffff; color: #000000; border: 1px solid #bcbcbc; font-family: 'Consolas'; }
                QProgressBar { border: 1px solid #bcbcbc; border-radius: 5px; text-align: center; color: #000000; background: #eee; }
                QProgressBar::chunk { background-color: #0078d7; }
                QTabBar::tab { background: #e1e1e1; color: #666; padding: 10px; }
                QTabBar::tab:selected { background: #f5f5f5; color: #0078d7; border-top: 2px solid #0078d7; }
            """)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VideoToolbox()
    window.show()
    sys.exit(app.exec())