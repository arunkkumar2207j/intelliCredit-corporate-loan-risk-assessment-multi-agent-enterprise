import logging
from typing import Dict, Any
from core.llm_provider import llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

logger = logging.getLogger(__name__)

def llm_judge_agent(state: Dict[str, Any]) -> Dict[str, Any]:
  """
  LLM-as-a-Judge: Validates the consistency between the Risk Score,
  Compliance Flags, and the final proposed Decision.
  """
  logger.info("LLM Judge: Auditing the agentic reasoning path.")

  # 1. Gather all evidence from the State
  audit_context = {
    "ratios": state.get("ratios"),
    "risk_score": state.get("risk_score"),
    "compliance_summary": state.get("compliance_summary"),
    "policy_flags": state.get("policy_flags"),
    "proposed_decision": state.get("proposed_decision"),
  }

  # 2. Define the Judicial Prompt
  parser = JsonOutputParser
  prompt = ChatPromptTemplate.from_template(
    """
    You are an Independent Audit AI for a major bank. Your role is a judge if the
    Underwriting Agents have made a logical decision.

    EVIDENCE TO REVIEW:
    {audit_context}

    JUDGEMENT CRITERIA:
    1. If Risk Score is < 40, Decision MUST be 'REJECTED' or 'MANUAL_REVIEW'.
    2. If Policy flags exist, Decision MUST NOT be 'APPROVED' without escalation.
    3. The explanation must match the date (e.g. don't cite high debt if debt is low).

    Returna JSON object:
     - verdit: 'PASSEDS' | 'FAILED'
     - critique" 'Detaildexplaination of the decision.'
     - final_override_decision: (Optional) A corrected decision if the agents failed logic
    """
  )

  try:
    chain = prompt | llm | parser
    judgement = chain.invoke({'audit_context':audit_context})

    logger.info(f"LLM Judge Verdict: {judgement['verdict']}")

    # 3. Apply the Audit Result to the State
    # If the judge fails the logic, we force a Manual Review
    final_decision = state.get("decision")
    if judgement['verdit'] == 'FAILED':
      final_decision = 'MANUAL_REVIEW_REQUIRED'

    return {
      "decision": final_decision,
      "judge_critique":judgement['critique'],
      "messages": [f'LLM judge: {judgement["verdict"]} - {judgement["critique"]}']
    }

  except Exception as e:
    logger.error(f"Judge Agent Error: {e}")
    return {"messages": ["Judge Agent failed to verify logic. Defaulting to safe state."]}
