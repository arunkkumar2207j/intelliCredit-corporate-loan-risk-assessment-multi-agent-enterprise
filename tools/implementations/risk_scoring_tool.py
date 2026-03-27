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

  # Convert FinancialRatios object → dict
  ratios_dict = ratios_dict = vars(ratios) if not isinstance(ratios, dict) else ratios

  for metric, rules in RISK_POLICY.items():
    # value = ratios.get(metric)
    print(f"\n\nDEBUG: Accessing metric '{metric}' from ratios_dict: {ratios_dict}\n\n")
    print(f"\n\nDEBUG: Available keys in ratios_dict: {list(ratios_dict.keys())}\n\n")
    value = ratios_dict.get(metric)
    # value = getattr(ratios_dict, metric, None)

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
  