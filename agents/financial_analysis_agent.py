import os
import sys

from model.schemas import FinancialData
# Adds the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
from typing import Dict, Any
from tools.implementations.financial_ratio_tool import compute_financial_ratios

# Setup professional logging
logger = logging.getLogger(__name__)

def financial_analysis_agent(state: Dict[str, Any]) -> Dict[str, Any]:
  """
  Analyzes financial data to produce risk ratios.
  Standard Enterprise Node Pattern: Input -> Validate -> Compute -> Return Patch.
  """
  logger.info("Financial Analysis Agent: Starting ratio computation.")
  print(f"\n\nFinancial Analysis Agent DEBUG:  {state}\n\n")

  # 1. Defensive Extraction
  financials_data = state.get("financial_data", {})
  if not financials_data:
    logger.error("Financial Analysis Agent: Financial data not available.")
    return {"messages": ["Error: financial data missing for analysis."]}
  
  try:
    # print(f"\n\nFinancial Analysis Agent: Received financial data: {financials_data}\n\n")
    # Convert dict to Pydantic Model so data.debt works
    financials_model = FinancialData(**financials_data['financial_data'])

    # print(f"\n\nFinancial Analysis Agent: Converted to Pydantic model: {financials_model}\n\n")

    # 2. Execution
    ratios = compute_financial_ratios(financials_model)

    # 3. The "State Patch" 
    # In LangGraph/Enterprise systems, return ONLY what changed.
    logger.info("Financial Analysis Agent: Successfully computed ratios")


    return {
      "ratios": ratios,
      "messages": ["Financial Analysis Agent: Computed debt-to-equity and liquidity ratios."]
    }
  except Exception as e:
    logger.exception("Financial Analysis Agent: Internal error: {e}")
    return {"messages": [f"Financial Analysis Agent failed: {str(e)}"]}
  

if __name__ == "__main__":
  state = {
        "financial_data": {
            "revenue": 1200000.0,
            "ebit": 300000.0,
            "debt": 40000.0,
            "equity": 800000.0,
            "current_assets": 15000.0,
            "current_liabilities": 1000000.0,
            "interest_expenses": 20000.0  # Optional, depending on your tool
        }
    }
  result = financial_analysis_agent(state)
  print(f"financial_analysis_agent: {result}")
