"""
parser.py
---------
Utilities for extracting and cleaning text from PDF resume files.
"""

import pdfplumber


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract all text from a PDF file using pdfplumber.

    Each page's text is stripped of leading/trailing whitespace.
    Empty or unreadable pages are skipped safely without raising errors.

    Args:
        pdf_path (str): Absolute or relative path to the PDF file.

    Returns:
        str: A single string containing all extracted text, with pages
             separated by newlines. Returns an empty string if the PDF
             has no readable text.

    Raises:
        FileNotFoundError: If the given pdf_path does not exist.
        pdfplumber.exceptions.PDFSyntaxError: If the file is not a valid PDF.
    """
    page_texts: list[str] = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            try:
                text = page.extract_text()
            except Exception as exc:
                # Log and skip any page that raises an unexpected error
                print(f"[parser] Warning: could not extract text from page {page_number}: {exc}")
                continue

            # Skip None results and pages that are entirely whitespace
            if text and text.strip():
                page_texts.append(text.strip())

    return "\n".join(page_texts)
