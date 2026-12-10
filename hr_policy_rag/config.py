import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
CHAT_MODEL = os.getenv("GEMINI_CHAT_MODEL", "gemini-3.5-flash-lite")
EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")

DATA_DIR = "data/hr_policy"
CHROMA_DIR = "chroma_db"
COLLECTION_NAME = "hr_policy_documents"

CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
TOP_K = 5