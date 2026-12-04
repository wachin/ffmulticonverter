# Test Files for FF Multi Converter

This directory contains a comprehensive suite of synthetic, copyright-free test files designed for manual and automated testing of all conversion tabs in FF Multi Converter (Audio, Video, Images, Documents, and platform-specific presets).

All files are programmatically generated using FFmpeg, Python (Pillow, openpyxl, python-docx, and ReportLab), ensuring they are 100% free of copyright restrictions.

---

## Directory Structure

### `audio/`
Small audio sample files in multiple containers and codecs:
- **`sine_440hz_2s.wav`** / `.mp3` / `.ogg` / `.flac` / `.m4a` / `.opus` — 440Hz A4 sine tone (2 seconds).
- **`multi_tone_3s.wav`** — Multi-frequency tone (440Hz + 880Hz mixed).
- **`white_noise_2s.wav`** — White noise test signal.

### `video/`
Video sample files across various resolutions, aspect ratios, and containers (MP4, WebM, MKV, MOV, AVI):
- **`color_bars_640x480_5s.*`** — SMPTE color bars (480p, 4:3).
- **`test_pattern_720p_5s.*`** — Test pattern source (720p, 16:9).
- **`test_pattern_1080p_5s.*`** — Test pattern source (1080p, 16:9).
- **`vertical_1080x1920_5s.*`** — Vertical video (1080x1920, 9:16) for TikTok, Instagram Reels, and YouTube Shorts preset testing.
- **`square_1080x1080_5s.*`** — Square video (1080x1080, 1:1) for Instagram feed preset testing.

### `images/`
Raster images in various formats and test patterns:
- **`color_squares.png`** — Grid of primary/secondary color blocks.
- **`gradient_rgb.png`** — Smooth RGB color gradient.
- **`text_and_shapes.png`** — Multilingual text (English, Spanish, French, Chinese, Japanese, Arabic) and geometric shapes.
- **`transparent_overlays.png`** — RGBA transparent shapes.
- **`smptebars_1920x1080.png`** — High-res color bars.
- **`mandelbrot_640x480.png`** — Fractal image for compression testing.
- **`life_320x240.png`** — Conway's Game of Life pattern.
- **`rgbtestsrc_640x480.png`** — RGB test source pattern.

### `documents/`
Spreadsheets, text documents, and PDFs:
- **`sample_workbook.xlsx`** — Multi-tab Excel workbook (Data, Formulas, Formatted Report).
- **`budget_template.xlsx`** — Financial spreadsheet with calculations and currency formatting.
- **`wide_data.xlsx`** — Spreadsheet with 26 columns (A-Z) and multiple rows.
- **`sample_document.docx`** — Word document with styled headings, bullet lists, tables, and multilingual text.
- **`document_with_diagram.docx`** — Word document containing flowchart/diagram layout descriptions.
- **`multi_page_document.docx`** — 5-page Word document with page breaks.
- **`simple_test.pdf`** — Single-page PDF with text, vector lines, and shapes.
- **`multi_page_test.pdf`** — 3-page PDF document.
- **`image_based_sample.pdf`** — Scanned-look document for OCR/conversion testing.
- **`table_test.pdf`** — PDF containing a formatted table.

---

## Regeneration

You can regenerate or recreate all test files at any time by running the generator script from the repository root:

```bash
python generate_test_files.py
```

### Dependencies
The generator script requires:
- `ffmpeg` (available on system PATH)
- Python packages: `Pillow`, `openpyxl`, `python-docx`, `reportlab`
