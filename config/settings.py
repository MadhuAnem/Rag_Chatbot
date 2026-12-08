import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Paths
DATA_DIR = os.getenv("DATA_DIR", str(BASE_DIR / "data"))
DB_PATH = os.getenv("DB_PATH", str(BASE_DIR / "database" / "products.db"))
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", str(BASE_DIR / "vectorstore" / "chroma_db"))
LOGS_DIR = os.getenv("LOGS_DIR", str(BASE_DIR / "logs"))

# LLM Config
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "gemini-2.5-flash")

# Embedding Config
EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2")
EMBEDDING_DIMENSION = 384

# RAG & Retrieval Config
DEFAULT_TOP_K = 5
CHUNK_SIZE = 600
CHUNK_OVERLAP = 100
RERANK_TOP_K = 3

# Source Reliability Rank Matrix (Lower index = higher priority)
SOURCE_PRIORITY = {
    "manufacturer_spec": 1,
    "official_certification": 2,
    "authorized_retailer": 3,
    "expert_review": 4,
    "customer_review": 5
}
