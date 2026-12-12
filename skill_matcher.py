
"""
Deterministic skill and experience matching utilities.

No AI/API is used here.
The same inputs always produce the same results.
"""

import re
from collections.abc import Iterable


DEFAULT_SKILL_CATALOG = [
    "python", "java", "c", "c++", "c#", "javascript", "typescript", "sql",
    "html", "css", "react", "angular", "vue", "node.js", "express",
    "flask", "django", "fastapi", "spring", "machine learning", "deep learning",
    "artificial intelligence", "natural language processing", "nlp",
    "computer vision", "tensorflow", "pytorch", "scikit-learn", "pandas",
    "numpy", "data analysis", "data visualization", "power bi", "tableau",
    "excel", "aws", "azure", "google cloud", "docker", "kubernetes",
    "linux", "git", "github", "rest api", "graphql", "mongodb", "postgresql",
    "mysql", "redis", "firebase", "cybersecurity", "networking", "testing",
    "selenium", "pytest", "junit", "agile", "scrum", "communication",
    "leadership", "problem solving", "project management", "data structures",
    "algorithms", "os", "operating systems"
]


SKILL_ALIASES = {
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "reactjs": "react",
    "node": "node.js",
    "nodejs": "node.js",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "nlp": "natural language processing",
    "sklearn": "scikit-learn",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "powerbi": "power bi",
    "restful api": "rest api",
}


PREFERRED_MARKERS = (
    "preferred", "nice to have", "good to have", "bonus",
    "desirable", "optional", "plus"
)

REQUIRED_MARKERS = (
    "required", "requirements", "must have", "must-have",
    "mandatory", "minimum qualifications", "essential"
)


def normalize_skill(skill):
    """Normalize a skill name for consistent comparison."""

    value = re.sub(r"\s+", " ", str(skill).strip().lower())
    value = value.strip(".,;:()[]{}")

    return SKILL_ALIASES.get(value, value)


def _as_list(value):

    if value is None:
        return []

    if isinstance(value, str):
        return [
            part.strip()
            for part in re.split(r"[,;\n|]", value)
            if part.strip()
        ]

    if isinstance(value, Iterable):
        return [
            str(item).strip()
            for item in value
            if item is not None and str(item).strip()
        ]

    return [str(value)]


def _section_for_position(text, position):
    """Identify whether a skill belongs to a required or preferred section."""

    before = text[max(0, position - 180):position].lower()

    preferred_positions = [
        before.rfind(marker) for marker in PREFERRED_MARKERS
    ]

    required_positions = [
        before.rfind(marker) for marker in REQUIRED_MARKERS
    ]

    preferred_pos = max(preferred_positions, default=-1)
    required_pos = max(required_positions, default=-1)

    if preferred_pos > required_pos and preferred_pos >= 0:
        return "preferred"

    if required_pos >= 0:
        return "required"

    return "required"


def extract_job_requirements(
    job_description,
    extra_requirements=None,
    skill_catalog=None
):
    """
    Extract known skills from a job description.

    This uses deterministic keyword matching, not semantic understanding.
    """

    text = str(job_description or "")

    catalog = [
        normalize_skill(skill)
        for skill in (skill_catalog or DEFAULT_SKILL_CATALOG)
    ]

    found = {
        "required": set(),
        "preferred": set()
    }

    # Match longer skills first.
    for skill in sorted(set(catalog), key=len, reverse=True):

        pattern = (
            r"(?<![a-z0-9+#.])"
            + re.escape(skill)
            + r"(?![a-z0-9+#.])"
        )

        match = re.search(pattern, text.lower())

        if match:
            section = _section_for_position(text, match.start())
            found[section].add(skill)

    # Add manually supplied requirements.
    if isinstance(extra_requirements, dict):

        for skill in _as_list(extra_requirements.get("required")):
            found["required"].add(normalize_skill(skill))

        for skill in _as_list(extra_requirements.get("preferred")):
            found["preferred"].add(normalize_skill(skill))

    elif extra_requirements is not None:

        for skill in _as_list(extra_requirements):
            found["required"].add(normalize_skill(skill))

    # Required skills take priority.
    found["preferred"] -= found["required"]

    return {
        "required": sorted(found["required"]),
        "preferred": sorted(found["preferred"])
    }


def extract_candidate_skills(candidate):
    """Read skills from the candidate dictionary."""

    raw = candidate.get("skills", [])

    return sorted({
        normalize_skill(skill)
        for skill in _as_list(raw)
        if normalize_skill(skill)
    })


def _as_list_of_experience(value):

    if value is None:
        return []

    if isinstance(value, list):
        return value

    if isinstance(value, tuple):
        return list(value)

    if isinstance(value, str):
        return [
            line.strip()
            for line in value.splitlines()
            if line.strip()
        ]

    return [value]


def _experience_text(item):

    if isinstance(item, dict):

        return " ".join(
            str(value)
            for value in item.values()
            if value is not None
        )

    return str(item)


def split_experience(experience_items, job_skills):
    """
    Separate experience entries based on matching job skills.
    """

    relevant = []
    irrelevant = []

    skill_set = set(job_skills)

    for item in _as_list_of_experience(experience_items):

        text = _experience_text(item).lower()

        matched = [
            skill
            for skill in sorted(skill_set, key=len, reverse=True)
            if re.search(
                r"(?<![a-z0-9+#.])"
                + re.escape(skill)
                + r"(?![a-z0-9+#.])",
                text
            )
        ]

        if matched:

            relevant.append({
                "experience": item,
                "evidence_skills": matched
            })

        elif skill_set:

            irrelevant.append(item)

    return relevant, irrelevant
