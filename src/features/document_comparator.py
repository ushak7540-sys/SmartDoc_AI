import ollama


class DocumentComparator:

    def __init__(self, model="llama3.2:3b"):
        self.model = model

    def compare_documents(self, document1, document2):

        if not document1 or not document2:
            return "Please provide two readable PDF documents."

        text1 = "\n\n".join(
            page.get("text", "")
            for page in document1
            if page.get("text", "").strip()
        )

        text2 = "\n\n".join(
            page.get("text", "")
            for page in document2
            if page.get("text", "").strip()
        )

        if not text1 or not text2:
            return "Unable to compare. One or both PDFs contain no readable text."

        prompt = f"""
You are SmartDoc AI Document Comparison Assistant.

Compare the following two PDF documents carefully.

DOCUMENT 1:
{text1}

DOCUMENT 2:
{text2}

Provide the comparison using these headings:

1. Overview of Document 1
2. Overview of Document 2
3. Common Topics
4. Unique Topics in Document 1
5. Unique Topics in Document 2
6. Key Differences
7. Final Comparison Summary

Rules:
- Use only the supplied document content.
- Do not invent information.
- Clearly explain similarities and differences.
- Use simple English.
- If information is missing, mention it.
- Do not assume that missing text means the documents disagree.
"""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                options={"temperature": 0}
            )

            result = response["message"]["content"].strip()

            if not result:
                return "Unable to generate the comparison."

            return result

        except Exception as error:
            print("Document comparison error:", error)

            return (
                "Unable to connect to Ollama. "
                "Please check whether Ollama is running."
            )