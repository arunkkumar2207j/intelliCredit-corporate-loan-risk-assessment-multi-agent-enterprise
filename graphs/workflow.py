import logging
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from model.state_models import LoanState
from agents.financial_analysis_agent import financial_analysis_agent
from agents.risk_agent import risk_agent
from agents.compliance_agent import compliance_agent
from agents.stress_test_agent import stress_testing_agent
from agents.decision_agent import decision_agent
from agents.judge_agent import llm_judge_agent

# Financial Analysis → Stress Testing → Risk Scoring → Compliance Check (RAG) → Decision/Manual Review.

# 1. Setup Structured Logging
logger = logging.getLogger(__name__)

def route_after_compliance(state: LoanState):
    """
    Determines if the loan should go to the Decision Agent 
    or be escalated for Manual Review.
    """
    flags = state.get("policy_flags", {})
    
    # If there are ANY high-risk flags, bypass the standard decision
    # and route to a human/manual review node.
    if any(flags.values()):
        return "manual_escalation"
    
    return "standard_decision"

def create_loan_workflow():
  """"
  Construct and compile the Multi-Agent Credit Assessment Workflow.
  Incorporate persistence ans state management
  """
  # 2. Initialize Builder with Schema
  workflow = StateGraph(LoanState)

  # 3. Register Nodes
  workflow.add_node("financial_analysis", financial_analysis_agent)
  workflow.add_node("risk_scoring", risk_agent)
  workflow.add_node("compliance_check", compliance_agent)
  workflow.add_node("stress_testing", stress_testing_agent)
  workflow.add_node("decision_generation", decision_agent)
  workflow.add_node("llm_judge", llm_judge_agent)

  # New Node for Human Intervention
  # workflow.add_node("manual_review", lambda state: {"messages": ["Escalated to human underwriter."]})
  workflow.add_node("manual_review", lambda state: {
    "decision": "MANUAL_REVIEW_REQUIRED",
    "messages": ["System flagged high-risk violations. Routing to senior underwriter."]
  })

  # 4. Define Execution Pipeline
  # Entry Point -> Sequential Logic
  workflow.set_entry_point("financial_analysis")

  workflow.add_edge("financial_analysis", "stress_testing")
  workflow.add_edge("stress_testing", "risk_scoring")
  workflow.add_edge("risk_scoring", "compliance_check")
  # workflow.add_edge("compliance_check", "decision_generation")

  # THE CONDITIONAL EDGE
  # After compliance_check, we call our router to decide the next step
  workflow.add_conditional_edges(
     "compliance_check", 
      route_after_compliance, 
      {
         "manual_escalation": "manual_review",
         "standard_decision": "decision_generation"
      }
  )
  
  # 5. The Final Exit
  workflow.add_edge("decision_generation", END)
  workflow.add_edge("manual_review", END)
#   workflow.add_edge("manual_review", "llm_judge")

  # The Judge is now the final exit to END
#   workflow.add_edge("llm_judge", END)

  # 6. Add Persistence (Crucial for Production)
  # This allows you to pause the graph, store it in a DB, and resume later.
  checkpointer = MemorySaver()

  logger.info("Loan Workflow Compiled.")

  return workflow.compile(checkpointer=checkpointer)

# Compile the singleton instance
loan_graph = create_loan_workflow()


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "test_thread"}}
    # Mock Initial Input
    initial_state = {
        "financial_data": {
            "revenue": 1000000, "ebit": 200000, "debt": 350000, 
            "equity": 100000, "current_assets": 150000, "current_liabilities": 100000
        }
    }
    
    # Run the graph
    print("🚀 Starting IntelliCredit Pipeline...")
    final_output = loan_graph.invoke(initial_state, config=config)
    
    print("\n--- FINAL GRAPH RESULTS ---")
    print(f"Decision: {final_output.get('decision', 'N/A')}")
    print(f"Messages: {final_output.get('messages', [])[-1]}")