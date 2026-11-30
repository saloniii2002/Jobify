"""
PDF Text Extraction Service using PyMuPDF (fitz).
Extracts raw text, detects scanned documents, and performs heuristic extraction of
contact info, technical skills, education, experience, projects, and certifications.
"""
import os
import re
from typing import Dict, Any, List, Optional
import pymupdf

# Common technical skills dictionary for heuristic matching
COMMON_TECH_SKILLS = [
    # Languages
    "Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "C", "Go", "Golang",
    "Rust", "Ruby", "PHP", "Swift", "Kotlin", "Scala", "R", "SQL", "HTML", "HTML5",
    "CSS", "CSS3", "Bash", "Shell",
    # Frameworks & Libraries
    "FastAPI", "Django", "Flask", "React", "React.js", "Next.js", "Vue", "Vue.js",
    "Angular", "Express", "Express.js", "Node.js", "Spring", "Spring Boot", ".NET",
    "Tailwind CSS", "Bootstrap", "PyTorch", "TensorFlow", "Keras", "Scikit-Learn",
    "Pandas", "NumPy", "OpenCV", "Hugging Face", "LangChain", "spaCy", "NLTK",
    # Databases & Caching
    "MySQL", "PostgreSQL", "SQLite", "MongoDB", "Redis", "Elasticsearch", "Cassandra",
    "DynamoDB", "Oracle", "Firebase", "Supabase", "SQLAlchemy", "Prisma",
    # Cloud, DevOps & Tools
    "Docker", "Kubernetes", "AWS", "Amazon Web Services", "Azure", "GCP", "Google Cloud",
    "Git", "GitHub", "GitLab", "CI/CD", "Linux", "Unix", "Nginx", "Apache", "Kafka",
    "RabbitMQ", "GraphQL", "REST", "RESTful APIs", "Microservices", "Terraform",
    # AI/ML & Data
    "Machine Learning", "Deep Learning", "Natural Language Processing", "NLP",
    "Computer Vision", "LLMs", "Generative AI", "Data Analysis", "Data Science",
]

COMMON_SOFT_SKILLS = [
    "Problem Solving", "Communication", "Teamwork", "Collaboration", "Leadership",
    "Time Management", "Critical Thinking", "Adaptability", "Agile", "Scrum",
]


class PDFExtractionError(Exception):
    """Custom exception raised when PDF parsing fails."""
    pass


def extract_raw_text(file_path: str) -> Dict[str, Any]:
    """
    Open PDF with PyMuPDF, extract text from each page, and detect scanned/empty PDFs.
    
    Returns:
        dict: {
            "raw_text": str,
            "page_count": int,
            "is_scanned": bool,
            "is_empty": bool,
            "metadata": dict
        }
    """
    if not os.path.exists(file_path):
        raise PDFExtractionError(f"File not found: {file_path}")

    file_size = os.path.getsize(file_path)
    if file_size == 0:
        raise PDFExtractionError("PDF file is empty (0 bytes)")

    try:
        doc = pymupdf.open(file_path)
    except Exception as exc:
        raise PDFExtractionError(f"Corrupted or invalid PDF file: {exc}") from exc

    try:
        page_count = doc.page_count
        if page_count == 0:
            raise PDFExtractionError("PDF document has 0 pages")

        pages_text = []
        for page_num in range(page_count):
            page = doc[page_num]
            text = page.get_text("text")
            if text:
                pages_text.append(text)

        full_text = "\n".join(pages_text).strip()
        metadata = doc.metadata or {}

        # Detect scanned/image-only PDFs (no or extremely sparse selectable text)
        alphanumeric_count = len(re.findall(r"[a-zA-Z0-9]", full_text))
        is_scanned = False
        is_empty = False

        if not full_text or alphanumeric_count == 0:
            is_empty = True
            is_scanned = True
        elif alphanumeric_count < 40 and page_count >= 1:
            is_scanned = True

        return {
            "raw_text": full_text,
            "page_count": page_count,
            "is_scanned": is_scanned,
            "is_empty": is_empty,
            "metadata": {
                "title": metadata.get("title") or None,
                "author": metadata.get("author") or None,
                "creator": metadata.get("creator") or None,
            },
        }
    finally:
        doc.close()


