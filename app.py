
import streamlit as st
import hashlib
import re
import html

from services.pdf_service import extract_text_from_pdf
from services.text_service import split_text_into_chunks
from config.bedrock_config import get_bedrock_client, MODEL_ID
from services.embedding_service import (
    generate_chunk_embeddings,
    get_semantically_relevant_chunks
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="DocuMind AI | Intelligent PDF Workspace",
    page_icon="📚",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "pdf_text": "",
    "chunks": [],
    "chunk_embeddings": [],
    "pdf_name": "",
    "pdf_hash": "",
    "pdf_pages": 0,
    "summary": "",
    "chat_history": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# PREMIUM UI STYLING
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(
            circle at 10% 5%,
            rgba(99, 91, 255, 0.16),
            transparent 35%
        ),
        radial-gradient(
            circle at 90% 80%,
            rgba(14, 165, 233, 0.10),
            transparent 35%
        ),
        #080d1b;

    color: #f8fafc;
}

/* Hide default header */
[data-testid="stHeader"] {
    background: transparent;
}

/* Main layout */
.block-container {
    padding-top: 2rem;
    padding-bottom: 4rem;
    max-width: 1250px;
}

/* Animated background glow */
.stApp::before {
    content: "";
    position: fixed;
    width: 350px;
    height: 350px;
    top: 25%;
    right: -180px;
    border-radius: 50%;
    background: rgba(124, 58, 237, 0.12);
    filter: blur(90px);
    pointer-events: none;
    animation: floatGlow 8s ease-in-out infinite alternate;
}

@keyframes floatGlow {
    from {
        transform: translateY(-50px);
    }
    to {
        transform: translateY(80px);
    }
}

/* Typography */
h1, h2, h3, p, label {
    color: #f8fafc;
}

/* Hero */
.hero {
    position: relative;
    overflow: hidden;
    padding: 35px;
    border-radius: 22px;
    background: linear-gradient(
        120deg,
        rgba(99, 91, 255, 0.19),
        rgba(147, 51, 234, 0.12),
        rgba(14, 165, 233, 0.10)
    );
    border: 1px solid rgba(167, 139, 250, 0.25);
    box-shadow: 0 15px 50px rgba(0,0,0,0.25);
    margin-bottom: 28px;
    animation: heroIn 0.8s ease-out;
}

@keyframes heroIn {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.hero h1 {
    font-size: 42px;
    font-weight: 800;
    letter-spacing: -1.5px;
    margin-bottom: 8px;
}

.hero p {
    color: #b9c3e4;
    font-size: 15px;
}

.hero-tag {
    display: inline-block;
    padding: 7px 13px;
    margin-top: 10px;
    border-radius: 30px;
    background: rgba(99, 91, 255, 0.20);
    border: 1px solid rgba(167, 139, 250, 0.30);
    color: #c4b5fd;
    font-size: 12px;
    font-weight: 600;
}

/* Section headings */
.section-heading {
    font-size: 23px;
    font-weight: 750;
    margin-top: 28px;
    margin-bottom: 5px;
    letter-spacing: -0.5px;
}

.section-subtitle {
    color: #94a3b8;
    font-size: 13px;
    margin-bottom: 20px;
}

/* Glass cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(20, 28, 54, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 16px;
    backdrop-filter: blur(14px);
    transition: transform 0.25s ease, border-color 0.25s ease,
                box-shadow 0.25s ease;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
    transform: translateY(-3px);
    border-color: rgba(139, 92, 246, 0.45);
    box-shadow: 0 12px 35px rgba(99, 91, 255, 0.12);
}

/* Buttons */
.stButton > button {
    background: linear-gradient(110deg, #635bff, #9333ea, #6366f1);
    background-size: 200% 200%;
    color: white;
    border: 1px solid rgba(196, 181, 253, 0.25);
    border-radius: 11px;
    padding: 11px 22px;
    font-weight: 700;
    transition: all 0.25s ease;
    box-shadow: 0 5px 18px rgba(124, 58, 237, 0.22);
}

.stButton > button:hover {
    transform: translateY(-3px) scale(1.02);
    background-position: 100% 50%;
    border-color: #c4b5fd;
    box-shadow: 0 10px 30px rgba(124, 58, 237, 0.40);
    color: white;
}

.stButton > button:active {
    transform: scale(0.97);
}

/* Input fields */
.stTextInput input,
.stTextArea textarea {
    background: rgba(30, 41, 65, 0.85);
    color: #ffffff;
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 10px;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #8b5cf6;
    box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.15);
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: rgba(30, 41, 65, 0.55);
    border: 1px dashed rgba(167, 139, 250, 0.55);
    border-radius: 15px;
    padding: 15px;
    transition: all 0.25s ease;
}

[data-testid="stFileUploader"]:hover {
    border-color: #a78bfa;
    background: rgba(99, 91, 255, 0.10);
}

/* Metrics */
[data-testid="stMetric"] {
    background: rgba(30, 41, 65, 0.75);
    border: 1px solid rgba(139, 92, 246, 0.20);
    padding: 17px;
    border-radius: 14px;
}

/* Expanders */
[data-testid="stExpander"] {
    background: rgba(20, 28, 54, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.17);
    border-radius: 12px;
}

/* Divider */
hr {
    border-color: rgba(148, 163, 184, 0.16);
}

/* Chat bubbles */
.chat-question {
    background: rgba(99, 91, 255, 0.15);
    border: 1px solid rgba(139, 92, 246, 0.25);
    padding: 15px;
    border-radius: 13px;
    margin: 10px 0;
}

.chat-answer {
    background: rgba(30, 41, 65, 0.75);
    border: 1px solid rgba(148, 163, 184, 0.15);
    padding: 17px;
    border-radius: 13px;
    margin: 10px 0 20px 0;
}

/* Footer */
.footer {
    text-align: center;
    color: #64748b;
    font-size: 12px;
    padding: 25px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# BEDROCK FUNCTIONS
# ==========================================

def get_relevant_chunks(chunks, question, max_chunks=5):

    chunk_embeddings = st.session_state.get(
        "chunk_embeddings", []
    )

    if not chunks:
        return []

    if len(chunks) <= max_chunks:
        return chunks

    if len(chunk_embeddings) != len(chunks):
        return chunks[:max_chunks]

    return get_semantically_relevant_chunks(
        chunks,
        chunk_embeddings,
        question,
        max_chunks
    )

def call_bedrock(prompt, max_tokens=1000):

    client = get_bedrock_client()

    response = client.converse(
        modelId=MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}]
            }
        ],
        inferenceConfig={
            "maxTokens": max_tokens,
            "temperature": 0.2
        }
    )

    return response["output"]["message"]["content"][0]["text"]


