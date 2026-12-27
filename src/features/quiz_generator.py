import ollama
import json


class QuizGenerator:

    def __init__(self, model="llama3.2:3b"):
        self.model = model

    def generate_quiz(self, chunks, number_of_questions=5):

        if not chunks:
            print("No document chunks available.")
            return []

        # Prepare document context
        context = "\n\n".join(
            chunk.get("text", "").strip()
            for chunk in chunks
            if chunk.get("text", "").strip()
        )

        if not context:
            print("No readable document content.")
            return []

        # Limit requested question count
        number_of_questions = max(
            1,
            min(int(number_of_questions), 15)
        )

        valid_questions = []
        seen_questions = set()

        # Retry if the model generates too few valid questions
        max_attempts = 3

        for attempt in range(max_attempts):

            remaining = number_of_questions - len(valid_questions)

            if remaining <= 0:
                break

            prompt = f"""
You are SmartDoc AI Quiz Generator.

Create exactly {remaining} NEW multiple-choice questions
using ONLY the supplied document context.

RULES:

1. Each question must have four options: A, B, C and D.
2. Each option must be factually different.
3. Exactly ONE option must be correct.
4. Incorrect options must be plausible.
5. Never create duplicate questions.
6. Never create two options with the same meaning.
7. Do not use outside knowledge.
8. Include a correct answer and explanation.
9. Use simple English.
10. Do not repeat these existing questions:

{json.dumps(list(seen_questions))}

Return ONLY valid JSON in this format:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": {{
                "A": "Option A",
                "B": "Option B",
                "C": "Option C",
                "D": "Option D"
            }},
            "answer": "A",
            "explanation": "Explanation based on the document"
        }}
    ]
}}

DOCUMENT CONTEXT:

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
                    options={
                        "temperature": 0
                    },
                    format="json"
                )

                result = json.loads(
                    response["message"]["content"]
                )

                questions = result.get("questions", [])

                if not isinstance(questions, list):
                    continue

                print(
                    f"Attempt {attempt + 1}: "
                    f"Generated {len(questions)} questions"
                )

                # Validate each question
                for question in questions:

                    if len(valid_questions) >= number_of_questions:
                        break

                    if not isinstance(question, dict):
                        continue

                    question_text = question.get("question")
                    options = question.get("options")
                    answer = question.get("answer")
                    explanation = question.get("explanation")

                    # Check question text
                    if not isinstance(question_text, str):
                        continue

                    question_text = question_text.strip()

                    if not question_text:
                        continue

                    question_key = question_text.casefold()

                    if question_key in seen_questions:
                        continue

                    # Check options
                    if not isinstance(options, dict):
                        continue

                    if set(options.keys()) != {"A", "B", "C", "D"}:
                        continue

                    if not all(
                        isinstance(value, str) and value.strip()
                        for value in options.values()
                    ):
                        continue

                    option_values = [
                        value.strip().casefold()
                        for value in options.values()
                    ]

                    # Reject identical options
                    if len(set(option_values)) != 4:
                        continue

                    # Check answer key
                    if answer not in {"A", "B", "C", "D"}:
                        continue

                    # Check explanation
                    if not isinstance(explanation, str):
                        continue

                    explanation = explanation.strip()

                    if not explanation:
                        continue

                    # Store validated question
                    seen_questions.add(question_key)

                    valid_questions.append({
                        "question": question_text,
                        "options": options,
                        "answer": answer,
                        "explanation": explanation
                    })

                print(
                    f"Attempt {attempt + 1}: "
                    f"Valid total = {len(valid_questions)}"
                )

            except json.JSONDecodeError as error:

                print("Quiz JSON error:", error)

            except Exception as error:

                print("Quiz generation error:", error)
                break

        # Final result
        print("Requested questions:", number_of_questions)
        print("Final valid questions:", len(valid_questions))

        if len(valid_questions) < number_of_questions:
            print(
                "Warning: Ollama could not generate "
                "the requested number of valid questions."
            )

        return valid_questions[:number_of_questions]