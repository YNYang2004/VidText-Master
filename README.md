# 📝 VidText Master

English | [中文说明](./README_ZH.md)

![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![GUI](https://img.shields.io/badge/GUI-PyQt6-orange.svg)
![Whisper](https://img.shields.io/badge/Engine-OpenAI--Whisper-green.svg)

**VidText Master** is an all-in-one desktop assistant born for high-efficiency audio and video transcription. Developed based on the PyQt6 framework, it integrates OpenAI Whisper's powerful speech recognition capabilities with streaming download technology, aiming to provide a one-stop automated solution from "video link" to "structured text."

Whether it's organizing online course notes, extracting podcast highlights, or creating subtitles for videos, VidText Master saves you a significant amount of repetitive labor.

> **Author**: YNYang2004  
> **License**: Apache-2.0 License

---

## 🌟 Core Features

### 1. 🎙️ Top-tier Recognition Engine (Transcription)
Built-in OpenAI's open-source **Whisper** speech recognition model, supporting hundreds of languages:
- **Multi-model Support**: Flexibly switch between various `.pt` specifications like `tiny`, `base`, `small`, `medium`, and `large`.
- **Hardware Acceleration**: Perfect support for NVIDIA GPU (CUDA) acceleration, increasing transcription speed by up to 10-20 times.
- **Intelligent Error Correction**: Strong anti-noise and contextual association capabilities, accurately restoring speech even with heavy accents.

### 2. 🚀 Automated Workflow (Auto Workflow)
This is the "Black Tech" feature most loved by users. Just input a video URL:
- **Fully Automated Chain**: Auto-download video -> Extract high-quality audio -> Whisper transcription -> Document generation -> Auto-cleanup.
- **Batch Concurrency**: Supports inputting multiple URLs at once (one per line); the program will complete all tasks sequentially.
- **Breakpoint Control**: Freely choose whether to keep the original downloaded video or the converted audio to meet different storage needs.

### 3. 📂 Deeply Customized Output (Output Control)
Thoroughly solve the problem of messy file management:
- **Flexible Location**: Supports custom output directories or automatic generation based on video filenames.
- **Naming Conventions**: Supports merging multiple tasks into a single document (Combined Mode) or generating independent Markdown/Text files for each video.
- **Rich Formats**: Preset MD, TXT, and other formats, convenient for subsequent editing in tools like Notion and Obsidian.

### 4. 🎨 Modern User Experience
- **Status Syncing**: Model settings and output configurations between the "Video to Text" and "Auto Workflow" tabs are synchronized in real-time, eliminating redundant operations.
- **Visual Interaction**: Features accurate task progress bars and real-time log output. For workflow tasks, it provides dual feedback of "local task percentage" and "global total progress," saying goodbye to blind waiting.
- **Asynchronous & Non-blocking**: All heavy computing tasks run in independent threads, ensuring a smooth and responsive interface.

---

## 🛠️ Technical Architecture

This project adopts a "Core Thread Control + Dynamic UI Binding" design architecture to ensure efficient task scheduling:

```text
VidText Master/
├── main.py                 # Core Entrance: UI logic, settings sync, theme management
├── requirements.txt        # Dependency list (PyQt6, openai-whisper, yt-dlp, etc.)
├── LICENSE                 # Apache-2.0 License
├── features/               # Core business logic pool
│   ├── __init__.py
│   ├── transcription.py    # Whisper core logic (Single/Multi-file processing)
│   ├── scraper.py          # Video scraping module based on yt-dlp
│   └── workflow.py         # Pipeline scheduler (Coordinates download, extraction, transcription)
└── Audio_Output/           # Temporary audio directory generated at runtime
```

**Underlying Logic**: 
- **TranscriptionThread**: Encapsulates audio extraction (FFmpeg) and Whisper calls, supporting custom path output.
- **WorkflowThread**: A high-level wrapper that communicates with `ScraperThread` and `TranscriptionThread` via signals/slots to achieve complex multi-step tasks.

---

## 🚀 Quick Start

### Method 1: Direct Execution (Recommended)
1. Go to the [Releases](https://github.com/YNYang2004/VidText-Master/releases) page of this repository.
2. Download the latest `VidTextMaster.exe`.
3. **Environment Requirements**: 
   - [FFmpeg](https://ffmpeg.org/download.html) must be installed and added to the system environment variables (Mandatory).
   - For GPU acceleration, ensure the corresponding NVIDIA graphics driver and CUDA environment are installed.
4. Double-click to run; no Python environment configuration is required.

### Method 2: Run from Source
1. **Clone Repository**:
   ```bash
   git clone https://github.com/YNYang2004/VidText-Master.git
   cd VidText-Master
   ```
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   # Note: ffmpeg command-line tool is also required
   ```
3. **Download Model**: When running a transcription task for the first time, the program will automatically download the model from OpenAI's official server. Please maintain a stable network connection.
4. **Start Program**:
   ```bash
   python main.py
   ```

---

## 📂 Interface Overview & Basic Interaction

Built on the **PyQt6** framework, the program features a modern tab-based layout divided into two core functional areas.

- **Global State Awareness**: A global task progress bar is located at the bottom. When processing 10 videos in "Workflow" mode, the progress bar linearly reflects the total progress from 0% to 100%, while the log area precisely displays which step of which video is currently being executed.
- **Auto-save Settings**: The program automatically records your last selected model path, output format, and hardware device (CUDA/CPU), so no reconfiguration is needed next time.
- **Smart Log Scrolling**: The log area supports "Auto-track," ensuring the latest transcription progress is always visible.

---

## 🎙️ Function 1: Video to Text

This module is used for processing existing local media files.

### 1. Model & Device Configuration
- **Select Model**: Click "Select Whisper Model (.pt)" to choose your downloaded Whisper model.
- **Device Selection**: 
  - `GPU (CUDA)`: Recommended. Essential for NVIDIA GPU users for extremely fast recognition.
  - `CPU`: Compatibility mode. Suitable for computers without dedicated GPUs or with small VRAM.

### 2. File Loading & Sorting
- Click the **"Select Files"** button to pick one or more MP4, MP3, WAV, MKV, etc. files.
- Supports **Multi-select Removal**: Select unwanted files in the pending list and click "Remove Selected."

### 3. Output Customization
- **Output Mode**: 
  - `Save in separate files`: Generates a document for each video.
  - `Combined into single file`: Merges all transcription content into one document in order.
- **Set Destination**:
  - In separate file mode, click to select a "Target Folder."
  - In combined mode, click to directly set the "Combined Filename and Path."

---

## 🚀 Function 2: Auto Workflow

This module is a powerful tool for processing online content, supporting direct extraction from mainstream video sites like YouTube and Bilibili.

### 1. Link Input
- Paste video links into the top text box.
- **Batch Support**: One link per line; the program will automatically parse them into a task queue.

### 2. File Retention Strategy
To save disk space or keep materials, we provide two key check boxes:
- **Keep Downloaded Video**: When checked, the original video file is kept in the `Workflow_Temp` directory after the task ends.
- **Keep Extracted Audio**: When checked, the intermediate audio files (MP3 format) required for transcription are preserved.

### 3. Execution Process
- Click **“Run Workflow”**.
- The program runs according to the following logic:
  1. `[Scraping]`: Parses and downloads the video (supports progress feedback).
  2. `[Transcribing]`: Extracts audio and calls Whisper for transcription.
  3. `[Cleanup]`: Cleans or moves intermediate files based on your selection.
  4. `[Merging]` (if combined mode is selected): Appends the results to the main document.

---

## 🛠️ Advanced Tips

### 1. How to get the best recognition results?
- **Language Setting**: Although there is an "Auto" mode, if the video language is clear, it is recommended to specify it manually (e.g., `Chinese`). This significantly reduces the probability of the model misidentifying it as other similar languages.
- **Model Size**: `large-v3` offers the best results but consumes the most VRAM; `base` or `small` is suitable for quick previews.

### 2. Solving GPU VRAM Overflow (Out of Memory)
- If you receive a `CUDA out of memory` error during transcription, try switching to a smaller model (e.g., from `medium` to `small`) or use `CPU` mode.

### 3. Spaces and Special Characters in Paths
- VidText Master has deep cleaning for file paths and supports Chinese paths and paths with spaces. However, for maximum stability, it is recommended that output directories do not contain overly complex special symbols.

---

## ⚠️ Troubleshooting & Notes

### Q: Why is the progress bar stuck at 40% or 90% for a long time?
- **A**: This is because Whisper is loading a massive model file into memory or performing intensive calculations on a very long video. Observe the log output; as long as there are no red errors, the program is running normally.

### Q: "Download failed" error during workflow?
- **A**: Please check your network connection. As some video sites have anti-crawling strategies, ensure your proxy settings are correct (if needed) or try updating the `yt-dlp` core.

### Q: FFmpeg environment not found?
- **A**: This program relies on FFmpeg for audio slicing. Ensure `ffmpeg.exe` is in your system path. You can verify this by typing `ffmpeg -version` in the command line.

---

## 📜 Developer Guide

Community contributions are welcome. If you want to add new features (e.g., supporting more output formats or integrating more models):
1. Create new logic classes in the `features/` directory.
2. Bind UI components in `main.py` via `connect` signals.
3. All time-consuming operations **must** inherit from `QThread` and send progress information via signals to ensure UI responsiveness.

---

## 📄 License

This project is licensed under the **Apache License 2.0**.

**Key Terms:**
- **Rights**: You are free to use, modify, and distribute this software.
- **Responsibility**: Original copyright notices must be retained.
- **Disclaimer**: The author is not responsible for any losses caused by using this software (e.g., accidental deletion of videos, mistranscription, etc.). **Backing up important data before processing is recommended.**

---

## 📧 Contact & Feedback

- **GitHub**: [YNYang2004](https://github.com/YNYang2004)
- **Submit Issue**: If you find any bugs or have new feature suggestions, please submit an Issue directly in the repository.
- **Project URL**: [https://github.com/YNYang2004/VidText-Master](https://github.com/YNYang2004/VidText-Master)