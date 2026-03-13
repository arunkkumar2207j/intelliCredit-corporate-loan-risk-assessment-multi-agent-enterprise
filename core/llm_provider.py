import logging
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

from config.settings import Settings

logger = logging.getLogger(__name__)
settings = Settings()

# 1. Initialize Embeddings (This stays in RAM for fast retrieval)
try:
  embeddings = HuggingFaceEmbeddings(model_name=settings.embedding_model)
  logger.info(f"Core: Embedding model loaded successfully.")
except Exception as e:
  logger.error(f"Core: Failed to load embedding model: {e}")
  embeddings = None

# 2. Initialize Groq LLM
try:
  llm = ChatGroq(
    temperature=0,
    groq_api_key=settings.groq_api_key,
    model_name=settings.groq_model_name
  )
  logger.info(f"Core: Groq LLM {settings.groq_model_name} initialized.")
except:
  logger.error(f"Core: Failed to initialize Groq LLM.")
  llm = None