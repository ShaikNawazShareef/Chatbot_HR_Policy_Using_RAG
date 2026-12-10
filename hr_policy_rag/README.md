# HR Policy RAG Assistant

A runnable end-to-end Retrieval-Augmented Generation (RAG) demo using:
- Gemini `gemini-embedding-001` for embeddings
- ChromaDB for persistent vector storage
- Google Gen AI SDK (`gemini-3.5-flash-lite`) for answer generation
- Streamlit for the chat frontend
- PDF, DOCX, TXT and Markdown ingestion

> The included HR handbook is fictional demo content, not a real employer policy.

## 1. Requirements
- Python 3.10+
- A Gemini API key from Google AI Studio
- VS Code with the Python extension

## 2. Open the project
Extract the ZIP, open the `hr_policy_rag` folder in VS Code, then open the integrated terminal.

## 3. Create and activate a virtual environment

Windows PowerShell:
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1