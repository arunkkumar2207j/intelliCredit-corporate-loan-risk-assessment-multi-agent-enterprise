from fastapi import APIRouter, HTTPException
from services.loan_service import LoanService
from model.schemas import LoanResponse, LoanRequest

router = APIRouter(prefix="/loans", tags=["Underwriting"])

@router.get("/health")
async def health_check():
  return {"status": "OK"}

@router.post("/evaluate", response_model=LoanResponse)
async def evaluate_loan(request: LoanRequest):
  """
  Public Endpoint: Accepts financial data and returns a credit decision.
  """
  try:
    # Convert Pydantic model to Dict and pass to the Service
    result = await LoanService.run_analysis(request.model_dump())
    return result
  except RuntimeError as e:
    # Professional: Map internal logic errors to 500 status codes
    raise HTTPException(status_code=500, detail=str(e))