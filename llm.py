import ollama

MODEL = "llama3.1:8b"


def generate_answer(question, context):
    prompt = f"""
    You are an AI study assistant.
    Answer the question using only the provided study material.
    If the answer is not in the material, say so.
    Include page numbers when available.

    Study material:
    {context}

    Question:
    {question}
    """

    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0.2}
    )

    return response["message"]["content"]