def extract_contact_info(text: str) -> Dict[str, Optional[str]]:
    """Extract candidate contact details from raw text using regex patterns."""
    contact: Dict[str, Optional[str]] = {
        "full_name": None,
        "email": None,
        "phone": None,
        "linkedin_url": None,
        "github_url": None,
        "location": None,
    }

    # Email
    email_match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
    if email_match:
        contact["email"] = email_match.group(0).rstrip(".")

    # Phone
    phone_match = re.search(
        r"(?:(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}|\+?\d{10,12})",
        text,
    )
    if phone_match:
        contact["phone"] = phone_match.group(0).strip()

    # LinkedIn URL
    linkedin_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/([a-zA-Z0-9_-]+)", text, re.IGNORECASE)
    if linkedin_match:
        contact["linkedin_url"] = f"https://linkedin.com/in/{linkedin_match.group(1)}"

    # GitHub URL
    github_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/([a-zA-Z0-9_-]+)", text, re.IGNORECASE)
    if github_match:
        username = github_match.group(1)
        if username.lower() not in ["pulls", "issues", "marketplace", "explore"]:
            contact["github_url"] = f"https://github.com/{username}"

    # Candidate Name (heuristic: first non-empty line of the resume that doesn't look like contact/header)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for line in lines[:5]:
        if (
            "@" not in line
            and "http" not in line.lower()
            and "resume" not in line.lower()
            and "curriculum" not in line.lower()
            and len(line.split()) <= 4
            and re.match(r"^[A-Za-z\s.'-]+$", line)
        ):
            contact["full_name"] = line
            break

    return contact


def extract_skills_heuristic(text: str) -> Dict[str, List[str]]:
    """Extract technical and soft skills by matching against comprehensive skill catalogs."""
    tech_skills_found = set()
    soft_skills_found = set()

    for skill in COMMON_TECH_SKILLS:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text, re.IGNORECASE):
            tech_skills_found.add(skill)

    for skill in COMMON_SOFT_SKILLS:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text, re.IGNORECASE):
            soft_skills_found.add(skill)

    # Group technical skills by category
    languages = [s for s in tech_skills_found if s in [
        "Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "C", "Go", "Golang",
        "Rust", "Ruby", "PHP", "Swift", "Kotlin", "Scala", "R", "SQL", "HTML", "HTML5",
        "CSS", "CSS3", "Bash", "Shell",
    ]]
    frameworks = [s for s in tech_skills_found if s in [
        "FastAPI", "Django", "Flask", "React", "React.js", "Next.js", "Vue", "Vue.js",
        "Angular", "Express", "Express.js", "Node.js", "Spring", "Spring Boot", ".NET",
        "Tailwind CSS", "Bootstrap", "PyTorch", "TensorFlow", "Keras", "Scikit-Learn",
        "Pandas", "NumPy", "OpenCV", "Hugging Face", "LangChain", "spaCy", "NLTK",
    ]]
    databases = [s for s in tech_skills_found if s in [
        "MySQL", "PostgreSQL", "SQLite", "MongoDB", "Redis", "Elasticsearch", "Cassandra",
        "DynamoDB", "Oracle", "Firebase", "Supabase", "SQLAlchemy", "Prisma",
    ]]
    tools = [s for s in tech_skills_found if s not in languages and s not in frameworks and s not in databases]

    return {
        "technical_skills": sorted(list(tech_skills_found)),
        "soft_skills": sorted(list(soft_skills_found)),
        "skills_by_category": {
            "Languages": sorted(languages),
            "Frameworks & Libraries": sorted(frameworks),
            "Databases": sorted(databases),
            "Tools & Platforms": sorted(tools),
        },
    }


