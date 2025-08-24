from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Dict, Any
from uuid import uuid4
import sqlite3
import os
import json
import traceback

# --- Absolute imports from utils ---
from utils.allowed_image import allowed_image, load_image_to_np

# --- Import your MRI model and plan functions ---
from model import MRIModel
from personalize import build_personalized_plan

# --- App ---
APP_TITLE = "NeuraView API (Alzheimer’s Assistant)"
DB_PATH = os.path.join(os.path.dirname(__file__), "neuraview.db")

app = FastAPI(
    title=APP_TITLE,
    version="0.1.0",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8082",
        "http://127.0.0.1:8082",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- DB helpers ---
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS shares (
        id TEXT PRIMARY KEY,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        patient_name TEXT,
        age INTEGER,
        quiz_json TEXT,
        mri_summary TEXT,
        risk_label TEXT,
        risk_score REAL,
        plan_json TEXT
    );
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        id TEXT PRIMARY KEY,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        full_name TEXT,
        email TEXT,
        when_iso TEXT,
        notes TEXT
    );
    """)
    conn.commit()
    conn.close()

@app.on_event("startup")
def _startup():
    init_db()

# --- Schemas ---
class QuizInput(BaseModel):
    age: int = Field(ge=0, le=120)
    memory_lapses: int = Field(ge=0, le=4)
    confusion: int = Field(ge=0, le=4)
    daily_tasks: int = Field(ge=0, le=4)
    family_history: int = Field(ge=0, le=1)

class QuizScore(BaseModel):
    score: float
    bucket: str

class MRIResult(BaseModel):
    risk_score: float
    risk_label: str
    summary: Dict[str, float]

class CombinedResult(BaseModel):
    risk_score: float
    risk_label: str
    quiz: QuizScore
    mri: MRIResult
    plan: Dict[str, Any]

class AppointmentIn(BaseModel):
    full_name: str
    email: EmailStr
    when_iso: str
    notes: Optional[str] = ""

class AppointmentOut(BaseModel):
    id: str
    message: str

class ShareIn(BaseModel):
    patient_name: str
    age: int
    quiz: QuizScore
    mri: MRIResult
    risk_label: str
    risk_score: float
    plan: Dict[str, Any]

class ShareOut(BaseModel):
    id: str
    url: str

# --- Model singleton ---
mri_model = MRIModel()

# --- Health endpoint ---
@app.get("/health")
def health():
    return {"status": "ok", "api": APP_TITLE}

# --- Quiz scoring ---
def score_quiz(age, memory_lapses, confusion, daily_tasks, family_history) -> QuizScore:
    base = memory_lapses*0.25 + confusion*0.25 + daily_tasks*0.25
    base += 0.15 if family_history == 1 else 0.0
    base += 0.10 if age >= 65 else 0.0
    score = max(0.0, min(1.0, base))
    if score < 0.33:
        bucket = "Low"
    elif score < 0.66:
        bucket = "Moderate"
    else:
        bucket = "High"
    return QuizScore(score=round(score,3), bucket=bucket)

@app.post("/api/quiz/score", response_model=QuizScore)
def api_quiz_score(payload: QuizInput):
    return score_quiz(payload.age, payload.memory_lapses, payload.confusion, payload.daily_tasks, payload.family_history)

# --- MRI prediction ---
@app.post("/api/mri/predict", response_model=MRIResult)
async def api_mri_predict(file: UploadFile = File(...)):
    if not allowed_image(file.filename):
        raise HTTPException(status_code=400, detail="Only png/jpg/jpeg images are allowed.")
    img = await file.read()
    np_img = load_image_to_np(img)
    pred = mri_model.predict(np_img)
    return MRIResult(**pred)

# --- Combined assessment ---
@app.post("/api/assess", response_model=CombinedResult)
async def api_full_assessment(
    age: int = Form(...),
    memory_lapses: int = Form(...),
    confusion: int = Form(...),
    daily_tasks: int = Form(...),
    family_history: int = Form(...),
    file: UploadFile = File(...),
):
    try:
        if not allowed_image(file.filename):
            raise HTTPException(status_code=400, detail="Only png/jpg/jpeg images are allowed.")
        img_bytes = await file.read()
        np_img = load_image_to_np(img_bytes)

        quiz = score_quiz(age, memory_lapses, confusion, daily_tasks, family_history)
        mri_pred = mri_model.predict(np_img)
        mri = MRIResult(**mri_pred)

        combined_score = 0.6 * mri.risk_score + 0.4 * quiz.score
        if combined_score < 0.33:
            label = "Low Risk"
        elif combined_score < 0.66:
            label = "Possible Early Alzheimer’s"
        else:
            label = "Concerning — consult a doctor"

        plan = build_personalized_plan(
            age=age,
            quiz_bucket=quiz.bucket,
            mri_label=mri.risk_label,
            combined_score=combined_score
        )

        return CombinedResult(
            risk_score=round(combined_score,3),
            risk_label=label,
            quiz=quiz,
            mri=mri,
            plan=plan
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

# --- Share endpoint ---
@app.post("/api/connect/share", response_model=ShareOut)
def api_share_report(data: ShareIn):
    share_id = str(uuid4())
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO shares (id, patient_name, age, quiz_json, mri_summary, risk_label, risk_score, plan_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        share_id,
        data.patient_name,
        data.age,
        json.dumps(data.quiz.model_dump()),
        json.dumps(data.mri.model_dump()),
        data.risk_label,
        data.risk_score,
        json.dumps(data.plan)
    ))
    conn.commit()
    conn.close()
    url = f"/api/connect/share/{share_id}"
    return ShareOut(id=share_id, url=url)

@app.get("/api/connect/share/{share_id}")
def api_get_shared(share_id: str):
    conn = get_db()
    cur = conn.cursor()
    row = cur.execute("SELECT * FROM shares WHERE id = ?", (share_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Share ID not found.")
    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "patient_name": row["patient_name"],
        "age": row["age"],
        "quiz": json.loads(row["quiz_json"]),
        "mri": json.loads(row["mri_summary"]),
        "risk_label": row["risk_label"],
        "risk_score": row["risk_score"],
        "plan": json.loads(row["plan_json"])
    }

# --- Appointment endpoint ---
@app.post("/api/connect/appointment", response_model=AppointmentOut)
def api_appointment(appt: AppointmentIn):
    appt_id = str(uuid4())
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO appointments (id, full_name, email, when_iso, notes)
        VALUES (?, ?, ?, ?, ?)
    """, (appt_id, appt.full_name, appt.email, appt.when_iso, appt.notes or ""))
    conn.commit()
    conn.close()
    return AppointmentOut(id=appt_id, message="Appointment request saved. A provider can follow up via email.")
