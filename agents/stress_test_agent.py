import logging

from typing import Dict, Any
from tools.implementations.stress_test_tool import run_stress_test

logger = logging.getLogger(__name__)
def stress_testing_agent(state: Dict[str, Any]) -> Dict[str, Any]:
  """
  Agent Node: Applies economic stress scenarios to raw financial data.
  """
  logger.info(f"Stress Agent: Starting scenario analysis.")
  print(f"Stress Agent DEBUG: policy_flags: {state}")

  # 1. Defensive Extraction
  financial_data = state.get("financial_data")

  if not financial_data:
    logger.error(f"Stress Agent: Financial data not available.")
    return {"messages": ["Error: financial data missing for analysis."]}
  
  # 2. Define which scenarios to run (could also come from state/config)
  scenarios_to_run = ["moderate_recession", "severe_crisis"]
  stress_results = {}
  logs = []

  try:
    for scenario in scenarios_to_run:
      # Call the Professional Tool for each scenario
      result = run_stress_test(financials=financial_data, scenario_key=scenario)
      stress_results[scenario] = result
      logs.append(f"Applied {result['scenario_name']}: {result['impact_summary']}")
    
    logger.info(f"\n\nStress Agent: Successfully completed {len(scenarios_to_run)} scenarios.\n\n")

    # 3. Return the Patch
    # We store this in a separate key so the 'Base Case' isn't lost
    return {
      "stressed_financials": stress_results,
      "messages": [f"Stress Agent: {log}" for log in logs]
    }
  except Exception as e:
    logger.exception(f"Stress Agent: Internal Error: {e}")
    return {"messages": [f"Stress Agent Error: {str(e)}"]}
  
if __name__ == "__main__":
  # 1. Setup structured logging to see your "Stress Agent: Starting..." logs
  logging.basicConfig(level=logging.INFO)

  # 2. Mock the state that is passed through the LangGraph
  # In a real run, this would contain data from the Financial Analysis Agent
  test_state = {
      "financial_data": {
          "revenue": 5000000.0,
          "ebit": 1200000.0,
          "debt": 800000.0,
          "equity": 2500000.0,
          "current_assets": 1500000.0,
          "current_liabilities": 900000.0
      }
  }

  # 3. Execute the agent
  print("\n🚀 Executing Stress Testing Agent...")
  result = stress_testing_agent(test_state)

  # 4. Professional Output Formatting
  print("\n" + "="*60)
  print("                INT ELLICREDIT STRESS REPORT")
  print("="*60)

  stressed_data = result.get("stressed_financials")

  for scenario_key, data in stressed_data.items():
    print(f"Scenario: {scenario_key}")
    print(f"  Revenue: {data['stressed_revenue']}")
    print(f"  EBIT:    {data['stressed_ebit']}")
    print(f"  Impact:  {data['impact_summary']}")
    print("\n")

  print("\n" + "-"*60)
  print("AGENT LOGS / MESSAGES:")
  for msg in result.get("messages", []):
      print(f"  • {msg}")
  print("="*60)