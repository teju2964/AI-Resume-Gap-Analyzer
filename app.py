
import streamlit as st
import pandas as pd
import plotly.express as px
import re
import io

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Resume Gap Analyzer",
    page_icon="📄",
    layout="wide"
)


# --------------------------------------------------
# SKILL DICTIONARY
# --------------------------------------------------

SKILL_DICTIONARY = [
    "python", "java", "c++", "c", "javascript", "typescript",
    "html", "css", "react", "angular", "node.js", "fastapi",
    "django", "flask", "sql", "mysql", "mongodb",
    "postgresql", "database", "excel", "power bi", "tableau",
    "pandas", "numpy", "matplotlib", "seaborn",
    "machine learning", "deep learning", "artificial intelligence",
    "data science", "data analysis", "data visualization",
    "natural language processing", "nlp", "tensorflow",
    "pytorch", "scikit-learn", "keras", "opencv",
    "generative ai", "gen ai", "llm", "langchain",
    "langgraph", "rag", "mcp", "openai", "anthropic",
    "prompt engineering", "api", "rest api",
    "aws", "azure", "google cloud", "docker",
    "kubernetes", "git", "github", "linux",
    "cybersecurity", "network security", "ethical hacking",
    "data engineering", "spark", "pyspark",
    "databricks", "snowflake", "bigquery",
    "statistics", "data structures", "algorithms",
    "object oriented programming", "oop",
    "communication", "problem solving"
]


# --------------------------------------------------
# EXTRACT TEXT FROM PDF
# --------------------------------------------------

def extract_text_from_pdf(uploaded_file):

    reader = PdfReader(uploaded_file)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


# --------------------------------------------------
# EXTRACT SKILLS
# --------------------------------------------------

def extract_skills(text):

    if not text:
        return []

    text = text.lower()

    detected_skills = []

    for skill in SKILL_DICTIONARY:

        pattern = r"(?<!\w)" + re.escape(skill.lower()) + r"(?!\w)"

        if re.search(pattern, text):
            detected_skills.append(skill)

    return sorted(set(detected_skills))


# --------------------------------------------------
# CALCULATE SKILL MATCHING
# --------------------------------------------------

def calculate_match(resume_text, job_description):

    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(job_description)

    matched = [
        skill for skill in jd_skills
        if skill in resume_skills
    ]

    missing = [
        skill for skill in jd_skills
        if skill not in resume_skills
    ]

    extra = [
        skill for skill in resume_skills
        if skill not in jd_skills
    ]

    if len(jd_skills) > 0:
        skill_coverage = (
            len(matched) / len(jd_skills)
        ) * 100
    else:
        skill_coverage = 0

    return (
        resume_skills,
        jd_skills,
        matched,
        missing,
        extra,
        skill_coverage
    )


# --------------------------------------------------
# CALCULATE RESUME AND JD SIMILARITY
# --------------------------------------------------

def calculate_similarity(resume_text, job_description):

    if not resume_text.strip() or not job_description.strip():
        return 0

    try:

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        vectors = vectorizer.fit_transform([
            resume_text,
            job_description
        ])

        similarity = cosine_similarity(
            vectors[0:1],
            vectors[1:2]
        )[0][0]

        return round(similarity * 100, 2)

    except ValueError:
        return 0


# --------------------------------------------------
# RECOMMEND JOBS
# --------------------------------------------------

def recommend_jobs(resume_skills):

    job_database = [

        {
            "Job Role": "Python Developer",
            "Required Skills": "python, django, flask, sql, api"
        },

        {
            "Job Role": "Data Analyst",
            "Required Skills": "python, sql, excel, power bi, tableau"
        },

        {
            "Job Role": "Data Scientist",
            "Required Skills": "python, machine learning, pandas, numpy, statistics"
        },

        {
            "Job Role": "Machine Learning Engineer",
            "Required Skills": "python, machine learning, deep learning, tensorflow, pytorch"
        },

        {
            "Job Role": "AI Engineer",
            "Required Skills": "python, generative ai, llm, langchain, rag"
        },

        {
            "Job Role": "Data Engineer",
            "Required Skills": "python, sql, spark, pyspark, databricks"
        },

        {
            "Job Role": "Frontend Developer",
            "Required Skills": "html, css, javascript, react, typescript"
        },

        {
            "Job Role": "Backend Developer",
            "Required Skills": "python, java, fastapi, django, sql, api"
        },

        {
            "Job Role": "Cybersecurity Analyst",
            "Required Skills": "cybersecurity, network security, linux, ethical hacking"
        }

    ]

    results = []

    resume_skills = set(resume_skills)

    for job in job_database:

        required = [
            skill.strip()
            for skill in job["Required Skills"].split(",")
        ]

        matched = [
            skill for skill in required
            if skill in resume_skills
        ]

        if len(required) > 0:

            match_percentage = (
                len(matched) / len(required)
            ) * 100

        else:
            match_percentage = 0

        results.append({

            "Job Role": job["Job Role"],

            "Match Percentage": round(
                match_percentage, 1
            ),

            "Matched Skills": ", ".join(matched)

        })

    jobs_df = pd.DataFrame(results)

    jobs_df = jobs_df.sort_values(
        by="Match Percentage",
        ascending=False
    )

    return jobs_df.reset_index(drop=True)


