import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from api.v1.loan_endpoints import router as loan_router
from config.settings import Settings
import logging
from services.loan_service import LoanService
from fastapi.middleware.cors import CORSMiddleware

settings = Settings()

# 1. Setup Structured Logging
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# 2. Initialize FastAPI
app = FastAPI(
    title=settings.app_name,
    description="Multi-agent financial underwriting system using LangGraph.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, change this to your Vercel URL
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Global Exception Handler
# Captures agent failures or logic errors and returns clean JSON
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Critical System Error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "The underwriting engine encountered an unexpected error.",
            "detail": str(exc) if settings.log_level == "DEBUG" else "Check server logs."
        }
    )

# 4. Include Routers
# This links your 'loan_endpoints.py' to the main app
app.include_router(loan_router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "IntelliCredit API Running"}

@app.post("/assess-loan")
async def assess_loan(data: dict):
    result = await LoanService.run_analysis(data)
    return result

# 5. Health Check
@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "online",
        "app": settings.app_name,
        "thresholds": {
            "approval": settings.approval_threshold,
            "manual": settings.manual_review_threshold
        }
    }

# 6. Run Server
if __name__ == "__main__":
    logger.info(f"Starting {settings.app_name} on port 8000...")
    uvicorn.run("api.main:app", host="127.0.0.1", port=8000, reload=True)