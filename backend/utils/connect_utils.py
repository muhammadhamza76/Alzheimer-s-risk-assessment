def connect_to_doctor(user_id: str) -> dict:
    """
    Simulates connecting user to a doctor.
    Later you can replace with real video/telehealth API.
    """
    return {
        "user": user_id,
        "doctor": "Dr. Sarah Johnson (Neuropsychiatrist)",
        "status": "Connected",
        "channel": "Zoom/Video Call Link"
    }
