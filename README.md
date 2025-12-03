# 🦙 Multi-PDF RAG Question-Answering Bot

A Streamlit-powered chatbot that leverages **Retrieval-Augmented Generation (RAG)** to answer questions across multiple PDF documents. The bot uses the Llama-3.3-70B model via Groq API and semantic search with Chroma vector store.

## 🎯 Features

- **Multi-PDF Upload:** Upload multiple PDF files at once through an intuitive Streamlit interface.
- **Semantic Search:** Uses HuggingFace embeddings to find relevant document chunks based on semantic meaning.
- **Persistent Vector Store:** Documents are chunked, embedded, and stored in a Chroma vector database for fast retrieval.
- **Context-Aware Answers:** Generates grounded, fact-based answers using the Llama-3.3-70B LLM powered by Groq.
- **Source Attribution:** Displays which PDF file(s) were used to generate each answer.
- **Continuous Chat:** Ask follow-up questions in the same session without re-uploading documents.
- **Organized File Structure:** Uploaded PDFs are automatically saved to a separate `uploaded_pdfs` folder.

## 🏗️ Architecture

```
User Input (Question)
         ↓
    Embeddings (HuggingFace)
         ↓
    Vector Store Query (Chroma)
         ↓
    Retrieve Top-K Relevant Chunks
         ↓
    Pass to LLM (Llama-3.3-70B via Groq)
         ↓
    Generate Answer + Return Sources
         ↓
    Display in Chat UI (Streamlit)
```

## 📋 Prerequisites

- Python 3.8+
- Groq API Key (get one free at [console.groq.com](https://console.groq.com))
- Poppler (for PDF text extraction) — already installed or available via package manager
- Tesseract-OCR (for scanned PDFs) — optional but recommended

## 🚀 Quick Start

### 1. Create and Activate Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

On Linux/macOS:
```bash
python -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 3. Set Up Environment Variables

Create or update `.env` file with your Groq API key:

```
GROQ_API_KEY=your_groq_api_key_here
```

Get your free API key from [console.groq.com](https://console.groq.com).

### 4. Run the App

```powershell
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## 📁 Project Structure

```
6_5_multi-PDF_RAG_QA_bot/
├── app.py                          # Streamlit UI & chat interface
├── rag_utility.py                  # RAG logic (document processing & Q&A)
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables (Groq API key)
├── env_template.txt                # Template for .env file
├── README.md                       # This file
├── uploaded_pdfs/                  # Folder for uploaded PDF files
│   ├── document1.pdf
│   └── document2.pdf
└── doc_vectorstore/                # Chroma vector database (persisted)
    ├── chroma.sqlite3
    └── (vector embeddings)
```

## 🔧 How It Works

### Document Processing (`rag_utility.py`)

1. **Load PDFs:** `UnstructuredPDFLoader` extracts text from uploaded PDFs.
2. **Chunk Text:** `RecursiveCharacterTextSplitter` splits documents into overlapping chunks (2000 chars, 200 char overlap).
3. **Embed Chunks:** `HuggingFaceEmbeddings` converts text chunks into numerical vectors.
4. **Store in Vector DB:** Chunks and embeddings are persisted in Chroma for fast retrieval.
5. **Attach Metadata:** Each chunk is tagged with the source filename for attribution.

### Question-Answering Flow

1. **Retrieve Relevant Chunks:** Query the vector store using the user's question (semantic similarity search).
2. **Generate Answer:** Pass retrieved chunks + question to Llama-3.3-70B via Groq API.
3. **Extract Sources:** Collect and deduplicate source filenames from the retrieved chunks.
4. **Return Results:** Answer + source filenames are returned and displayed in the chat UI.

### Chat UI (`app.py`)

- Streamlit session state maintains chat history across reruns.
- `st.chat_input()` provides a continuous input field for follow-up questions.
- Chat messages and sources are displayed in chronological order.
- Uploaded PDFs are saved to the `uploaded_pdfs` folder.

## 📦 Dependencies

- **streamlit:** Web UI framework
- **langchain-community:** Document loaders & text splitters
- **langchain-chroma:** Chroma vector store integration
- **langchain-groq:** Groq LLM integration
- **langchain-huggingface:** HuggingFace embeddings
- **langchain-text-splitters:** Text chunking utilities
- **chromadb:** Vector database
- **unstructured[pdf]:** PDF text extraction
- **sentence-transformers:** HuggingFace embedding models
- **python-dotenv:** Environment variable management

## ⚙️ Configuration

Edit `rag_utility.py` to customize:

```python
# Chunk size and overlap
chunk_size=2000
chunk_overlap=200

# LLM model and temperature
model="llama-3.3-70b-versatile"
temperature=0

# Vector store persistence
persist_directory=f"{working_dir}/doc_vectorstore"
```

## 🎮 Usage

1. **Upload PDFs:** Click "Upload PDF files" and select one or more PDFs.
2. **Wait for Processing:** Each file will be processed and indexed (shows "Processed X.pdf").
3. **Ask Questions:** Type a question in the chat input at the bottom.
4. **View Answer & Sources:** The bot responds with an answer and lists source filenames used.
5. **Continue Chat:** Ask follow-up questions without re-uploading.
6. **Clear History:** Refresh the page to start a new conversation.

## 🔄 Session Management

- **Chat History:** Persists during the Streamlit session; cleared on page refresh or app restart.
- **Vector Store:** Persists across sessions in `doc_vectorstore/`; newly uploaded PDFs are added to the same store.
- **Clear Vector Store:** Delete the `doc_vectorstore/` folder to reset the vector database.

## 📊 Example Queries

- "What are the main topics covered in these documents?"
- "Summarize the key findings."
- "What is mentioned about [topic] in document X?"
- "How do the two documents compare?"
- "What are the next steps mentioned?"

## 🛠️ Troubleshooting

### Import Error: `langchain.chains`
Install `langchain-classic`:
```powershell
pip install langchain-classic
```

### Vector Store Not Found
Delete `doc_vectorstore/` and re-upload PDFs to rebuild the index:
```powershell
Remove-Item -Recurse -Force doc_vectorstore
```

### Groq API Key Error
Ensure your `.env` file contains a valid `GROQ_API_KEY`:
```
GROQ_API_KEY=gsk_your_actual_key_here
```

### PDF Extraction Issues
Ensure Poppler is installed:
```powershell
winget install oschwartz10612.Poppler
# or
choco install poppler
```

## 🚀 Future Enhancements

- Add support for other document formats (DOCX, TXT, CSV).
- Implement multi-turn conversations with explicit context windows.
- Add document summarization and key-concept extraction.
- Support for web search integration (e.g., Tavily API).
- User authentication and per-user vector stores.
- Streaming responses for faster feedback.
- Advanced filtering (date range, source file, confidence scores).

## 📝 License

This project is part of a Generative AI course. Use it for learning and educational purposes.

## 🤝 Support

For issues or questions, refer to the course materials or consult the LangChain, Chroma, and Streamlit documentation.

---

**Built with:** Streamlit • LangChain • Chroma • Groq • HuggingFace
