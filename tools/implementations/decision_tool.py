from typing import Dict, Tuple, Any

def evaluate_loan_policy(risk_score: float, policy_flags: Dict[str, bool]) -> Dict[str, Any]:
  """
  Business Logic: Executes the formal credit policy.
  This is kept separate so it can be unit-tested without an LLM.
  """
  violations = [flag for flag, triggered in policy_flags.items() if triggered]

  if violations:
    return {"decision":"REJECTED", "decision_reason": f"Policy Violations: {', '.join(violations)}"}
  if risk_score >= 70:
    return {"decision":"APPROVED", "decision_reason": f"High confidence score: {risk_score}"}
  if risk_score >= 50:
    return {"decision":"MANUAL_REVIEW", "decision_reason": f"Borderline score: {risk_score}"}
  
  return {"decision":"REJECTED", "decision_reason": f"Low Score: {risk_score}"}