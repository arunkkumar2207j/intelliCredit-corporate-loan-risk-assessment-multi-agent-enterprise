import logging
from typing import Dict, Any
from tools.implementations.compliance_tool import check_policy_complaince, PolicyThresholds

from services.rag.engine import RAGEngine
from core.llm_provider import llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

logger = logging.getLogger(__name__)

def compliance_agent(state:Dict[str, Any]) -> Dict[str, Any]:
  """
  Evaluates financial ratios against corporate lending policies.
  Provides detailed violation reports instead of simple boolean flags.
  """
  logger.info("Complaint Agent: Starting policy check.")

  # 1. Defensive Extraction
  ratios = state.get("ratios")
  # policy = PolicyThresholds()
  if not ratios:
    logger.error(f"Compliance Agent: Financial data not available.")
    return {"messages": [f"Compliance Agent Error: financial data missing for analysis."]}
  
  try:
    # 2. RETRIEVE: Fetch specific policy context from FAISS
    # We query for the specific ratios we are looking at
    query = "What are the requirements for Debt-to-Equity, Current Ratio, and EBIT margins?"
    policy_context = RAGEngine.get_context(query)

    # 3. REASON: Use Groq to compare ratios vs. policy
    parser = JsonOutputParser()
    prompt = ChatPromptTemplate.from_template(
      """
      You are a Senior Compliance Officer at a financial institution.
      You are evaluating a loan application based on the following ratios:

      POLICY CONTEXT:
      {context}

      APPLICANT RATIOS:
      {ratios}

      Return a JSON object with exactly these keys:
      - is_compliant: boolean
      - status: "Approved" | "Flagged" | "Rejected"
      - violations: list of string
      - explanation: a concise summary citing the policy
      """
    )

    chain = prompt | llm | parser

    # 4. EXECUTE
    report = chain.invoke({
       "context": policy_context,
       "ratios": ratios,
       "format_instructions": parser.get_format_instructions()
    })

    logger.info(f"Compliance Agent: Analysis complete. Status: {report['status']}")

    # 5. Return State Patch
    return {
       "is_compliant": report['is_compliant'],
       "compliance_summary": report['explanation'],
       "policy_flags": report['violations'],
       "messages": [f"Compliance Agent: {report['status']} - {report['explanation']}"]
    }

    #########################################################
    # Static data using 'check_policy_complaince'
      # # 2. Execution
      # # We assume our 'Professional' tool returns an object with 'flags' and 'violations'
      # compliance_report = check_policy_complaince(ratios, policy)

      # is_compliant = compliance_report.is_complaint
      # violations = compliance_report.violations
      # flags = compliance_report.flags

      # # 3. Create a summary for the Audit Trail
      # summary = "Policy Cleared" if is_compliant else f"Violations: {', '.join(violations)}"
      # status_text = "Compliant" if is_compliant else "Flagged"
      # logger.info(f"Compliance Agent: Verification Completed. Status: {status_text}")

      # # 4. Return the Delta (State Patch)
      # return {
      #   "is_compliant": is_compliant,
      #   "policy_flags": flags,
      #   "compliance_summary": summary,
      #   "messages": [f"Compliance Agent: {summary}"]
      # }
  #########################################################
  
  except Exception as e:
    logger.exception(f"Compliance Agent Error: {e}")
    return {"messages": f"Complaince Agent failed: A technical issue occurred during policy check."}
  

if __name__ == "__main__":
    # SCENARIO 1: Negative Revenue
    bad_data_1 = {
        "revenue": -100.0, 
        "ebit": 50.0, 
        "debt": 0, "equity": 100, 
        "current_assets": 50, "current_liabilities": 10
    }

    # SCENARIO 2: Impossible EBIT (Higher than Revenue)
    bad_data_2 = {
        "revenue": 1000.0, 
        "ebit": 5000.0, # Impossible!
        "debt": 0, "equity": 100, 
        "current_assets": 50, "current_liabilities": 10
    }

    for i, data in enumerate([bad_data_1, bad_data_2], 1):
        print(f"\n--- Integrity Test {i} ---")
        try:
            # This is where Pydantic blocks the bad data
            valid_data = FinancialData(**data)
        except ValueError as e:
            print(f"❌ Blocked by Firewall: {e}")