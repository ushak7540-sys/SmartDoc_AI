import streamlit as st
import hashlib

from src.document_processor.pdf_loader import extract_text_from_pdf
from src.document_processor.text_chunker import split_text_into_chunks

from src.rag.retriever import RAGRetriever
from src.rag.answer_generator import AnswerGenerator

from src.features.source_verifier import SourceVerifier
from src.features.document_comparator import DocumentComparator
from src.features.learning_roadmap import LearningRoadmap
from src.features.quiz_generator import QuizGenerator
from src.features.summarizer import DocumentSummarizer
from src.features.voice_assistant import VoiceAssistant


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SmartDoc AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# PREMIUM UI DESIGN
# =========================================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #F8F6FF, #F1EDFF, #EEF3FF);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #F0EAFE, #E8E0FC);
    border-right: 1px solid #DDD0FA;
}

.main-heading {
    color: #6038B5;
    font-size: 43px;
    font-weight: 850;
}

.sub-heading {
    color: #77718E;
    font-size: 16px;
    margin-bottom: 25px;
}

.hero {
    background: linear-gradient(120deg, #6038B5, #8D6ADB);
    padding: 32px;
    border-radius: 22px;
    color: white;
    margin: 15px 0 25px 0;
    box-shadow: 0 10px 30px rgba(96, 56, 181, 0.16);
}

.hero h2 {
    color: white;
    font-size: 29px;
}

.hero p {
    color: #F0E9FF;
    font-size: 16px;
}

.feature-card {
    background: rgba(255,255,255,0.92);
    border: 1px solid #E4D9FA;
    border-radius: 18px;
    padding: 22px;
    min-height: 130px;
    margin-bottom: 8px;
    box-shadow: 0 5px 18px rgba(65,39,110,0.05);
}

.feature-card h3 {
    color: #6038B5;
    font-size: 19px;
}

.feature-card p {
    color: #77718E;
    font-size: 14px;
    line-height: 1.6;
}

.stButton button {
    background: linear-gradient(90deg, #6038B5, #8864D3);
    color: white;
    border: none;
    border-radius: 11px;
    font-weight: 650;
    padding: 10px 18px;
}

.stButton button:hover {
    background: #4D299B;
    color: white;
}

[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.82);
    border: 1px solid #E9E1F8;
    border-radius: 15px;
    padding: 15px;
}

.stTextInput input,
.stTextArea textarea {
    border-radius: 10px;
    border: 1px solid #D8CCF2;
}

.footer {
    text-align: center;
    color: #817895;
    font-size: 13px;
    padding: 20px 0;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# FEATURE LIST
# =========================================================

FEATURES = [
    "Dashboard",
    "Document Chat",
    "Source Verification",
    "AI Summarizer",
    "Quiz Generator",
    "PDF Comparison",
    "Learning Roadmap",
    "Voice Assistant"
]


# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "selected_feature": "Dashboard",
    "chat_history": [],
    "retriever": None,
    "generator": None,
    "document_names": [],
    "document_pages": {},
    "all_chunks": [],
    "processed_hash": None,
    "quiz_questions": [],
    "quiz_answers": {},
    "quiz_submitted": False,
    "quiz_version": 0,
    "summary": "",
    "verification_result": None,
    "comparison_result": "",
    "roadmap_result": None
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# NAVIGATION
# =========================================================

def navigate_to(name):
    """Navigate using Dashboard feature buttons."""
    if name in FEATURES:
        st.session_state.selected_feature = name


def sidebar_navigation_changed():
    """Update selected feature when sidebar radio changes."""
    st.session_state.selected_feature = (
        st.session_state.workspace_radio
    )


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def documents_ready():
    return (
        st.session_state.retriever is not None
        and len(st.session_state.all_chunks) > 0
    )


def reset_feature_results():
    st.session_state.chat_history = []
    st.session_state.quiz_questions = []
    st.session_state.quiz_answers = {}
    st.session_state.quiz_submitted = False
    st.session_state.summary = ""
    st.session_state.verification_result = None
    st.session_state.comparison_result = ""
    st.session_state.roadmap_result = None


def get_upload_hash(files):
    digest = hashlib.sha256()

    for file in files:
        digest.update(file.name.encode("utf-8"))
        digest.update(file.getvalue())

    return digest.hexdigest()


def process_documents(files):

    all_chunks = []
    document_pages = {}
    document_names = []

    progress = st.progress(0)

    for index, uploaded_file in enumerate(files):

        uploaded_file.seek(0)

        pages = extract_text_from_pdf(uploaded_file)

        if not pages:
            st.warning(
                f"No readable text found in {uploaded_file.name}."
            )
            progress.progress((index + 1) / len(files))
            continue

        for page in pages:
            page["source"] = uploaded_file.name

        chunks = split_text_into_chunks(pages)

        for chunk in chunks:
            chunk["source"] = uploaded_file.name

        all_chunks.extend(chunks)

        document_pages[uploaded_file.name] = pages
        document_names.append(uploaded_file.name)

        progress.progress((index + 1) / len(files))

    if not all_chunks:
        raise ValueError(
            "No readable text was found in your PDF documents."
        )

    retriever = RAGRetriever()
    retriever.add_documents(all_chunks)

    st.session_state.retriever = retriever
    st.session_state.generator = AnswerGenerator()
    st.session_state.all_chunks = all_chunks
    st.session_state.document_pages = document_pages
    st.session_state.document_names = document_names

    reset_feature_results()


def show_sources(sources):

    if not sources:
        st.info("No source references were returned.")
        return

    with st.expander("📄 View Sources"):

        for source in sources:

            document = source.get(
                "source",
                source.get("document", "Uploaded PDF")
            )

            page = source.get("page", "Unknown")

            st.write(f"📄 {document} — Page {page}")


def show_upload_reminder():

    st.warning(
        "Please go to Dashboard and upload and process your PDFs first."
    )

    st.button(
        "Go to Dashboard",
        key="go_to_dashboard",
        on_click=navigate_to,
        args=("Dashboard",)
    )


# =========================================================
# APPLICATION HEADER
# =========================================================

st.markdown(
    '<div class="main-heading">📚 SmartDoc AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-heading">'
    'Understand. Explore. Learn. — Intelligent Document Assistant'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.markdown("## 📚 SmartDoc AI")
    st.caption("Your Intelligent AI Workspace")

    st.divider()

    if "workspace_radio" not in st.session_state:
        st.session_state.workspace_radio = (
            st.session_state.selected_feature
        )

    st.radio(
        "WORKSPACE",
        FEATURES,
        key="workspace_radio",
        on_change=sidebar_navigation_changed
    )

    st.divider()

    st.markdown("### 📊 Workspace Status")

    if documents_ready():

        st.success("Documents processed")

        st.metric(
            "PDF Documents",
            len(st.session_state.document_names)
        )

        st.metric(
            "Text Chunks",
            len(st.session_state.all_chunks)
        )

    else:
        st.info("Upload PDFs to get started.")

    st.divider()

    st.caption("Powered by Python • FAISS • Ollama")


# =========================================================
# ACTIVE FEATURE
# =========================================================

feature = st.session_state.selected_feature


# =========================================================
# DASHBOARD
# =========================================================

if feature == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h2>Welcome to Your AI Workspace ✨</h2>
        <p>
        Understand documents, discover information,
        compare PDFs and learn smarter with artificial intelligence.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📂 Upload Your PDF Documents")

    uploaded_files = st.file_uploader(
        "Choose one or multiple PDF documents",
        type=["pdf"],
        accept_multiple_files=True,
        key="dashboard_upload"
    )

    if uploaded_files:

        st.write("### Selected Documents")

        for file in uploaded_files:
            st.write(f"📄 {file.name}")

        current_hash = get_upload_hash(uploaded_files)

        if current_hash != st.session_state.processed_hash:
            st.info(
                "New documents selected. Process them to update your workspace."
            )

        if st.button(
            "⚡ Process All Documents",
            use_container_width=True
        ):

            if (
                current_hash == st.session_state.processed_hash
                and documents_ready()
            ):
                st.success("These documents are already processed.")

            else:

                try:
                    with st.spinner(
                        "Processing PDFs and creating knowledge base..."
                    ):
                        process_documents(uploaded_files)

                    st.session_state.processed_hash = current_hash

                    st.success("All documents processed successfully!")
                    st.balloons()

                except Exception as error:
                    st.error(f"Processing failed: {error}")

    if documents_ready():

        st.success(
            f"{len(st.session_state.document_names)} PDF(s) ready for all features."
        )

        with st.expander("📄 View Processed Documents"):
            for name in st.session_state.document_names:
                st.write(f"📄 {name}")

    st.divider()

    st.subheader("🚀 Explore Your Workspace")

    cards = [
        ("💬", "Document Chat", "Ask questions about your PDFs."),
        ("🔍", "Source Verification", "Check answers against document evidence."),
        ("📝", "AI Summarizer", "Create simple document summaries."),
        ("🧠", "Quiz Generator", "Generate practice questions."),
        ("📊", "PDF Comparison", "Compare two uploaded PDFs."),
        ("🎯", "Learning Roadmap", "Generate a learning roadmap."),
        ("🎙️", "Voice Assistant", "Convert text into speech.")
    ]

    columns = st.columns(3)

    for index, card in enumerate(cards):

        with columns[index % 3]:

            st.markdown(
                f"""
                <div class="feature-card">
                    <h3>{card[0]} {card[1]}</h3>
                    <p>{card[2]}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.button(
                f"Open {card[1]} →",
                key=f"open_feature_{index}",
                use_container_width=True,
                on_click=navigate_to,
                args=(card[1],)
            )


# =========================================================
# COMMON DOCUMENT CHECK
# =========================================================

elif not documents_ready():

    show_upload_reminder()


# =========================================================
# DOCUMENT CHAT
# =========================================================

elif feature == "Document Chat":

    st.title("💬 Chat with Documents")

    st.write(
        "Ask questions and receive answers based on your uploaded PDFs."
    )

    for chat in st.session_state.chat_history:

        with st.chat_message("user"):
            st.write(chat["question"])

        with st.chat_message("assistant"):
            st.write(chat["answer"])
            show_sources(chat["sources"])

    question = st.chat_input(
        "Ask anything about your PDFs..."
    )

    if question:

        with st.chat_message("user"):
            st.write(question)

        try:

            with st.chat_message("assistant"):

                with st.spinner("Searching your documents..."):

                    results = st.session_state.retriever.retrieve(
                        question,
                        top_k=5
                    )

                    response = st.session_state.generator.generate_answer(
                        question,
                        results
                    )

                st.write(response["answer"])
                show_sources(response.get("sources", []))

            st.session_state.chat_history.append({
                "question": question,
                "answer": response["answer"],
                "sources": response.get("sources", [])
            })

        except Exception as error:
            st.error(f"Chat error: {error}")


# =========================================================
# SOURCE VERIFICATION
# =========================================================

elif feature == "Source Verification":

    st.title("🔍 AI Source Verification")

    st.write(
        "Check whether an answer is supported by your uploaded documents."
    )

    answer = st.text_area(
        "Enter the answer you want to verify:",
        placeholder="Paste your answer here...",
        height=160
    )

    if st.button("🔍 Verify Answer", use_container_width=True):

        if not answer.strip():
            st.warning("Please enter an answer.")

        else:

            try:

                with st.spinner("Checking document evidence..."):

                    retrieved_chunks = st.session_state.retriever.retrieve(
                        answer,
                        top_k=5
                    )

                    verifier = SourceVerifier()

                    result = verifier.verify_answer(
                        answer,
                        retrieved_chunks
                    )

                    st.session_state.verification_result = result

            except Exception as error:
                st.error(f"Verification failed: {error}")

    result = st.session_state.verification_result

    if result:

        st.divider()
        st.subheader("📋 Verification Report")

        status = result.get("status", "Not Verified")

        if status == "Supported":
            st.success("✅ Supported by the document")

        elif status == "Partially Supported":
            st.warning("⚠️ Partially Supported")

        elif status == "Not Supported":
            st.error("❌ Not Supported")

        else:
            st.info(status)

        st.write(result.get("explanation", ""))
        show_sources(result.get("sources", []))


# =========================================================
# AI SUMMARIZER
# =========================================================

elif feature == "AI Summarizer":

    st.title("📝 AI Document Summarizer")

    st.write(
        "Generate a clear and organized summary from your uploaded PDFs."
    )

    st.success(
        f"{len(st.session_state.document_names)} document(s) available."
    )

    if st.button("✨ Generate AI Summary", use_container_width=True):

        try:

            with st.spinner("Reading and summarizing documents..."):

                summarizer = DocumentSummarizer()

                summary = summarizer.summarize(
                    st.session_state.all_chunks
                )

                st.session_state.summary = summary

        except Exception as error:
            st.error(f"Summary generation failed: {error}")

    if st.session_state.summary:

        st.divider()
        st.subheader("📖 Generated Summary")

        st.markdown(st.session_state.summary)

        st.download_button(
            "⬇️ Download Summary",
            data=st.session_state.summary,
            file_name="SmartDoc_AI_Summary.txt",
            mime="text/plain",
            use_container_width=True
        )


# =========================================================
# QUIZ GENERATOR
# =========================================================

elif feature == "Quiz Generator":

    st.title("🧠 AI Quiz Generator")

    st.write(
        "Create multiple-choice questions from your PDF documents."
    )

    number_of_questions = st.selectbox(
        "Choose number of questions",
        [5, 10, 15]
    )

    if st.button("🧠 Generate Quiz", use_container_width=True):

        try:

            with st.spinner("Preparing your quiz..."):

                quiz_generator = QuizGenerator()

                questions = quiz_generator.generate_quiz(
                    st.session_state.all_chunks,
                    number_of_questions=number_of_questions
                )

                valid_questions = []

                for item in questions:

                    if not isinstance(item, dict):
                        continue

                    options = item.get("options", {})
                    answer = item.get("answer", "").upper()

                    if (
                        item.get("question")
                        and isinstance(options, dict)
                        and all(
                            key in options
                            for key in ["A", "B", "C", "D"]
                        )
                        and answer in ["A", "B", "C", "D"]
                    ):
                        valid_questions.append(item)

                st.session_state.quiz_questions = valid_questions
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.quiz_version += 1

                if not valid_questions:
                    st.warning("No valid questions generated. Try again.")

        except Exception as error:
            st.error(f"Quiz generation failed: {error}")

    questions = st.session_state.quiz_questions

    if questions:

        st.divider()
        st.subheader("📝 Your Quiz")

        total_questions = len(questions)

        st.write(f"Total Questions: {total_questions}")

        for index, item in enumerate(questions):

            st.markdown(
                f"**Question {index + 1}: {item['question']}**"
            )

            selected_answer = st.radio(
                "Choose your answer:",
                ["A", "B", "C", "D"],
                format_func=lambda option, opts=item["options"]: (
                    f"{option}. {opts[option]}"
                ),
                key=f"quiz_{st.session_state.quiz_version}_{index}",
                index=None,
                disabled=st.session_state.quiz_submitted
            )

            st.session_state.quiz_answers[index] = selected_answer

            if st.session_state.quiz_submitted:

                correct_answer = item["answer"].upper()

                if selected_answer == correct_answer:
                    st.success("Correct answer!")

                else:
                    st.error(
                        f"Correct answer: {correct_answer}. "
                        f"{item['options'][correct_answer]}"
                    )

                st.info(
                    item.get("explanation", "No explanation available.")
                )

            st.divider()

        if not st.session_state.quiz_submitted:

            if st.button("Submit Quiz", use_container_width=True):

                st.session_state.quiz_submitted = True
                st.rerun()

        else:

            score = sum(
                1
                for index, item in enumerate(questions)
                if st.session_state.quiz_answers.get(index)
                == item["answer"].upper()
            )

            st.success(f"Your Score: {score} / {total_questions}")

            st.progress(score / total_questions)

            if score == total_questions:
                st.balloons()
                st.success("Excellent! All answers are correct.")

            elif score >= total_questions / 2:
                st.info("Good effort! Keep practising.")

            else:
                st.info("Keep learning and try again.")

            if st.button("Generate New Quiz"):

                st.session_state.quiz_questions = []
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.rerun()


# =========================================================
# PDF COMPARISON
# =========================================================

elif feature == "PDF Comparison":

    st.title("📊 AI PDF Comparison")

    st.write(
        "Compare two PDFs already uploaded on your Dashboard."
    )

    available_documents = st.session_state.document_names

    if len(available_documents) < 2:

        st.warning(
            "Please upload at least two different PDFs on the Dashboard "
            "to use PDF Comparison."
        )

    else:

        col1, col2 = st.columns(2)

        with col1:
            pdf_one_name = st.selectbox(
                "Select First PDF",
                available_documents,
                key="comparison_first"
            )

        with col2:

            pdf_two_options = [
                name for name in available_documents
                if name != pdf_one_name
            ]

            pdf_two_name = st.selectbox(
                "Select Second PDF",
                pdf_two_options,
                key="comparison_second"
            )

        if st.button("✨ Compare Documents", use_container_width=True):

            try:

                with st.spinner("AI is comparing your PDFs..."):

                    pages_one = st.session_state.document_pages[pdf_one_name]
                    pages_two = st.session_state.document_pages[pdf_two_name]

                    comparator = DocumentComparator()

                    comparison = comparator.compare_documents(
                        pages_one,
                        pages_two
                    )

                    st.session_state.comparison_result = comparison

            except Exception as error:
                st.error(f"Comparison failed: {error}")

    if st.session_state.comparison_result:

        st.divider()
        st.subheader("📋 AI Comparison Report")

        st.markdown(st.session_state.comparison_result)

        st.download_button(
            "⬇️ Download Comparison Report",
            data=st.session_state.comparison_result,
            file_name="SmartDoc_AI_Comparison.txt",
            mime="text/plain",
            use_container_width=True
        )


# =========================================================
# LEARNING ROADMAP
# =========================================================

elif feature == "Learning Roadmap":

    st.title("🎯 AI Learning Roadmap")

    st.write(
        "Create a structured learning roadmap from your documents."
    )

    if st.button(
        "✨ Generate Learning Roadmap",
        use_container_width=True
    ):

        try:

            with st.spinner("Creating your learning roadmap..."):

                roadmap_generator = LearningRoadmap()

                roadmap = roadmap_generator.generate_roadmap(
                    st.session_state.all_chunks
                )

                st.session_state.roadmap_result = roadmap

        except Exception as error:
            st.error(f"Roadmap generation failed: {error}")

    roadmap = st.session_state.roadmap_result

    if roadmap:

        st.divider()
        st.subheader("Your Learning Roadmap")

        for index, stage in enumerate(roadmap, start=1):

            with st.expander(
                f"📌 {stage.get('stage', f'Stage {index}')}: "
                f"{stage.get('title', 'Learning Stage')}"
            ):

                st.write(stage.get("description", ""))

                st.markdown("**Topics to learn:**")

                for topic in stage.get("topics", []):
                    st.write(f"• {topic}")

    elif roadmap == []:
        st.warning(
            "No roadmap generated. Please upload a PDF with learning content and try again."
        )
# =========================================================
# VOICE ASSISTANT
# =========================================================

elif feature == "Voice Assistant":

    st.title("🎙️ SmartDoc AI Voice Assistant")

    st.write(
        "Convert your text into speech using your local system."
    )

    voice_text = st.text_area(
        "Enter text to speak:",
        placeholder="Type something you want to hear...",
        height=160
    )

    if st.button("🔊 Speak Text", use_container_width=True):

        if not voice_text.strip():
            st.warning("Please enter some text.")

        else:

            try:

                assistant = VoiceAssistant()
                assistant.speak(voice_text)

                st.success("Speech request completed.")

            except Exception as error:
                st.error(f"Voice assistant error: {error}")


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown("""
<div class="footer">
    <b>SmartDoc AI</b><br>
    Understand. Explore. Learn.<br>
    Intelligent Document Understanding and Learning Assistant
</div>
""", unsafe_allow_html=True)