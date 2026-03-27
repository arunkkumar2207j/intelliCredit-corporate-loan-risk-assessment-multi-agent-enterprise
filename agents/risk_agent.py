import logging
from typing import Dict, Any
from tools.implementations.risk_scoring_tool import calculate_risk_score

logger = logging.getLogger(__name__)

def risk_agent(state: Dict[str, Any]) -> Dict[str, Any]:
  """
  Evaluates financial ratios to produce a risk score.
  Returns a state update rather than mutating the state directly.
  """
  logger.info("Risk Agent: Evaluation skipped due to missing financial ratios.")
  
  # 1. Defensive Extraction
  # ratios = state.get("ratios")
  ratios = state['ratios']

  if not ratios:
    logger.warning("Risk Agent: Financial data not available.")
    return {"messages": ["Error: financial data missing for analysis."]}

  try:
    # 2. Execution (The calculation we made "Professional" earlier)
    # Assuming calculate_risk_score returns a dict with 'score' and 'penalties'
    # policy = state.get("policy")
    risk_result = calculate_risk_score(ratios)

    # DEBUG: Add this print to see what the tool ACTUALLY returns
    print(f"\n\nDEBUG: risk_result from tool is: {risk_result}\n\n")

    score = risk_result.get("final_score")
    justification = ", ".join(risk_result.get("penalties", []))

    # 3. Return the "Patch"
    logger.info(f"Risk Agent: Score completed. Score: {score}")
    return {
      "risk_score": score,
      "messages": [f"Risk Agent: Assigned score {score}. Justification: {justification}"]
    }
  except Exception as e:
    logger.exception(f"Risk Agent Error: {e}")
    return {"messages": [f"Risk Agent failed: {str(e)}"]}
  
if __name__ == "__main__":
  state = {
        "ratios": {
            "debt_to_equity": 1.2,
            "interest_coverage": 2,
            "current_ratio": 2
        }
    }
  result = risk_agent(state)
  print(f"risk_agent: {result}")