from rag import extract_pdf_text
from rag import chunk_text
from rag import retrieve_chunks
from llm import generate_answer

pages = extract_pdf_text("test.pdf")
chunks = chunk_text(pages)

question = "What is the difference between external, temporal, and state events?"
results = retrieve_chunks(question, chunks)

context = ""

for result in results:
    context += f"Page {result['page']}: {result['text']}\n\n"

answer = generate_answer(question, context)

print("Question:", question)
print("Answer:", answer)