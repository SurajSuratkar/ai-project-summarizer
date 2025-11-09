from pathlib import Path
from dotenv import load_dotenv
import os

# load .env from project root (backend/.env)
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(env_path)
print(">>> .env loaded from:", env_path)
print(">>> DEEPSEEK_API_KEY present:", bool(os.getenv("DEEPSEEK_API_KEY")))

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_API_BASE = os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com/v1")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "mistralai/mistral-7b-instruct")
# ... rest unchanged ...

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
VECTOR_DIR = os.getenv("VECTOR_DIR", "vectorstore")
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")

MAX_FILE_MB = int(os.getenv("MAX_FILE_MB", "25"))
MAX_PAPERS = int(os.getenv("MAX_PAPERS", "10"))
TOP_K_IDEAS = int(os.getenv("TOP_K_IDEAS", "8"))
SUMMARY_TARGET_WORDS = int(os.getenv("SUMMARY_TARGET_WORDS", "160"))
