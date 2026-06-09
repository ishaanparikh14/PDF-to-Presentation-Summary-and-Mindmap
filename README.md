# 📄➜📊 DocuMorph

<div align="center">

**Transform any PDF into Interactive Presentations, Mind Maps, and Structured Summaries — locally, in seconds.**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.7-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

---

**[Features](#-features) · [Screenshots](#-screenshots) · [Quick Start](#-quick-start) · [Installation](#-installation) · [Usage](#-usage-guide) · [API](#-api-reference) · [Architecture](#-architecture) · [Contributing](#-contributing)**

</div>

---

## ✨ Features

| Feature | Description |
|---|---|
| 📊 **PDF → Presentation** | Generates professional HTML slide decks and editable `.pptx` files with automatic content extraction |
| 🧠 **Mind Maps** | Builds hierarchical concept maps visualising document structure and topic relationships |
| 📝 **Smart Summaries** | Extracts key insights in structured lecture-note format with automatic section detection |
| 🖼️ **Visual Enhancement** | Fetches contextual stock images via Unsplash API to make slides engaging |
| ✏️ **In-Browser Editing** | Live slide deck editor and interactive mind map viewer — no extra software needed |
| ⚡ **REST API** | Full programmatic access for automation and integration |

---

## 📸 Screenshots

### Landing Page
![Landing Page](assets/Landing%20Page.png)

### How It Works
![Working](assets/Working.png)

### Processing Pipeline
![Processing Pipeline](assets/Processing%20Pipeline.png)

### Output Formats
![Output Formats](assets/Output%20Formats.png)

### Editable PowerPoint Output
![Editable PPT](assets/Editable%20PPT.png)

### Editable Mind Map Output
![Editable Mind Map](assets/Editable%20Outputs%20of%20Maps.png)

---

## 🚀 Quick Start

```bash
git clone https://github.com/ishaanparikh14/PDF-to-Presentation-Summary-and-Mindmap.git
cd PDF-to-Presentation-Summary-and-Mindmap

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

pip install -r requirements.txt

# Create .env and add your Unsplash key
echo UNSPLASH_ACCESS_KEY=your_key_here > .env

python app.py
# → Open http://localhost:5000
```

---

## 📋 Table of Contents

- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Running the App](#-running-the-app)
- [Usage Guide](#-usage-guide)
- [API Reference](#-api-reference)
- [Project Structure](#-project-structure)
- [Architecture](#-architecture)
- [Configuration](#-configuration)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🔧 Prerequisites

- **Python 3.10+** — [Download](https://www.python.org/downloads/)
- **Git** — [Download](https://git-scm.com/downloads)
- **Unsplash API Key** (free) — [Get one](https://unsplash.com/developers)
- **CUDA 11.8** *(optional)* — for GPU acceleration on large documents

> The app runs fine on CPU; CUDA just speeds things up for large PDFs.

---

## 💻 Installation

### 1. Clone the repository

```bash
git clone https://github.com/ishaanparikh14/PDF-to-Presentation-Summary-and-Mindmap.git
cd PDF-to-Presentation-Summary-and-Mindmap
```

### 2. Create and activate a virtual environment

**Windows**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Key packages installed:

| Package | Version | Purpose |
|---|---|---|
| Flask | 3.0.0 | Web framework & REST API |
| PyMuPDF | 1.26.7 | PDF text & image extraction |
| python-pptx | 1.0.2 | PowerPoint generation |
| PyTorch | 2.7.1+cu118 | Deep learning (optional features) |
| Transformers | 4.57.6 | Hugging Face models |
| manim | 0.19.1 | Mind map rendering |
| openai-whisper | 20250625 | Speech recognition (optional) |
| piper-tts | 1.3.0 | Text-to-speech (optional) |

> PyTorch is bundled with CUDA 11.8 support. If you have no GPU it will automatically fall back to CPU.

### 4. Set up environment variables

Copy the example and fill in your key:

```bash
cp .env.example .env
```

`.env` contents:

```env
UNSPLASH_ACCESS_KEY=your_unsplash_access_key_here
```

**Getting an Unsplash API key:**
1. Go to [unsplash.com/developers](https://unsplash.com/developers)
2. Create a free account and a new application
3. Copy the **Access Key**

---

## 🏃 Running the App

```bash
python app.py
```

Expected output:

```
 * Running on http://0.0.0.0:5000
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

Open **http://localhost:5000** in your browser.

---

## 📖 Usage Guide

### Step 1 — Upload your PDF

- Go to `http://localhost:5000/app`
- Drag and drop or click to upload a `.pdf` (max 50 MB)

### Step 2 — Process the document

Click **Process**. The pipeline runs two steps:
- **Step 1** — Extracts text, images, headings, and equations from the PDF
- **Step 2** — Builds a scene graph that classifies content types

### Step 3 — Generate outputs

| Output | What you get |
|---|---|
| 📊 HTML Slide Deck | Interactive web presentation with Unsplash images and MathJax equations |
| 📑 PowerPoint (`.pptx`) | Fully formatted file, ready for PowerPoint or Google Slides |
| 🧠 Mind Map (`.png`) | Visual hierarchy of document concepts |
| 📝 Summary (`.txt`) | Structured lecture-note-style summary |

### Step 4 — Download or edit

- Download any output directly
- **Edit HTML slides** at `http://localhost:5000/app/edit-html-deck`
- **Explore the mind map** interactively at `http://localhost:5000/app/mindmap-v2`

---

## 🔌 API Reference

Base URL: `http://localhost:5000`

### Upload PDF

```http
POST /api/upload
Content-Type: multipart/form-data
```

```bash
curl -X POST http://localhost:5000/api/upload -F "file=@document.pdf"
```

```json
{ "message": "File uploaded successfully", "filename": "document.pdf" }
```

---

### Process Document

```http
POST /api/process
```

Runs pipeline Steps 1 and 2.

```json
{ "message": "Processing complete", "status": "success" }
```

---

### Generate Outputs

| Endpoint | Method | Description |
|---|---|---|
| `/api/generate/ppt` | POST | Generate PowerPoint presentation |
| `/api/generate/summary` | POST | Generate text summary |
| `/api/generate/mindmap` | POST | Generate mind map PNG |
| `/api/generate/html-deck` | POST | Generate HTML slide deck |

All return:
```json
{ "message": "<output> generated successfully", "filename": "<file>" }
```

---

### Download Outputs

| Endpoint | Method | Returns |
|---|---|---|
| `/api/download/ppt` | GET | `presentation.pptx` |
| `/api/download/summary` | GET | `summary.txt` |
| `/api/download/mindmap` | GET | `mindmap.png` |
| `/api/download/html-deck` | GET | `deck.html` |

---

### Get Generation Progress

```http
GET /api/progress
```

```json
{
  "status": "processing",
  "progress": 75,
  "current_step": "pptx_conversion",
  "message": "Converting to PowerPoint format...",
  "slides": [...]
}
```

`status` values: `idle` · `processing` · `complete` · `error`

---

### Get Mind Map Data

```http
GET /api/data/mindmap
```

Returns the mind map JSON structure used by the interactive viewer.

---

### Full workflow example

```bash
# 1. Upload
curl -X POST http://localhost:5000/api/upload -F "file=@doc.pdf"

# 2. Process
curl -X POST http://localhost:5000/api/process

# 3. Generate PowerPoint
curl -X POST http://localhost:5000/api/generate/ppt

# 4. Download
curl http://localhost:5000/api/download/ppt --output presentation.pptx
```

---

## 📁 Project Structure

> Folders marked **[git-ignored]** are excluded from version control — they contain generated or user-provided files that can always be recreated by running the app.

```
DocuMorph/
│
├── app.py                          # Flask server — main entry point
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
├── .gitignore
├── LICENSE
├── README.md                       # This file
│
├── assets/                         # README screenshots (tracked)
│   ├── Landing Page.png
│   ├── Working.png
│   ├── Processing Pipeline.png
│   ├── Output Formats.png
│   ├── Editable PPT.png
│   └── Editable Outputs of Maps.png
│
├── pipeline/                       # Document processing pipeline
│   ├── step1_document_intent.py    # PDF extraction & section parsing
│   ├── step2_scene_graph.py        # Scene structure generation
│   ├── step3_ppt_generator.py      # PowerPoint slide generation
│   ├── html_to_pptx.py             # HTML → PPTX converter
│   └── run_pipeline.py             # Pipeline orchestrator
│
├── insights/                       # Content generation modules
│   ├── generate_insights.py        # Rule-based insight extraction
│   ├── generate_insights_gemini.py # AI-powered insights (optional)
│   ├── summary/
│   │   └── summary.txt             # [git-ignored] generated summary
│   └── mindmap/
│       ├── render_mindmap.py       # Mind map renderer (tracked)
│       ├── mindmap.json            # [git-ignored] generated data
│       ├── mindmap.md              # [git-ignored] generated markdown
│       └── mindmap.png             # [git-ignored] generated image
│
├── slide_renderer/                 # HTML slide generation
│   ├── render_slides.py            # Slide rendering engine (tracked)
│   ├── deck.html                   # [git-ignored] generated deck
│   ├── assets/                     # [git-ignored] fetched Unsplash images
│   └── templates/                  # Slide layout templates (tracked)
│       ├── intro.html
│       ├── text_visual.html
│       ├── equation.html
│       ├── conclusion.html
│       └── styles/base.css
│
├── templates/                      # Flask Jinja2 templates (tracked)
│   ├── index.html                  # Landing page
│   ├── app.html                    # Main application UI
│   ├── mindmap_v2.html             # Interactive mind map viewer
│   └── html_deck_editor.html       # In-browser deck editor
│
├── static/                         # Static assets served by Flask
│
├── ppt/
│   ├── generated/                  # [git-ignored] generated .pptx files
│   └── themes/                     # PPT themes (tracked)
│
├── data/
│   ├── input/                      # [git-ignored] copied input PDF
│   ├── extracted/                  # [git-ignored] extracted text, images & manifests
│   └── scene_graph/                # [git-ignored] generated scenes.json
│
├── outputs/                        # [git-ignored] all final generated outputs
│   ├── slides/
│   ├── summary/
│   └── mindmap/
│
└── uploads/                        # [git-ignored] user-uploaded PDFs
```

---

## 🏗️ Architecture

### Processing Pipeline

```
┌─────────────────────────────────────────┐
│           INPUT: PDF Document           │
└──────────────────┬──────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│   STEP 1 — Document Intent Extraction   │
│  • Extract text & images (PyMuPDF)      │
│  • Detect headings / sections (regex)   │
│  • Parse LaTeX equations                │
│  Output → data/extracted/               │
└──────────────────┬──────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│   STEP 2 — Scene Graph Construction     │
│  • Classify content types:              │
│    title · narrative · equation · figure│
│  • Build hierarchical structure         │
│  Output → data/scene_graph/scenes.json  │
└────────┬──────────────┬─────────────────┘
         │              │              │
         ▼              ▼              ▼
  ┌────────────┐ ┌────────────┐ ┌────────────┐
  │ HTML Slides│ │  Mind Map  │ │  Summary   │
  │ + PPTX     │ │  PNG/JSON  │ │  TXT       │
  └────────────┘ └────────────┘ └────────────┘
```

### Technology Stack

| Layer | Technology | Role |
|---|---|---|
| Web framework | Flask 3.0 | REST API + HTML templating |
| PDF processing | PyMuPDF 1.26.7 | Text & image extraction |
| Presentations | python-pptx 1.0.2 | `.pptx` generation |
| Mind maps | Manim 0.19.1 | Animated / static rendering |
| AI / NLP (optional) | PyTorch 2.7.1 + Transformers 4.57.6 | Advanced content understanding |
| Equations | MathJax | LaTeX rendering in HTML slides |
| Images | Unsplash API | Contextual stock photos |
| Frontend | HTML5 + CSS3 + JavaScript | Browser UI |

> The core pipeline uses **rule-based NLP** (regex + heuristics). The ML stack is there for optional/experimental AI features.

---

## ⚙️ Configuration

### Environment variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `UNSPLASH_ACCESS_KEY` | **Yes** | — | Unsplash API key for slide images |
| `FLASK_ENV` | No | `development` | Flask environment |
| `FLASK_DEBUG` | No | `True` | Enable debug mode |

### App-level settings (`app.py`)

```python
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB upload limit
app.config['SECRET_KEY'] = 'your-secret-key-here'     # Change for production
```

---

## 🔥 Troubleshooting

**Port 5000 already in use**
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```
Or change the port at the bottom of `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

---

**ModuleNotFoundError**

Make sure the virtual environment is active:
```bash
venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

---

**Unsplash quota exceeded**

The free tier allows 50 requests/hour. Slides still generate without images — just wait for the quota to reset or upgrade your Unsplash plan.

---

**GPU / CUDA not detected**

The app falls back to CPU automatically. To enable GPU:
1. Install [CUDA 11.8](https://developer.nvidia.com/cuda-11-8-0-download-archive)
2. Reinstall PyTorch:
   ```bash
   pip install torch==2.7.1+cu118 --extra-index-url https://download.pytorch.org/whl/cu118
   ```

---

**PDF processing fails**

- Confirm the PDF is not password-protected or corrupted
- Check the file is under 50 MB
- Try a different PDF to isolate the issue

---

## 🤝 Contributing

Contributions are welcome — bug reports, feature requests, and pull requests alike.

### Reporting bugs

Open an issue with:
- Clear steps to reproduce
- Expected vs. actual behaviour
- OS, Python version, and relevant logs
- Screenshots if applicable

### Suggesting features

Open an issue with the `enhancement` label. Include the use case and a rough implementation idea if you have one.

### Submitting a pull request

1. Fork the repo and create a feature branch
   ```bash
   git checkout -b feature/your-feature-name
   ```
2. Make your changes, following the style guide below
3. Commit with a descriptive message
   ```bash
   git commit -m "Add support for password-protected PDFs"
   ```
4. Push and open a PR against `main`

### Code style

- Follow [PEP 8](https://peps.python.org/pep-0008/)
- Add docstrings to all public functions and classes
- Use type hints where practical
- Keep functions small and focused
- Reference any related issues in your PR description

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for full text.

---

## 👨‍💻 Author

**Ishaan Parikh**

- GitHub: [@ishaanparikh14](https://github.com/ishaanparikh14)
- Project: [PDF-to-Presentation-Summary-and-Mindmap](https://github.com/ishaanparikh14/PDF-to-Presentation-Summary-and-Mindmap)

---

## 🙏 Acknowledgements

Built on top of these great open-source projects:

[PyMuPDF](https://pymupdf.readthedocs.io/) · [Flask](https://flask.palletsprojects.com/) · [python-pptx](https://python-pptx.readthedocs.io/) · [PyTorch](https://pytorch.org/) · [Hugging Face Transformers](https://huggingface.co/) · [Manim](https://www.manim.community/) · [MathJax](https://www.mathjax.org/) · [Unsplash](https://unsplash.com/) · [OpenAI Whisper](https://github.com/openai/whisper) · [Piper TTS](https://github.com/rhasspy/piper)

---

<div align="center">

Made with ❤️ by [Ishaan Parikh](https://github.com/ishaanparikh14) · If this helped you, drop a ⭐

</div>
