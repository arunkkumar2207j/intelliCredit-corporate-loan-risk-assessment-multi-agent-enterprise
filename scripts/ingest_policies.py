import os
from dotenv import load_dotenv
load_dotenv()

# Now set these explicitly in the OS environment for the current session
os.environ["USER_AGENT"] = "IntelliCreditApp/1.0"
# Ensure the key name matches what HuggingFace expects
if os.getenv("HF_KEY"):
    os.environ["HF_TOKEN"] = os.getenv("HF_TOKEN")


import sys
import logging
from typing import List
from langchain_community.document_loaders import (TextLoader, PyPDFLoader, Docx2txtLoader, CSVLoader, UnstructuredExcelLoader, WebBaseLoader)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS


logger = logging.getLogger(__name__)

# Ensure the project root is in the path so we can import our core modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.llm_provider import embeddings
from config.settings import settings

def get_loader(file_path:str):
  """
  Factory function to return the correct loader based on file extension or URL.
  """
  if file_path.startswith(("http://", "https://")):
      return WebBaseLoader(file_path)
  
  ext = os.path.splitext(file_path)[1].lower()
  if ext == ".txt":
    return TextLoader(file_path)
  elif ext == ".pdf":
    return PyPDFLoader(file_path)
  elif ext == ".docx":
    return Docx2txtLoader(file_path)
  elif ext == ".csv":
    return CSVLoader(file_path)
  elif ext in [".xlsx", ".xls"]:
    # Note: Requires 'unstructured' and 'openpyxl'
    return UnstructuredExcelLoader(file_path, mode="elements")
  elif file_path.startswith("http"):
    return WebBaseLoader(file_path)
  else:
    logger.warning(f"Unsupported format '{ext}' for source: {file_path}. Skipping.")
    return None
  
def run_universal_ingestion(source_list: List[str]):
  """
  Orchestrates the ETL process: Extract, Transform, and Load into FAISS.
  """
  all_documents = []

  # 1. EXTRACT: Load data from various sources
  for source in source_list:
    try:
      loader = get_loader(source)
      if loader:
        logger.info(f"Loading {source}...")
        all_documents.extend(loader.load())
    except:
      logger.error(f"Failed to load {source}")

  if not all_documents:
    logger.error("No documents loaded. Exiting.")
    return
  
  # 2. TRANSFORM: Split into manageable chunks
  logger.info(f"Splitting {len(all_documents)} documents into chunks...")
  text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=0, separators=["\n\n"])
  chunks = text_splitter.split_documents(all_documents)
  logger.info(f"Created {len(chunks)} text chunks.")

  # 3. LOAD: Generate embeddings and save to FAISS
  logger.info(f"Generating embeddings and building Vector Store...")
  try:
    vector_db = FAISS.from_documents(chunks, embeddings)
    vector_db.save_local(settings.faiss_index_path)
    logger.info(f"Success! FAISS index saved to: {settings.faiss_index_path}")
  except Exception as e:
    logger.error(f"Failed to build Vector Store: {e}")


# def run_ingestion():
#   # 1. Set Path
#   raw_data_path = "data/corporate_policy.txt"
#   index_dest_path = settings.faiss_index_path

#   if not os.path.exists(raw_data_path):
#     logger.warning(f"INGESTION: {raw_data_path} not found. Skipping ingestion.")
#     return
  
#   logger.info(f"INGESTION: Ingesting {raw_data_path} into {index_dest_path}...")

#   # 2. Load and Split
#   loader = TextLoader(raw_data_path)
#   documents = loader.load()

#   # We split text into chunks so the LLM gets specific context, not the whole book
#   text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
#   docs = text_splitter.split_documents(documents)

#   logger.info(f"INGESTION: Splite into {len(docs)} chunks.")

#   # 3. Create Vector Store (FAISS)
#   vector_db = FAISS.from_documents(docs, embeddings)
#   vector_db.save_local(index_dest_path)
#   logger.info(f"Success! FAISS index saved to: {index_dest_path}")

#   logger.info(f"INGESTION: Ingestion complete.")

# if __name__ == "__main__":
#   run_ingestion()

if __name__ == "__main__":
    # Example usage for your Capstone
    sources = [
        "data/corporate_policy.txt",
        "data/Sample_Financial_Policies_AFOA.pdf",
        "https://www.investopedia.com/terms/c/currentratio.asp" # External context
    ]
    
    # Ensure data folder exists
    os.makedirs("data", exist_ok=True)
    
    run_universal_ingestion(sources)