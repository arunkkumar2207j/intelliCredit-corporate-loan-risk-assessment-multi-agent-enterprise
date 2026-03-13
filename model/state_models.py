from typing import TypedDict, Dict, Any, Annotated
import operator

class LoanState(TypedDict):
  # --- Input Data (Static) ---
  borrower_name: str
  loan_amount: float
  financial_data: Dict[str, Any]
  
  # --- Agent Outputs (Dynamic) ---
  ratios: Dict[str, float]
  risk_score: float
  policy_flag: Dict[str, bool]
  compliance_summary: str
  stressed_financials: Dict[str, Any]

  # --- The "Decision" Block ---
  decision: str
  decision_reason: str

  # --- The Audit Trail ---
  messages: Annotated[list[str], operator.add]