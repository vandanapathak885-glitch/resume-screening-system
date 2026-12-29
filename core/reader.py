from docx import Document
from pypdf import PdfReader


def read_file(f):
    f.seek(0)
    name = f.name.lower()
    try:
        if name.endswith(".pdf"):
            return "\n".join(p.extract_text() or "" for p in PdfReader(f).pages)
        if name.endswith(".docx"):
            doc = Document(f)
            lines = [p.text for p in doc.paragraphs]
            lines += [c.text for t in doc.tables for r in t.rows for c in r.cells]
            return "\n".join(lines)
        return f.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""