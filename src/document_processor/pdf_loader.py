import pymupdf
import re


def clean_page_text(text):
    """
    Clean extracted PDF text while preserving
    meaningful sentences and line breaks.
    """

    # Normalize line endings
    text = text.replace("\r", "\n")

    # Remove excessive spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_text_from_pdf(pdf_file):
    """
    Extract and clean PDF text page by page.
    Preserve original page numbers.
    """

    document = pymupdf.open(
        stream=pdf_file.read(),
        filetype="pdf"
    )

    extracted_pages = []

    try:

        for page_number, page in enumerate(
            document,
            start=1
        ):

            raw_text = page.get_text("text")

            cleaned_text = clean_page_text(raw_text)

            if cleaned_text:

                extracted_pages.append({
                    "page": page_number,
                    "text": cleaned_text
                })

    finally:
        document.close()

    return extracted_pages