
import json

from ranking_agent import rank_candidates


# Step 1: Load candidate information extracted by Member 1
print("Loading extracted candidate information...")

with open("candidate_output.json", "r", encoding="utf-8") as file:
    candidate = json.load(file)


# Step 2: Create a list of candidates
candidates = [candidate]


# Step 3: Enter the job description
job_description = """
Python Developer

Required skills:
Python, SQL, Flask, Git

Preferred skills:
Machine Learning, Docker, AWS

Experience:
Experience in Python development and database management.
"""


# Step 4: Rank the candidate using Member 2's ranking agent
print("\nComparing candidate with job requirements...")

ranked_candidates = rank_candidates(
    candidates,
    job_description
)


# Step 5: Display the results
print("\n========== RESUME SCREENING RESULTS ==========")

for result in ranked_candidates:

    print("\nCandidate:", result["name"])
    print("Rank:", result["rank"])
    print("Match Score:", result["score"], "%")

    print("\nMatched Required Skills:")
    print(result["matched_required_skills"])

    print("\nMissing Required Skills:")
    print(result["missing_required_skills"])

    print("\nMatched Preferred Skills:")
    print(result["matched_preferred_skills"])

    print("\nExplanation:")
    for reason in result["explanation"]:
        print("-", reason)

    print("\nScore Breakdown:")
    print(result["score_breakdown"])

    print("\n" + "=" * 45)
