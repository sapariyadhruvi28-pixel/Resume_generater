from io import BytesIO
from xml.sax.saxutils import escape
import re

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.units import mm


def generate_pdf(
    name,
    email,
    phone,
    location,
    linkedin,
    education,
    experience,
    skills,
    projects,
    ai_resume,
    template="Professional",
    theme="Blue",
    font="Poppins",
    profile=None
):

    buffer = BytesIO()

    # ==============================
    # THEME COLORS
    # ==============================

    theme_colors = {
        "Blue": "#2563EB",
        "Green": "#16A34A",
        "Purple": "#7C3AED",
        "Black": "#111827",
        "Red": "#DC2626"
    }

    theme_color = colors.HexColor(
        theme_colors.get(theme, "#2563EB")
    )

    # ==============================
    # FONT
    # ==============================

    font_map = {
        "Poppins": "Helvetica",
        "Arial": "Helvetica",
        "Calibri": "Helvetica",
        "Times New Roman": "Times-Roman"
    }

    selected_font = font_map.get(
        font,
        "Helvetica"
    )

    # ==============================
    # DOCUMENT
    # ==============================

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    # ==============================
    # STYLES
    # ==============================

    title_size = 24
    heading_size = 12

    if template == "Modern":
        title_size = 26
        heading_size = 13

    elif template == "Classic":
        title_size = 22
        heading_size = 12

    elif template == "Professional":
        title_size = 24
        heading_size = 13

    title_style = ParagraphStyle(
        "Title",
        fontName=selected_font,
        fontSize=title_size,
        leading=28,
        textColor=theme_color,
        spaceAfter=5
    )

    contact_style = ParagraphStyle(
        "Contact",
        fontName=selected_font,
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#555555")
    )

    heading_style = ParagraphStyle(
        "Heading",
        fontName=selected_font,
        fontSize=heading_size,
        leading=16,
        textColor=theme_color,
        spaceBefore=9,
        spaceAfter=5
    )

    body_style = ParagraphStyle(
        "Body",
        fontName=selected_font,
        fontSize=9.3,
        leading=13.5,
        textColor=colors.HexColor("#222222"),
        spaceAfter=4
    )

    bullet_style = ParagraphStyle(
        "Bullet",
        fontName=selected_font,
        fontSize=9.2,
        leading=13,
        leftIndent=10,
        firstLineIndent=-6,
        spaceAfter=3
    )

    footer_style = ParagraphStyle(
        "Footer",
        fontName=selected_font,
        fontSize=7.5,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#777777")
    )

    story = []

    # ==============================
    # HEADER
    # ==============================

    safe_name = escape(
        str(name).strip()
        if name
        else "Your Name"
    )

    name_paragraph = Paragraph(
        f"<b>{safe_name}</b>",
        title_style
    )

    contact_parts = []

    if email:
        contact_parts.append(
            escape(str(email))
        )

    if phone:
        contact_parts.append(
            escape(str(phone))
        )

    if location:
        contact_parts.append(
            escape(str(location))
        )

    if linkedin:
        contact_parts.append(
            escape(str(linkedin))
        )

    contact_text = " | ".join(contact_parts)

    contact_paragraph = Paragraph(
        contact_text,
        contact_style
    ) if contact_text else Spacer(1, 1)

    # ==============================
    # PROFILE PHOTO
    # ==============================

    photo = None

    if profile is not None:

        try:

            from reportlab.platypus import Image

            if hasattr(profile, "getvalue"):
                image_data = profile.getvalue()
            else:
                image_data = profile

            photo = Image(
                BytesIO(image_data),
                width=27 * mm,
                height=27 * mm
            )

            photo.hAlign = "RIGHT"

        except Exception:
            photo = None

    # ==============================
    # MODERN HEADER
    # ==============================

    if template == "Modern":

        header_data = []

        if photo:
            header_data = [[
                [
                    name_paragraph,
                    contact_paragraph
                ],
                photo
            ]]

            header_table = Table(
                header_data,
                colWidths=[140 * mm, 30 * mm]
            )

        else:

            header_table = Table(
                [[
                    [
                        name_paragraph,
                        contact_paragraph
                    ]
                ]],
                colWidths=[170 * mm]
            )

        header_table.setStyle(
            TableStyle([
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP"
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.HexColor("#F5F7FF")
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    theme_color
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    10
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    10
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    10
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    10
                )
            ])
        )

        story.append(header_table)

    # ==============================
    # CLASSIC HEADER
    # ==============================

    elif template == "Classic":

        story.append(
            Paragraph(
                f"<b>{safe_name}</b>",
                title_style
            )
        )

        if contact_text:
            story.append(contact_paragraph)

        line = Table(
            [[""]],
            colWidths=[174 * mm],
            rowHeights=[1.5]
        )

        line.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    theme_color
                )
            ])
        )

        story.append(Spacer(1, 5))
        story.append(line)

    # ==============================
    # PROFESSIONAL HEADER
    # ==============================

    else:

        if photo:

            header_table = Table(
                [[
                    [
                        name_paragraph,
                        contact_paragraph
                    ],
                    photo
                ]],
                colWidths=[140 * mm, 30 * mm]
            )

            header_table.setStyle(
                TableStyle([
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "TOP"
                    ),
                    (
                        "ALIGN",
                        (1, 0),
                        (1, 0),
                        "RIGHT"
                    )
                ])
            )

            story.append(header_table)

        else:

            story.append(name_paragraph)

            if contact_text:
                story.append(contact_paragraph)

    story.append(Spacer(1, 8))

    # ==============================
    # SECTION FUNCTION
    # ==============================

    def add_section(title, content):

        if not content:
            return

        story.append(
            Paragraph(
                f"<b>{escape(str(title))}</b>",
                heading_style
            )
        )

        text = str(content).strip()

        lines = text.splitlines()

        for line in lines:

            line = line.strip()

            if not line:
                story.append(Spacer(1, 2))
                continue

            # Markdown heading
            if line.startswith("###"):
                heading_text = line.replace(
                    "###", ""
                ).strip()

                story.append(
                    Paragraph(
                        f"<b>{escape(heading_text)}</b>",
                        heading_style
                    )
                )

            elif line.startswith("##"):
                heading_text = line.replace(
                    "##", ""
                ).strip()

                story.append(
                    Paragraph(
                        f"<b>{escape(heading_text)}</b>",
                        heading_style
                    )
                )

            # Bullet
            elif line.startswith("* ") or line.startswith("- "):

                bullet_text = line[2:].strip()

                story.append(
                    Paragraph(
                        f"• {escape(bullet_text)}",
                        bullet_style
                    )
                )

            else:

                story.append(
                    Paragraph(
                        escape(line),
                        body_style
                    )
                )

    # ==============================
    # EDUCATION
    # ==============================

    add_section(
        "Education",
        education
    )

    # ==============================
    # EXPERIENCE
    # ==============================

    add_section(
        "Experience",
        experience
    )

    # ==============================
    # SKILLS
    # ==============================

    add_section(
        "Skills",
        skills
    )

    # ==============================
    # PROJECTS
    # ==============================

    add_section(
        "Projects",
        projects
    )

    # ==============================
    # AI RESUME
    # ==============================

    if ai_resume:

        add_section(
            "Professional Resume",
            ai_resume
        )

    # ==============================
    # FOOTER
    # ==============================

    story.append(
        Spacer(1, 12)
    )

    story.append(
        Paragraph(
            "Generated using AI Resume Generator",
            footer_style
        )
    )

    # ==============================
    # BUILD
    # ==============================

    doc.build(story)

    pdf = buffer.getvalue()

    buffer.close()

    return pdf