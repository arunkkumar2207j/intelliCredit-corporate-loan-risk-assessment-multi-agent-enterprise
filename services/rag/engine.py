import os
import logging
from langchain_community.vectorstores import FAISS
from core.llm_provider import embeddings
from config.settings import settings

logger = logging.getLogger(__name__)

class RAGEngine:
  @staticmethod
  def get_context(query:str, k:int=3) -> str:
    """
    Retreive the most relevent policy text from FAISS index.
    """
    if not os.path.exists(settings.faiss_index_path):
      logger.warn(f"RAG: FAISS index not found. Using default fallback policy.")
      return "Standard Policy: Max Debt-to-Equity 3.0, Min Current Ratio 1.2."
    
    try:
      # Load the local index
      vector_db = FAISS.load_local(
        settings.faiss_index_path,
        embeddings,
        allow_dangerous_deserialization=True
      )
      # Perform similarity search
      docs = vector_db.similarity_search(query, k=k)
      context = "\n\n".join([doc.page_content for doc in docs])

      logger.info("RAG: Context retrieved successfully.")
      return context
    except Exception as e:
      logger.error(f"""RAG: Failed to retrieve context: {e}""")
      return "Error retrieving policy. Defaulting to strict manual review."