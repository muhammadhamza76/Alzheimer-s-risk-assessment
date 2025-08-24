def generate_assessment(mri_result: dict, quiz_result: dict) -> dict:
    """Generate a combined assessment report."""
    report = {
        "mri_findings": mri_result["findings"],
        "mri_confidence": mri_result["confidence"],
        "quiz_score": quiz_result["total_score"],
        "quiz_risk": quiz_result["risk_level"],
        "recommendation": ""
    }

    # Basic rule engine
    if quiz_result["risk_level"] == "High":
        report["recommendation"] = "Immediate consultation with a psychiatrist."
    elif quiz_result["risk_level"] == "Moderate":
        report["recommendation"] = "Monitor symptoms and consider counseling."
    else:
        report["recommendation"] = "Healthy, no urgent action required."

    return report
