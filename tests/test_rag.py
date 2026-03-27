import os
import sys

# 1. Add the project root to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.rag.engine import RAGEngine

def verify_brain():
    print("🔍 Testing RAG Retrieval...")
    
    # 2. Ask a question that exists in your corporate_policy.txt
    test_query = "What is the requirement for Debt-to-Equity ratio?"
    
    try:
        context = RAGEngine.get_context(test_query)
        
        print("\n--- RETRIEVED POLICY CONTEXT ---")
        if context:
            print(context)
            print("\n✅ Success: The RAG engine found relevant policy text.")
        else:
            print("⚠️ Warning: RAG engine returned empty context. Check your FAISS index.")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    verify_brain()