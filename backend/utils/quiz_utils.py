def evaluate_quiz(answers: dict) -> dict:
    """
    Simple scoring system for quiz answers.
    Expects: {"q1": 1-5, "q2": 1-5, ...}
    """
    score = sum(answers.values())
    risk_level = "Low"
    if score > 15:
        risk_level = "High"
    elif score > 8:
        risk_level = "Moderate"

    return {
        "total_score": score,
        "risk_level": risk_level
    }
