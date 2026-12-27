import re


def split_text_into_chunks(pages, chunk_size=700, overlap=150):
    """
    Split PDF text into overlapping sentence-based chunks.
    Preserve page numbers and complete sentences.
    """

    chunks = []

    for page in pages:

        text = page["text"].strip()
        page_number = page["page"]

        if not text:
            continue

        # Split text into sentences
        sentences = re.split(
            r'(?<=[.!?])\s+',
            text
        )

        current_chunk = ""

        for sentence in sentences:

            sentence = sentence.strip()

            if not sentence:
                continue

            # Handle sentences longer than chunk size
            if len(sentence) > chunk_size:

                if current_chunk.strip():
                    chunks.append({
                        "text": current_chunk.strip(),
                        "page": page_number
                    })

                    current_chunk = ""

                for start in range(0, len(sentence), chunk_size - overlap):
                    part = sentence[start:start + chunk_size]

                    if part.strip():
                        chunks.append({
                            "text": part.strip(),
                            "page": page_number
                        })

                continue

            # Add sentence if it fits
            if len(current_chunk) + len(sentence) + 1 <= chunk_size:

                current_chunk += sentence + " "

            else:

                if current_chunk.strip():

                    chunks.append({
                        "text": current_chunk.strip(),
                        "page": page_number
                    })

                # Keep the last overlap characters
                overlap_text = current_chunk[-overlap:].strip()

                current_chunk = (
                    overlap_text + " " + sentence + " "
                )

        # Save remaining text
        if current_chunk.strip():

            chunks.append({
                "text": current_chunk.strip(),
                "page": page_number
            })

    return chunks