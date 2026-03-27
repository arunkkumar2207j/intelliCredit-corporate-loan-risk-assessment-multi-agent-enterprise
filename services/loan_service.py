import uuid
import logging
from typing import Dict, Any, Optional
from graphs.workflow import loan_graph

logger = logging.getLogger(__name__)

class LoanService:
  """
  Business Logic layer: Orchestrate the execution of the loan workflow.
  This can be called by FastAPI, a CLI, or a Background Worker.
  """

  @staticmethod
  async def run_analysis(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute the full multi-agent workflow for a single loan request.
    """
    # 1. Generate unique session ID for LangGraph persistence
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    # 2. Map the incoming JSON to the graph's expected initial state
      # Your workflow expects 'financial_data'
    initial_state = {
      "financial_data": data,
      "messages": ["System: Initialzing multi-agent risk assessment."]
    }

    try:
      logger.info(f"Loan Service: Starting analysis for the thread: {thread_id}")
      # 3. Execute the Graph (Async)
      final_state = await loan_graph.ainvoke(initial_state, config)
      # 4. Return a structured result
      return {
        "thread_id": thread_id,
        "decision": final_state.get("decision", "ERROR"),
        "risk_score": final_state.get("risk_score", 0),
        "decision_reason": final_state.get("decision_reason", "ERROR"),
        "compliance": final_state.get("compliance_summary"),
        "policy_flags": final_state.get("policy_flags", []),
        "audit_trail": final_state.get("messages", [])
      }
    except Exception as e:
      logger.exception("Loan analysis failed")
      return {
          "thread_id": thread_id,
          "error": str(e)
      }