from fastapi import APIRouter, UploadFile, File
from app.utils.ml_model import analyze_mri

router = APIRouter()

@router.post("/predict")
async def predict_mri(file: UploadFile = File(...)):
    """Upload MRI scan and return analysis result"""
    contents = await file.read()
    result = analyze_mri(contents)  # dummy ML logic
    return {"filename": file.filename, "mri_result": result}
