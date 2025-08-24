from typing import Dict, Any

def build_personalized_plan(
    age: int,
    quiz_bucket: str,
    mri_label: str,
    combined_score: float
) -> Dict[str, Any]:
    """
    Turn Detect -> Personalize.
    Simple rules that produce clear actions, lifestyle tips, and follow-ups.
    """

    tier = ("Low" if combined_score < 0.33 else
            "Moderate" if combined_score < 0.66 else
            "High")

    actions = []
    followups = []
    lifestyle = [
        "30–45 min daily brisk walk / light cardio",
        "Mediterranean-style diet; hydrate well",
        "7–8 hours of sleep; consistent schedule",
        "Social engagement 3–5x/week (calls, group activities)",
        "Cognitive games: memory/attention 10–15 min daily"
    ]

    if tier == "Low":
        actions += [
            "Reassure: Low immediate risk. Keep regular wellness checks.",
            "Re-take cognitive self-assessment in 3 months."
        ]
        followups += ["Optional baseline visit with a clinician if worried."]
    elif tier == "Moderate":
        actions += [
            "Recommend appointment with GP/neurologist for evaluation.",
            "Consider blood tests / cognitive screening (MoCA/MMSE)."
        ]
        followups += [
            "Schedule follow-up in 4–6 weeks to review findings.",
            "Track symptoms weekly in app (memory, confusion, daily tasks)."
        ]
    else:  # High
        actions += [
            "Encourage prompt medical consult with specialist.",
            "Bring family member/caregiver to the visit for history.",
        ]
        followups += [
            "Request imaging review and full cognitive testing.",
            "Discuss safety at home (medications, driving, cooking)."
        ]

    # Small tweaks by quiz & MRI labels
    if quiz_bucket == "High":
        actions.append("Prioritize cognitive testing sooner (within 2–3 weeks).")
    if mri_label == "Concerning":
        actions.append("Ask for imaging specialist review of recent MRI scan(s).")

    return {
        "tier": tier,
        "explanation": {
            "quiz_bucket": quiz_bucket,
            "mri_label": mri_label,
            "combined_score": round(combined_score, 3)
        },
        "next_actions": actions,
        "lifestyle": lifestyle,
        "followups": followups
    }
