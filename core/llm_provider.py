from dotenv import load_dotenv
load_dotenv()

import logging
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

from config.settings import Settings

logger = logging.getLogger(__name__)
settings = Settings()

print("DEBUG groq_model_name:", repr(settings.groq_model_name))  # repr shows if it's empty
print("DEBUG groq_api_key:", repr(settings.groq_api_key[:5]))    # just first 5 chars

# 1. Initialize Embeddings (This stays in RAM for fast retrieval)
try:
  embeddings = HuggingFaceEmbeddings(model_name=settings.embedding_model)
  logger.info(f"Core: Embedding model loaded successfully.")
except Exception as e:
  logger.error(f"Core: Failed to load embedding model: {e}")
  embeddings = None

# 2. Initialize Groq LLM
print("DEBUG groq_model_name:", settings.groq_model_name)
print("DEBUG groq_api_key set:", bool(settings.groq_api_key))

try:
  llm = ChatGroq(
    temperature=0,
    # groq_api_key=settings.groq_api_key,
    # model=settings.groq_model_name,
    model="llama-3.3-70b-versatile"
  )
  logger.info(f"Core: Groq LLM {settings.groq_model_name} initialized.")
except Exception as e:
  logger.error(f"Core: Failed to initialize Groq LLM: {e}")  # ← add {e}
  raise  # ← re-raise so it doesn't silently set llm = None