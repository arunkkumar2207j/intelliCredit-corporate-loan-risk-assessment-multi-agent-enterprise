from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Dict, List, Optional

class FinancialData(BaseModel):
    """
    The core financial metrics.
    """
    revenue: float = Field(..., description="Annual Gross Revenue")
    ebit: float = Field(..., description="Earnings Before Interest and Taxes")
    debt: float = Field(..., ge=0, description="Total outstanding debt")
    equity: float = Field(..., description="Total shareholder equity")
    current_assets: float = Field(..., ge=0)
    current_liabilities: float = Field(..., ge=0)
    interest_expenses: float = Field(0.0, ge=0)

    @field_validator('revenue')
    @classmethod
    def revenue_must_not_be_zero(cls, v: float):
        """Prevents division by zero errors in ratio agents."""
        if v == 0:
            raise ValueError("Revenue cannot be zero for financial ratio calculations.")
        return v
    
    @field_validator('equity')
    @classmethod
    def equity_must_not_be_zero(cls, v: float):
        """Prevents division by zero errors in ratio agents."""
        if v == 0:
            raise ValueError("Equity cannot be zero for financial ratio calculations.")
        return v
    
    @model_validator(mode='after')
    def validate_margin_sanity(self) -> 'FinancialData':
        """Logic check: EBIT cannot be higher than Revenue (mathematically impossible)."""
        if self.ebit > self.revenue:
            raise ValueError(f"Data Integrity Error: EBIT ({self.ebit}) exceeds Revenue ({self.revenue}).")
        return self

class FinancialRatios(BaseModel):
  debt_to_equity: float
  interest_coverage: float
  current_ratio: float


class LoanRequest(FinancialData):
    """
    Data contract for incoming loan applications.
    This ensures all required financial fields are present and valid.
    """
    borrower_name: str = Field(..., min_length=1, description="Legal name of the entity")
    loan_amount: float = Field(..., gt=0, description="Total requested loan amount")
    
    class Config:
        json_schema_extra = {
            "example": {
                "borrower_name": "Acme Corp",
                "loan_amount": 500000.0,
                "revenue": 200000.0,
                "ebit": 450000.0,
                "debt": 100000.0,
                "equity": 900000.0,
                "current_assets": 300000.0,
                "current_liabilities": 150000.0,
                "interest_expenses": 20000.0
            }
        }

class LoanResponse(BaseModel):
    """
    The structured output sent back to the client.
    Maps internal LoanState data to a clean API format.
    """
    thread_id: str = Field(..., description="Unique session ID for tracking/audit")
    decision: str = Field(..., description="Final outcome: APPROVED, REJECTED, or MANUAL_REVIEW")
    decision_reason: str = Field(..., description="A human-readable explanation of the result")
    
    # Analysis Metrics
    risk_score: float = Field(..., description="0-100 score of creditworthiness")
    compliance_summary: str = Field(..., description="Summary from the compliance agent")
    
    # Detailed Data
    ratios: Dict[str, float] = Field(..., description="Calculated financial ratios")
    policy_flag: Dict[str, bool] = Field(..., description="Triggered risk flags")
    
    # Audit trail (Optional)
    messages: Optional[List[str]] = Field(None, description="Step-by-step agent logs")