def ask_bedrock(question, chunks, chat_history=None):

    # Previous conversation context
    history_context = ""

    if chat_history:
        recent_history = chat_history[-5:]

        for chat in recent_history:
            history_context += f"""
Previous Question: {chat['question']}
Previous Answer: {chat['answer']}

"""

    # Contextual retrieval
    retrieval_question = question

    if chat_history:
        recent_context = chat_history[-2:]

        previous_context = ""

        for chat in recent_context:
            previous_context += f"""
Previous Question: {chat['question']}
Previous Answer: {chat['answer']}
"""

        retrieval_question = f"""
{previous_context}

Latest Question: {question}
"""

    relevant_chunks = get_relevant_chunks(
        chunks,
        retrieval_question
    )

    context = "\n\n".join(relevant_chunks)
    context = context[:30000]

    prompt = f"""
You are DocuMind AI, an intelligent PDF assistant.

Answer the user's latest question using ONLY the provided document.

CONVERSATION HISTORY:
{history_context}

Rules:
- Understand follow-up questions using the conversation history.
- Resolve references such as "it", "they", and "that" using previous messages.
- Give accurate and useful answers.
- Never invent information.
- If information is missing, say it is not available in the document.
- Distinguish actual experience from knowledge or exposure.
- Use clear headings and bullet points when useful.
- Always prioritize the latest question.

DOCUMENT:
{context}

LATEST QUESTION:
{question}
"""

    return call_bedrock(prompt, max_tokens=800)
def generate_summary(document_text):

    document_context = document_text[:45000]

    prompt = f"""
You are DocuMind AI, an intelligent document summarization assistant.

Analyze the following PDF and create a professional summary.

Use this structure:

## Executive Summary
Give a clear overview of the document.

## Key Points
List the most important information.

## Important Details
Highlight relevant names, technologies, facts and figures.

## Final Takeaway
Give a short conclusion.

Important rules:
- Only use information found in the document.
- Never invent facts.
- Keep the summary accurate and readable.
- Do not claim information that is not supported by the PDF.

DOCUMENT:
{document_context}
"""

    return call_bedrock(prompt, max_tokens=1200)


# ==========================================
# HERO SECTION
# ==========================================

st.markdown(
    """
<div class="hero">
    <div style="font-size:45px;">📚</div>
    <h1>DocuMind AI</h1>
    <p>
        Your intelligent PDF companion.<br>
        Upload, understand, summarize and chat
        with your documents.
    </p>
    <span class="hero-tag">
        ✦ POWERED BY AMAZON BEDROCK AI
    </span>
</div>
    """,
    unsafe_allow_html=True
)

# ==========================================
# DOCUMENT UPLOAD
# ==========================================

st.markdown(
    '<div class="section-heading">📂 Your Documents</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">Upload a PDF and let AI understand your document.</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Drop your PDF here or browse files",
    type=["pdf"]
)


