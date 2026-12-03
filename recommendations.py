def generate_suggestions(missing_skills, matched_skills):

    suggestions = []

    if missing_skills:

        suggestions.append(
            "Focus on learning these missing skills: "
            + ", ".join(missing_skills)
        )

        suggestions.append(
            "Build practical projects using the missing skills."
        )

        suggestions.append(
            "Add relevant certifications after completing training."
        )

    if matched_skills:

        suggestions.append(
            "Highlight your matching skills in your resume summary."
        )

        suggestions.append(
            "Demonstrate these skills through your project experience."
        )

    suggestions.append(
        "Use measurable achievements in your resume wherever possible."
    )

    suggestions.append(
        "Customize your resume for every job application."
    )

    return suggestions