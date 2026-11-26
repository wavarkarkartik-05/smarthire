"""Reads text out of an uploaded PDF resume."""
import re

from pypdf import PdfReader


def extract_text_from_pdf(file) -> str:
    """Return all text in the PDF. `file` can be a path or a file-like object.

    Raises ValueError with a friendly message if the PDF cannot be read.
    Note: scanned PDFs (photos of paper) contain no text layer, so they return "".
    That would need OCR, which is out of scope for this beginner project.
    """
    try:
        reader = PdfReader(file)
        if reader.is_encrypted:
            raise ValueError("This PDF is password-protected. Please upload an unlocked copy.")
        pages = [page.extract_text() or "" for page in reader.pages]
    except ValueError:
        raise
    except Exception as exc:  # pypdf raises several different error types
        raise ValueError("Could not read this file. Please upload a valid PDF.") from exc

    text = "\n".join(pages)
    return re.sub(r"[ \t]+", " ", text).strip()  # collapse repeated spaces
