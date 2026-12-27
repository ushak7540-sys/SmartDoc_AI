import ollama
import json


class LearningRoadmap:

    def __init__(self, model="llama3.2:3b"):
        self.model = model

    def generate_roadmap(self, chunks):

        if not chunks:
            return []

        context = "\n\n".join(
            chunk.get("text", "").strip()
            for chunk in chunks
            if chunk.get("text", "").strip()
        )

        if not context:
            return []

        prompt = f"""
You are SmartDoc AI Learning Roadmap Generator.

Create a learning roadmap using ONLY the uploaded
document content.

Return valid JSON in this format:

{{
    "roadmap": [
        {{
            "stage": "Stage 1",
            "title": "Topic name",
            "topics": [
                "Topic 1",
                "Topic 2"
            ],
            "description": "Short explanation"
        }}
    ]
}}

Rules:
1. Identify the subject from the document.
2. Arrange topics from basic to advanced.
3. Include only topics found in the document.
4. Do not add outside knowledge.
5. Use simple English.
6. Create meaningful learning stages.
7. Avoid duplicate topics.

DOCUMENT CONTENT:

{context}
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
                options={"temperature": 0},
                format="json"
            )

            result = json.loads(
                response["message"]["content"]
            )

            roadmap = result.get("roadmap", [])

            if not isinstance(roadmap, list):
                return []

            return [
                stage for stage in roadmap
                if isinstance(stage, dict)
                and isinstance(stage.get("topics"), list)
                and stage.get("title")
            ]

        except Exception as error:

            print("Roadmap generation error:", error)
            return []