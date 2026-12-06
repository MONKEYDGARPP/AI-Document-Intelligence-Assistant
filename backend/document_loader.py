import pymupdf
from pathlib import Path


def extract_pdf_text(pdf_path):

    pdf_path = Path(pdf_path)

    # Check whether the PDF exists
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    # Check the file extension
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    extracted_pages = []

    # Open the PDF document
    with pymupdf.open(pdf_path) as document:

        # Check whether the PDF contains pages
        if len(document) == 0:
            raise ValueError("The PDF contains no pages.")

        # Read each page
        for page_number,page in enumerate(document, start=1):

            # Extract text from the current page
            page_text = page.get_text("text",sort=True)

            # Store page information
            extracted_pages.append({
                "page_number": page_number,
                "text": page_text
            })

    # Check whether any readable text was extracted
    if not any(page["text"].strip() for page in extracted_pages):
        raise ValueError(
            "No readable text found in the PDF."
        )

    return extracted_pages