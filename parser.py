import io
import re
from typing import Optional


def parse_syllabus_text(raw_text: str) -> str:
    """Clean and normalize raw text syllabus."""
    if not raw_text:
        return ""

    # Normalize newlines
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    # Remove multiple blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Strip leading/trailing whitespaces per line
    lines = [line.strip() for line in text.split("\n")]
    return "\n".join([line for line in lines if line])


def parse_syllabus_pdf(file_bytes: bytes) -> str:
    """Extract clean text content from PDF bytes using pypdf."""
    try:
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(file_bytes))
        extracted_text = []

        for page_idx, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                extracted_text.append(text)

        full_text = "\n".join(extracted_text)
        return parse_syllabus_text(full_text)
    except Exception as e:
        print(f"Error parsing PDF: {e}")
        return ""
