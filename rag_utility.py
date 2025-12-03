import os
from dotenv import load_dotenv

from langchain_community.document_loaders import UnstructuredPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain.chains import RetrievalQA


# Load environment variables from .env file
load_dotenv()

working_dir = os.path.dirname(os.path.abspath((__file__)))
uploaded_pdfs_dir = os.path.join(working_dir, "uploaded_pdfs")

# Load the embedding model
embedding = HuggingFaceEmbeddings()

# Load the Llama-3.3-70B model from Groq
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)

def process_document_to_chroma_db(file_name):
    # Load the PDF document using UnstructuredPDFLoader
    loader = UnstructuredPDFLoader(os.path.join(uploaded_pdfs_dir, file_name))
    documents = loader.load()
    # Split the text into chunks for embedding
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=2000,
        chunk_overlap=200
    )
    texts = text_splitter.split_documents(documents)
    # attach source filename metadata to each chunk so we can report sources later
    for d in texts:
        md = getattr(d, "metadata", None) or {}
        md["source"] = file_name
        d.metadata = md
    # Store the document chunks in a Chroma vector database
    vectordb = Chroma.from_documents(
        documents=texts,
        embedding=embedding,
        persist_directory=f"{working_dir}/doc_vectorstore"
    )
    return 0

def answer_question(user_question):
    # Load the persistent Chroma vector database
    vectordb = Chroma(
        persist_directory=f"{working_dir}/doc_vectorstore",
        embedding_function=embedding
    )
    # Create a retriever for document search
    retriever = vectordb.as_retriever()

    # Create a RetrievalQA chain to answer user questions using Llama-3.3-70B
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
    )

    response = qa_chain.invoke({"query": user_question})

    # best-effort extraction of answer text
    answer = None
    source_docs = None
    if isinstance(response, dict):
        answer = response.get("result") or response.get("answer") or response.get("output_text")
        source_docs = response.get("source_documents") or response.get("source_documents")
    else:
        try:
            answer = str(response)
        except Exception:
            answer = ""

    # collect source filenames from returned documents
    sources = []
    if source_docs:
        for doc in source_docs:
            md = getattr(doc, "metadata", None) or {}
            src = md.get("source") or md.get("source_file") or md.get("filename")
            if not src:
                src = getattr(doc, "source", None)
            if src:
                sources.append(src)

    # dedupe while preserving order
    seen = set()
    sources_unique = []
    for s in sources:
        if s not in seen:
            seen.add(s)
            sources_unique.append(s)

    return answer, sources_unique