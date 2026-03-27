from pydantic import BaseModel, Field
from model.schemas import FinancialData, FinancialRatios
import logging

logger = logging.getLogger(__name__)

# class FinancialData(BaseModel):
#   revenue:float = Field(..., gt=0)
#   debt:float = Field(default=0)
#   equity:float = Field(..., gt=0)
#   ebit:float
#   interest_expenses:float = Field(..., gt=0)
#   current_assets:float = Field(..., gt=0)
#   current_liabilities:float = Field(..., gt=0)

# class FinancialRatios(BaseModel):
#   debt_to_equity: float
#   interest_coverage: float
#   current_ratio: float

def compute_financial_ratios(data:FinancialData) -> FinancialRatios:
  """
  Calculates key risk metrics. 
  Validation is handled by the FinancialData model.
  """
  print(f"\n\ncompute_financial_ratios: {data}\n\n")
  print(f"\n\ncompute_financial_ratios: {data.current_liabilities}\n\n")

  try:
    # Defensive checks for denominators
    liabilities = data.current_liabilities if data.current_liabilities > 0 else 1.0
    equity = data.equity if data.equity != 0 else 1.0
    interest = data.interest_expenses if data.interest_expenses > 0 else 1.0

    interest_coverage = (data.ebit / interest) if interest > 0 else 99.0

    _financialData = FinancialRatios(
      debt_to_equity= data.debt / equity,
      interest_coverage= interest_coverage,
      current_ratio = data.current_assets / liabilities
    )

    logger.info(f"Financial_ratio_tool: Computed Ratios: {_financialData}")
    print(f"\n\nFinancial_ratio_tool: Computed Ratios PRINT: {_financialData}\n\n") 


    return FinancialRatios(
      debt_to_equity= data.debt / equity,
      interest_coverage= interest_coverage,
      current_ratio = data.current_assets / liabilities
    )

    # return {
    #   "debt_to_equity": data.debt / equity,
    #   "interest_coverage": interest_coverage,
    #   "current_ratio": data.current_assets / liabilities
    # }

    # debt = data.debt
    # equity = data.equity
    # ebit = data.ebit
    # interest_expenses = data.interest_expenses
    # current_assets = data.current_assets
    # current_liabilities = data.current_liabilities

    # return FinancialRatios(
    #   debt_to_equity= debt / equity,
    #   interest_coverage = ebit / interest_expenses,
    #   current_ratio= current_assets / current_liabilities
    # )
  except ZeroDivisionError:
    # Handle the edge case where a liability might be zero
    # In finance, this usually implies a "Perfect" ratio or an error
    raise ValueError("Cannot compute ratios: Zero value detected in denominator.")