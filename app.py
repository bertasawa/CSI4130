
import streamlit as st
import hashlib
from rag import extract_pdf_text, chunk_text, retrieve_chunks
from llm import generate_answer
from quiz import generate_quiz

st.set_page_config(
    page_title="StudyAI | Adaptive Study Assistant",
    page_icon="📚",
    layout="wide"
)

# Website styling
st.markdown("""
<style>
    .stApp {
        background-color: #F4F6FB;
        color: #1E293B;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 20px;
    }

    .hero {
        background: linear-gradient(120deg, #312E81, #6366F1);
        padding: 35px;
        border-radius: 18px;
        margin-bottom: 25px;
        color: white;
    }

    .hero h1 {
        color: white;
        font-size: 38px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #E0E7FF;
        font-size: 17px;
        margin-bottom: 0;
    }

    .stButton > button {
        background-color: #4F46E5;
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        min-height: 44px;
    }

    .stButton > button:hover {
        background-color: #3730A3;
        color: white;
    }

    [data-testid="stForm"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 24px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }

    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
        font-size: 16px;
        padding: 12px;
    }

    .section-card {
        background-color: white;
        padding: 24px;
        border-radius: 14px;
        border: 1px solid #E2E8F0;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("📚 StudyAI")
    st.caption("Adaptive AI Study Assistant")

    st.divider()
    st.subheader("Study Materials")

    uploaded_file = st.file_uploader(
        "Upload your PDF",
        type=["pdf"]
    )

    st.divider()
    st.subheader("AI Engine")
    st.success("Llama 3.1 8B")
    st.caption("Local AI powered by Ollama")
    st.caption("No paid API required")

    st.divider()
    st.subheader("How to use")
    st.write("1. Upload your study material.")
    st.write("2. Ask your AI tutor questions.")
    st.write("3. Complete practice quizzes.")
    st.write("4. Review your personalized recommendations.")

# Main banner
st.markdown("""
<div class="hero">
    <h1>Study smarter, not harder.</h1>
    <p>Transform your study materials into personalized
    learning experiences with artificial intelligence.</p>
</div>
""", unsafe_allow_html=True)

if uploaded_file is None:
    st.info("Upload a PDF using the sidebar to begin studying.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 💬 AI Tutor")
        st.write("Ask questions and receive answers grounded in your study materials.")

    with col2:
        st.markdown("### 📝 Practice Quizzes")
        st.write("Test your understanding with AI-generated questions.")

    with col3:
        st.markdown("### 📈 Adaptive Learning")
        st.write("Identify weak topics and receive personalized practice.")

else:
    # Reset study progress when a different PDF is uploaded
    file_id = hashlib.sha256(uploaded_file.getvalue()).hexdigest()

    if st.session_state.get("file_id") != file_id:
        for key in [
            "quiz", "quiz_difficulty", "quiz_focus",
            "weak_topics", "next_difficulty", "quiz_results",
            "tutor_answer", "tutor_question", "history",
            "quiz_id", "tutor_sources"
        ]:
            st.session_state.pop(key, None)

        st.session_state["file_id"] = file_id

    try:
        pages = extract_pdf_text(uploaded_file)
        chunks = chunk_text(pages)
    except Exception:
        st.error("Unable to process this PDF.")
        st.stop()

    if not chunks:
        st.warning("No readable text was found in this PDF.")
        st.stop()

    if "history" not in st.session_state:
        st.session_state["history"] = []

    st.success(f"Study material ready: {uploaded_file.name}")

    # Dashboard statistics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Pages Processed", len(pages))

    with col2:
        st.metric("Knowledge Chunks", len(chunks))

    with col3:
        st.metric("Quizzes Completed", len(st.session_state["history"]))

    with col4:
        st.metric("AI Model", "8B")

    st.divider()

    tutor_tab, quiz_tab, progress_tab = st.tabs([
        "💬 AI Tutor",
        "📝 Practice Quiz",
        "📈 Study Progress"
    ])

    # AI Tutor
    with tutor_tab:
        st.header("Ask your AI tutor")
        st.caption("Receive answers supported by your uploaded study material.")

        question = st.text_input(
            "Your question",
            placeholder="What would you like to learn today?"
        )

        if st.button("Generate Answer", use_container_width=True):
            if question.strip():
                with st.spinner("Analyzing your study materials..."):
                    try:
                        results = retrieve_chunks(question, chunks)

                        if not results:
                            st.warning("No relevant information was found.")
                        else:
                            context = ""

                            for result in results:
                                context += (
                                    f"Page {result['page']}: "
                                    f"{result['text']}\n\n"
                                )

                            answer = generate_answer(question, context)

                            st.session_state["tutor_answer"] = answer
                            st.session_state["tutor_question"] = question
                            st.session_state["tutor_sources"] = results

                    except Exception:
                        st.error("Unable to generate an answer. Make sure Ollama is running.")

            else:
                st.warning("Please enter a question.")

        if "tutor_answer" in st.session_state:
            with st.container(border=True):
                st.subheader("AI Response")
                st.caption(st.session_state["tutor_question"])
                st.write(st.session_state["tutor_answer"])
                with st.expander("View Retrieved Sources"):
                    for source in st.session_state.get("tutor_sources", []):
                        st.markdown(f"**Page {source['page']}**")
                        st.caption(
                            f"Similarity score: {source['score']:.3f}"
                        )
                        st.write(source["text"])
                        st.divider()

    # Practice Quiz
    with quiz_tab:
        st.header("Test your knowledge")
        st.caption("Generate practice questions tailored to your learning needs.")

        difficulty = st.selectbox(
            "Select initial difficulty",
            ["easy", "medium", "hard"],
            index=1
        )

        adaptive_difficulty = st.session_state.get(
            "next_difficulty", difficulty
        )

        weak_topics = st.session_state.get("weak_topics", [])

        if weak_topics:
            st.info(
                "Next quiz will focus on: " +
                ", ".join(weak_topics)
            )

        st.write(
            "**Next quiz difficulty:**",
            adaptive_difficulty.capitalize()
        )

        if st.button("Generate Quiz", use_container_width=True):
            with st.spinner("Creating personalized practice questions..."):
                quiz_context = ""

                for page in pages:
                    quiz_context += page["text"] + "\n\n"

                try:
                    st.session_state["quiz"] = generate_quiz(
                        quiz_context,
                        adaptive_difficulty,
                        weak_topics
                    )

                    st.session_state["quiz_difficulty"] = adaptive_difficulty
                    st.session_state["quiz_focus"] = weak_topics.copy()

                    st.session_state["quiz_id"] = (
                        st.session_state.get("quiz_id", 0) + 1
                    )

                    st.session_state.pop("quiz_results", None)

                except Exception:
                    st.error(
                        "Unable to generate a valid quiz. Please try again."
                    )

        if "quiz" in st.session_state:
            questions = st.session_state["quiz"]["questions"]

            st.write(
                "**Current difficulty:**",
                st.session_state["quiz_difficulty"].capitalize()
            )

            focus_topics = st.session_state.get("quiz_focus", [])

            if focus_topics:
                st.info(
                    "Personalized quiz focusing on: " +
                    ", ".join(focus_topics)
                )
            else:
                st.info("General practice quiz.")

            quiz_id = st.session_state.get("quiz_id", 0)

            with st.form(f"quiz_form_{quiz_id}"):
                answers = []

                for i, q in enumerate(questions):
                    st.markdown(
                        f"**Question {i + 1}: {q['question']}**"
                    )

                    selected = st.radio(
                        "Select an answer",
                        q["choices"],
                        index=None,
                        key=f"{file_id}_{quiz_id}_question_{i}",
                        label_visibility="collapsed"
                    )

                    answers.append(selected)

                    if i < len(questions) - 1:
                        st.divider()

                submitted = st.form_submit_button(
                    "Submit Quiz",
                    use_container_width=True
                )

            if submitted:
                if None in answers:
                    st.warning("Please answer all questions.")

                elif "quiz_results" in st.session_state:
                    st.info("This quiz has already been graded.")

                else:
                    score = 0
                    weak_topics = []
                    feedback = []

                    for i, q in enumerate(questions):
                        correct = q["choices"][q["correct_answer"]]
                        is_correct = answers[i] == correct

                        if is_correct:
                            score += 1
                        else:
                            weak_topics.append(q["topic"])

                        feedback.append({
                            "question": q["question"],
                            "selected": answers[i],
                            "correct": correct,
                            "is_correct": is_correct,
                            "explanation": q["explanation"],
                            "topic": q["topic"]
                        })

                    percentage = score / len(questions) * 100

                    if percentage < 60:
                        next_difficulty = "easy"
                    elif percentage < 80:
                        next_difficulty = "medium"
                    else:
                        next_difficulty = "hard"

                    st.session_state["weak_topics"] = list(
                        dict.fromkeys(weak_topics)
                    )

                    st.session_state["next_difficulty"] = next_difficulty

                    st.session_state["quiz_results"] = {
                        "score": score,
                        "total": len(questions),
                        "percentage": percentage,
                        "feedback": feedback
                    }

                    st.session_state["history"].append({
                        "score": percentage,
                        "difficulty": st.session_state["quiz_difficulty"]
                    })

            # Display saved quiz results
            if "quiz_results" in st.session_state:
                results = st.session_state["quiz_results"]

                st.divider()
                st.header("Your Quiz Results")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Final Score",
                        f"{results['percentage']:.0f}%"
                    )

                with col2:
                    st.metric(
                        "Correct Answers",
                        f"{results['score']}/{results['total']}"
                    )

                st.progress(results["percentage"] / 100)

                for i, item in enumerate(results["feedback"]):
                    with st.expander(
                        f"Question {i + 1} — " +
                        ("Correct" if item["is_correct"] else "Incorrect"),
                        expanded=not item["is_correct"]
                    ):
                        st.write(item["question"])

                        if item["is_correct"]:
                            st.success("Correct!")
                        else:
                            st.error("Incorrect")
                            st.write("Your answer:", item["selected"])

                        st.write("Correct answer:", item["correct"])
                        st.write("Explanation:", item["explanation"])
                        st.caption("Topic: " + item["topic"])

                st.subheader("Personalized Recommendations")

                if st.session_state["weak_topics"]:
                    st.write("Review the following topics:")

                    for topic in st.session_state["weak_topics"]:
                        st.write(f"- {topic}")
                else:
                    st.success("You answered all questions correctly!")

                st.write(
                    "**Recommended difficulty:**",
                    st.session_state["next_difficulty"].capitalize()
                )

    # Study Progress
    with progress_tab:
        st.header("Your learning progress")
        st.caption("Track your quiz performance and personalized recommendations.")

        history = st.session_state["history"]

        if history:
            scores = [item["score"] for item in history]
            average = sum(scores) / len(scores)

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Quizzes Completed", len(history))

            with col2:
                st.metric("Average Score", f"{average:.0f}%")

            with col3:
                st.metric("Best Score", f"{max(scores):.0f}%")

            st.subheader("Quiz Performance")
            st.line_chart({
                "Quiz Score (%)": scores
            })

            st.subheader("Recommended Study Topics")

            weak_topics = st.session_state.get("weak_topics", [])

            if weak_topics:
                for topic in weak_topics:
                    st.warning(topic)
            else:
                st.success("No weak topics identified in your latest quiz.")

            st.subheader("Adaptive Difficulty")

            st.write(
                "Recommended next difficulty:",
                st.session_state.get(
                    "next_difficulty", "medium"
                ).capitalize()
            )

        else:
            st.info("Complete your first quiz to see your learning progress.")

st.divider()
st.caption(
    "AI-generated answers and quizzes may contain inaccuracies. "
    "Always verify important information against your original study materials."
)
st.caption("StudyAI | Adaptive AI Study Assistant | CSI 4130 Course Project")
