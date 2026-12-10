# 📘 HR Policy RAG Assistant

An AI-powered **HR Policy Assistant** built using Python, Streamlit, Gemini, and ChromaDB. It helps employees quickly find answers to HR-related questions using uploaded company policy documents.

## 🚀 Features

- 🤖 AI-powered HR question answering
- 📚 Retrieval-Augmented Generation (RAG)
- 🔍 Semantic document search
- 📄 Supports PDF, DOCX, TXT, and Markdown documents
- 🧠 Gemini-powered language model
- 🗄️ ChromaDB vector database
- 📌 Source-grounded answers with retrieved policy references
- 🔄 Re-index documents whenever policies change
- 💬 Interactive chat interface
- ⚙️ Adjustable context chunks (Top-K)

## 🛠️ Tech Stack

- **Language:** Python
- **Frontend:** Streamlit
- **LLM:** Google Gemini
- **Vector Database:** ChromaDB
- **Technique:** Retrieval-Augmented Generation (RAG)
- **Embeddings:** Configurable embedding model

## 📂 Project Structure

```text
HR-Policy-RAG-Assistant/
│
├── app.py
├── config.py
├── ingest.py
├── rag.py
├── requirements.txt
├── .env
├── .gitignore
│
├── data/
│   └── HR policy documents
│
└── chroma_db/
    └── Vector database
```

## ⚙️ Installation

**1. Clone the repository**

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

**2. Navigate to the project**

```bash
cd HR-Policy-RAG-Assistant
```

**3. Create a virtual environment**

```bash
python -m venv .venv
```

**4. Activate the environment**

Windows PowerShell:

```bash
.venv\Scripts\Activate
```

**5. Install dependencies**

```bash
pip install -r requirements.txt
```

## 🔑 Environment Variables

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Add other configuration variables if required by your `config.py`.

## ▶️ Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 💡 Example Questions

- How many annual leave days do employees receive?
- What is the work-from-home policy?
- When is monthly salary paid?
- What documents are needed for expense reimbursement?

## 🔄 How It Works

1. Upload or place HR policy documents in the data directory.
2. Extract and process document content.
3. Generate embeddings for document chunks.
4. Store embeddings in ChromaDB.
5. Retrieve relevant document sections for user questions.
6. Generate answers using Gemini.
7. Display answers alongside retrieved source references.

## 🔒 Security

- Keep API keys inside `.env`.
- Never upload API keys or secrets to GitHub.
- Use `.gitignore` to exclude sensitive files and local databases.

## 🎯 Project Objective

To simplify access to company HR policies through an AI-powered conversational assistant that provides relevant answers based on organizational documents.

## 👨‍💻 Author

**Shaik Nawaz Shareef**

GitHub: https://github.com/ShaikNawazShareef

---

⭐ If you find this project useful, consider giving it a star!
