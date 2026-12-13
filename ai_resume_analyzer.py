#!/usr/bin/env python3
"""AI Resume Analyzer - score a resume against a job description.

Stdlib only. Run plainly for a demo, or:
    python3 ai_resume_analyzer.py resume.txt job.txt
"""
import re
import sys
from collections import Counter

STOPWORDS = set("""a an the and or of to in for with on at by from as is are was were be been
being have has had will would can could should may might must shall do does did done
you your we our they their he she it its this that these those i me my who whom which
what when where why how all any both each few more most other some such no nor not
only own same so than too very just also into over under again further then once here
there about between through during before after above below up down out off""".split())

SKILL_KEYWORDS = [
    "python", "java", "javascript", "typescript", "sql", "html", "css", "react",
    "node", "django", "flask", "git", "github", "docker", "kubernetes", "aws",
    "azure", "gcp", "machine learning", "deep learning", "data analysis",
    "pandas", "numpy", "tensorflow", "pytorch", "api", "rest", "testing",
    "agile", "linux", "communication", "leadership", "problem solving",
    "project management", "excel", "tableau", "power bi", "statistics",
    "automation", "ci/cd", "mongodb", "postgresql", "mysql",
]

SECTIONS = {
    "contact": ["email", "@", "phone", "linkedin"],
    "summary": ["summary", "profile", "objective", "about"],
    "experience": ["experience", "employment", "work history", "internship"],
    "education": ["education", "degree", "university", "college", "school"],
    "skills": ["skills", "technologies", "tools", "expertise"],
    "projects": ["projects", "portfolio", "built", "developed"],
    "achievements": ["achievements", "awards", "certifications", "honors"],
}

ACTION_VERBS = ["built", "developed", "designed", "led", "created", "improved",
                "automated", "delivered", "launched", "optimized", "managed",
                "implemented", "achieved", "reduced", "increased"]


def extract_keywords(text):
    """Return meaningful keywords (skills first, then frequent words)."""
    lower = text.lower()
    found = [s for s in SKILL_KEYWORDS if s in lower]
    words = [w for w in re.findall(r"[a-z][a-z+#.]{2,}", lower)
             if w not in STOPWORDS]
    frequent = [w for w, c in Counter(words).most_common(40) if c >= 2]
    return found, frequent


def analyze_resume(resume, job_description):
    if not resume.strip() or not job_description.strip():
        raise ValueError("Resume and job description must not be empty.")
    jd_skills, jd_words = extract_keywords(job_description)
    resume_lower = resume.lower()
    matched = [s for s in jd_skills if s in resume_lower]
    missing = [s for s in jd_skills if s not in resume_lower]
    word_matched = [w for w in jd_words if w in resume_lower]

    skill_score = (len(matched) / len(jd_skills) * 100) if jd_skills else 0
    word_score = (len(word_matched) / len(jd_words) * 100) if jd_words else 0
    sections_found = {name: any(k in resume_lower for k in keys)
                      for name, keys in SECTIONS.items()}
    section_score = sum(sections_found.values()) / len(SECTIONS) * 100
    verbs = [v for v in ACTION_VERBS if v in resume_lower]
    numbers = re.findall(r"\d+(?:\.\d+)?\s*(?:%|x|k|users|projects)?", resume)
    word_count = len(resume.split())

    overall = round(0.5 * skill_score + 0.2 * word_score + 0.3 * section_score)
    suggestions = []
    if missing:
        suggestions.append(f"Add missing keywords (if true): {', '.join(missing[:6])}")
    for name, ok in sections_found.items():
        if not ok:
            suggestions.append(f"Add a clear '{name.title()}' section.")
    if len(verbs) < 4:
        suggestions.append("Use more action verbs: built, led, improved, automated...")
    if len(numbers) < 3:
        suggestions.append("Quantify impact with numbers (%, users, time saved).")
    if word_count < 200:
        suggestions.append("Resume looks short - add project/experience detail.")
    elif word_count > 900:
        suggestions.append("Resume looks long - trim to the most relevant points.")
    if not suggestions:
        suggestions.append("Strong match - tailor the summary to this exact role.")

    return {
        "overall_score": overall,
        "skill_match_percent": round(skill_score, 1),
        "matched_skills": matched,
        "missing_skills": missing,
        "sections": sections_found,
        "action_verbs_found": verbs,
        "quantified_points": len(numbers),
        "word_count": word_count,
        "suggestions": suggestions,
    }


def print_report(r):
    print("=" * 56)
    print(f"  OVERALL MATCH SCORE : {r['overall_score']}/100")
    print(f"  Skill keyword match : {r['skill_match_percent']}%")
    print(f"  Resume word count   : {r['word_count']}")
    print("=" * 56)
    print("\nMatched skills :", ", ".join(r["matched_skills"]) or "none")
    print("Missing skills :", ", ".join(r["missing_skills"]) or "none")
    print("\nSections:")
    for name, ok in r["sections"].items():
        print(f"  [{'x' if ok else ' '}] {name.title()}")
    print(f"\nAction verbs: {', '.join(r['action_verbs_found']) or 'none'}")
    print(f"Quantified points: {r['quantified_points']}")
    print("\nSuggestions:")
    for s in r["suggestions"]:
        print(f"  - {s}")


SAMPLE_RESUME = """
Shabd Vyas - AI Engineer
Email: hello@example.com | LinkedIn: linkedin.com/in/shabdvyas
Summary: AI Engineer building practical AI tools and agents in Python.
Experience: Built automation tools and web apps; improved workflows by 40%.
Projects: Developed 50+ Python projects using APIs, Git and GitHub.
Skills: Python, JavaScript, HTML, CSS, Git, GitHub, REST API, automation,
machine learning basics, communication, problem solving.
Education: Grade 10 student, New Look School.
Achievements: Grand Prize Winner, Times of India AI Bootcamp.
"""

SAMPLE_JD = """
We are hiring a Python developer with skills in Python, SQL, Django,
REST API development, Git, Docker, testing and data analysis.
Experience with pandas, machine learning and cloud (AWS) is a plus.
Strong communication and problem solving skills required.
"""


def main(argv):
    if len(argv) == 3:
        try:
            with open(argv[1], encoding="utf-8") as f:
                resume = f.read()
            with open(argv[2], encoding="utf-8") as f:
                jd = f.read()
        except OSError as e:
            print(f"Error reading files: {e}")
            return 1
    else:
        print("Demo mode - analysing a sample resume vs sample job description.\n")
        resume, jd = SAMPLE_RESUME, SAMPLE_JD
    try:
        print_report(analyze_resume(resume, jd))
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
