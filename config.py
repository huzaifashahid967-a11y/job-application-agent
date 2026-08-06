import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")


def _csv_env(name, default=""):
    return [
        value.strip()
        for value in os.getenv(name, default).split(",")
        if value.strip()
    ]


def _bool_env(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}

# ---------- Groq ----------
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

CHAT_MODEL = "llama-3.3-70b-versatile"

# ---------- Embeddings ----------
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

# ---------- Retrieval ----------
TOP_K = 4

# ---------- Chunking ----------
CHUNK_SIZE_TOKENS = 300
CHUNK_OVERLAP_TOKENS = 50

# ---------- Storage ----------
DATA_DIR = PROJECT_ROOT / "data"
DB_DIR = PROJECT_ROOT / "chroma_db"
COLLECTION_NAME = "job_hunt_docs"

# ---------- Deployment ----------
FRONTEND_ORIGINS = _csv_env(
    "FRONTEND_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
)
SAVE_OUTPUT_FILES = _bool_env("SAVE_OUTPUT_FILES", False)
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", PROJECT_ROOT / "outputs"))
