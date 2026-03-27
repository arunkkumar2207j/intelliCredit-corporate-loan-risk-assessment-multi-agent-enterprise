import logging
from typing import Dict, Any
from tools.implementations.compliance_tool import check_policy_complaince, PolicyThresholds

from services.rag.engine import RAGEngine
from core.llm_provider import llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from tools.guardrails.hallucination_check import HallucinationGuard
from tools.guardrails.pii_filter import PIIFilter

pii = PIIFilter()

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
    raw_context = RAGEngine.get_context(query)

    # Ensure no sensitive info is in the retrieved context before sending to LLM
    policy_context = pii.filter_pii(raw_context)

    # GUARDRAIL 2: Context Integrity
    if "No policy index found" in policy_context or not policy_context.strip():
       logger.warning("Guardrail Agent: No policy index found. Using default fallback policy.")
       policy_context = "Standard Policy: Max Debt-to-Equity 3.0, Min Current Ratio 1.2."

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

    # Convert FinancialRatios object to dict
    ratios_dict = vars(ratios) if not isinstance(ratios, dict) else ratios
    
    # Add this before chain.invoke
    print("DEBUG ratios_dict:", ratios_dict)
    print(f"\n\n")
    print("DEBUG ratios_dict type:", type(ratios_dict))
    print(f"\n\n")
    print("DEBUG policy_context:", policy_context[:100])
    print(f"\n\n")

    chain = prompt | llm | parser

    # 4. EXECUTE
    report = chain.invoke({
       "context": policy_context,
       "ratios": ratios_dict,
      #  "format_instructions": parser.get_format_instructions()
    })

    logger.info(f"Compliance Agent: Analysis complete. Status: {report['status']}")

    # GUARDRAIL: Hallucination Check
    # Verify the LLM explanation actually aligns with the retrieved policy
    is_grounded = HallucinationGuard.verify_grounding(report['explanation'], policy_context)

    if not is_grounded:
      logger.warning("Hallucination Guard: Output failed grounding check.")
      report['explanation'] = "Verify again internal corporate lending policies."

    # # GUARDRAIL 3: Hallucination/Output Validation
    # # Ensure the LLM didn't just 'say yes' without checking the policy
    # if report['is_compliant'] is True and not report['explanation']():
    #    report['explanation'] = "Verify again internal corporate lending policies."

    # 5. Return State Patch
    return {
       "is_compliant": report['is_compliant'],
       "compliance_summary": report['explanation'],
       "policy_flags": report['violations'],
       "messages": [f"Compliance Agent: {report['status']} - {report['explanation']}"]
    }

  
  except Exception as e:
    logger.exception(f"Compliance Agent Error: {e}")
    return {"messages": [f"Complaince Agent failed: A technical issue occurred during policy check."]}
  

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