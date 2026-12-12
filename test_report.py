
import json

from report_agent import generate_report
from ranking_agent import rank_candidates


# Step 1: Load the candidate extracted by Member 1

with open("candidate_output.json", "r", encoding="utf-8") as file:
    candidate = json.load(file)


# Step 2: Enter the job description

job_description = """
Python Developer

Required skills:
Python, SQL, Flask, Git

Preferred skills:
Machine Learning, Docker, AWS
"""


# Step 3: Get ranking results from Member 2

ranked_candidates = rank_candidates(
    [candidate],
    job_description
)

ranking_result = ranked_candidates[0]


# Step 4: Generate report using Member 3

print("\nGenerating candidate evaluation report...")

report = generate_report(
    candidate,
    ranking_result,
    job_description
)


# Step 5: Display report

print("\n")
print(report)


# Step 6: Save report

with open(
    "candidate_report.md",
    "w",
    encoding="utf-8"
) as file:

    file.write(report)


print("\nReport saved successfully!")
