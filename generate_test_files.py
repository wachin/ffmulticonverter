#!/usr/bin/env python3
"""
Generate copyright-free test files for FF Multi Converter testing.
Creates audio, video, image, and document test files.
"""

import os
import subprocess
import sys
from pathlib import Path

try:
    import openpyxl
    from openpyxl.drawing.image import Image as XLImage
    from openpyxl.chart import BarChart, Reference
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    print("openpyxl not available, Excel files will be skipped")

try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    PYTHON_DOCX_AVAILABLE = True
except ImportError:
    PYTHON_DOCX_AVAILABLE = False
    print("python-docx not available, Word files will be skipped")

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("PIL/Pillow not available, images will be limited")


BASE_DIR = Path(__file__).parent
TEST_DIR = BASE_DIR / "test_files"
AUDIO_DIR = TEST_DIR / "audio"
VIDEO_DIR = TEST_DIR / "video"
IMAGES_DIR = TEST_DIR / "images"
DOCS_DIR = TEST_DIR / "documents"


def run_cmd(cmd, cwd=None):
    """Run command and return success."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)


def generate_audio_files():
    """Generate test audio files using ffmpeg."""
    print("\n=== Generating Audio Files ===")
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Sine wave WAV (440Hz A4, 2 seconds)
    print("Generating sine wave WAV...")
    ok, out, err = run_cmd(f'ffmpeg -f lavfi -i "sine=frequency=440:duration=2:sample_rate=44100" -y "{AUDIO_DIR}/sine_440hz_2s.wav"')
    print("  OK" if ok else f"  FAILED: {err}")

    # 2. Multi-frequency tone WAV
    print("Generating multi-tone WAV...")
    ok, out, err = run_cmd(f'ffmpeg -f lavfi -i "sine=frequency=440:duration=3:sample_rate=44100" -f lavfi -i "sine=frequency=880:duration=3:sample_rate=44100" -filter_complex "amix=inputs=2" -y "{AUDIO_DIR}/multi_tone_3s.wav"')
    print("  OK" if ok else f"  FAILED: {err}")

    # 3. White noise
    print("Generating white noise...")
    ok, out, err = run_cmd(f'ffmpeg -f lavfi -i "anoisesrc=color=white:duration=2:sample_rate=44100" -y "{AUDIO_DIR}/white_noise_2s.wav"')
    print("  OK" if ok else f"  FAILED: {err}")

    # 4. Convert to other formats
    formats = ['mp3', 'ogg', 'flac', 'm4a', 'opus', 'wav']
    for fmt in formats:
        if fmt == 'wav':
            continue
        print(f"Converting to {fmt}...")
        ok, out, err = run_cmd(f'ffmpeg -i "{AUDIO_DIR}/sine_440hz_2s.wav" -y "{AUDIO_DIR}/sine_440hz_2s.{fmt}"')
        print("  OK" if ok else f"  FAILED: {err}")


def generate_video_files():
    """Generate test video files using ffmpeg."""
    print("\n=== Generating Video Files ===")
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Color bars (test pattern)
    print("Generating SMPTE color bars...")
    ok, out, err = run_cmd(f'ffmpeg -f lavfi -i "smptebars=duration=5:size=640x480:rate=30" -y "{VIDEO_DIR}/color_bars_640x480_5s.mp4"')
    print("  OK" if ok else f"  FAILED: {err}")

    # 2. Gradient test pattern
    print("Generating gradient test pattern...")
    ok, out, err = run_cmd(f'ffmpeg -f lavfi -i "testsrc=duration=5:size=1280x720:rate=30" -y "{VIDEO_DIR}/test_pattern_720p_5s.mp4"')
    print("  OK" if ok else f"  FAILED: {err}")

    # 3. RGB test pattern
    print("Generating RGB test pattern...")
    ok, out, err = run_cmd(f'ffmpeg -f lavfi -i "testsrc2=duration=5:size=1920x1080:rate=30" -y "{VIDEO_DIR}/test_pattern_1080p_5s.mp4"')
    print("  OK" if ok else f"  FAILED: {err}")

    # 4. Vertical video (9:16) for TikTok/Reels/Shorts testing
    print("Generating vertical video (1080x1920)...")
    ok, out, err = run_cmd(f'ffmpeg -f lavfi -i "testsrc=duration=5:size=1080x1920:rate=30" -y "{VIDEO_DIR}/vertical_1080x1920_5s.mp4"')
    print("  OK" if ok else f"  FAILED: {err}")

    # 5. Square video (1:1) for Instagram
    print("Generating square video (1080x1080)...")
    ok, out, err = run_cmd(f'ffmpeg -f lavfi -i "testsrc=duration=5:size=1080x1080:rate=30" -y "{VIDEO_DIR}/square_1080x1080_5s.mp4"')
    print("  OK" if ok else f"  FAILED: {err}")

    # 6. Convert to other formats
    for src in VIDEO_DIR.glob("*.mp4"):
        for fmt in ['webm', 'mkv', 'mov', 'avi']:
            out_file = src.with_suffix(f'.{fmt}')
            print(f"Converting {src.name} to {fmt}...")
            ok, out, err = run_cmd(f'ffmpeg -i "{src}" -y "{out_file}"')
            print("  OK" if ok else f"  FAILED: {err}")


def generate_image_files():
    """Generate test image files using PIL and ffmpeg."""
    print("\n=== Generating Image Files ===")
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    if PIL_AVAILABLE:
        from PIL import Image, ImageDraw, ImageFont

        # 1. Simple colored squares
        print("Generating colored squares PNG...")
        img = Image.new('RGB', (800, 600), color='white')
        draw = ImageDraw.Draw(img)
        colors = ['red', 'green', 'blue', 'yellow', 'cyan', 'magenta', 'black', 'white']
        for i, color in enumerate(colors):
            x = (i % 4) * 200
            y = (i // 4) * 300
            draw.rectangle([x, y, x+190, y+290], fill=color, outline='black')
        img.save(IMAGES_DIR / "color_squares.png")
        print("  OK")

        # 2. Gradient image
        print("Generating gradient PNG...")
        img = Image.new('RGB', (1024, 768))
        for x in range(1024):
            for y in range(768):
                r = int(255 * x / 1023)
                g = int(255 * y / 767)
                b = 128
                img.putpixel((x, y), (r, g, b))
        img.save(IMAGES_DIR / "gradient_rgb.png")
        print("  OK")

        # 3. Text with Unicode
        print("Generating text image...")
        img = Image.new('RGB', (800, 400), color='white')
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 32)
        except:
            font = ImageFont.load_default()
        text = "Test Image: English, Español, Français, 中文, 日本語, العربية"
        draw.text((50, 50), text, fill='black', font=font)
        draw.text((50, 150), "Lines, circles, rectangles:", fill='blue', font=font)
        draw.line([50, 220, 750, 220], fill='red', width=3)
        draw.ellipse([50, 250, 200, 350], outline='green', width=3)
        draw.rectangle([250, 250, 400, 350], outline='blue', width=3)
        img.save(IMAGES_DIR / "text_and_shapes.png")
        print("  OK")

        # 4. Transparent PNG
        print("Generating transparent PNG...")
        img = Image.new('RGBA', (400, 400), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse([50, 50, 350, 350], fill=(255, 0, 0, 128), outline=(255, 0, 0, 255), width=5)
        draw.rectangle([100, 100, 300, 300], fill=(0, 255, 0, 128), outline=(0, 255, 0, 255), width=5)
        img.save(IMAGES_DIR / "transparent_overlays.png")
        print("  OK")

    # 5. Generate via ffmpeg (test patterns)
    print("Generating test pattern images via ffmpeg...")
    patterns = [
        ("smptebars", "1920x1080"),
        ("testsrc", "1920x1080"),
        ("testsrc2", "1280x720"),
        ("rgbtestsrc", "640x480"),
        ("color=c=red", "320x240"),
        ("color=c=blue", "320x240"),
        ("color=c=green", "320x240"),
        ("mandelbrot", "640x480"),
        ("life", "320x240"),
    ]

    for pattern, size in patterns:
        out_file = IMAGES_DIR / f"{pattern}_{size}.png"
        if '=' in pattern:
            # color=c=red format
            cmd = f'ffmpeg -f lavfi -i "{pattern}:size={size}" -vframes 1 -y "{out_file}"'
        else:
            cmd = f'ffmpeg -f lavfi -i "{pattern}=size={size}" -vframes 1 -y "{out_file}"'
        ok, out, err = run_cmd(cmd)
        print(f"  {pattern}: {'OK' if ok else 'FAILED'}")


def generate_document_files():
    """Generate test document files (Excel, Word, PDF)."""
    print("\n=== Generating Document Files ===")
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    # Generate Excel files
    if OPENPYXL_AVAILABLE:
        print("Generating Excel files...")

        # Simple multi-sheet workbook
        wb = openpyxl.Workbook()

        # Sheet 1: Basic data
        ws1 = wb.active
        ws1.title = "Data"
        ws1['A1'] = "Product"
        ws1['B1'] = "Price"
        ws1['C1'] = "Stock"
        data = [
            ("Widget A", 19.99, 100),
            ("Widget B", 29.99, 50),
            ("Widget C", 9.99, 200),
            ("Gadget X", 49.99, 25),
            ("Gadget Y", 79.99, 10),
        ]
        for row, (prod, price, stock) in enumerate(data, 2):
            ws1[f'A{row}'] = prod
            ws1[f'B{row}'] = price
            ws1[f'C{row}'] = stock

        # Sheet 2: Formulas
        ws2 = wb.create_sheet("Formulas")
        ws2['A1'] = "Value 1"
        ws2['B1'] = "Value 2"
        ws2['C1'] = "Sum"
        ws2['D1'] = "Average"
        for i in range(2, 11):
            ws2[f'A{i}'] = i * 10
            ws2[f'B{i}'] = i * 5
            ws2[f'C{i}'] = f'=A{i}+B{i}'
            ws2[f'D{i}'] = f'=AVERAGE(A{i}:B{i})'
        ws2['C11'] = '=SUM(C2:C10)'
        ws2['D11'] = '=AVERAGE(D2:D10)'

        # Sheet 3: Formatted
        ws3 = wb.create_sheet("Formatted")
        ws3['A1'] = "Formatted Report"
        ws3['A1'].font = openpyxl.styles.Font(bold=True, size=16)
        ws3.merge_cells('A1:C1')
        headers = ["Category", "Item", "Amount"]
        for col, h in enumerate(headers, 1):
            cell = ws3.cell(row=3, column=col, value=h)
            cell.font = openpyxl.styles.Font(bold=True)
            cell.fill = openpyxl.styles.PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.font = openpyxl.styles.Font(bold=True, color="FFFFFF")

        wb.save(DOCS_DIR / "sample_workbook.xlsx")
        print("  sample_workbook.xlsx: OK")

        # Financial workbook
        wb2 = openpyxl.Workbook()
        ws = wb2.active
        ws.title = "Budget"
        ws['A1'] = "Monthly Budget"
        ws['A1'].font = openpyxl.styles.Font(bold=True, size=14)
        categories = ["Income", "Rent", "Utilities", "Food", "Transport", "Entertainment", "Savings"]
        amounts = [5000, -1500, -300, -600, -200, -150, 1250]
        ws['A3'] = "Category"
        ws['B3'] = "Amount"
        ws['C3'] = "Notes"
        for i, (cat, amt) in enumerate(zip(categories, amounts), 4):
            ws[f'A{i}'] = cat
            ws[f'B{i}'] = amt
            ws[f'B{i}'].number_format = '$#,##0.00'
        ws['B11'] = '=SUM(B4:B10)'
        ws['B11'].font = openpyxl.styles.Font(bold=True)
        ws['A11'] = "Total"
        wb2.save(DOCS_DIR / "budget_template.xlsx")
        print("  budget_template.xlsx: OK")

        # Wide workbook with many columns
        wb3 = openpyxl.Workbook()
        ws = wb3.active
        ws.title = "Wide Data"
        for col in range(1, 27):  # A-Z
            ws.cell(row=1, column=col, value=f"Col{col}")
        for row in range(2, 21):
            for col in range(1, 27):
                ws.cell(row=row, column=col, value=f"R{row}C{col}")
        wb3.save(DOCS_DIR / "wide_data.xlsx")
        print("  wide_data.xlsx: OK")

    # Generate Word documents
    if PYTHON_DOCX_AVAILABLE:
        print("Generating Word documents...")

        # Simple document
        doc = Document()
        doc.add_heading('Test Document', 0)

        p = doc.add_paragraph('This is a sample document for testing conversion.')
        p.add_run(' It contains ').bold = True
        p.add_run('formatted text').italic = True

        doc.add_heading('Section 1: Lists', level=1)
        for item in ['First item', 'Second item', 'Third item', 'Fourth item']:
            doc.add_paragraph(item, style='List Bullet')

        doc.add_heading('Section 2: Table', level=1)
        table = doc.add_table(rows=4, cols=3)
        table.style = 'Table Grid'
        headers = ['Name', 'Value', 'Description']
        for i, h in enumerate(headers):
            table.rows[0].cells[i].text = h
        data = [
            ('Alpha', '100', 'First item'),
            ('Beta', '200', 'Second item'),
            ('Gamma', '300', 'Third item'),
        ]
        for i, (name, val, desc) in enumerate(data, 1):
            table.rows[i].cells[0].text = name
            table.rows[i].cells[1].text = val
            table.rows[i].cells[2].text = desc

        doc.add_heading('Section 3: Unicode', level=1)
        doc.add_paragraph('English: Hello World')
        doc.add_paragraph('Español: Hola Mundo')
        doc.add_paragraph('Français: Bonjour le monde')
        doc.add_paragraph('中文: 你好世界')
        doc.add_paragraph('日本語: こんにちは世界')
        doc.add_paragraph('العربية: مرحبا بالعالم')

        doc.save(DOCS_DIR / "sample_document.docx")
        print("  sample_document.docx: OK")

        # Document with image placeholder
        doc2 = Document()
        doc2.add_heading('Document with Images', 0)
        doc2.add_paragraph('This document references images for conversion testing.')
        doc2.add_heading('Diagram Description', level=1)
        doc2.add_paragraph('A flowchart would appear here showing the conversion process:')
        doc2.add_paragraph('Input File → Select Preset → Convert → Output File', style='List Bullet')
        doc2.add_paragraph('The actual image conversion is tested separately via the Images tab.')
        doc2.save(DOCS_DIR / "document_with_diagram.docx")
        print("  document_with_diagram.docx: OK")

        # Multi-page document
        doc3 = Document()
        for page in range(1, 6):
            doc3.add_heading(f'Page {page}', level=1)
            doc3.add_paragraph(f'This is the content of page {page}. ' * 10)
            if page < 5:
                doc3.add_page_break()
        doc3.save(DOCS_DIR / "multi_page_document.docx")
        print("  multi_page_document.docx: OK")

    # Generate PDF files using LibreOffice headless if available
    print("Generating PDF files...")
    ok, out, err = run_cmd('which libreoffice || which soffice || which soffice.com')
    if ok:
        print("  LibreOffice found, converting docs to PDF...")
        for docx in DOCS_DIR.glob("*.docx"):
            pdf = docx.with_suffix('.pdf')
            ok2, out2, err2 = run_cmd(f'libreoffice --headless --convert-to pdf "{docx}" --outdir "{DOCS_DIR}"')
            print(f"    {docx.name} -> PDF: {'OK' if ok2 else 'FAILED'}")

        for xlsx in DOCS_DIR.glob("*.xlsx"):
            pdf = xlsx.with_suffix('.pdf')
            ok2, out2, err2 = run_cmd(f'libreoffice --headless --convert-to pdf "{xlsx}" --outdir "{DOCS_DIR}"')
            print(f"    {xlsx.name} -> PDF: {'OK' if ok2 else 'FAILED'}")
    else:
        print("  LibreOffice not found, creating simple PDF via other means...")
        # Try to create a simple PDF using reportlab if available
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.pdfgen import canvas

            c = canvas.Canvas(str(DOCS_DIR / "simple_test.pdf"), pagesize=letter)
            c.drawString(100, 750, "Simple Test PDF")
            c.drawString(100, 700, "Generated by reportlab for conversion testing")
            c.drawString(100, 650, "Contains: text, lines, shapes")
            c.line(100, 630, 500, 630)
            c.rect(100, 550, 200, 50)
            c.ellipse(350, 550, 450, 600)
            c.save()
            print("  simple_test.pdf: OK")

            # Multi-page PDF
            c = canvas.Canvas(str(DOCS_DIR / "multi_page_test.pdf"), pagesize=letter)
            for page in range(1, 4):
                c.drawString(100, 750, f"Page {page} of 3")
                c.drawString(100, 700, f"Content for page {page}")
                c.showPage()
            c.save()
            print("  multi_page_test.pdf: OK")
        except ImportError:
            print("  reportlab not available, skipping PDF generation")


def main():
    print("=" * 60)
    print("FF Multi Converter - Test File Generator")
    print("=" * 60)

    generate_audio_files()
    generate_video_files()
    generate_image_files()
    generate_document_files()

    print("\n" + "=" * 60)
    print("Test file generation complete!")
    print("=" * 60)

    # Summary
    for subdir in ['audio', 'video', 'images', 'documents']:
        dir_path = TEST_DIR / subdir
        if dir_path.exists():
            files = list(dir_path.glob('*'))
            print(f"\n{subdir.capitalize()} ({len(files)} files):")
            for f in sorted(files):
                size_kb = f.stat().st_size / 1024
                print(f"  {f.name} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()