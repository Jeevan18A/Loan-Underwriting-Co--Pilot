from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class LoanApplication(BaseModel):
    """Schema for loan application data"""
    ACC_NO: Optional[int] = Field(None, description="Account number")
    INVESTMENT_TOTAL: int = Field(..., description="Total investment amount")
    ACCCURRENTBALANCE: int = Field(..., description="Current account balance")
    INF_MARITAL_STATUS: str = Field(..., description="Marital status")
    INF_GENDER: str = Field(..., description="Gender")
    INSTALL_SIZE: float = Field(..., description="Installment size")
    DUE_PAYMENT: int = Field(..., description="Due payment amount")
    COMPENSATION_CHARGED: str = Field(..., description="Compensation charged status")
    CLIENT_TYPE: str = Field(..., description="Client type")
    REPAY_MODE: str = Field(..., description="Repayment mode")

class PredictionRequest(BaseModel):
    """Schema for prediction request"""
    application: LoanApplication
    include_explanation: bool = Field(False, description="Include feature importance explanation")

class FeatureImportance(BaseModel):
    """Schema for feature importance"""
    feature: str
    importance: float
    value: float

class PredictionResponse(BaseModel):
    """Schema for prediction response"""
    prediction: float = Field(..., description="Probability of default (0-1)")
    risk_level: str = Field(..., description="Risk level classification")
    recommendation: str = Field(..., description="Loan recommendation")
    explanation: Optional[List[FeatureImportance]] = Field(None, description="Feature importance explanation")
    timestamp: datetime = Field(default_factory=datetime.now, description="Prediction timestamp")

class RiskScorecard(BaseModel):
    """Schema for risk scorecard"""
    total_score: int
    max_score: int
    risk_grade: str
    breakdown: Dict[str, int]
    recommendation: str

class CreditMemoResponse(BaseModel):
    """Schema for credit memo response"""
    application_id: Optional[str]
    prediction: float
    risk_level: str
    recommendation: str
    credit_memo: str
    risk_scorecard: RiskScorecard
    explanation: Optional[List[FeatureImportance]]
    timestamp: datetime = Field(default_factory=datetime.now)

class DocumentUploadResponse(BaseModel):
    """Schema for document upload response"""
    document_id: str
    filename: str
    file_type: str
    size: int
    upload_status: str
    extracted_data: Optional[Dict[str, Any]] = None
    processing_status: str

class HealthResponse(BaseModel):
    """Schema for health check response"""
    status: str
    timestamp: datetime = Field(default_factory=datetime.now)
    version: str = "1.0.0"
    model_status: str

class ErrorResponse(BaseModel):
    """Schema for error responses"""
    error: str
    message: str
    timestamp: datetime = Field(default_factory=datetime.now)

class BatchPredictionRequest(BaseModel):
    """Schema for batch prediction request"""
    applications: List[LoanApplication]
    include_explanation: bool = Field(False, description="Include feature importance explanation")

class BatchPredictionResponse(BaseModel):
    """Schema for batch prediction response"""
    predictions: List[PredictionResponse]
    total_applications: int
    processing_time: float
    timestamp: datetime = Field(default_factory=datetime.now)