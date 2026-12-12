
import json

from resume_parser import extract_text
from extractor import extract_candidate


# Read PDF resume
file_path = "test_resumes/sample.pdf"

with open(file_path, "rb") as file:
    file_bytes = file.read()


# Step 1: Extract resume text
print("Reading resume...")

resume_text = extract_text(file_bytes, file_path)

print("Resume text extracted successfully!")


# Step 2: Extract candidate information
print("Sending resume to Gemini...")

candidate = extract_candidate(resume_text)


# Step 3: Display candidate details
print("\nCANDIDATE INFORMATION")

print(json.dumps(candidate, indent=4))


# Step 4: Save output
with open("candidate_output.json", "w", encoding="utf-8") as file:

    json.dump(
        candidate,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\nCandidate information saved successfully!")