def extract_sections_heuristic(text: str) -> Dict[str, Any]:
    """Extract education, experience, projects, and certifications using section markers."""
    sections: Dict[str, List[Dict[str, Any]]] = {
        "education": [],
        "experience": [],
        "projects": [],
        "certifications": [],
    }

    # Split lines and identify sections
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    current_section = None
    section_buffers: Dict[str, List[str]] = {
        "education": [],
        "experience": [],
        "projects": [],
        "certifications": [],
        "other": [],
    }

    for line in lines:
        upper = line.upper()
        if any(h in upper for h in ["EDUCATION", "ACADEMIC BACKGROUND", "QUALIFICATIONS"]):
            current_section = "education"
        elif any(h in upper for h in ["EXPERIENCE", "WORK HISTORY", "EMPLOYMENT"]):
            current_section = "experience"
        elif any(h in upper for h in ["PROJECTS", "ACADEMIC PROJECTS", "KEY PROJECTS"]):
            current_section = "projects"
        elif any(h in upper for h in ["CERTIFICATIONS", "CERTIFICATES", "LICENSES"]):
            current_section = "certifications"
        elif any(h in upper for h in ["SKILLS", "SUMMARY", "OBJECTIVE", "PUBLICATIONS"]):
            current_section = "other"
        else:
            if current_section and current_section in section_buffers:
                section_buffers[current_section].append(line)

    # Process Education lines
    if section_buffers["education"]:
        edu_text = " ".join(section_buffers["education"])
        degree_match = re.search(r"(B\.?Tech|Bachelor|M\.?Tech|Master|B\.?S\.?|M\.?S\.?|Diploma|Ph\.?D)[\w\s,.-]+", edu_text, re.IGNORECASE)
        sections["education"].append({
            "institution": section_buffers["education"][0] if section_buffers["education"] else "University / College",
            "degree": degree_match.group(0).strip() if degree_match else "Bachelor's Degree",
            "field_of_study": "Computer Science / Engineering",
            "details": section_buffers["education"][:4],
        })

    # Process Experience lines
    if section_buffers["experience"]:
        sections["experience"].append({
            "company": section_buffers["experience"][0] if section_buffers["experience"] else "Technology Company",
            "title": "Software Engineer / Developer",
            "description": " ".join(section_buffers["experience"][:3]),
            "highlights": section_buffers["experience"][1:6],
        })

    # Process Projects
    if section_buffers["projects"]:
        for p_line in section_buffers["projects"][:3]:
            if len(p_line) > 5:
                sections["projects"].append({
                    "name": p_line.split(":")[0].strip() if ":" in p_line else p_line[:40],
                    "description": p_line,
                    "technologies": [s for s in COMMON_TECH_SKILLS if s.lower() in p_line.lower()],
                })

    # Process Certifications
    if section_buffers["certifications"]:
        sections["certifications"] = section_buffers["certifications"][:5]

    return sections


def generate_ats_suggestions(text: str, skills: List[str]) -> List[str]:
    """Generate intelligent ATS and resume improvement recommendations."""
    suggestions = []

    if len(skills) < 5:
        suggestions.append("Add more specific technical skills, libraries, and frameworks to improve automated keyword matching.")
    elif len(skills) >= 10:
        suggestions.append(f"Strong technical keyword footprint detected with {len(skills)} recognized technologies.")

    if not re.search(r"\b(metrics|increased|improved|reduced|optimized|achieved|built|delivered|accelerated)\b", text, re.IGNORECASE):
        suggestions.append("Quantify your experience bullet points with measurable impact metrics (e.g., 'improved latency by 35%', 'reduced costs by 20%').")

    if not re.search(r"github\.com", text, re.IGNORECASE):
        suggestions.append("Include your GitHub profile link to showcase live project source code and engineering contributions.")

    if not re.search(r"linkedin\.com", text, re.IGNORECASE):
        suggestions.append("Include your LinkedIn profile link to establish professional credibility.")

    if len(text.split()) < 200:
        suggestions.append("Your resume content is relatively brief. Expand upon project architectures and key technical responsibilities.")

    # Always ensure at least 3 actionable recommendations
    default_tips = [
        "Use active action verbs (Engineered, Architected, Designed, Deployed) at the start of each bullet point.",
        "Ensure consistent date formatting across all education and experience entries (e.g., MMM YYYY).",
        "Group your technical skills into clear categories (Languages, Frameworks, Cloud, Databases) for readability.",
    ]
    for tip in default_tips:
        if len(suggestions) < 3 and tip not in suggestions:
            suggestions.append(tip)

    return suggestions
