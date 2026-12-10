from pathlib import Path
from typing import List, Dict
import hashlib
import pymupdf as fitz
from docx import Document as DocxDocument

from google import genai
from google.genai import types
import chromadb

from config import (
    GEMINI_API_KEY, EMBEDDING_MODEL, DATA_DIR, CHROMA_DIR,
    COLLECTION_NAME, CHUNK_SIZE, CHUNK_OVERLAP
)


def get_gemini_client() -> genai.Client:
    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing. Add it to .env or copy .env.example to .env."
        )
    return genai.Client(api_key=GEMINI_API_KEY)


def load_file(path: Path) -> str:
    """Extract text from supported HR policy files."""
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        with fitz.open(path) as pdf:
            return "\n".join(page.get_text("text") for page in pdf)

    if suffix == ".docx":
        doc = DocxDocument(path)
        return "\n".join(p.text for p in doc.paragraphs)

    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")

    return ""


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE,
               overlap: int = CHUNK_OVERLAP) -> List[str]:
    """Simple character-based chunking with overlap."""
    text = " ".join(text.split())
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))

        # Prefer a sentence/word boundary near the end of the chunk.
        if end < len(text):
            boundary = text.rfind(". ", start + chunk_size // 2, end)
            if boundary == -1:
                boundary = text.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary + 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break
        start = max(end - overlap, start + 1)

    return chunks


def get_collection():
    db = chromadb.PersistentClient(path=CHROMA_DIR)
    return db.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )


def embed_texts(texts: List[str], batch_size: int = 100):
    """Create Gemini embeddings in batches."""
    client = get_gemini_client()
    all_embeddings = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
        )
        all_embeddings.extend([item.values for item in response.embeddings])
    return all_embeddings


def ingest_documents():
    folder = Path(DATA_DIR)
    folder.mkdir(parents=True, exist_ok=True)

    documents: List[Dict] = []
    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".pdf", ".docx", ".txt", ".md"}:
            text = load_file(path)
            for index, chunk in enumerate(chunk_text(text)):
                chunk_id = hashlib.sha256(
                    f"{path.resolve()}:{index}:{chunk}".encode("utf-8")
                ).hexdigest()
                documents.append({
                    "id": chunk_id,
                    "text": chunk,
                    "source": path.name,
                    "chunk": index
                })

    if not documents:
        return {"files": 0, "chunks": 0, "message": "No supported documents found."}

    collection = get_collection()

    # Rebuild this demo collection so removed/changed files don't leave stale chunks.
    existing = collection.get()
    if existing and existing.get("ids"):
        collection.delete(ids=existing["ids"])

    texts = [item["text"] for item in documents]
    embeddings = embed_texts(texts)

    # Chroma accepts batches; keep batches modest.
    for start in range(0, len(documents), 100):
        batch_docs = documents[start:start + 100]
        batch_embeddings = embeddings[start:start + 100]
        collection.add(
            ids=[d["id"] for d in batch_docs],
            documents=[d["text"] for d in batch_docs],
            embeddings=batch_embeddings,
            metadatas=[
                {"source": d["source"], "chunk": d["chunk"]}
                for d in batch_docs
            ]
        )

    return {
        "files": len({d["source"] for d in documents}),
        "chunks": len(documents),
        "message": "Indexing completed successfully."
    }


if __name__ == "__main__":
    print(ingest_documents())