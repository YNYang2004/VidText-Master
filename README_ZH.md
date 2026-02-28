# 📝 VidText Master

[English Version](./README.md) | 中文说明

![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![GUI](https://img.shields.io/badge/GUI-PyQt6-orange.svg)
![Whisper](https://img.shields.io/badge/Engine-OpenAI--Whisper-green.svg)

**VidText Master** 是一款专为高效处理音视频转录而生的全能桌面助手。它基于 PyQt6 框架开发，集成了 OpenAI Whisper 强大的语音识别能力与流媒体下载技术，旨在提供从“视频链接”到“结构化文本”的一站式自动化方案。

无论是整理网课笔记、提取播客精华，还是为视频制作字幕，VidText Master 都能为您节省大量的重复劳动。

> **作者**: YNYang2004  
> **协议**: Apache-2.0 License

---

## 🌟 核心特性

### 1. 🎙️ 顶级识别引擎 (Transcription)
内置 OpenAI 开源的 **Whisper** 语音识别模型，支持上百种语言：
- **多模型支持**: 可灵活切换 `tiny`, `base`, `small`, `medium`, `large` 等多种 `.pt` 规格模型。
- **硬件加速**: 完美支持 NVIDIA GPU (CUDA) 加速，转录速度提升可达 10-20 倍。
- **智能纠错**: 具备强大的抗噪能力和上下文关联能力，即使是口音较重的语音也能精准还原。

### 2. 🚀 自动化工作流 (Auto Workflow)
这是本软件最受用户欢迎的“黑科技”功能。只需输入视频 URL：
- **全自动链条**: 自动下载视频 -> 提取高保质音频 -> Whisper 转录 -> 生成文档 -> 自动清理。
- **批量并发**: 支持一次性填入多个 URL（每行一个），程序将按序自动完成所有任务。
- **断点级控制**: 自由选择是否保留下载的原始视频或转换后的音频，满足不同的存储需求。

### 3. 📂 深度定制化输出 (Output Control)
彻底解决文件管理混乱的问题：
- **灵活位置**: 支持自定义输出目录，或根据视频文件名自动生成。
- **命名规范**: 支持将多个任务合并为单个文档（Combined Mode），或为每个视频生成独立的 Markdown/文本文件。
- **格式丰富**: 预设 MD、TXT 等多种格式，方便后续在 Notion、Obsidian 等工具中编辑。

### 4. 🎨 现代化的用户体验
- **状态同步**: “视频转文字”与“自动化工作流”标签页的模型设置、输出配置实现实时同步，无需重复操作。
- **视觉交互**: 拥有精准的任务进度条与实时日志输出。针对工作流任务，提供“局部任务百分比”与“全局总进度”双重反馈，彻底告别盲目等待。
- **异步非阻塞**: 所有重计算任务均在独立线程运行，界面流畅不卡顿。

---

## 🛠️ 技术架构

本项目采用“核心线程控制 + 动态 UI 绑定”的设计架构，确保了高效的任务调度：

```text
VidText Master/
├── main.py                 # 核心入口：负责窗口 UI 逻辑、设置同步、主题管理
├── requirements.txt        # 依赖清单（包含 PyQt6, openai-whisper, yt-dlp 等）
├── LICENSE                 # Apache-2.0 许可证
├── features/               # 核心业务逻辑池
│   ├── __init__.py
│   ├── transcription.py    # Whisper 转录核心逻辑（支持单文件/多文件处理）
│   ├── scraper.py          # 基于 yt-dlp 的视频抓取模块
│   └── workflow.py         # 自动化流水线调度器（协调下载、提取与转录）
└── Audio_Output/           # 运行时生成的临时音频目录
```

**底层逻辑**: 
- **TranscriptionThread**: 封装了音频提取（FFmpeg）与 Whisper 调用，支持自定义路径输出。
- **WorkflowThread**: 高级封装，通过信号槽机制与 `ScraperThread`、`TranscriptionThread` 进行通信，实现复杂的多步任务。

---

## 🚀 快速开始

### 方法一：直接运行可执行文件 (推荐)
1. 前往本仓库的 [Releases](https://github.com/YNYang2004/VidText-Master/releases) 页面。
2. 下载最新的 `VidTextMaster.exe`。
3. **环境要求**: 
   - 电脑需安装 [FFmpeg](https://ffmpeg.org/download.html) 并添加到系统环境变量（必要）。
   - 如需 GPU 加速，请确保安装了对应的 NVIDIA 显卡驱动与 CUDA 环境。
4. 双击即可运行，无需配置 Python 环境。

### 方法二：通过源码运行
1. **克隆仓库**:
   ```bash
   git clone https://github.com/YNYang2004/VidText-Master.git
   cd VidText-Master
   ```
2. **安装依赖**:
   ```bash
   pip install -r requirements.txt
   # 注意：还需安装 ffmpeg 命令行工具
   ```
3. **下载模型**: 首次运行转录任务时，程序会自动从 OpenAI 官方服务器下载模型，请保持网络畅通。
4. **启动程序**:
   ```bash
   python main.py
   ```

---

## 📂 界面概览与基础交互

本程序基于 **PyQt6** 框架构建，采用现代化的选项卡（Tab）式布局，主要分为两个核心功能区。

- **全局状态感知**：底部设有全局任务进度条。当您在“工作流”模式下处理 10 个视频时，进度条将线性反映从 0% 到 100% 的总进度，而日志区会精确显示当前第几个视频正在进行哪一步操作。
- **设置自动保存**：程序会自动记录您最后一次选择的模型路径、输出格式、硬件设备（CUDA/CPU），下次启动无需重新配置。
- **智能日志滚动**：日志区支持“自动追踪”功能，确保最新的转录进度始终显示在视野范围内。

---

## 🎙️ 功能一：视频/音频转文字 (Video to Text)

此模块用于处理本地已有的媒体文件。

### 1. 模型与设备配置
- **选择模型**: 点击“Select Whisper Model (.pt)”，选择您下载好的 Whisper 模型。
- **设备选择**: 
  - `GPU (CUDA)`: 推荐。拥有 NVIDIA 显卡的用户必选，识别速度极快。
  - `CPU`: 兼容模式。适合没有独立显卡或显存较小的电脑。

### 2. 文件加载与排序
- 点击 **“Select Files”** 按钮选择一个或多个 MP4, MP3, WAV, MKV 等文件。
- 支持 **多选删除**：在待处理列表中选中不想要的文件，点击“Remove Selected”即可。

### 3. 输出位置定制
- **Output Mode**: 
  - `Save in separate files`: 每个视频生成对应的文档。
  - `Combined into single file`: 所有视频的转录内容按顺序合并为一个文档。
- **Set Destination**:
  - 在独立文件模式下，点击后可选择一个“目标文件夹”。
  - 在合并模式下，点击后可直接设置“合并后的文件名及路径”。

---

## 🚀 功能二：自动化工作流 (Auto Workflow)

此模块是处理在线内容的利器，支持从 YouTube, Bilibili 等主流视频网站直接提取内容。

### 1. 链接输入
- 在顶部文本框中粘贴视频链接。
- **支持批量**: 每行一个链接，程序会自动将其解析为任务队列。

### 2. 文件保留策略
为了节省磁盘空间或保留素材，我们提供了两个关键勾选项：
- **Keep Downloaded Video**: 勾选后，下载的原始视频文件将保留在 `Workflow_Temp` 目录中，任务结束不删除。
- **Keep Extracted Audio**: 勾选后，转录所需的中间音频文件（MP3 格式）将被保留。

### 3. 执行流程
- 点击 **“Run Workflow”**。
- 程序将按以下逻辑运行：
  1. `[Scraping]`：解析并下载视频（支持进度反馈）。
  2. `[Transcribing]`：提取音频并调用 Whisper 进行转录。
  3. `[Cleanup]`：根据您的勾选状态，清理或移动中间文件。
  4. `[Merging]`（如果选择了合并模式）：将结果追加到主文档。

---

## 🛠️ 进阶操作指南 (Tips)

### 1. 如何获得最佳识别效果？
- **语言设置**: 虽然有“Auto”模式，但如果视频语言明确，建议手动指定（如 `Chinese`），这能显著降低模型误判为其他相似语言的概率。
- **模型大小**: `large-v3` 效果最好但最吃显存；`base` 或 `small` 适合快速预览。

### 2. 解决 GPU 显存溢出 (Out of Memory)
- 如果您在转录时程序报错 `CUDA out of memory`，请尝试切换到较小的模型（如从 `medium` 换到 `small`），或改用 `CPU` 模式运行。

### 3. 路径中的空格与特殊字符
- VidText Master 内部已对文件路径进行了深度清洗，支持中文路径和带空格的路径。但为了极致的稳定性，建议输出目录不要包含过于复杂的特殊符号。

---

## ⚠️ 常见问题与注意事项 (Troubleshooting)

### Q: 为什么进度条卡在 40% 或 90% 很久？
- **A**: 这是因为 Whisper 正在加载巨大的模型文件到显存中，或者正在对超长视频进行密集计算。请观察日志输出，只要没有红色报错，程序就在正常运行。

### Q: 执行工作流时提示“Download failed”？
- **A**: 请检查您的网络连接。由于某些视频网站有反爬策略，请确保您的代理设置正确（如果需要），或尝试更新 `yt-dlp` 内核。

### Q: 找不到 FFmpeg 环境？
- **A**: 本程序依赖 FFmpeg 进行音频切片。请确保 `ffmpeg.exe` 在您的系统路径中。您可以打开命令行输入 `ffmpeg -version` 进行验证。

---

## 📜 开发者指南

本项目欢迎社区贡献。如果你想添加新功能（例如支持更多的输出格式或集成更多的模型）：
1. 在 `features/` 目录下创建新的逻辑类。
2. 在 `main.py` 中通过 `connect` 信号绑定 UI 组件。
3. 所有的耗时操作**必须**继承自 `QThread`，并通过信号发送进度信息，以保证 UI 响应。

---

## 📄 开源协议

本项目采用 **Apache License 2.0** 协议授权。

**主要条款：**
- **权利**: 您可以自由使用、修改、分发本软件。
- **责任**: 必须保留原始版权声明。
- **免责**: 作者不承担任何因使用本软件导致的损失（如误删视频、误转录等）。**建议在处理重要数据前进行备份。**

---

## 📧 联系与反馈

- **GitHub**: [YNYang2004](https://github.com/YNYang2004)
- **提交 Issue**: 如果您在使用过程中发现任何 Bug，或有新的功能建议，请直接在仓库提交 Issue。
- **项目地址**: [https://github.com/YNYang2004/VidText-Master](https://github.com/YNYang2004/VidText-Master)