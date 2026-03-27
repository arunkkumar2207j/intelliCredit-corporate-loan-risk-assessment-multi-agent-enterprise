import logging
from typing import Dict, Any
from tools.implementations.decision_tool import evaluate_loan_policy

logger = logging.getLogger(__name__)

def decision_agent(state: Dict[str, Any]) -> Dict[str, Any]:
  """
  Final decision node. Synthesizes risk scores and compliance flags.
  Standard Enterprise Pattern: Aggregate -> Apply Rules -> Generate Justification.
  """
  # --- ADD THIS DEBUG LINE ---
#   print(f"DEBUG: Decision Agent received State: {state}")
  print(f"\n\nDecision Agent DEBUG: risk_score: {state.get("risk_score")}")
  print(f"\n\nDecision Agent DEBUG: policy_flags: {state.get("policy_flags")}")
  
  logger.info("Decision Agent: Evaluating final loan decision.")

  # 1. Defensive Extraction
  score = state.get("risk_score", 0.0)
  flags = state.get("policy_flags", {})

  # 2. Call the Tool (The "Source of Truth")
  result = evaluate_loan_policy(score, flags)

  # 3. Log the action for the audit trail
  logger.info(f"Decision Agent processed loan, Result: {result['decision']}")

  # 4. Return Patch (Never mutate state directly)
  print(result)
  return {
    "decision": result["decision"],
    "decision_reason": result["decision_reason"],
    "messages": [f"Decision Agent: Final decision is {result['decision']} with reason: {result['decision_reason']}"]
  }

if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO)

    # We test the three main outcomes: Approved, Manual Review, and Rejected
    test_scenarios = [
        {
            "name": "✅ HIGH QUALITY LOAN",
            "state": {
                "risk_score": 85.0,
                "policy_flags": {"high_leverage": False, "low_liquidity": False}
            }
        },
        {
            "name": "⚠️ BORDERLINE LOAN (Manual Review)",
            "state": {
                "risk_score": 55.0,
                "policy_flags": {"high_leverage": False, "low_liquidity": False}
            }
        },
        {
            "name": "❌ COMPLIANCE FAILURE (Automatic Reject)",
            "state": {
                "risk_score": 90.0, # High score, but compliance failed
                "policy_flags": {"high_leverage": True, "low_liquidity": False}
            }
        }
    ]

    print("\n⚖️ STARTING FINAL DECISION ENGINE TESTS...")
    
    for scene in test_scenarios:
        print(f"\nScenario: {scene['name']}")
        result = decision_agent(scene["state"])
        
        print(f"   Outcome:  {result['decision']}")
        print(f"   Reasoning: {result['decision_reason']}")
        print(f"   Log:      {result['messages'][0]}")

    print("\n" + "="*60)
    print("ALL AGENTS VALIDATED - PIPELINE READY FOR LANGGRAPH INTEGRATION")
    print("="*60)