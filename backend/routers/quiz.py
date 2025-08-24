from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class QuizInput(BaseModel):
    age: int
    memory_lapses: int
    confusion: int
    daily_tasks: int
    family_history: int

@router.post("/score")
async def quiz_score(data: QuizInput):
    """Compute risk score from quiz"""
    score = (
        data.memory_lapses * 2 +
        data.confusion * 2 +
        data.daily_tasks +
        data.family_history * 3
    )
    label = "High Risk" if score >= 6 else "Moderate Risk" if score >= 3 else "Low Risk"
    return {"quiz_score": score, "risk_label": label}
