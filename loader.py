import io
import os
from pathlib import Path

import pandas as pd
import pymupdf
import pytesseract
from docx import Document
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = os.getenv("TESSERACT_CMD", r"C:\Program Files\Tesseract-OCR\tesseract.exe")
MIN_CHARS = 20                                   # fewer characters than this -> treat the page as scanned
SUPPORTED = {".pdf", ".docx", ".xlsx"}


def _item(text, source, where):
    return {"text": text, "source": source, "page_or_section": where}


def _pdf(path):
    items = []
    for i, page in enumerate(pymupdf.open(path), 1):
        text = page.get_text().strip()
        if len(text) < MIN_CHARS:                # OCR fallback
            img = Image.open(io.BytesIO(page.get_pixmap(dpi=300).tobytes("png")))
            text = pytesseract.image_to_string(img).strip()
            print(f"  OCR used: {path.name} page {i} ({len(text)} chars)")
        if text:
            items.append(_item(text, path.name, i))
    return items


def _docx(path):
    doc = Document(path)
    items, heading, buf = [], "Introduction", []
    for p in doc.paragraphs:
        if not p.text.strip():
            continue
        if p.style.name.startswith("Heading"):
            if buf:
                items.append(_item("\n".join(buf), path.name, heading))
            heading, buf = p.text, []
        else:
            buf.append(p.text)
    if buf:
        items.append(_item("\n".join(buf), path.name, heading))
    for n, t in enumerate(doc.tables, 1):
        rows = [[c.text.strip() for c in r.cells] for r in t.rows]
        if len(rows) > 1:
            text = "\n".join(", ".join(f"{h}: {v}" for h, v in zip(rows[0], r) if v) for r in rows[1:])
            items.append(_item(text, path.name, f"table {n}"))
    return items


def _xlsx(path):
    items = []
    for sheet, df in pd.read_excel(path, sheet_name=None).items():
        for i, row in enumerate(df.to_dict("records"), 2):
            cells = {k: v for k, v in row.items() if pd.notna(v) and str(v).strip()}   # skip empty cells
            if cells:
                items.append(_item(f"{sheet}: " + ", ".join(f"{k} is {v}" for k, v in cells.items()),
                                   path.name, f"{sheet} row {i}"))
    return items


def load_document(path):
    """Returns a list of {text, source, page_or_section} for pdf, docx and xlsx."""
    path = Path(path)
    loaders = {".pdf": _pdf, ".docx": _docx, ".xlsx": _xlsx}
    if path.suffix.lower() not in loaders:
        raise ValueError(f"Unsupported file type '{path.suffix}'. Supported: {', '.join(sorted(SUPPORTED))}")
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return loaders[path.suffix.lower()](path)