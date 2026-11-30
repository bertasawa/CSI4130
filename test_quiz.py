from rag import extract_pdf_text
from quiz import generate_quiz
import json

pages = extract_pdf_text("test.pdf")

context = ""

for page in pages:
    context += page["text"] + "\n\n"

weak_topics = ["Use Case Diagrams", "Event Decomposition Technique"]

print("Focus topics:", weak_topics)
print("Difficulty: easy")

quiz = generate_quiz(
    context,
    difficulty="easy",
    weak_topics=weak_topics
)

print(json.dumps(quiz, indent=4))