import ollama
import time
from rag import extract_pdf_text, chunk_text, retrieve_chunks
from llm import generate_answer, MODEL


def baseline_answer(question):
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "user", "content": question}
        ],
        options={"temperature": 0.2}
    )

    return response["message"]["content"]


pages = extract_pdf_text("test.pdf")
chunks = chunk_text(pages)

questions = [
    "What is the difference between functional and non-functional requirements?",
    "What are the three types of events in event decomposition?",
    "What is the purpose of acceptance criteria?",
    "What are the four main subsystems of the CSM project?",
    "What is the difference between includes and extends relationships?"
]

for question in questions:
    print("\n" + "=" * 60)
    print("QUESTION:", question)

    start = time.perf_counter()
    baseline = baseline_answer(question)
    baseline_time = time.perf_counter() - start

    start = time.perf_counter()

    results = retrieve_chunks(question, chunks)

    context = ""

    for result in results:
        context += f"Page {result['page']}: {result['text']}\n\n"

    rag_answer = generate_answer(question, context)
    rag_time = time.perf_counter() - start

    print("\nBASELINE ANSWER:")
    print(baseline)
    print(f"Response time: {baseline_time:.2f} seconds")

    print("\nRAG ANSWER:")
    print(rag_answer)
    print(f"Response time: {rag_time:.2f} seconds")