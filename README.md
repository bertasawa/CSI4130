
# Adaptive AI Study Assistant Using RAG and Personalized Learning

## StudyAI

**Author:** Berta Sawa  
**Course:** CSI 4130 - Artificial Intelligence

## Presentation Video

[Watch Presentation Recording](Final%20Presentation%20Recorded.mp4)

## Project Overview

StudyAI is an AI-powered study assistant that helps students learn from their uploaded study materials. It uses Retrieval-Augmented Generation (RAG) to provide document-based answers and adaptive learning to generate personalized practice quizzes.

## Features

- PDF upload and text extraction
- AI-generated answers with page citations
- Retrieved source excerpts
- Interactive multiple-choice quizzes
- Automatic grading and explanations
- Weak-topic identification
- Adaptive quiz difficulty
- Study progress dashboard
- Local AI processing without a paid API

## Technologies Used

- Python
- Streamlit
- PyPDF
- Scikit-learn
- TF-IDF and cosine similarity
- Ollama
- Llama 3.1 8B

## Installation and Setup

1. Clone the repository:

   ```
   git clone https://github.com/bertasawa/CSI4130.git
   cd CSI4130
   ```

2. Create and activate a virtual environment:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the required libraries:

   ```
   pip install -r requirements.txt
   ```

4. Install Ollama from https://ollama.com/download and make sure it is running.

5. Download the AI model:

   ```
   ollama pull llama3.1:8b
   ```

6. Run the application:

   ```
   streamlit run app.py
   ```

## How to Use

1. Upload a PDF containing study material.
2. Ask questions using the AI Tutor tab.
3. Generate and complete a practice quiz.
4. Review your score and personalized recommendations.
5. Generate another quiz based on your previous performance.
6. View your quiz performance in the Study Progress tab.

## Evaluation Results

| Metric | Baseline | RAG |
|---|---|---|
| Accuracy | 40% | 100% |
| Average Response Time | 11.78 s | 5.85 s |
| Correct Page Citations | 0/5 | 5/5 |

These results are based on five evaluation questions using a single study document.

## Limitations

AI-generated answers and quizzes may contain inaccuracies. Study progress is stored during the current session, and performance depends on the user's hardware.

## Final Report

[View Final Report](Final%20Report.pdf)