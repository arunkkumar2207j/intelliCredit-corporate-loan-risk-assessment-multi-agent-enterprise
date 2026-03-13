RISK_POLICY = {
    "debt_to_equity": {"threshold": 3.0, "penalty": 30},
    "interest_coverage": {"threshold": 2.0, "penalty": 30},
    "current_ratio": {"threshold": 1.0, "penalty": 20},
}

from typing import TypedDict, List

class RiskBreakDown(TypedDict):
  final_score: float
  penalties: List[str]

def calculate_risk_score(ratios: dict) -> RiskBreakDown:
  score = 100.0
  applied_penalties = []

  for metric, rules in RISK_POLICY.items():
    value = ratios.get(metric)

    # Professional check: What if the analyst agent forgot a ratio?
    if value is None:
      applied_penalties.append(f"MISSING DATA: {metric} (Penalties: {rules['penalty']})")
      score -= rules["penalty"]
      continue

    # Logic: Debt-to-equity is bad when HIGH. Interest/Current are bad when LOW.
    is_bad = (value > rules["threshold"]) if metric == "debt_to_equity" else (value < rules["threshold"])

    if is_bad:
      applied_penalties.append(f"CRITICAL: {metric} is {value} (Threshold: {rules['threshold']})")
      score -= rules["penalty"]

  return {
    "final_score": max(score, 0),
    "penalties": applied_penalties
  }
  