# --------------------------------------------------
# PERSONALIZED RESUME IMPROVEMENTS
# --------------------------------------------------

def generate_suggestions(missing, matched):

    suggestions = []

    if missing:

        suggestions.append(
            "Learn and practice the missing skills "
            "that are genuinely relevant to your target role."
        )

        suggestions.append(
            "Consider adding projects that demonstrate "
            "one or two of the missing skills."
        )

        suggestions.append(
            "Include relevant keywords from the job "
            "description where they accurately reflect your experience."
        )

    if matched:

        suggestions.append(
            "Highlight your matched skills in your "
            "professional summary and project descriptions."
        )

    suggestions.append(
        "Use measurable achievements in your resume "
        "where you can support them with real results."
    )

    suggestions.append(
        "Keep your resume clear, concise and tailored "
        "to the position you are applying for."
    )

    suggestions.append(
        "Never add skills or work experience that you "
        "do not actually possess."
    )

    return suggestions


# --------------------------------------------------
# GENERATE PDF REPORT
# --------------------------------------------------

def generate_pdf_report(
    resume_name,
    match_score,
    skill_coverage,
    similarity,
    matched_skills,
    missing_skills,
    recommended_jobs
):

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            "<b>AI Resume Gap Analyzer</b>",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            "<b>Resume:</b> " + resume_name,
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            "<b>Analysis Summary</b>",
            styles["Heading2"]
        )
    )

    summary_data = [
        ["Metric", "Result"],
        ["Skill Coverage", f"{skill_coverage:.1f}%"],
        ["Resume-JD Similarity", f"{similarity:.1f}%"],
        ["Overall Match Score", f"{match_score:.1f}%"]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[250, 180]
    )

    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8)
        ])
    )

    elements.append(summary_table)

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            "<b>Matched Skills</b>",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            ", ".join(matched_skills) if matched_skills else "None detected",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            "<b>Missing Skills</b>",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            ", ".join(missing_skills) if missing_skills else "None detected",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            "<b>Recommended Jobs</b>",
            styles["Heading2"]
        )
    )

    job_data = [
        ["Job Role", "Match %"]
    ]

    for _, row in recommended_jobs.head(10).iterrows():

        job_data.append([
            str(row["Job Role"]),
            str(row["Match Percentage"]) + "%"
        ])

    job_table = Table(
        job_data,
        colWidths=[300, 130]
    )

    job_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8)
        ])
    )

    elements.append(job_table)

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            "<b>Personalized Improvement Suggestions</b>",
            styles["Heading2"]
        )
    )

    suggestions = generate_suggestions(
        missing_skills,
        matched_skills
    )

    for suggestion in suggestions:

        elements.append(
            Paragraph(
                "&#8226; " + suggestion,
                styles["Normal"]
            )
        )

        elements.append(Spacer(1, 6))

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            "Generated by AI Resume Gap Analyzer",
            styles["Italic"]
        )
    )

    document.build(elements)

    buffer.seek(0)

    return buffer.getvalue()


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

st.title("📄 AI Resume Gap Analyzer")

st.write(
    "Analyze your resume against a job description, "
    "identify missing skills and discover suitable jobs."
)

st.divider()


# --------------------------------------------------
# RESUME UPLOAD
# --------------------------------------------------

st.subheader("📤 Upload Your Resume")

uploaded_file = st.file_uploader(
    "Upload your resume in PDF format",
    type=["pdf"]
)


# --------------------------------------------------
# JOB DESCRIPTION
# --------------------------------------------------

st.subheader("📋 Job Description")

job_description = st.text_area(
    "Paste the job description here",
    height=200,
    placeholder="Paste the complete job description..."
)


# --------------------------------------------------
# ANALYZE BUTTON
# --------------------------------------------------

