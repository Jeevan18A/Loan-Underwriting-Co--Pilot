from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from typing import List, Optional
import os
import uuid
import time
from datetime import datetime

from src.api.schema import (
    LoanApplication, PredictionRequest, PredictionResponse, FeatureImportance,
    CreditMemoResponse, RiskScorecard, DocumentUploadResponse, HealthResponse,
    BatchPredictionRequest, BatchPredictionResponse, ErrorResponse
)
from src.models.predict import predict, predict_with_explanation
from src.llm.report_generator import generate_report, generate_risk_scorecard

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        # Check if models are loaded
        from src.models.predict import load_models
        models = load_models()
        model_status = "loaded" if models else "not_loaded"
        
        return HealthResponse(
            status="healthy",
            model_status=model_status
        )
    except Exception as e:
        return HealthResponse(
            status="unhealthy",
            model_status="error"
        )

@router.post("/predict", response_model=PredictionResponse)
async def make_prediction(request: PredictionRequest):
    """Make a single loan prediction"""
    try:
        app_data = request.application.dict()
        
        if request.include_explanation:
            result = predict_with_explanation(app_data)
            if result is None:
                raise HTTPException(status_code=500, detail="Model not available")
            
            prediction = result['prediction']
            risk_level = result['risk_level']
            explanation_data = result['explanation']
            
            # Convert to schema format
            explanation = [
                FeatureImportance(
                    feature=exp['feature'],
                    importance=exp['importance'],
                    value=exp['value']
                ) for exp in explanation_data
            ]
        else:
            prediction = predict(app_data)
            if prediction is None:
                raise HTTPException(status_code=500, detail="Model not available")
            
            risk_level = classify_risk(prediction)
            explanation = None
        
        # Use enhanced decision logic that accounts for data imbalance
        recommendation = get_enhanced_recommendation(prediction, app_data)
        risk_level = classify_enhanced_risk(prediction, app_data)
        
        return PredictionResponse(
            prediction=prediction,
            risk_level=risk_level,
            recommendation=recommendation,
            explanation=explanation
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/credit-memo", response_model=CreditMemoResponse)
async def generate_credit_memo(request: PredictionRequest):
    """Generate comprehensive credit memo"""
    try:
        app_data = request.application.dict()
        
        # Get prediction with explanation
        result = predict_with_explanation(app_data)
        if result is None:
            raise HTTPException(status_code=500, detail="Model not available")
        
        prediction = result['prediction']
        risk_level = result['risk_level']
        explanation_data = result['explanation']
        
        # Generate credit memo
        credit_memo = generate_report(prediction, app_data, result)
        
        # Generate risk scorecard
        risk_scorecard_data = generate_risk_scorecard(app_data)
        risk_scorecard = RiskScorecard(**risk_scorecard_data)
        
        # Convert explanation to schema format
        explanation = [
            FeatureImportance(
                feature=exp['feature'],
                importance=exp['importance'],
                value=exp['value']
            ) for exp in explanation_data
        ]
        
        # Use enhanced decision logic that accounts for data imbalance
        recommendation = get_enhanced_recommendation(prediction, app_data)
        risk_level = classify_enhanced_risk(prediction, app_data)
        
        return CreditMemoResponse(
            application_id=str(app_data.get('ACC_NO', 'N/A')),
            prediction=prediction,
            risk_level=risk_level,
            recommendation=recommendation,
            credit_memo=credit_memo,
            risk_scorecard=risk_scorecard,
            explanation=explanation
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch-predict", response_model=BatchPredictionResponse)
async def batch_predict(request: BatchPredictionRequest):
    """Make batch predictions"""
    try:
        start_time = time.time()
        predictions = []
        
        for app in request.applications:
            app_data = app.dict()
            
            if request.include_explanation:
                result = predict_with_explanation(app_data)
                if result is None:
                    continue
                
                prediction = result['prediction']
                risk_level = result['risk_level']
                explanation_data = result['explanation']
                
                explanation = [
                    FeatureImportance(
                        feature=exp['feature'],
                        importance=exp['importance'],
                        value=exp['value']
                    ) for exp in explanation_data
                ]
            else:
                prediction = predict(app_data)
                if prediction is None:
                    continue
                
                risk_level = classify_risk(prediction)
                explanation = None
            
            recommendation = get_recommendation(prediction)
            
            predictions.append(PredictionResponse(
                prediction=prediction,
                risk_level=risk_level,
                recommendation=recommendation,
                explanation=explanation
            ))
        
        processing_time = time.time() - start_time
        
        return BatchPredictionResponse(
            predictions=predictions,
            total_applications=len(request.applications),
            processing_time=processing_time
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload-document", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form(...),
    application_id: Optional[str] = Form(None)
):
    """Upload and process documents"""
    try:
        # Create uploads directory if it doesn't exist
        os.makedirs("data/uploads", exist_ok=True)
        
        # Generate unique document ID
        document_id = str(uuid.uuid4())
        
        # Save file
        file_extension = os.path.splitext(file.filename)[1]
        saved_filename = f"{document_id}{file_extension}"
        file_path = f"data/uploads/{saved_filename}"
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # TODO: Implement document processing
        # This would involve OCR, document parsing, etc.
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            file_type=document_type,
            size=len(content),
            upload_status="success",
            processing_status="pending"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models/info")
async def get_model_info():
    """Get information about loaded models"""
    try:
        from src.models.predict import load_models
        import joblib
        
        models = load_models()
        if models is None:
            raise HTTPException(status_code=404, detail="Models not found")
        
        # Get model metadata
        feature_columns = models['feature_columns']
        
        return {
            "status": "loaded",
            "features_count": len(feature_columns),
            "features": feature_columns,
            "model_types": ["RandomForest", "XGBoost", "Ensemble"],
            "version": "1.0.0"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Import enhanced decision logic
from .enhanced_decision_logic import get_enhanced_recommendation, classify_enhanced_risk

# Helper functions
def classify_risk(prediction: float) -> str:
    """Classify risk level based on prediction"""
    if prediction > 0.7:
        return "VERY HIGH"
    elif prediction > 0.6:
        return "HIGH"
    elif prediction > 0.4:
        return "MEDIUM"
    elif prediction > 0.2:
        return "LOW"
    else:
        return "VERY LOW"

def get_recommendation(prediction: float) -> str:
    """Get recommendation based on prediction"""
    if prediction > 0.6:
        return "REJECT LOAN"
    elif prediction > 0.4:
        return "REVIEW WITH ADDITIONAL DOCUMENTATION"
    else:
        return "APPROVE LOAN"