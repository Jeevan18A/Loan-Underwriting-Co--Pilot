from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import router

app = FastAPI(
    title="Loan Underwriting Copilot API",
    description="AI-powered loan underwriting and risk assessment system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router, prefix="/api/v1", tags=["predictions"])

@app.get("/")
def home():
    return {
        "message": "Loan Underwriting Copilot API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }

@app.get("/api/v1")
def api_info():
    return {
        "name": "Loan Underwriting Copilot API",
        "version": "1.0.0",
        "description": "AI-powered loan underwriting and risk assessment system",
        "endpoints": {
            "health": "/api/v1/health",
            "predict": "/api/v1/predict",
            "credit-memo": "/api/v1/credit-memo",
            "batch-predict": "/api/v1/batch-predict",
            "upload-document": "/api/v1/upload-document",
            "models-info": "/api/v1/models/info"
        }
    }