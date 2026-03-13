from pydantic import BaseModel
from typing import Dict

class StressScenario(BaseModel):
  name: str
  revenue_multiplier: float
  ebit_multiplier: float
  description: str

SCENARIOS = {
    "moderate_recession": StressScenario(
        name="Moderate Recession",
        revenue_multiplier=0.9,
        ebit_multiplier=0.85,
        description="10% revenue drop, 15% EBIT contraction"
    ),
    "severe_crisis": StressScenario(
        name="Severe Crisis",
        revenue_multiplier=0.7,
        ebit_multiplier=0.5,
        description="30% revenue drop, 50% EBIT contraction"
    )
}

def run_stress_test(financials: Dict[str, float], scenario_key: str = "moderate_recession"):
  """
  Executes a specific stress scenario against financial data.
  """

  # 1. Look up the scenario
  scenario = SCENARIOS.get(scenario_key)
  if not scenario:
    raise ValueError(f"Scenario '{scenario_key}' is not defined in the Risk Policy.")
  
  try:
    results = {
      "scenario_name": scenario.name,
      "stressed_revenue": financials.get("revenue", 0) * scenario.revenue_multiplier,
      "stressed_ebit": financials.get("ebit", 0) * scenario.ebit_multiplier,
      "impact_summary": scenario.description
    }
    return results
  except KeyError as e:
    # Professional logging: Tell the agent exactly what data is missing
    raise ValueError(f"Stress test failed: Financial data is missing required field: {e}")