if uploaded_file:

    file_hash = hashlib.sha256(
        uploaded_file.getvalue()
    ).hexdigest()

    if st.session_state.pdf_hash != file_hash:

        st.session_state.pdf_text = ""
        st.session_state.chunks = []
        st.session_state.pdf_pages = 0
        st.session_state.summary = ""
        st.session_state.chat_history = []

        st.session_state.pdf_hash = file_hash
        st.session_state.pdf_name = uploaded_file.name

    st.success(f"📄 Document selected: {uploaded_file.name}")

    if st.button("⚡ Process PDF", use_container_width=True):

        with st.spinner("Extracting and processing your document..."):

            uploaded_file.seek(0)

            result = extract_text_from_pdf(uploaded_file)

            if result["success"]:

                st.session_state.pdf_text = result["text"]

                st.session_state.pdf_pages = result["total_pages"]

                st.session_state.chunks = split_text_into_chunks(
                    result["text"]
                )

                st.session_state.chunk_embeddings = generate_chunk_embeddings(
                    st.session_state.chunks
                )

                st.session_state.summary = ""
                st.session_state.chat_history = []

                st.success("Your PDF has been processed successfully!")

            else:

                st.error(
                    f"PDF processing failed: {result['error']}"
                )


# ==========================================
# DOCUMENT STATISTICS
# ==========================================

if st.session_state.pdf_text:

    st.markdown(
        '<div class="section-heading">📊 Document Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Pages",
            st.session_state.pdf_pages
        )

    with col2:
        st.metric(
            "Text Chunks",
            len(st.session_state.chunks)
        )

    with col3:
        st.metric(
            "Characters",
            f"{len(st.session_state.pdf_text):,}"
        )

    with st.expander("📄 View Extracted PDF Text"):

        st.text_area(
            "Extracted Content",
            st.session_state.pdf_text,
            height=300
        )

    with st.expander("🧩 View Text Chunks"):

        for index, chunk in enumerate(
            st.session_state.chunks
        ):

            st.markdown(f"**Chunk {index + 1}**")

            st.text_area(
                f"Content {index + 1}",
                chunk,
                height=130,
                key=f"new_chunk_{index}"
            )


    # ======================================
    # AI SUMMARIZER
    # ======================================

    st.divider()

    st.markdown(
        '<div class="section-heading">✨ AI Document Summarizer</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Turn lengthy documents into clear, meaningful summaries.</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.markdown("### 🪄 Generate Your AI Summary")

        st.write(
            "Let Amazon Nova Lite analyze your PDF "
            "and identify its most important information."
        )

        if st.button(
            "✨ Generate AI Summary",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "AI is reading and summarizing your document..."
                ):

                    summary = generate_summary(
                        st.session_state.pdf_text
                    )

                    st.session_state.summary = summary

                st.success("Your document summary is ready!")

            except Exception as e:

                st.error(f"Summary generation failed: {str(e)}")

        if st.session_state.summary:

            st.markdown("---")

            st.markdown("### 📋 Your Document Summary")

            st.markdown(st.session_state.summary)



# ==========================================
# AI CHATBOT
# ==========================================

st.divider()

st.markdown(
    '<div class="section-heading">💬 Chat with your Document</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">Ask questions and get answers directly from your PDF.</div>',
    unsafe_allow_html=True
)

question = st.text_input(
    "Your Question",
    placeholder="Ask anything about your document..."
)

if st.button("🚀 Send Question", use_container_width=True):

    if not question.strip():

        st.warning("Please enter a question first.")

    elif not st.session_state.pdf_text:

        st.warning("Please upload and process a PDF first.")

    else:

        try:

            with st.spinner("DocuMind AI is thinking..."):

                answer = ask_bedrock(
                    question,
                    st.session_state.chunks,
                    st.session_state.chat_history
                )

            st.session_state.chat_history.append({
                "question": question,
                "answer": answer
            })

        except Exception as e:

            st.error(f"AI response failed: {str(e)}")



# ==========================================
# CHAT HISTORY
# ==========================================

if st.session_state.chat_history:

    st.divider()

    st.markdown(
        '<div class="section-heading">🤖 Conversation History</div>',
        unsafe_allow_html=True
    )

    if st.button("🗑️ Clear Conversation"):

        st.session_state.chat_history = []
        st.rerun()

    for chat in st.session_state.chat_history:

        st.markdown(
            f"""
            <div class="chat-question">
                <strong>🧑 You</strong><br><br>
                {html.escape(chat["question"])}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="chat-answer"><strong>🤖 DocuMind AI</strong></div>',
            unsafe_allow_html=True
        )

        st.markdown(chat["answer"])

        st.divider()



# ==========================================
# FOOTER
# ==========================================

st.markdown(
    """
<div class="footer">
    <div style="font-size:24px;">📚</div>
    <h3>DOCUMIND AI</h3>
    <p>Intelligent Documents. Smarter Understanding.</p>
    <p>Built with ❤️ by Muhammad Saim</p>
    <p>© 2026 DocuMind AI. All rights reserved.</p>
</div>
    """,
    unsafe_allow_html=True
)
