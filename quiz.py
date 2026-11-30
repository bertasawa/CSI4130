import ollama
import json
from llm import MODEL


def generate_quiz(context, difficulty="medium", weak_topics=None):

    focus = ", ".join(weak_topics) if weak_topics else "All topics"

    prompt = f"""
    You are an AI study assistant.

    Create 5 multiple-choice questions based only on
    the provided study material.

    Difficulty: {difficulty}
    Focus topics: {focus}

    Difficulty guidelines:
    - Easy questions should test basic definitions.
    - Medium questions should test understanding.
    - Hard questions should test application and scenarios.

    Requirements:
    - Generate exactly five questions.
    - Include exactly four choices per question.
    - Only one choice should be factually correct.
    - Vary the position of the correct answer.
    - Do not use "all of the above" or "none of the above".
    - Incorrect choices must be clearly incorrect.
    - Include an explanation and topic for each question.
    - Verify that the correct answer matches the explanation.
    - If specific focus topics are provided, all questions
      must directly relate to those topics.
    - Double-check every answer before returning the JSON.

    Return JSON in this format:

    {{
        "questions": [
            {{
                "question": "Question text",
                "choices": [
                    "Choice A",
                    "Choice B",
                    "Choice C",
                    "Choice D"
                ],
                "correct_answer": "Exact text of the correct choice",
                "explanation": "Explanation text",
                "topic": "Topic name"
            }}
        ]
    }}

    The correct_answer must exactly match one of the
    four choices. Return the full answer text, not
    a number or letter.

    Study material:
    {context}
    """

    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        format="json",
        options={"temperature": 0.3}
    )

    quiz = json.loads(response["message"]["content"])

    if len(quiz["questions"]) != 5:
        raise ValueError("Expected five quiz questions.")

    for q in quiz["questions"]:
        if len(q["choices"]) != 4:
            raise ValueError("Expected four answer choices.")

        if len(set(q["choices"])) != 4:
            raise ValueError("Duplicate answer choices detected.")

        if q["correct_answer"] not in q["choices"]:
            raise ValueError("Invalid correct answer.")

        q["correct_answer"] = q["choices"].index(
            q["correct_answer"]
        )

    return quiz