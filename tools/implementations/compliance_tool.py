from pydantic import BaseModel
from typing import Dict, List, Optional

class PolicyThresholds(BaseModel):
  max_leverage: float = 3.0
  min_current_ratio: float = 1.0
  min_interest_cover: float = 2.0

class ComplianceResult(BaseModel):
  is_complaint: bool
  violations: List[str]
  flags: Dict[str, bool]

def check_policy_complaince(ratios: Dict[str, float], policy: PolicyThresholds) -> ComplianceResult:
  violations = []
  flags={
    "high_leverage": False,
    "low_liquidity": False,
    "weak_interest_cover": False
  }
  # Defensive check: Leverage
  leverage = ratios.get("debt_to_equity")
  if leverage is not None and leverage > policy.max_leverage:
    flags["high_leverage"] = True
    violations.append(f"Leverage ({leverage:.2f}) exceeds max threshold of {policy.max_leverage}")

  # Defensive check: Liquidity
  liquidity = ratios.get("current_ratio")
  if liquidity is not None and liquidity < policy.min_current_ratio:
    flags["low_liquidity"] = True
    violations.append(f"Current Ratio ({liquidity:.2f}) below minimum of {policy.min_current_ratio}")

  # Defensive check: Interest Cover
  cover = ratios.get("interest_coverage")
  if cover is not None and cover < policy.min_interest_cover:
    flags["weak_interest_cover"] = True
    violations.append(f"Interest Cover ({cover:0.2f}) below minimum of {policy.min_interest_cover}")

  return ComplianceResult(
    is_complaint=len(violations) == 0,
    violations= violations,
    flags= flags
  )
