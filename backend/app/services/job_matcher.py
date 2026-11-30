
import re


SKILL_PATTERNS = {
    "Python": ["python"],
    "Java": ["java"],
    "C++": ["c++"],
    "C#": ["c#"],
    "JavaScript": ["javascript"],
    "TypeScript": ["typescript"],
    "SQL": ["sql"],
    "HTML": ["html"],
    "CSS": ["css"],
    "React": ["react", "react.js"],
    "Angular": ["angular"],
    "Vue.js": ["vue", "vue.js"],
    "Node.js": ["node.js", "nodejs"],
    "Express.js": ["express.js", "express"],
    "FastAPI": ["fastapi"],
    "Django": ["django"],
    "Flask": ["flask"],
    "Spring Boot": ["spring boot"],
    "REST API": ["rest api", "restful api"],
    "MongoDB": ["mongodb"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "SQLite": ["sqlite"],
    "Redis": ["redis"],
    "Git": ["git"],
    "GitHub": ["github"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "Google Cloud": ["google cloud", "gcp"],
    "Machine Learning": ["machine learning"],
    "Deep Learning": ["deep learning"],
    "Natural Language Processing": [
        "natural language processing",
        "nlp"
    ],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "Data Structures": ["data structures"],
    "Algorithms": ["algorithms"],
    "OOP": ["object-oriented programming", "oops", "oop"],
    "Operating Systems": ["operating systems", "os"],
    "Computer Networks": ["computer networks"],
    "DBMS": ["dbms", "database management system"],
    "Agile": ["agile"],
    "CI/CD": [
        "ci/cd",
        "continuous integration",
        "continuous deployment"
    ],
}


PREFERRED_MARKERS = [
    "preferred",
    "nice to have",
    "good to have",
    "bonus",
    "desirable",
    "optional",
    "a plus",
    "would be an advantage",
]

MANDATORY_MARKERS = [
    "required",
    "mandatory",
    "must have",
    "must possess",
    "essential",
    "minimum qualifications",
    "requirements",
    "required qualifications",
]


def find_skills(text: str) -> set[str]:
    """Find recognized technical skills in text."""

    found_skills = set()
    normalized_text = text.lower()

    for skill, aliases in SKILL_PATTERNS.items():
        for alias in aliases:
            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(alias)
                + r"(?![a-z0-9])"
            )

            if re.search(pattern, normalized_text):
                found_skills.add(skill)
                break

    return found_skills


def extract_job_skill_priorities(job_description: str) -> dict:
    """
    Classify job skills as mandatory or preferred.

    Supports headings appearing on the same line or separate lines.
    Skills without an explicit priority heading are treated as mandatory.
    If a skill appears in both categories, mandatory takes priority.
    """

    mandatory_skills = set()
    preferred_skills = set()

    # Match priority headings, including common variations.
    preferred_pattern = (
        r"preferred(?:\s+(?:skills|qualifications|experience))?"
        r"|nice\s+to\s+have"
        r"|good\s+to\s+have"
        r"|desirable(?:\s+skills)?"
        r"|optional(?:\s+skills)?"
        r"|bonus"
        r"|a\s+plus"
        r"|would\s+be\s+an\s+advantage"
    )

    mandatory_pattern = (
        r"required(?:\s+(?:skills|qualifications|experience))?"
        r"|mandatory(?:\s+skills)?"
        r"|must\s+have"
        r"|must\s+possess"
        r"|essential(?:\s+skills)?"
        r"|minimum\s+qualifications"
        r"|requirements"
    )

    heading_pattern = re.compile(
        r"(?P<preferred>\b(?:"
        + preferred_pattern
        + r")\s*[:\-–]?\s*)"
        r"|(?P<mandatory>\b(?:"
        + mandatory_pattern
        + r")\s*[:\-–]?\s*)",
        re.IGNORECASE
    )

    matches = list(heading_pattern.finditer(job_description))

    # No priority headings: conservatively treat all skills as mandatory.
    if not matches:
        mandatory_skills = find_skills(job_description)

    else:
        # Text before the first heading is treated as mandatory.
        first_section = job_description[:matches[0].start()]
        mandatory_skills.update(find_skills(first_section))

        # Extract the content belonging to each priority heading.
        for index, match in enumerate(matches):

            start = match.end()

            if index + 1 < len(matches):
                end = matches[index + 1].start()
            else:
                end = len(job_description)

            section_text = job_description[start:end]
            section_skills = find_skills(section_text)

            if match.group("preferred"):
                preferred_skills.update(section_skills)
            else:
                mandatory_skills.update(section_skills)

    # Mandatory classification wins if a skill appears in both.
    preferred_skills -= mandatory_skills

    return {
        "mandatory_skills": mandatory_skills,
        "preferred_skills": preferred_skills,
    }


def match_resume_with_job(
    resume_text: str,
    job_description: str
) -> dict:
    """
    Calculate a weighted technical skill match score.

    Mandatory skills contribute 70%.
    Preferred skills contribute 30%.

    If only one category exists, that category contributes 100%.
    """

    resume_skills = find_skills(resume_text)

    priorities = extract_job_skill_priorities(
        job_description
    )

    mandatory_skills = priorities["mandatory_skills"]
    preferred_skills = priorities["preferred_skills"]

    required_skills = mandatory_skills | preferred_skills

    if not required_skills:
        raise ValueError(
            "No recognized technical skills found in the job description."
        )

    matched_mandatory = resume_skills & mandatory_skills
    missing_mandatory = mandatory_skills - resume_skills

    matched_preferred = resume_skills & preferred_skills
    missing_preferred = preferred_skills - resume_skills

    if mandatory_skills and preferred_skills:

        mandatory_percentage = (
            len(matched_mandatory) / len(mandatory_skills)
        ) * 100

        preferred_percentage = (
            len(matched_preferred) / len(preferred_skills)
        ) * 100

        mandatory_contribution = mandatory_percentage * 0.70
        preferred_contribution = preferred_percentage * 0.30

        match_score = round(
            mandatory_contribution + preferred_contribution
        )

        mandatory_weight = 70
        preferred_weight = 30

    elif mandatory_skills:

        mandatory_percentage = (
            len(matched_mandatory) / len(mandatory_skills)
        ) * 100

        preferred_percentage = None

        mandatory_contribution = mandatory_percentage
        preferred_contribution = 0

        match_score = round(mandatory_percentage)

        mandatory_weight = 100
        preferred_weight = 0

    else:

        preferred_percentage = (
            len(matched_preferred) / len(preferred_skills)
        ) * 100

        mandatory_percentage = None

        mandatory_contribution = 0
        preferred_contribution = preferred_percentage

        match_score = round(preferred_percentage)

        mandatory_weight = 0
        preferred_weight = 100

    return {
        "match_score": match_score,
        "score_type": "weighted_skill_match",

        "score_breakdown": {
            "mandatory": {
                "weight": mandatory_weight,
                "total": len(mandatory_skills),
                "matched": len(matched_mandatory),
                "missing": len(missing_mandatory),
                "percentage": (
                    round(mandatory_percentage, 2)
                    if mandatory_percentage is not None
                    else None
                ),
                "contribution": round(
                    mandatory_contribution, 2
                ),
            },
            "preferred": {
                "weight": preferred_weight,
                "total": len(preferred_skills),
                "matched": len(matched_preferred),
                "missing": len(missing_preferred),
                "percentage": (
                    round(preferred_percentage, 2)
                    if preferred_percentage is not None
                    else None
                ),
                "contribution": round(
                    preferred_contribution, 2
                ),
            },
        },

        "resume_skills": sorted(resume_skills),
        "required_skills": sorted(required_skills),
        "mandatory_skills": sorted(mandatory_skills),
        "preferred_skills": sorted(preferred_skills),
        "matched_skills": sorted(
            matched_mandatory | matched_preferred
        ),
        "missing_skills": sorted(
            missing_mandatory | missing_preferred
        ),
    }
