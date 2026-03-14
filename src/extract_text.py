from pathlib import Path

import fitz  # PyMuPDF


def extract_text_from_pdf(file_path) -> str:
    """Extract and return the full text from a PDF file."""
    # Convert input into a Path object for reliable file handling.
    pdf_path = Path(file_path)

    # Store text from each page in this list.
    text_parts = []

    # Open the PDF and loop through all pages.
    with fitz.open(pdf_path) as document:
        for page in document:
            # Extract plain text from the current page.
            text_parts.append(page.get_text("text"))

    # Combine all page text into one string and return it.
    return "\n".join(text_parts).strip()
