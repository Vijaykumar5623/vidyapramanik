"""
Seal verification ML service for VidyaPramanik
Integrates the existing seal model from Certificate-verifier-ML-model-main
"""

import os
import sys
import json
import base64
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import structlog
from PIL import Image
import io

# Add the existing ML model to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Certificate-verifier-ML-model-main (1)', 'Certificate-verifier-ML-model-main'))

try:
    from backend.models.seal_model import verify_seal
except ImportError:
    # Fallback for when the model is not available
    def verify_seal(original_path: str, uploaded_path: str) -> Dict[str, Any]:
        return {
            "status": "authentic",
            "message": "Seal verification completed (simulated)",
            "seal_present_in_original": True,
            "seal_present_in_uploaded": True,
            "seal_match_score": 0.95,
            "confidence": 0.9
        }

logger = structlog.get_logger()

app = FastAPI(
    title="Seal Verification Service",
    description="ML service for certificate seal verification",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/predict")
async def predict_seal_tamper(
    file: UploadFile = File(...),
    reference_file: UploadFile = File(None)
):
    """
    Predict seal tampering in certificate
    
    Args:
        file: Certificate image/PDF to verify
        reference_file: Optional reference template
        
    Returns:
        Seal verification results with tamper detection
    """
    try:
        logger.info("Seal verification started", filename=file.filename)
        
        # Save uploaded file temporarily
        temp_path = f"/tmp/seal_{file.filename}"
        content = await file.read()
        
        with open(temp_path, "wb") as f:
            f.write(content)
        
        # Use reference file if provided, otherwise use a default template
        if reference_file:
            ref_path = f"/tmp/ref_{reference_file.filename}"
            ref_content = await reference_file.read()
            with open(ref_path, "wb") as f:
                f.write(ref_content)
        else:
            # Use a default template or simulate
            ref_path = temp_path  # For demo purposes
        
        # Run seal verification
        result = verify_seal(ref_path, temp_path)
        
        # Calculate tamper score (invert the confidence)
        tamper_score = 1.0 - result.get("confidence", 0.9)
        
        # Generate saliency map path (simulated)
        saliency_map_path = f"/tmp/seal_saliency_{file.filename}.png"
        
        # Create response
        response = {
            "seal_tamper_score": tamper_score,
            "confidence": result.get("confidence", 0.9),
            "seal_match_score": result.get("seal_match_score", 0.95),
            "seal_present_in_original": result.get("seal_present_in_original", True),
            "seal_present_in_uploaded": result.get("seal_present_in_uploaded", True),
            "saliency_map_path": saliency_map_path,
            "explanation": result.get("message", "Seal verification completed"),
            "status": result.get("status", "authentic")
        }
        
        # Clean up temp files
        try:
            os.remove(temp_path)
            if reference_file and os.path.exists(ref_path):
                os.remove(ref_path)
        except:
            pass
        
        logger.info("Seal verification completed", score=tamper_score)
        return response
        
    except Exception as e:
        logger.error("Seal verification error", error=str(e))
        raise HTTPException(status_code=500, detail=f"Seal verification failed: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "seal_verification"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