if st.button(
    "🚀 Analyze Resume",
    use_container_width=True
):

    if uploaded_file is None:

        st.error("Please upload your resume first.")

    elif not job_description.strip():

        st.error("Please enter a job description.")

    else:

        try:

            with st.spinner("Analyzing your resume..."):

                # Extract resume text

                resume_text = extract_text_from_pdf(
                    uploaded_file
                )

                if not resume_text.strip():

                    st.error(
                        "No readable text found in your PDF. "
                        "Please upload a text-based PDF."
                    )

                    st.stop()

                # Extract skills

                (
                    resume_skills,
                    jd_skills,
                    matched,
                    missing,
                    extra,
                    skill_coverage
                ) = calculate_match(
                    resume_text,
                    job_description
                )

                # Calculate similarity

                similarity = calculate_similarity(
                    resume_text,
                    job_description
                )

                # Overall match score

                overall_score = round(
                    (skill_coverage * 0.7) +
                    (similarity * 0.3),
                    1
                )

                # Recommend jobs

                jobs = recommend_jobs(
                    resume_skills
                )

                # Generate suggestions

                suggestions = generate_suggestions(
                    missing,
                    matched
                )

                # Save results for display after reruns

                st.session_state["analysis"] = {

                    "resume_name": uploaded_file.name,
                    "resume_text": resume_text,
                    "resume_skills": resume_skills,
                    "jd_skills": jd_skills,
                    "matched": matched,
                    "missing": missing,
                    "extra": extra,
                    "skill_coverage": skill_coverage,
                    "similarity": similarity,
                    "overall_score": overall_score,
                    "jobs": jobs,
                    "suggestions": suggestions

                }

        except Exception as e:

            st.error(f"Analysis failed: {e}")


# --------------------------------------------------
# DISPLAY ANALYSIS RESULTS
# --------------------------------------------------

if "analysis" in st.session_state:

    result = st.session_state["analysis"]

    resume_skills = result["resume_skills"]
    jd_skills = result["jd_skills"]
    matched = result["matched"]
    missing = result["missing"]
    extra = result["extra"]
    skill_coverage = result["skill_coverage"]
    similarity = result["similarity"]
    overall_score = result["overall_score"]
    jobs = result["jobs"]
    resume_text = result["resume_text"]
    suggestions = result["suggestions"]


    st.divider()

    st.header("📊 Resume Analysis Results")


    # SCORE METRICS

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Overall Match Score",
        f"{overall_score}%"
    )

    col2.metric(
        "Skill Coverage",
        f"{skill_coverage:.1f}%"
    )

    col3.metric(
        "Resume-JD Similarity",
        f"{similarity:.1f}%"
    )


    # MATCHED SKILLS

    st.subheader("✅ Matched Skills")

    if matched:

        st.success(", ".join(matched))

    else:

        st.info("No matching skills detected.")


    # MISSING SKILLS

    st.subheader("❌ Missing Skills")

    if missing:

        st.warning(", ".join(missing))

    else:

        st.success("No missing skills detected.")


    # EXTRA SKILLS

    st.subheader("⭐ Additional Resume Skills")

    if extra:

        st.write(", ".join(extra))

    else:

        st.info("No additional skills detected.")


    # PIE CHART

    st.subheader("📈 Skill Coverage Chart")

    if jd_skills:

        chart_df = pd.DataFrame({

            "Category": ["Matched", "Missing"],

            "Count": [
                len(matched),
                len(missing)
            ]

        })

        fig = px.pie(
            chart_df,
            names="Category",
            values="Count",
            hole=0.55,
            title="Required Skill Coverage"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.warning(
            "No skills from the built-in skill dictionary "
            "were detected in the job description."
        )


    # RECOMMENDED JOBS

    st.subheader("💼 Recommended Jobs")

    if not jobs.empty:

        st.dataframe(
            jobs,
            use_container_width=True,
            hide_index=True
        )

        csv_data = jobs.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Download Job Recommendations CSV",
            data=csv_data,
            file_name="job_recommendations.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:

        st.info("No job recommendations available.")


    # PERSONALIZED SUGGESTIONS

    st.subheader("🚀 Personalized Resume Improvement")

    for suggestion in suggestions:

        st.info(suggestion)


    # PDF REPORT DOWNLOAD

    st.subheader("📥 Download Your Analysis Report")

    pdf_report = generate_pdf_report(

        resume_name=result["resume_name"],

        match_score=overall_score,

        skill_coverage=skill_coverage,

        similarity=similarity,

        matched_skills=matched,

        missing_skills=missing,

        recommended_jobs=jobs

    )

    st.download_button(

        label="📄 Download PDF Report",

        data=pdf_report,

        file_name="AI_Resume_Gap_Analysis_Report.pdf",

        mime="application/pdf",

        use_container_width=True

    )


    # EXTRACTED TEXT

    with st.expander("View Extracted Resume Text"):

        st.text(resume_text[:12000])


    # DETECTED SKILLS

    with st.expander("View Detected Skills"):

        st.write("Resume Skills:", resume_skills)

        st.write("Job Description Skills:", jd_skills)


    st.divider()

    st.caption(
        "Built with Python, Streamlit, NLP, Scikit-learn, "
        "Pandas, Plotly, PyPDF and ReportLab."
    )
