
import streamlit as st
import os
from pypdf import PdfReader
from google import genai
from dotenv import load_dotenv

# Load local .env file
load_dotenv()

st.set_page_config(
    page_title="Mini RAG PDF Chatbot",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Mini RAG PDF Chatbot")
st.write("Upload a PDF and ask questions about it.")

# Get API key from local environment or Streamlit Cloud Secrets
try:
    api_key = st.secrets["GOOGLE_API_KEY"]
except Exception:
    api_key = os.getenv("GOOGLE_API_KEY")

uploaded_file = st.file_uploader(
    "Upload PDF",
    type="pdf"
)

if uploaded_file:
    reader = PdfReader(uploaded_file)

    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""

    if not text.strip():
        st.error("No readable text found in this PDF.")
        st.stop()

    chunk_size = 500

    chunks = [
        text[i:i + chunk_size]
        for i in range(0, len(text), chunk_size)
    ]

    st.success(f"PDF processed: {len(chunks)} chunks")

    question = st.text_input(
        "Ask a question about your PDF"
    )

    if question:
        relevant_chunks = [
            chunk for chunk in chunks
            if any(
                word.lower() in chunk.lower()
                for word in question.split()
                if len(word) > 3
            )
        ]

        context = "\n".join(relevant_chunks[:3])

        if not context:
            st.warning("Information not found in PDF.")

        elif not api_key:
            st.error("Google API key not configured.")

        else:
            try:
                client = genai.Client(api_key=api_key)

                prompt = f"""
                Answer using only the following PDF context.
                If the answer is not present, say so.

                Context:
                {context}

                Question:
                {question}
                """

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

                st.subheader("🤖 AI Answer")
                st.write(response.text)

            except Exception as e:
                st.error(f"Gemini API error: {e}")



