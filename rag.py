from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def extract_pdf_text(uploaded_file):
    reader = PdfReader(uploaded_file)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text and text.strip():
            pages.append({
                "page": page_number,
                "text": text
            })

    return pages


def chunk_text(pages, chunk_size=150, overlap=40):
    chunks = []

    for page in pages:
        words = page["text"].split()

        for i in range(0, len(words), chunk_size - overlap):
            chunks.append({
                "page": page["page"],
                "text": " ".join(words[i:i + chunk_size])
            })

            if i + chunk_size >= len(words):
                break

    return chunks


def retrieve_chunks(question, chunks, top_k=5):
    if not chunks:
        return []

    documents = [chunk["text"] for chunk in chunks]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True
    )

    try:
        document_vectors = vectorizer.fit_transform(documents)
    except ValueError:
        return []

    question_vector = vectorizer.transform([question])

    scores = cosine_similarity(
        question_vector, document_vectors
    ).flatten()

    indices = scores.argsort()[::-1][:top_k]

    return [
        {
            "page": chunks[i]["page"],
            "text": chunks[i]["text"],
            "score": float(scores[i])
        }
        for i in indices if scores[i] > 0
    ]