
"""
It will:
- Create a professional, structured PDF report.
- Include the weighted match score and score breakdown.
- Separate mandatory and preferred skill comparisons.
- Include Groq's AI-generated assessment and suggestions.
- Return PDF bytes without saving the report to disk.
"""

from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)


def generate_analysis_report(analysis: dict) -> bytes:
    """
    Generate a downloadable PDF resume analysis report.
    The PDF is generated in memory and is not saved on disk.
    """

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
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=28,
        textColor=colors.HexColor("#263B63"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.grey,
        alignment=TA_CENTER,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#263B63"),
        spaceBefore=14,
        spaceAfter=8
    )

    normal_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        "ReportBullet",
        parent=normal_style,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=5
    )

    score_style = ParagraphStyle(
        "Score",
        parent=styles["Heading1"],
        fontSize=25,
        textColor=colors.HexColor("#287A58"),
        alignment=TA_CENTER
    )

    story = []

    def add_paragraph(text, style=normal_style):
        safe_text = escape(str(text))
        story.append(Paragraph(safe_text, style))

    def add_section(title):
        story.append(Paragraph(title, heading_style))

    def add_list(items):
        if not items:
            add_paragraph("No information available.")
            return

        for item in items:
            add_paragraph(
                f"&#8226; {escape(str(item))}",
                bullet_style
            )

    def add_skill_table(title, skills, breakdown):
        """Display a skill category and its matching statistics."""

        add_section(title)

        weight = breakdown.get("weight", 0)
        total = breakdown.get("total", 0)
        matched = breakdown.get("matched", 0)
        missing = breakdown.get("missing", 0)
        percentage = breakdown.get("percentage")
        contribution = breakdown.get("contribution", 0)

        percentage_text = (
            f"{percentage}%"
            if percentage is not None
            else "N/A"
        )

        if total == 0:
            add_paragraph("No skills identified in this category.")
            return

        table_data = [
            [
                Paragraph("<b>Metric</b>", normal_style),
                Paragraph("<b>Value</b>", normal_style)
            ],
            ["Weight", f"{weight}%"],
            ["Total Skills", str(total)],
            ["Matched Skills", str(matched)],
            ["Missing Skills", str(missing)],
            ["Match Percentage", percentage_text],
            ["Score Contribution", f"{contribution}%"]
        ]

        table = Table(
            table_data,
            colWidths=[170, 305]
        )

        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#E9EFF8")),
                ("TEXTCOLOR", (0, 0), (-1, 0),
                 colors.HexColor("#263B63")),
                ("GRID", (0, 0), (-1, -1), 0.5,
                 colors.HexColor("#DCE3ED")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
            ])
        )

        story.append(table)
        story.append(Spacer(1, 8))

        add_paragraph(
            f"Skills: {', '.join(skills) if skills else 'None'}"
        )

    # Report title
    story.append(
        Paragraph("HireSense AI", title_style)
    )

    story.append(
        Paragraph(
            "Resume Analysis and Job Matching Report",
            subtitle_style
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#DCE3ED")
        )
    )

    story.append(Spacer(1, 15))

    # Basic information
    filename = analysis.get("filename", "Resume")

    add_paragraph(f"Resume: {filename}")

    add_paragraph(
        f"Report generated: "
        f"{datetime.now().strftime('%d %B %Y, %I:%M %p')}"
    )

    # Overall match score
    add_section("Overall Weighted Skill Match")

    match_score = analysis.get("match_score", 0)

    story.append(
        Paragraph(f"{match_score}%", score_style)
    )

    story.append(Spacer(1, 5))

    add_paragraph(
        "Scoring method: Weighted technical skill matching"
    )

    # Score breakdown
    score_breakdown = analysis.get("score_breakdown", {})

    mandatory_breakdown = score_breakdown.get(
        "mandatory", {}
    )

    preferred_breakdown = score_breakdown.get(
        "preferred", {}
    )

    add_skill_table(
        "Mandatory Skills Breakdown",
        analysis.get("mandatory_skills", []),
        mandatory_breakdown
    )

    add_skill_table(
        "Preferred Skills Breakdown",
        analysis.get("preferred_skills", []),
        preferred_breakdown
    )

    # Overall skill comparison
    add_section("Overall Skill Comparison")

    matched_skills = analysis.get("matched_skills", [])
    missing_skills = analysis.get("missing_skills", [])
    required_skills = analysis.get("required_skills", [])
    resume_skills = analysis.get("resume_skills", [])

    table_data = [
        [
            Paragraph("<b>Category</b>", normal_style),
            Paragraph("<b>Skills</b>", normal_style)
        ],
        [
            Paragraph("Matched Skills", normal_style),
            Paragraph(
                escape(", ".join(matched_skills) or "None"),
                normal_style
            )
        ],
        [
            Paragraph("Missing Skills", normal_style),
            Paragraph(
                escape(", ".join(missing_skills) or "None"),
                normal_style
            )
        ],
        [
            Paragraph("Required Skills", normal_style),
            Paragraph(
                escape(", ".join(required_skills) or "None"),
                normal_style
            )
        ],
        [
            Paragraph("Resume Skills", normal_style),
            Paragraph(
                escape(", ".join(resume_skills) or "None"),
                normal_style
            )
        ]
    ]

    skills_table = Table(
        table_data,
        colWidths=[125, 350],
        repeatRows=1
    )

    skills_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#E9EFF8")),
            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.HexColor("#263B63")),
            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#DCE3ED")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
        ])
    )

    story.append(skills_table)

    # AI analysis
    ai_analysis = analysis.get("ai_analysis", {})

    add_section("AI-Powered Analysis")

    add_paragraph(
        "Match Summary",
        heading_style
    )

    add_paragraph(
        ai_analysis.get(
            "match_summary",
            "No summary available."
        )
    )

    add_paragraph(
        "Experience Relevance",
        heading_style
    )

    add_paragraph(
        ai_analysis.get(
            "experience_relevance",
            "No experience assessment available."
        )
    )

    add_section("Candidate Strengths")
    add_list(ai_analysis.get("strengths", []))

    add_section("AI-Identified Missing Skills")
    add_list(ai_analysis.get("missing_skills", []))

    add_section("Improvement Suggestions")
    add_list(ai_analysis.get("improvement_suggestions", []))

    add_section("Resume Improvement Recommendations")
    add_list(ai_analysis.get("resume_improvements", []))

    # Disclaimer
    story.append(Spacer(1, 15))

    story.append(
        HRFlowable(
            width="100%",
            thickness=0.5,
            color=colors.HexColor("#DCE3ED")
        )
    )

    story.append(Spacer(1, 8))

    disclaimer = (
        "Disclaimer: This report provides automated resume analysis "
        "and job-description matching. The match score is based on "
        "recognized technical skills using a weighted scoring method. "
        "It does not represent a complete assessment of candidate "
        "suitability or a guaranteed probability of selection."
    )

    add_paragraph(disclaimer)

    # Build PDF in memory
    document.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
