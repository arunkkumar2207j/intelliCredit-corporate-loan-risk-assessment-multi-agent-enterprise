import re
import logging

logger = logging.getLogger(__name__)

class PIIFilter:
  def __init__(self) -> None:
    # Patterns for common PII (Phone, Email, SSN/ID)
    self.patterns = {
      "EMAIL": r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+',
      "PHONE": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
      "ID_NUMBER": r'\b\d{3}-\d{2}-\d{4}\b'  # Example SSN format
    }

  def filter_pii(self, text):

    if not text:
      return text
    
    scrubbed_text = text

    for pattern in self.patterns:
      scrubbed_text = re.sub(pattern, "REDACTED", scrubbed_text)
    
    if scrubbed_text != text:
      logger.info("PII Filter: Sensitive information redacted from prompt.")

    return scrubbed_text
  

if __name__ == "__main__":
  # Configure basic logging to see the output during the test
  logging.basicConfig(level=logging.INFO)

  filter_tool = PIIFilter()
  sample_text = "Contact Arun at arun.k@example.com or 123-456-7890."
  
  print("\n--- PII Filter Test ---")
  print(f"Original: {sample_text}")
  print(f"Scrubbed: {filter_tool.filter_pii(sample_text)}")