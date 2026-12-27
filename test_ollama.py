import ollama

response = ollama.chat(
    model="llama3.2:3b",
    messages=[
        {
            "role": "user",
            "content": "Explain Linear Regression in simple English."
        }
    ]
)

print(response["message"]["content"])