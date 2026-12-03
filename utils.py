import re
import pandas as pd
from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = {
    "python": ["python"],
    "java": ["java"],
    "sql": ["sql", "mysql", "postgresql", "sqlite"],
    "machine learning": ["machine learning", "ml"],
    "deep learning": ["deep learning"],
    "artificial intelligence": ["artificial intelligence", " ai "],
    "natural language processing": ["natural language processing", "nlp"],
    "data analysis": ["data analysis", "data analytics"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"],
    "power bi": ["power bi"],
    "tableau": ["tableau"],
    "excel": ["excel", "microsoft excel"],
    "statistics": ["statistics", "statistical"],
    "data visualization": ["data visualization", "visualization"],
    "html": ["html"],
    "css": ["css"],
    "javascript": ["javascript"],
    "react": ["react", "react.js"],
    "django": ["django"],
    "flask": ["flask"],
    "fastapi": ["fastapi"],
    "rest api": ["rest api", "restful api"],
    "git": ["git", "github"],
    "docker": ["docker"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure"],
    "mongodb": ["mongodb"],
    "communication": ["communication", "verbal communication"],
    "problem solving": ["problem solving", "analytical skills"],
    "data structures": ["data structures", "dsa"],
    "c++": ["c++"],
    "c": [" c "],
        "langchain": ["langchain"],
    "langgraph": ["langgraph"],
    "generative ai": ["generative ai", "genai"],
    "large language models": ["large language models", "llm"],
    "prompt engineering": ["prompt engineering"],
    "rag": ["rag", "retrieval augmented generation"],
    "fastapi": ["fastapi"],
    "node.js": ["node.js", "nodejs"],
    "typescript": ["typescript"],
    "react": ["react", "react.js"],
    "pyspark": ["pyspark"],
    "snowflake": ["snowflake"],
    "databricks": ["databricks"],
    "bigquery": ["bigquery"],
    "kubernetes": ["kubernetes"],
    "ci/cd": ["ci/cd"],
    "linux": ["linux"],
    "cybersecurity": ["cybersecurity"],
    "powerpoint": ["powerpoint"],
    "data engineering": ["data engineering"],
}

def extract_resume_text(uploaded_file):
    """Extract selectable text from a PDF uploaded to Streamlit."""
    reader = PdfReader(uploaded_file)
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages)

def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def extract_skills(text):
    """Find skills from a small curated dictionary; this can be extended."""
    normalized = " " + clean_text(text) + " "
    found = []
    for skill, aliases in SKILLS.items():
        for alias in aliases:
            alias_norm = " " + clean_text(alias) + " "
            if alias_norm in normalized:
                found.append(skill)
                break
    return sorted(set(found))

def calculate_match(resume_text, job_description, resume_skills, jd_skills):
    matched = sorted(set(resume_skills).intersection(jd_skills))
    missing = sorted(set(jd_skills).difference(resume_skills))
    extra = sorted(set(resume_skills).difference(jd_skills))
    return matched, missing, extra

def calculate_text_similarity(resume_text, job_description):
    """TF-IDF cosine similarity between resume and job description."""
    documents = [clean_text(resume_text), clean_text(job_description)]
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform(documents)
        score = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
        return round(float(score) * 100, 1)
    except ValueError:
        return 0.0

def recommend_jobs(resume_skills, csv_path="jobs.csv"):
    """Rank sample roles by overlap with the user's detected resume skills."""
    try:
        jobs = pd.read_csv(csv_path)
    except FileNotFoundError:
        return pd.DataFrame(columns=["Job Role", "Matching Skills", "Recommendation Score"])
    user_skills = set(resume_skills)
    rows = []
    for _, row in jobs.iterrows():
        required = {s.strip().lower() for s in str(row["Required Skills"]).split(",") if s.strip()}
        common = sorted(user_skills.intersection(required))
        score = round(len(common) / len(required) * 100, 1) if required else 0
        rows.append({
            "Job Role": row["Job Role"],
            "Matching Skills": ", ".join(common) if common else "Build foundational skills",
            "Recommendation Score": score
        })
    result = pd.DataFrame(rows)
    return result.sort_values("Recommendation Score", ascending=False).head(5)
