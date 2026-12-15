"""Build the course report DOCX and fill static TOC page numbers from a PDF pass.

Usage (with backend/.venv active or its Python):
    .venv/Scripts/python.exe docs/tools/generate_report.py
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

from docx import Document
from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docx_helpers import setup_document
from report_content import OUTLINE, build_content

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
OUT_DIR = DOCS / "tools" / "output"
FINAL_DOCX = DOCS / "晴川优品电商系统课程设计报告.docx"
FINAL_PDF = DOCS / "晴川优品电商系统课程设计报告.pdf"
SOFFICE_CANDIDATES = [
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
]


def find_soffice():
    for candidate in SOFFICE_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    found = shutil.which("soffice")
    if found:
        return found
    raise RuntimeError("LibreOffice is required to compute TOC page numbers and verify pagination.")


def save_doc(doc, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


def convert_to_pdf(docx_path, out_dir):
    soffice = find_soffice()
    out_dir.mkdir(parents=True, exist_ok=True)
    command = [
        soffice,
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        str(out_dir),
        str(docx_path),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=240)
    if result.returncode != 0:
        raise RuntimeError(f"LibreOffice conversion failed: {result.stderr or result.stdout}")
    pdf_path = out_dir / (docx_path.stem + ".pdf")
    if not pdf_path.exists():
        raise RuntimeError(f"PDF not found after conversion: {pdf_path}")
    return pdf_path


def normalize(value):
    return re.sub(r"\s+", "", value or "")


def read_outline(pdf_path):
    reader = PdfReader(str(pdf_path))
    page_map = {}

    def walk(items):
        for item in items:
            if isinstance(item, list):
                walk(item)
            else:
                title = getattr(item, "title", "").strip()
                if title:
                    try:
                        page = reader.get_destination_page_number(item) + 1
                    except Exception:
                        continue
                    page_map.setdefault(title, page)

    walk(reader.outline)
    return reader, page_map


def fallback_page_map(reader, page_map, titles):
    page_texts = [normalize(page.extract_text() or "") for page in reader.pages]
    for title in titles:
        if title in page_map:
            continue
        needle = normalize(title)
        matches = [index + 1 for index, text in enumerate(page_texts) if needle and needle in text]
        if matches:
            page_map[title] = matches[-1]
    return page_map


def main():
    placeholder_pages = {heading: "00" for heading, _ in OUTLINE}
    first_doc = build_content(placeholder_pages)
    first_docx = OUT_DIR / "report_pass1.docx"
    save_doc(first_doc, first_docx)
    first_pdf = convert_to_pdf(first_docx, OUT_DIR)

    reader, page_map = read_outline(first_pdf)
    page_map = fallback_page_map(reader, page_map, [heading for heading, _ in OUTLINE])
    missing = [heading for heading, _ in OUTLINE if heading not in page_map]
    if missing:
        raise RuntimeError("Missing TOC page numbers for: " + " | ".join(missing))

    final_doc = build_content(page_map)
    save_doc(final_doc, FINAL_DOCX)

    # Verify the final pagination and save a PDF copy for visual checking.
    final_pdf = convert_to_pdf(FINAL_DOCX, OUT_DIR)
    final_reader, final_outline = read_outline(final_pdf)
    final_outline = fallback_page_map(final_reader, final_outline, [heading for heading, _ in OUTLINE])
    changed = [
        heading
        for heading, _ in OUTLINE
        if final_outline.get(heading) != page_map.get(heading)
    ]
    if changed:
        raise RuntimeError("Pagination changed after filling TOC: " + " | ".join(changed))

    shutil.copyfile(final_pdf, FINAL_PDF)

    print(f"DOCX: {FINAL_DOCX}")
    print(f"PDF:  {FINAL_PDF}")
    print(f"Pages: {len(final_reader.pages)}")
    for heading, level in OUTLINE:
        indent = "  " if level == 2 else ""
        print(f"{indent}{heading}: {page_map[heading]}")


if __name__ == "__main__":
    main()
