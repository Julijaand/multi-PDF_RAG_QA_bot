import os

import streamlit as st

from rag_utility import process_document_to_chroma_db, answer_question

# set the working directory
working_dir = os.path.dirname(os.path.abspath((__file__)))
uploaded_pdfs_dir = os.path.join(working_dir, "uploaded_pdfs")

# Create uploaded_pdfs folder if it doesn't exist
os.makedirs(uploaded_pdfs_dir, exist_ok=True)

st.title("🦙 Llama-3.3-70B - Multi-PDF Document RAG")

# Initialize chat history in session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# file uploader widget (allow multiple PDFs)
uploaded_files = st.file_uploader("Upload PDF files", type=["pdf"], accept_multiple_files=True)

if uploaded_files:
    for uploaded_file in uploaded_files:
        save_path = os.path.join(uploaded_pdfs_dir, uploaded_file.name)
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        process_document_to_chroma_db(uploaded_file.name)
        st.info(f"Processed {uploaded_file.name}")

st.markdown("---")

# Display chat history
for entry in st.session_state.chat_history:
    with st.chat_message(entry["role"]):
        st.markdown(entry["content"])
        if entry.get("sources"):
            st.markdown("**Sources:** " + ", ".join(entry["sources"]))

# text input for continuous questions
st.markdown("---")
user_question = st.chat_input("Ask your question across uploaded documents...")

if user_question:
    # Add user question to history
    st.session_state.chat_history.append({"role": "user", "content": user_question})
    
    # Get answer
    answer, sources = answer_question(user_question)
    
    # Add assistant response to history
    st.session_state.chat_history.append({
        "role": "assistant", 
        "content": answer or "(no answer returned)",
        "sources": sources
    })
    
    # Rerun to refresh the display
    st.rerun()