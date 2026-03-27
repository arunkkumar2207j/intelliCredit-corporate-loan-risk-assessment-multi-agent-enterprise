import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

class HallucinationGuard:
  @staticmethod
  def verify_grounding(llm_output:str, retrived_context:str) -> bool:
    """
    Simple keyword-based alignment check.
    Ensures the LLM is referencing terms found in the Policy Context.
    """
    if not llm_output or not retrived_context:
      return False
    
    # 1. Clean and tokenize the context to find 'source of truth' keywords
    # Focus on specific financial terms like 'ratio', 'limit', 'threshold'
    context_text = set(retrived_context.lower().split())

    # 2. Check if the LLM mentions key nouns from the context
    output_words = llm_output.lower().split()
    matches = [word for word in output_words if word in context_text and len(word) > 2]

    # 3. If there are zero matches of significant words, it might be hallucinating
    if len(matches) < 1:
      logger.warning("Hallucination Guard: LLM output lacks grounding in retrieved context.")
      return False
    
    logger.info(f"Hallucination Guard: Passed with {len(matches)} contextual matches.")
    return True
  
  @staticmethod
  def check_range_violation(score: float):
    """Guardrail to ensure score stays within 0-100."""
    if not (0 <= score <= 100):
      logger.error(f"Logic Guardrail: Invalid score detected: {score}")
      return False
    return True