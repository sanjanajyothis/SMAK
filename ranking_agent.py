
"""
Candidate ranking module for the AI Resume Screening System.

Scoring:
- Required skills: 60 points
- Preferred skills: 20 points
- Relevant experience: 20 points

The scoring is deterministic and explainable.
"""

from skill_matcher import (
    extract_job_requirements,
    extract_candidate_skills,
    split_experience
)


DEFAULT_WEIGHTS = {
    "required": 60.0,
    "preferred": 20.0,
    "experience": 20.0
}


def _score_coverage(candidate_skills, required_skills, weight):

    if not required_skills:
        return None

    matched = set(candidate_skills) & set(required_skills)

    score = (
        len(matched) / len(required_skills)
    ) * weight

    return round(score, 2)


def _experience_score(experience_items, job_skills, weight):

    if not job_skills:
        return None

    if not experience_items:
        return 0.0

    relevant, irrelevant = split_experience(
        experience_items,
        job_skills
    )

    total = len(relevant) + len(irrelevant)

    if total == 0:
        return 0.0

    score = (len(relevant) / total) * weight

    return round(score, 2)


def _make_reason(
    matched_required,
    missing_required,
    matched_preferred,
    relevant_experience
):

    reasons = []

    if matched_required:
        reasons.append(
            "Matched required skills: "
            + ", ".join(matched_required)
        )

    if missing_required:
        reasons.append(
            "Missing required skills: "
            + ", ".join(missing_required)
        )

    if matched_preferred:
        reasons.append(
            "Matched preferred skills: "
            + ", ".join(matched_preferred)
        )

    if relevant_experience:
        reasons.append(
            "Relevant experience evidence found."
        )

    if not reasons:
        reasons.append(
            "No matching skills or relevant experience found."
        )

    return reasons


def rank_candidates(
    candidates,
    job_description,
    weights=None,
    extra_requirements=None
):
    """
    Rank candidates against a job description.
    """

    if not isinstance(candidates, list):
        raise ValueError("Candidates must be provided as a list.")

    if not candidates:
        return []

    scoring_weights = DEFAULT_WEIGHTS.copy()

    if weights:

        for key, value in weights.items():

            if key not in scoring_weights:
                raise ValueError(f"Unknown scoring category: {key}")

            if value < 0:
                raise ValueError("Scoring weights cannot be negative.")

            scoring_weights[key] = float(value)

    if sum(scoring_weights.values()) <= 0:
        raise ValueError("At least one scoring weight must be positive.")

    requirements = extract_job_requirements(
        job_description,
        extra_requirements
    )

    required_skills = requirements["required"]
    preferred_skills = requirements["preferred"]

    job_skills = required_skills + preferred_skills

    # Redistribute weights if a requirement category is empty.
    available = {
        "required": bool(required_skills),
        "preferred": bool(preferred_skills),
        "experience": bool(job_skills)
    }

    active_weight = sum(
        scoring_weights[key]
        for key in scoring_weights
        if available[key]
    )

    results = []

    for candidate in candidates:

        if not isinstance(candidate, dict):
            raise ValueError("Each candidate must be a dictionary.")

        candidate_skills = extract_candidate_skills(candidate)

        matched_required = sorted(
            set(candidate_skills) & set(required_skills)
        )

        missing_required = sorted(
            set(required_skills) - set(candidate_skills)
        )

        matched_preferred = sorted(
            set(candidate_skills) & set(preferred_skills)
        )

        experience_items = candidate.get("experience", [])

        required_points = _score_coverage(
            candidate_skills,
            required_skills,
            scoring_weights["required"]
        )

        preferred_points = _score_coverage(
            candidate_skills,
            preferred_skills,
            scoring_weights["preferred"]
        )

        experience_points = _experience_score(
            experience_items,
            job_skills,
            scoring_weights["experience"]
        )

        earned = 0.0
        possible = 0.0

        for key, points in [
            ("required", required_points),
            ("preferred", preferred_points),
            ("experience", experience_points)
        ]:

            if points is not None and available[key]:

                earned += points
                possible += scoring_weights[key]

        # Normalize the score to a 100-point scale.
        if possible > 0:

            score = (earned / possible) * 100

        else:

            score = 0.0

        score = round(score, 2)

        relevant_experience, _ = split_experience(
            experience_items,
            job_skills
        )

        reasons = _make_reason(
            matched_required,
            missing_required,
            matched_preferred,
            relevant_experience
        )

        results.append({

            "name": candidate.get("name") or "Unknown",

            "score": score,

            "matched_required_skills": matched_required,

            "missing_required_skills": missing_required,

            "matched_preferred_skills": matched_preferred,

            "relevant_experience": relevant_experience,

            "explanation": reasons,

            "score_breakdown": {
                "required": required_points,
                "preferred": preferred_points,
                "experience": experience_points
            }
        })

    # Sort by score, highest first.
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # Assign ranks.
    for index, result in enumerate(results, start=1):
        result["rank"] = index

    return results


if __name__ == "__main__":

    job = """
    Python Developer

    Required skills: Python, SQL

    Preferred skills: Machine Learning, Docker
    """

    candidates = [

        {
            "name": "Asha",
            "skills": [
                "Python",
                "SQL",
                "Pandas",
                "Machine Learning"
            ],
            "experience": [
                "Developed Python projects using Pandas and SQL.",
                "Created a basic website using HTML and CSS."
            ]
        },

        {
            "name": "Ravi",
            "skills": [
                "Java",
                "HTML",
                "CSS"
            ],
            "experience": [
                "Created a Java web application."
            ]
        }
    ]

    ranked_candidates = rank_candidates(
        candidates,
        job
    )

    print("\nCANDIDATE RANKING\n")

    for candidate in ranked_candidates:

        print("Rank:", candidate["rank"])
        print("Name:", candidate["name"])
        print("Score:", candidate["score"])
        print("Explanation:", candidate["explanation"])
        print("Breakdown:", candidate["score_breakdown"])
        print("-" * 50)
