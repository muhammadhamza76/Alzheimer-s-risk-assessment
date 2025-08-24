from fastapi import APIRouter
from pydantic import BaseModel
import uuid

router = APIRouter()

class ShareInput(BaseModel):
    patient_name: str
    age: int
    quiz: dict
    mri: dict
    risk_label: str
    risk_score: int
    plan: dict

class AppointmentInput(BaseModel):
    full_name: str
    email: str
    when_iso: str
    notes: str | None = None

@router.post("/share")
async def share_results(data: ShareInput):
    """Simulate sharing results"""
    share_id = str(uuid.uuid4())
    return {"message": "Shared successfully", "url": f"/api/connect/share/{share_id}"}

@router.post("/appointment")
async def book_appointment(data: AppointmentInput):
    """Book an appointment with doctor"""
    return {
        "message": "Appointment booked successfully",
        "confirmation_id": str(uuid.uuid4()),
        "details": data
    }
