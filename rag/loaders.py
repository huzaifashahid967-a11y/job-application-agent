"""
Loads raw text out of whatever's sitting in data/ (CV PDF, job postings as
.txt/.md, notes, etc). Keep this dumb and simple — its only job is
file -> plain string.
"""
from pathlib import Path
from pypdf import PdfReader


def load_document(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    elif path.suffix.lower() in (".txt", ".md"):
        return path.read_text(encoding="utf-8", errors="ignore")
    else:
        raise ValueError(f"Unsupported file type: {path.suffix}")


def load_all_documents(data_dir: Path) -> list[tuple[str, str]]:
    """Returns list of (filename, text) for every supported file in data_dir."""
    docs = []
    for path in sorted(data_dir.iterdir()):
        if path.suffix.lower() in (".pdf", ".txt", ".md"):
            text = load_document(path)
            if text.strip():
                docs.append((path.name, text))
    return docs
