from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)


def generate_pdf_report(
    resume_name,
    match_score,
    skill_coverage,
    similarity,
    matched_skills,
    missing_skills,
    recommended_jobs
):
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=21,
        textColor=colors.HexColor("#1D4ED8"),
        alignment=TA_CENTER,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#1D4ED8"),
        spaceBefore=14,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    story = []

    # Report title
    story.append(Paragraph("AI RESUME GAP ANALYSIS REPORT", title_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.blue))
    story.append(Spacer(1, 15))

    # Basic information
    story.append(Paragraph(
        f"<b>Resume:</b> {escape(str(resume_name))}", normal_style
    ))
    story.append(Paragraph(
        f"<b>Report Generated:</b> {datetime.now().strftime('%d-%m-%Y %H:%M')}",
        normal_style
    ))

    story.append(Spacer(1, 15))

    # Match summary
    story.append(Paragraph("1. Resume Match Summary", heading_style))

    summary_data = [
        ["Metric", "Result"],
        ["Overall Match Score", f"{match_score}%"],
        ["Skill Coverage", f"{skill_coverage}%"],
        ["Text Similarity", f"{similarity}%"]
    ]

    summary_table = Table(summary_data, colWidths=[3 * inch, 2.5 * inch])

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1D4ED8")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#EFF6FF"))
    ]))

    story.append(summary_table)

    # Matched skills
    story.append(Paragraph("2. Matched Skills", heading_style))

    if matched_skills:
        matched_text = ", ".join(escape(str(s)) for s in matched_skills)
    else:
        matched_text = "No matching skills detected."

    story.append(Paragraph(matched_text, normal_style))

    # Missing skills
    story.append(Paragraph("3. Missing Skills / Skill Gaps", heading_style))

    if missing_skills:
        missing_text = ", ".join(escape(str(s)) for s in missing_skills)
    else:
        missing_text = "No missing skills detected."

    story.append(Paragraph(missing_text, normal_style))

    # Job recommendations
    story.append(Paragraph("4. Recommended Job Roles", heading_style))

    if isinstance(recommended_jobs, pd.DataFrame) and not recommended_jobs.empty:

        job_data = [[
            "Job Role",
            "Matching Skills",
            "Recommendation Score"
        ]]

        for _, row in recommended_jobs.iterrows():
            job_data.append([
                Paragraph(escape(str(row["Job Role"])), normal_style),
                Paragraph(escape(str(row["Matching Skills"])), normal_style),
                f'{row["Recommendation Score"]}%'
            ])

        job_table = Table(
            job_data,
            colWidths=[1.5 * inch, 2.8 * inch, 1.4 * inch],
            repeatRows=1
        )

        job_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1D4ED8")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 7)
        ]))

        story.append(job_table)

    else:
        story.append(Paragraph("No job recommendations available.", normal_style))

    # Suggestions
    story.append(Paragraph("5. Improvement Suggestions", heading_style))

    suggestions = [
        "Focus on developing the missing skills relevant to your target job.",
        "Add practical projects demonstrating your technical knowledge.",
        "Include measurable project outcomes wherever possible.",
        "Tailor your resume to the requirements of each job description.",
        "Only list skills and experience you genuinely possess."
    ]

    for suggestion in suggestions:
        story.append(Paragraph(
            f"&bull; {escape(suggestion)}",
            normal_style
        ))
        story.append(Spacer(1, 5))

    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "Generated by AI Resume Gap Analyzer | "
        "This report provides an indicative analysis and is not a hiring decision.",
        styles["Italic"]
    ))

    document.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
