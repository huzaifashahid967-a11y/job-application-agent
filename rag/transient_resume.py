from io import BytesIO
from pathlib import Path

from pypdf import PdfReader


SUPPORTED_RESUME_TYPES = {".pdf", ".txt", ".md"}


def extract_resume_text(filename: str, content: bytes) -> str:
    suffix = Path(filename or "").suffix.lower()

    if not content:
        raise ValueError("The uploaded resume file is empty.")

    if suffix not in SUPPORTED_RESUME_TYPES:
        supported = ", ".join(sorted(SUPPORTED_RESUME_TYPES))
        raise ValueError(f"Unsupported resume file type. Upload one of: {supported}.")

    if suffix == ".pdf":
        reader = PdfReader(BytesIO(content))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    else:
        text = content.decode("utf-8", errors="ignore")

    if not text.strip():
        raise ValueError("The uploaded resume did not contain readable text.")

    return text
