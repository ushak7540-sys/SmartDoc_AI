import ollama


class DocumentSummarizer:

    def __init__(self, model="llama3.2:3b"):
        self.model = model

    def summarize(self, chunks):

        if not chunks:
            return "No document content available."

        context = "\n\n".join(
            chunk.get("text", "")
            for chunk in chunks
            if chunk.get("text", "").strip()
        )

        if not context:
            return "No readable text found in the document."

        prompt = f"""
You are SmartDoc AI Document Summarizer.

Summarize ONLY the supplied document content.

Rules:
1. Use simple English.
2. Include the main ideas.
3. Organize the summary with headings.
4. Include important points.
5. Do not add outside information.
6. Do not invent facts.

DOCUMENT CONTENT:
{context}

SUMMARY:
"""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                options={"temperature": 0}
            )

            summary = response["message"]["content"].strip()

            if not summary:
                return "Unable to generate a summary."

            return summary

        except Exception as error:
            print("Summarization error:", error)
            return "Unable to connect to Ollama. Please check whether it is running."