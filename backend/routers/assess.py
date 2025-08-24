# routers/assess.py
from fastapi import APIRouter, UploadFile, File, Form
from utils.mri_utils import analyze_mri  # <- updated

router = APIRouter()

@router.post("/assess")
async def assess(
    file: UploadFile = File(...),
    age: int = Form(...),
    memory_lapses: int = Form(...),
    confusion: int = Form(...),
    daily_tasks: int = Form(...),
    family_history: int = Form(...)
):
    """Combine MRI + quiz into one assessment"""
    contents = await file.read()
    mri_result = analyze_mri(contents)

    # Simple scoring
    quiz_score = memory_lapses*2 + confusion*2 + daily_tasks + family_history*3
    risk_score = quiz_score + mri_result.get("score", 0)
    label = "High Risk" if risk_score >= 10 else "Moderate Risk" if risk_score >= 5 else "Low Risk"

    plan = {
        "recommendations": [
            "Cognitive exercises",
            "Consult a neurologist",
            "Healthy lifestyle habits"
        ]
    }

    return {
        "risk_score": risk_score,
        "risk_label": label,
        "quiz": {
            "age": age,
            "memory_lapses": memory_lapses,
            "confusion": confusion,
            "daily_tasks": daily_tasks,
            "family_history": family_history,
            "score": quiz_score
        },
        "mri": mri_result,
        "plan": plan
    }
