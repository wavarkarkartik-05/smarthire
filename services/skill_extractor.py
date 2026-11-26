"""Finds skills in text using a curated skills dictionary.

How it works (simple, explainable "rule-based NLP"):
  1. SKILL_ALIASES maps a clean skill name to the different ways people write it.
  2. We turn each alias into a regular expression with word boundaries.
  3. If any alias appears in the text, we report the clean skill name.

Why not machine learning here? A dictionary is predictable, fast and easy to debug.
Limitation: it only finds skills that are in the dictionary. Add more below.
"""
import re

SKILL_ALIASES = {
    # Languages
    "Python": ["python"],
    "Java": ["java"],
    "JavaScript": ["javascript", "js", "ecmascript"],
    "TypeScript": ["typescript"],
    "C++": ["c++"],
    "C#": ["c#"],
    "Go": ["golang"],
    "R": ["r programming"],
    # Databases
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "SQLite": ["sqlite"],
    "MongoDB": ["mongodb", "mongo"],
    # Web
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "React": ["react", "reactjs", "react.js"],
    "Angular": ["angular"],
    "Node.js": ["node.js", "nodejs"],
    "Django": ["django"],
    "Flask": ["flask"],
    "FastAPI": ["fastapi"],
    "Streamlit": ["streamlit"],
    "Spring Boot": ["spring boot", "springboot"],
    "REST API": ["rest api", "rest apis", "restful api", "restful apis", "restful"],
    # Data and AI
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning"],
    "NLP": ["nlp", "natural language processing"],
    "Computer Vision": ["computer vision"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Scikit-learn": ["scikit-learn", "scikit learn", "sklearn"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Keras": ["keras"],
    "Data Analysis": ["data analysis", "data analytics", "data analyst"],
    "Data Visualization": ["data visualization", "data visualisation"],
    "Matplotlib": ["matplotlib"],
    "Statistics": ["statistics", "statistical analysis"],
    "Power BI": ["power bi", "powerbi"],
    "Tableau": ["tableau"],
    "Excel": ["excel", "ms excel", "microsoft excel"],
    # DevOps and cloud
    "Git": ["git"],
    "GitHub": ["github"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "Jenkins": ["jenkins"],
    "Terraform": ["terraform"],
    "CI/CD": ["ci/cd", "ci cd", "continuous integration"],
    "Prometheus": ["prometheus"],
    "Grafana": ["grafana"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "GCP": ["gcp", "google cloud"],
    "Linux": ["linux"],
    # Engineering fundamentals
    "Data Structures": ["data structures"],
    "Algorithms": ["algorithms"],
    "OOP": ["oop", "object oriented programming", "object-oriented programming"],
    "System Design": ["system design"],
    "Microservices": ["microservices"],
    "Unit Testing": ["unit testing", "pytest", "unittest"],
    "Agile": ["agile", "scrum"],
    # Soft skills
    "Communication": ["communication"],
    "Problem Solving": ["problem solving", "problem-solving"],
    "Teamwork": ["teamwork"],
}

ALL_SKILLS = sorted(SKILL_ALIASES)


def _build_pattern(alias: str) -> re.Pattern:
    """Match the alias only as a whole word.

    The lookarounds say: the characters before/after must not be a letter, digit, '+' or '#'.
    That is why "java" does NOT match inside "javascript", but "c++" still works.
    """
    return re.compile(
        r"(?<![A-Za-z0-9+#])" + re.escape(alias) + r"(?![A-Za-z0-9+#])",
        flags=re.IGNORECASE,
    )


# Compile every regex once when the module loads (faster than rebuilding per resume).
_PATTERNS = {
    skill: [_build_pattern(alias) for alias in aliases]
    for skill, aliases in SKILL_ALIASES.items()
}

# Reverse lookup: "sklearn" -> "Scikit-learn". Used to clean what people type.
_ALIAS_TO_SKILL = {skill.lower(): skill for skill in SKILL_ALIASES}
for _skill, _aliases in SKILL_ALIASES.items():
    for _alias in _aliases:
        _ALIAS_TO_SKILL.setdefault(_alias.lower(), _skill)


def extract_skills(text: str) -> list[str]:
    """Return the clean skill names found in `text`, in dictionary order."""
    found = []
    for skill, patterns in _PATTERNS.items():
        if any(pattern.search(text) for pattern in patterns):
            found.append(skill)
    return found


def normalize_skill(raw: str) -> str:
    """Turn 'sklearn' or ' Postgres ' into the canonical name, else keep what was typed."""
    cleaned = raw.strip()
    return _ALIAS_TO_SKILL.get(cleaned.lower(), cleaned)


def parse_skill_list(text: str) -> list[str]:
    """Split 'Python, sql; Excel' into ['Python', 'SQL', 'Excel'] (no duplicates)."""
    skills, seen = [], set()
    for part in re.split(r"[,;\n]", text or ""):
        if not part.strip():
            continue
        skill = normalize_skill(part)
        if skill.casefold() not in seen:
            seen.add(skill.casefold())
            skills.append(skill)
    return skills


def skills_to_text(skills: list[str]) -> str:
    """Opposite of parse_skill_list: ['Python', 'SQL'] -> 'Python, SQL' (what we store in the DB)."""
    return ", ".join(parse_skill_list(", ".join(skills)))
