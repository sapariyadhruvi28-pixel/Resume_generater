import streamlit as st
import os
from io import BytesIO
from html import escape
from xml.sax.saxutils import escape as pdf_escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

from ai_helper import improve_resume


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="AI Resume Generator",
    page_icon="📄",
    layout="wide"
)


# ==========================================================
# LOAD CSS
# ==========================================================

if os.path.exists("style.css"):
    with open("style.css", "r", encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )


# ==========================================================
# SESSION STATE
# ==========================================================

defaults = {
    "step": 1,

    "name": "",
    "email": "",
    "phone": "",
    "location": "",
    "linkedin": "",

    "college": "",
    "degree": "",
    "cgpa": "",
    "year": "",

    "experience": "",
    "skills": "",
    "projects": "",

    "profile": None,

    "template": "Professional",
    "theme": "Blue",
    "font": "Helvetica",
    "layout": "Single Column",
    "ai_style": "ATS Friendly",
    "include_photo": False,

    "selected_template": "Professional",

    "ai_resume": "",
    "pdf_data": None
}


for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================================
# RESUME DESIGN DATA
# ==========================================================

TEMPLATES = {

    "Classic": {
        "color": "#374151",
        "bg": "#FFFFFF",
        "accent": "#F3F4F6",
        "font": "Times-Roman",
        "layout": "Single Column",
        "description": "Traditional and timeless"
    },

    "Modern": {
        "color": "#2563EB",
        "bg": "#FFFFFF",
        "accent": "#EFF6FF",
        "font": "Helvetica",
        "layout": "Single Column",
        "description": "Clean modern blue design"
    },

    "Professional": {
        "color": "#7C3AED",
        "bg": "#FFFFFF",
        "accent": "#F5F3FF",
        "font": "Helvetica",
        "layout": "Single Column",
        "description": "Formal corporate style"
    },

    "Creative": {
        "color": "#EA580C",
        "bg": "#FFFFFF",
        "accent": "#FFF7ED",
        "font": "Helvetica",
        "layout": "Single Column",
        "description": "Bold and creative"
    },

    "Elegant": {
        "color": "#57534E",
        "bg": "#FFFFFF",
        "accent": "#FAFAF9",
        "font": "Times-Roman",
        "layout": "Single Column",
        "description": "Sophisticated elegance"
    },

    "Student": {
        "color": "#16A34A",
        "bg": "#FFFFFF",
        "accent": "#F0FDF4",
        "font": "Helvetica",
        "layout": "Single Column",
        "description": "Perfect for freshers"
    },

    "Tech": {
        "color": "#0891B2",
        "bg": "#FFFFFF",
        "accent": "#ECFEFF",
        "font": "Helvetica",
        "layout": "Single Column",
        "description": "Technology & IT focused"
    },

    "Two Column": {
        "color": "#0284C7",
        "bg": "#FFFFFF",
        "accent": "#F0F9FF",
        "font": "Helvetica",
        "layout": "Two Column",
        "description": "Professional two-column"
    },
}


# ==========================================================
# THEME COLORS
# ==========================================================

THEMES = {
    "Blue": "#2563EB",
    "Purple": "#7C3AED",
    "Green": "#16A34A",
    "Orange": "#EA580C",
    "Red": "#DC2626",
    "Black": "#111827",
    "Cyan": "#0891B2",
    "Pink": "#DB2777"
}


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def clean_text(value):
    if value is None:
        return ""
    return str(value).strip()


def education_text():
    return (
        f"College: {clean_text(st.session_state.college)}\n"
        f"Degree: {clean_text(st.session_state.degree)}\n"
        f"CGPA / Percentage: {clean_text(st.session_state.cgpa)}\n"
        f"Passing Year: {clean_text(st.session_state.year)}"
    )


def display_value(value, placeholder):
    value = clean_text(value)
    if value:
        return value
    return placeholder


def split_lines(text):
    text = clean_text(text)
    if not text:
        return []
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]


def get_template_color():
    """Get the hex color for the currently selected template."""
    tpl = st.session_state.get("selected_template", "Professional")
    return TEMPLATES.get(tpl, TEMPLATES["Professional"])["color"]


# ==========================================================
# STEP PROGRESS BAR
# ==========================================================

def show_progress_bar():
    progress = (st.session_state.step - 1) / 6
    step_names = [
        "Personal", "Education", "Experience",
        "Skills", "Projects", "Design", "Preview"
    ]
    current_name = step_names[st.session_state.step - 1]

    st.markdown(
        f"""
        <div style="
            background: white;
            border-radius: 14px;
            padding: 16px 22px;
            margin-bottom: 20px;
            box-shadow: 0 2px 12px rgba(0,0,0,0.06);
            border: 1px solid #f1f5f9;
        ">
            <div style="
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 10px;
            ">
                <span style="font-weight:700; color:#1e293b; font-size:15px;">
                    Step {st.session_state.step} of 7 — {current_name}
                </span>
                <span style="font-weight:600; color:#2563eb; font-size:14px;">
                    {int(progress * 100)}% complete
                </span>
            </div>
            <div style="
                background: #e2e8f0;
                border-radius: 8px;
                height: 8px;
                overflow: hidden;
            ">
                <div style="
                    background: linear-gradient(90deg, #2563eb, #7c3aed);
                    height: 100%;
                    width: {int(progress * 100)}%;
                    border-radius: 8px;
                    transition: width 0.5s ease;
                "></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================================
# PREVIEW DATA
# ==========================================================

def get_preview_data():
    return {
        "name": display_value(st.session_state.name, "Your Name"),
        "email": display_value(st.session_state.email, "your@email.com"),
        "phone": display_value(st.session_state.phone, "Phone Number"),
        "location": display_value(st.session_state.location, "Your Location"),
        "linkedin": clean_text(st.session_state.linkedin),
        "college": display_value(st.session_state.college, "College Name"),
        "degree": display_value(st.session_state.degree, "Degree"),
        "cgpa": display_value(st.session_state.cgpa, "CGPA / Percentage"),
        "year": display_value(st.session_state.year, "Passing Year"),
        "experience": display_value(
            st.session_state.experience,
            "Your experience will appear here."
        ),
        "skills": display_value(
            st.session_state.skills,
            "Your skills will appear here."
        ),
        "projects": display_value(
            st.session_state.projects,
            "Your projects will appear here."
        )
    }


# ==========================================================
# VISUAL RESUME PREVIEW (Step 7)
# ==========================================================

def show_resume_preview():
    data = get_preview_data()
    template_name = st.session_state.selected_template
    template = TEMPLATES.get(template_name, TEMPLATES["Professional"])
    theme_color = template["color"]

    # Dark template
    if template_name == "Dark":
        background = "#111827"
        text_color = "#F9FAFB"
        muted_color = "#D1D5DB"
    else:
        background = "#FFFFFF"
        text_color = "#1F2937"
        muted_color = "#6B7280"

    # ------------------------------------------------------
    # PREVIEW HEADER
    # ------------------------------------------------------

    st.markdown(
        f"""
        <div style="
            background:{background};
            color:{text_color};
            border:2px solid {theme_color};
            border-radius:16px;
            padding:35px;
            margin-top:10px;
            box-shadow: 0 4px 24px rgba(0,0,0,0.08);
        ">
            <div style="
                display:flex;
                justify-content:space-between;
                align-items:flex-start;
                border-bottom:3px solid {theme_color};
                padding-bottom:20px;
                margin-bottom:25px;
            ">
                <div>
                    <h1 style="
                        color:{theme_color};
                        margin:0;
                        font-size:34px;
                        font-weight:800;
                        letter-spacing:-0.5px;
                    ">
                        {escape(data["name"])}
                    </h1>
                    <p style="
                        color:{muted_color};
                        margin-top:10px;
                        font-size:14px;
                    ">
                        {escape(data["email"])}
                        &nbsp; | &nbsp;
                        {escape(data["phone"])}
                        &nbsp; | &nbsp;
                        {escape(data["location"])}
                    </p>
                    {
                        f'''
                        <p style="
                            color:{muted_color};
                            margin-top:5px;
                            font-size:13px;
                        ">
                            🔗 {escape(data["linkedin"])}
                        </p>
                        '''
                        if data["linkedin"]
                        else ""
                    }
                </div>
            </div>
        """,
        unsafe_allow_html=True
    )

    # ======================================================
    # TWO COLUMN
    # ======================================================

    if (
        st.session_state.layout == "Two Column"
        or template_name == "Two Column"
    ):
        left, right = st.columns([1, 2], gap="large")

        with left:
            st.markdown(
                f"""
                <div style="
                    background:{template['accent']};
                    padding:20px;
                    border-radius:12px;
                ">
                    <h3 style="color:{theme_color}; font-size:13px; text-transform:uppercase; letter-spacing:1px;">
                        Education
                    </h3>
                    <p style="font-size:14px;"><b>{escape(data["college"])}</b></p>
                    <p style="font-size:13px; color:#6b7280;">{escape(data["degree"])}</p>
                    <p style="font-size:13px; color:#6b7280;">{escape(data["cgpa"])}</p>
                    <p style="font-size:13px; color:#6b7280;">{escape(data["year"])}</p>
                    <h3 style="color:{theme_color}; margin-top:25px; font-size:13px; text-transform:uppercase; letter-spacing:1px;">
                        Skills
                    </h3>
                    <p style="font-size:13px;">
                        {escape(data["skills"]).replace(chr(10), "<br>")}
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

        with right:
            st.markdown(
                f"""
                <h3 style="
                    color:{theme_color};
                    border-bottom:2px solid {theme_color};
                    padding-bottom:6px;
                    font-size:13px;
                    text-transform:uppercase;
                    letter-spacing:1px;
                ">
                    Experience
                </h3>
                """,
                unsafe_allow_html=True
            )
            st.write(data["experience"])

            st.markdown(
                f"""
                <h3 style="
                    color:{theme_color};
                    border-bottom:2px solid {theme_color};
                    padding-bottom:6px;
                    margin-top:25px;
                    font-size:13px;
                    text-transform:uppercase;
                    letter-spacing:1px;
                ">
                    Projects
                </h3>
                """,
                unsafe_allow_html=True
            )
            st.write(data["projects"])

    # ======================================================
    # SINGLE COLUMN
    # ======================================================

    else:
        section_style = (
            f"color:{theme_color}; "
            f"border-bottom:2px solid {theme_color}; "
            f"padding-bottom:6px; "
            f"font-size:13px; "
            f"text-transform:uppercase; "
            f"letter-spacing:1px;"
        )

        st.markdown(
            f"<h3 style='{section_style}'>Education</h3>",
            unsafe_allow_html=True
        )
        st.write(
            f"{data['college']} | "
            f"{data['degree']} | "
            f"{data['cgpa']} | "
            f"{data['year']}"
        )

        st.markdown(
            f"<h3 style='{section_style} margin-top:25px;'>Experience</h3>",
            unsafe_allow_html=True
        )
        st.write(data["experience"])

        st.markdown(
            f"<h3 style='{section_style} margin-top:25px;'>Skills</h3>",
            unsafe_allow_html=True
        )
        st.write(data["skills"])

        st.markdown(
            f"<h3 style='{section_style} margin-top:25px;'>Projects</h3>",
            unsafe_allow_html=True
        )
        st.write(data["projects"])

    st.markdown("</div>", unsafe_allow_html=True)


# ==========================================================
# SIDEBAR
# ==========================================================

with st.sidebar:

    # Logo
    logo_path = "assets/logo.png"
    if os.path.exists(logo_path):
        st.image(logo_path, use_container_width=True)

    # App title
    st.markdown(
        """
        <div style="
            text-align:center;
            padding: 10px 5px 20px 5px;
        ">
            <h2 style="
                color:#60a5fa !important;
                margin-bottom:4px;
                font-size:22px;
                font-weight:700;
            ">
                AI Resume
            </h2>
            <p style="
                color:#94a3b8 !important;
                font-size:13px;
                margin:0;
            ">
                Professional Resume Generator
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    # Step tracker
    st.markdown(
        "<p style='color:#94a3b8 !important; font-size:12px; "
        "font-weight:600; text-transform:uppercase; "
        "letter-spacing:1px; margin-bottom:10px;'>Progress</p>",
        unsafe_allow_html=True
    )

    steps = {
        1: ("👤", "Personal Details"),
        2: ("🎓", "Education"),
        3: ("💼", "Experience"),
        4: ("⚡", "Skills"),
        5: ("📁", "Projects"),
        6: ("🎨", "Choose Design"),
        7: ("✅", "Final Preview"),
    }

    for number, (icon, title) in steps.items():

        if number == st.session_state.step:
            # Active step
            st.markdown(
                f"""
                <div style="
                    background: linear-gradient(135deg, #2563eb, #1d4ed8);
                    color: white;
                    padding: 10px 14px;
                    border-radius: 10px;
                    margin: 4px 0;
                    font-weight: 600;
                    font-size: 13px;
                    box-shadow: 0 4px 12px rgba(37,99,235,0.3);
                ">
                    {icon} {number}. {title}
                </div>
                """,
                unsafe_allow_html=True
            )

        elif number < st.session_state.step:
            # Completed step
            st.markdown(
                f"""
                <div style="
                    color: #4ade80 !important;
                    padding: 8px 14px;
                    margin: 3px 0;
                    font-size: 13px;
                    font-weight: 500;
                ">
                    ✓ {number}. {title}
                </div>
                """,
                unsafe_allow_html=True
            )

        else:
            # Future step
            st.markdown(
                f"""
                <div style="
                    color: #64748b !important;
                    padding: 8px 14px;
                    margin: 3px 0;
                    font-size: 13px;
                ">
                    {icon} {number}. {title}
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("---")

    # Current design summary
    st.markdown(
        "<p style='color:#94a3b8 !important; font-size:12px; "
        "font-weight:600; text-transform:uppercase; "
        "letter-spacing:1px; margin-bottom:8px;'>Selected Design</p>",
        unsafe_allow_html=True
    )

    tpl = st.session_state.selected_template
    tpl_data = TEMPLATES.get(tpl, TEMPLATES["Professional"])
    tpl_color = tpl_data["color"]

    st.markdown(
        f"""
        <div style="
            background: rgba(255,255,255,0.07);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 10px;
            padding: 12px 14px;
        ">
            <div style="display:flex; align-items:center; margin-bottom:6px;">
                <span style="
                    display:inline-block;
                    width:12px; height:12px;
                    border-radius:50%;
                    background:{tpl_color};
                    margin-right:8px;
                "></span>
                <span style="color:#e2e8f0 !important; font-weight:600; font-size:14px;">
                    {tpl}
                </span>
            </div>
            <p style="color:#94a3b8 !important; font-size:12px; margin:0;">
                {tpl_data.get('description', '')}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.markdown(
        "<p style='color:#475569 !important; font-size:11px; "
        "text-align:center;'>AI Resume Generator © 2025</p>",
        unsafe_allow_html=True
    )


# ==========================================================
# STEP 1 - PERSONAL DETAILS
# ==========================================================

if st.session_state.step == 1:

    show_progress_bar()

    st.title("👤 Personal Details")

    st.markdown(
        "<p style='color:#64748b; font-size:15px; margin-bottom:24px;'>"
        "Enter your basic information to get started.</p>",
        unsafe_allow_html=True
    )

    st.markdown("---")

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.session_state.name = st.text_input(
            "Full Name",
            value=st.session_state.name,
            placeholder="e.g. enter your full name"
        )
        st.session_state.email = st.text_input(
            "Email Address",
            value=st.session_state.email,
            placeholder="e.g. enter your email address"
        )
        st.session_state.phone = st.text_input(
            "Phone Number",
            value=st.session_state.phone,
            placeholder="e.g. enter your phone number"
        )

    with col2:
        st.session_state.location = st.text_input(
            "Location",
            value=st.session_state.location,
            placeholder="e.g. City, State"
        )
        st.session_state.linkedin = st.text_input(
            "LinkedIn Profile",
            value=st.session_state.linkedin,
            placeholder="e.g. linkedin.com/in/yourname"
        )
        st.session_state.include_photo = st.checkbox(
            "Include profile photo in resume",
            value=st.session_state.include_photo
        )

    if st.session_state.include_photo:
        st.session_state.profile = st.file_uploader(
            "Upload Profile Photo",
            type=["png", "jpg", "jpeg"],
            help="Photo will appear in the top-right corner of the PDF"
        )

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.button(
            "← Back",
            disabled=True,
            use_container_width=True
        )

    with col2:
        if st.button(
            "Next: Education →",
            use_container_width=True
        ):
            st.session_state.step = 2
            st.rerun()


# ==========================================================
# STEP 2 - EDUCATION
# ==========================================================

elif st.session_state.step == 2:

    show_progress_bar()

    st.title("🎓 Education")

    st.markdown(
        "<p style='color:#64748b; font-size:15px; margin-bottom:24px;'>"
        "Enter your educational background.</p>",
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.session_state.college = st.text_input(
        "College / Institute Name",
        value=st.session_state.college,
        placeholder="e.g. Gujarat Technological University"
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.session_state.degree = st.text_input(
            "Degree / Course",
            value=st.session_state.degree,
            placeholder="e.g. Diploma in Information Technology"
        )

    with col2:
        st.session_state.cgpa = st.text_input(
            "CGPA / Percentage",
            value=st.session_state.cgpa,
            placeholder="e.g. 8.5 CGPA or 85%"
        )

    st.session_state.year = st.text_input(
        "Passing Year",
        value=st.session_state.year,
        placeholder="e.g. 2025"
    )

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "← Back: Personal Details",
            use_container_width=True
        ):
            st.session_state.step = 1
            st.rerun()

    with col2:
        if st.button(
            "Next: Experience →",
            use_container_width=True
        ):
            st.session_state.step = 3
            st.rerun()


# ==========================================================
# STEP 3 - EXPERIENCE
# ==========================================================

elif st.session_state.step == 3:

    show_progress_bar()

    st.title("💼 Work Experience")

    st.markdown(
        "<p style='color:#64748b; font-size:15px; margin-bottom:24px;'>"
        "Add your internship, job, training or practical experience.</p>",
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.session_state.experience = st.text_area(
        "Experience Details",
        value=st.session_state.experience,
        height=240,
        placeholder=(
            "Example:\n"
            "• Completed internship in web development at XYZ Company (2024)\n"
            "• Worked with Python, HTML, CSS and MySQL\n"
            "• Built a student registration system using Flask\n"
            "• Participated in team sprints and code reviews"
        ),
        help="Use bullet points (•) for a clean, ATS-friendly format"
    )

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "← Back: Education",
            use_container_width=True
        ):
            st.session_state.step = 2
            st.rerun()

    with col2:
        if st.button(
            "Next: Skills →",
            use_container_width=True
        ):
            st.session_state.step = 4
            st.rerun()


# ==========================================================
# STEP 4 - SKILLS
# ==========================================================

elif st.session_state.step == 4:

    show_progress_bar()

    st.title("⚡ Skills")

    st.markdown(
        "<p style='color:#64748b; font-size:15px; margin-bottom:24px;'>"
        "List your technical and professional skills — one per line.</p>",
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.session_state.skills = st.text_area(
        "Skills",
        value=st.session_state.skills,
        height=220,
        placeholder=(
            "Python\n"
            "HTML & CSS\n"
            "JavaScript\n"
            "SQL & MySQL\n"
            "Streamlit\n"
            "Problem Solving\n"
            "Communication"
        ),
        help="Enter one skill per line for best PDF formatting"
    )

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "← Back: Experience",
            use_container_width=True
        ):
            st.session_state.step = 3
            st.rerun()

    with col2:
        if st.button(
            "Next: Projects →",
            use_container_width=True
        ):
            st.session_state.step = 5
            st.rerun()


# ==========================================================
# STEP 5 - PROJECTS
# ==========================================================

elif st.session_state.step == 5:

    show_progress_bar()

    st.title("📁 Projects")

    st.markdown(
        "<p style='color:#64748b; font-size:15px; margin-bottom:24px;'>"
        "Showcase your academic, personal or internship projects.</p>",
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.session_state.projects = st.text_area(
        "Projects",
        value=st.session_state.projects,
        height=240,
        placeholder=(
            "AI Resume Generator (2024)\n"
            "• Built a Streamlit web application that generates professional resumes\n"
            "• Used Python, Groq AI API and ReportLab for PDF generation\n\n"
            "Student Management System (2023)\n"
            "• Developed a Flask-based web app to manage student records\n"
            "• Integrated MySQL database with CRUD operations"
        ),
        help="List project name followed by bullet points describing what you built"
    )

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "← Back: Skills",
            use_container_width=True
        ):
            st.session_state.step = 4
            st.rerun()

    with col2:
        if st.button(
            "Next: Choose Design →",
            use_container_width=True
        ):
            st.session_state.step = 6
            st.rerun()


# ==========================================================
# STEP 6 - CHOOSE RESUME DESIGN
# ==========================================================

elif st.session_state.step == 6:

    import streamlit.components.v1 as components

    show_progress_bar()

    st.title("🎨 Choose Your Resume Design")

    st.markdown(
        "<p style='color:#64748b; font-size:15px; margin-bottom:24px;'>"
        "Select a template below — each preview shows your actual information.</p>",
        unsafe_allow_html=True
    )

    # ------------------------------------------------------
    # GET USER INFORMATION
    # ------------------------------------------------------

    name = clean_text(st.session_state.name) or "Your Name"
    email = clean_text(st.session_state.email) or "your@email.com"
    phone = clean_text(st.session_state.phone) or "+91 XXXXX XXXXX"
    location = clean_text(st.session_state.location) or "City, State"
    linkedin = clean_text(st.session_state.linkedin)
    college = clean_text(st.session_state.college) or "College Name"
    degree = clean_text(st.session_state.degree) or "Your Degree"
    cgpa = clean_text(st.session_state.cgpa) or "CGPA"
    year = clean_text(st.session_state.year) or "Year"
    experience = clean_text(st.session_state.experience)
    skills = clean_text(st.session_state.skills)
    projects = clean_text(st.session_state.projects)

    # ------------------------------------------------------
    # CREATE REAL TEMPLATE PREVIEW HTML
    # ------------------------------------------------------

    def create_template_preview(template_name, info):

        color = info["color"]
        bg = info.get("bg", "#FFFFFF")
        font = info.get("font", "Arial")
        accent = info.get("accent", "#f3f4f6")

        # Contact line
        contact_parts = []
        if email:
            contact_parts.append(escape(email))
        if phone:
            contact_parts.append(escape(phone))
        if location:
            contact_parts.append(escape(location))
        contact_html = " &nbsp;|&nbsp; ".join(contact_parts)

        linkedin_html = ""
        if linkedin:
            linkedin_html = f"""
                <div class="linkedin">🔗 {escape(linkedin)}</div>
            """

        # Education
        ed_items = []
        if college:
            ed_items.append(f"<b>{escape(college)}</b>")
        if degree:
            ed_items.append(escape(degree))
        if cgpa:
            ed_items.append(f"CGPA: {escape(cgpa)}")
        if year:
            ed_items.append(f"Year: {escape(year)}")
        education_html = ""
        if ed_items:
            education_html = f"""
                <div class="section-title" style="color:{color};">EDUCATION</div>
                <div class="section-content">{"<br>".join(ed_items)}</div>
            """

        # Experience
        exp_html = ""
        if experience:
            lines = [l.strip() for l in experience.splitlines() if l.strip()]
            bullets = "".join(
                f'<div class="bullet">• {escape(l.lstrip("•-* "))}</div>'
                for l in lines[:4]
            )
            exp_html = f"""
                <div class="section-title" style="color:{color};">EXPERIENCE</div>
                <div class="section-content">{bullets}</div>
            """

        # Skills
        sk_html = ""
        if skills:
            lines = [l.strip() for l in skills.splitlines() if l.strip()]
            tags = "".join(
                f'<span class="skill">{escape(l.lstrip("•-* "))}</span>'
                for l in lines[:8]
            )
            sk_html = f"""
                <div class="section-title" style="color:{color};">SKILLS</div>
                <div class="skills-container">{tags}</div>
            """

        # Projects
        pr_html = ""
        if projects:
            lines = [l.strip() for l in projects.splitlines() if l.strip()]
            bullets = "".join(
                f'<div class="bullet">• {escape(l.lstrip("•-* "))}</div>'
                for l in lines[:3]
            )
            pr_html = f"""
                <div class="section-title" style="color:{color};">PROJECTS</div>
                <div class="section-content">{bullets}</div>
            """

        # ------------------------------------------
        # TWO COLUMN LAYOUT
        # ------------------------------------------

        if template_name == "Two Column":

            left_col = f"""
                <div class="left-col" style="background:{color};">
                    <div class="left-name">{escape(name)}</div>
                    <div class="left-contact">{contact_html}</div>
                    {linkedin_html}
                    <div class="left-heading">SKILLS</div>
                    <div class="left-skills">{sk_html.replace(f'<div class="section-title" style="color:{color};">SKILLS</div>', '')}</div>
                </div>
            """
            right_col = f"""
                <div class="right-col">
                    {education_html}
                    {exp_html}
                    {pr_html}
                </div>
            """

            return f"""<!DOCTYPE html><html><head><style>
                *{{box-sizing:border-box; margin:0; padding:0;}}
                body{{font-family:{font},Arial,sans-serif; background:white;}}
                .resume{{width:100%; height:310px; display:flex; background:{bg}; overflow:hidden; border-radius:8px;}}
                .left-col{{width:32%; color:white; padding:16px; overflow:hidden;}}
                .right-col{{width:68%; padding:16px; color:#1f2937; overflow:hidden;}}
                .left-name{{font-size:14px; font-weight:bold; margin-bottom:8px; line-height:1.3;}}
                .left-contact{{font-size:7px; line-height:1.6; opacity:0.85;}}
                .linkedin{{font-size:7px; margin-top:6px; opacity:0.7;}}
                .left-heading{{font-size:9px; font-weight:bold; margin:12px 0 5px; text-transform:uppercase; letter-spacing:0.5px;}}
                .section-title{{font-size:9px; font-weight:bold; text-transform:uppercase; letter-spacing:0.5px; border-bottom:1px solid #d1d5db; padding-bottom:2px; margin:10px 0 5px;}}
                .section-content{{font-size:7px; line-height:1.5;}}
                .bullet{{font-size:7px; line-height:1.4; margin-bottom:2px;}}
                .skill{{display:inline-block; background:rgba(255,255,255,0.2); padding:2px 5px; border-radius:3px; font-size:6.5px; margin:1px; color:white;}}
                .skills-container{{margin-top:2px;}}
            </style></head><body>
                <div class="resume">{left_col}{right_col}</div>
            </body></html>"""

        # ------------------------------------------
        # SINGLE COLUMN LAYOUT
        # ------------------------------------------

        else:

            # Some templates have colored header bar
            header_bg = ""
            header_text_color = f"color:{color};"

            if template_name in ("Student", "Tech", "Modern"):
                header_bg = f"background:{accent};"

            return f"""<!DOCTYPE html><html><head><style>
                *{{box-sizing:border-box; margin:0; padding:0;}}
                body{{font-family:{font},Arial,sans-serif; background:white;}}
                .resume{{width:100%; height:310px; padding:0; background:{bg}; overflow:hidden; border-radius:8px;}}
                .header{{padding:14px 16px 10px; {header_bg}}}
                .name{{font-size:20px; font-weight:bold; color:{color}; margin-bottom:4px; line-height:1.2;}}
                .contact{{font-size:7.5px; color:#6b7280; line-height:1.5;}}
                .linkedin{{font-size:7px; color:#6b7280; margin-top:3px;}}
                .divider{{height:2.5px; background:{color}; margin:8px 0;}}
                .body{{padding:0 16px 16px;}}
                .section-title{{font-size:9px; font-weight:bold; color:{color}; text-transform:uppercase; letter-spacing:0.5px; border-bottom:1px solid {color}30; padding-bottom:2px; margin:8px 0 4px;}}
                .section-content{{font-size:7.5px; line-height:1.5; color:#374151;}}
                .bullet{{font-size:7.5px; line-height:1.4; margin-bottom:2px; color:#374151;}}
                .skill{{display:inline-block; background:{color}; color:white; padding:2px 6px; border-radius:3px; font-size:6.5px; margin:1px;}}
                .skills-container{{margin-top:3px;}}
            </style></head><body>
                <div class="resume">
                    <div class="header">
                        <div class="name">{escape(name)}</div>
                        <div class="contact">{contact_html}</div>
                        {linkedin_html}
                    </div>
                    <div class="divider"></div>
                    <div class="body">
                        {education_html}
                        {exp_html}
                        {sk_html}
                        {pr_html}
                    </div>
                </div>
            </body></html>"""

    # ------------------------------------------------------
    # DISPLAY TEMPLATE CARDS
    # ------------------------------------------------------

    selected = st.session_state.selected_template

    template_names = list(TEMPLATES.keys())

    for row_start in range(0, len(template_names), 4):
        row = template_names[row_start:row_start + 4]
        cols = st.columns(4, gap="medium")

        for col, tname in zip(cols, row):
            info = TEMPLATES[tname]
            is_selected = (selected == tname)

            with col:

                # Template name header
                border_style = (
                    f"border: 2.5px solid {info['color']};"
                    if is_selected
                    else "border: 2px solid #e2e8f0;"
                )

                st.markdown(
                    f"""
                    <div style="
                        text-align:center;
                        margin-bottom:6px;
                    ">
                        <span style="
                            color:{info['color']};
                            font-size:16px;
                            font-weight:700;
                        ">{tname}</span>
                        {'<br><span style="color:#16a34a; font-size:12px; font-weight:600;">✓ Selected</span>' if is_selected else ''}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                # Live preview
                preview_html = create_template_preview(tname, info)

                components.html(
                    f"""
                    <div style="{border_style} border-radius:10px; overflow:hidden; box-shadow: 0 2px 12px rgba(0,0,0,0.08);">
                        {preview_html}
                    </div>
                    """,
                    height=330,
                    scrolling=False
                )

                # Select button
                if st.button(
                    f"{'✓ Selected' if is_selected else 'Select'} {tname}",
                    key=f"select_{tname}",
                    use_container_width=True
                ):
                    st.session_state.selected_template = tname
                    st.session_state.template = tname
                    st.session_state.font = info["font"]
                    st.session_state.layout = info["layout"]
                    st.rerun()

    # ------------------------------------------------------
    # CURRENT SELECTION STATUS
    # ------------------------------------------------------

    st.markdown("---")

    current = TEMPLATES[st.session_state.selected_template]

    st.success(
        f"✅ **Template Selected:** {st.session_state.selected_template}  "
        f"| Font: {current['font']}  "
        f"| Layout: {current['layout']}  "
        f"| {current.get('description', '')}"
    )

    # Navigation
    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "← Back: Projects",
            use_container_width=True
        ):
            st.session_state.step = 5
            st.rerun()

    with col2:
        if st.button(
            "Continue to Final Preview →",
            type="primary",
            use_container_width=True
        ):
            st.session_state.template = st.session_state.selected_template
            st.session_state.font = current["font"]
            st.session_state.layout = current["layout"]
            st.session_state.step = 7
            st.rerun()


# ==========================================================
# STEP 7 - FINAL PREVIEW + AI + PDF DOWNLOAD
# ==========================================================

elif st.session_state.step == 7:

    show_progress_bar()

    st.title("✅ Final Resume Preview")

    st.markdown(
        "<p style='color:#64748b; font-size:15px; margin-bottom:24px;'>"
        "Review your resume, generate AI-enhanced content, and download your PDF.</p>",
        unsafe_allow_html=True
    )

    # ======================================================
    # DESIGN METRICS
    # ======================================================

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Template", st.session_state.selected_template)

    with col2:
        st.metric("Font", st.session_state.font)

    with col3:
        st.metric("Layout", st.session_state.layout)

    # ======================================================
    # RESUME PREVIEW
    # ======================================================

    st.markdown("---")

    st.subheader("📄 Resume Preview")

    show_resume_preview()

    # ======================================================
    # AI RESUME ENHANCEMENT
    # ======================================================

    st.markdown("---")

    st.subheader("🤖 AI Resume Enhancement")

    st.markdown(
        "<p style='color:#64748b; font-size:14px; margin-bottom:16px;'>"
        "Click below to use AI to improve your resume content, "
        "create a professional summary, and optimize for ATS systems.</p>",
        unsafe_allow_html=True
    )

    if st.button(
        "✨ Generate AI-Enhanced Resume",
        use_container_width=True
    ):
        education = education_text()

        with st.spinner("Generating your professional resume with AI..."):

            try:
                ai_result = improve_resume(
                    st.session_state.name,
                    education,
                    st.session_state.experience,
                    st.session_state.skills,
                    st.session_state.projects
                )
                st.session_state.ai_resume = ai_result
                st.success("✅ AI Resume Generated Successfully!")

            except Exception as e:
                st.error(
                    "⚠️ AI generation failed. "
                    "Please check your GROQ_API_KEY in .env file."
                )
                st.caption(str(e))

    # Show AI result
    if st.session_state.ai_resume:

        st.markdown("---")

        st.subheader("📝 AI Generated Content")

        st.markdown(
            f"""
            <div style="
                background:#f8faff;
                border:1px solid #dbeafe;
                border-radius:14px;
                padding:24px;
                font-size:14px;
                line-height:1.7;
                color:#1e293b;
                white-space:pre-wrap;
            ">
            {escape(st.session_state.ai_resume)}
            </div>
            """,
            unsafe_allow_html=True
        )

    # ======================================================
    # PDF GENERATOR
    # ======================================================

    def build_resume_pdf():

        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=16 * mm,
            leftMargin=16 * mm,
            topMargin=16 * mm,
            bottomMargin=16 * mm
        )

        story = []

        # --------------------------------------------------
        # COLOR — from selected template
        # --------------------------------------------------

        tpl_name = st.session_state.selected_template
        tpl_info = TEMPLATES.get(tpl_name, TEMPLATES["Professional"])
        hex_color = tpl_info["color"]
        pdf_color = colors.HexColor(hex_color)

        # --------------------------------------------------
        # FONT
        # --------------------------------------------------

        pdf_font = "Helvetica"
        if st.session_state.font in ("Times-Roman", "Georgia"):
            pdf_font = "Times-Roman"
        elif st.session_state.font == "Courier":
            pdf_font = "Courier"

        pdf_font_bold = pdf_font + "-Bold" if pdf_font != "Helvetica" else "Helvetica-Bold"

        # --------------------------------------------------
        # STYLES
        # --------------------------------------------------

        name_style = ParagraphStyle(
            "Name",
            fontName=pdf_font_bold,
            fontSize=26,
            leading=30,
            textColor=pdf_color,
            alignment=TA_LEFT,
            spaceAfter=5
        )

        contact_style = ParagraphStyle(
            "Contact",
            fontName=pdf_font,
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#555555"),
            spaceAfter=10
        )

        heading_style = ParagraphStyle(
            "Heading",
            fontName=pdf_font_bold,
            fontSize=12,
            leading=16,
            textColor=pdf_color,
            spaceBefore=10,
            spaceAfter=5
        )

        body_style = ParagraphStyle(
            "Body",
            fontName=pdf_font,
            fontSize=9.5,
            leading=14,
            textColor=colors.HexColor("#222222"),
            spaceAfter=4
        )

        bullet_style = ParagraphStyle(
            "Bullet",
            fontName=pdf_font,
            fontSize=9.5,
            leading=14,
            textColor=colors.HexColor("#222222"),
            leftIndent=12,
            firstLineIndent=-8,
            spaceAfter=3
        )

        footer_style = ParagraphStyle(
            "Footer",
            fontName=pdf_font,
            fontSize=8,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#9CA3AF")
        )

        # --------------------------------------------------
        # PROFILE PHOTO
        # --------------------------------------------------

        photo_element = None

        if (
            st.session_state.include_photo
            and st.session_state.profile is not None
        ):
            try:
                photo_bytes = st.session_state.profile.getvalue()
                photo_buffer = BytesIO(photo_bytes)
                photo_element = Image(
                    photo_buffer,
                    width=26 * mm,
                    height=26 * mm
                )
            except Exception:
                photo_element = None

        # --------------------------------------------------
        # HEADER
        # --------------------------------------------------

        safe_name = pdf_escape(
            display_value(st.session_state.name, "Your Name")
        )

        safe_email = pdf_escape(
            display_value(st.session_state.email, "your@email.com")
        )

        safe_phone = pdf_escape(
            display_value(st.session_state.phone, "Phone")
        )

        safe_location = pdf_escape(
            display_value(st.session_state.location, "Location")
        )

        safe_linkedin = pdf_escape(
            clean_text(st.session_state.linkedin)
        )

        header_text = [
            Paragraph(f"<b>{safe_name}</b>", name_style),
            Paragraph(
                f"{safe_email}  |  {safe_phone}  |  {safe_location}",
                contact_style
            )
        ]

        if safe_linkedin:
            header_text.append(
                Paragraph(safe_linkedin, contact_style)
            )

        if photo_element is not None:
            header_table = Table(
                [[header_text, photo_element]],
                colWidths=[148 * mm, 26 * mm]
            )
            header_table.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
            story.append(header_table)
        else:
            story.extend(header_text)

        # Divider
        divider = Table(
            [[""]],
            colWidths=[178 * mm],
            rowHeights=[2.5]
        )
        divider.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), pdf_color)
        ]))
        story.append(Spacer(1, 5))
        story.append(divider)
        story.append(Spacer(1, 8))

        # --------------------------------------------------
        # SECTION HELPER
        # --------------------------------------------------

        def add_section(title, content_lines, is_bullets=True):
            if not content_lines:
                return
            story.append(
                Paragraph(f"<b>{pdf_escape(title)}</b>", heading_style)
            )
            for line in content_lines:
                line = clean_text(line)
                if not line:
                    continue
                clean_line = pdf_escape(line.lstrip("•-* "))
                if is_bullets:
                    story.append(
                        Paragraph(f"• {clean_line}", bullet_style)
                    )
                else:
                    story.append(
                        Paragraph(clean_line, body_style)
                    )

        # --------------------------------------------------
        # EDUCATION
        # --------------------------------------------------

        story.append(
            Paragraph("<b>EDUCATION</b>", heading_style)
        )

        ed_lines = [
            st.session_state.college,
            st.session_state.degree,
            st.session_state.cgpa,
            st.session_state.year,
        ]

        for line in ed_lines:
            line = clean_text(line)
            if line:
                story.append(
                    Paragraph(pdf_escape(line), body_style)
                )

        # --------------------------------------------------
        # EXPERIENCE
        # --------------------------------------------------

        exp_lines = split_lines(st.session_state.experience)
        add_section("EXPERIENCE", exp_lines, is_bullets=True)

        # --------------------------------------------------
        # SKILLS
        # --------------------------------------------------

        skill_lines = split_lines(st.session_state.skills)
        add_section("SKILLS", skill_lines, is_bullets=True)

        # --------------------------------------------------
        # PROJECTS
        # --------------------------------------------------

        project_lines = split_lines(st.session_state.projects)
        add_section("PROJECTS", project_lines, is_bullets=True)

        # --------------------------------------------------
        # AI ENHANCED CONTENT
        # --------------------------------------------------

        if st.session_state.ai_resume:
            story.append(
                Paragraph("<b>AI ENHANCED CONTENT</b>", heading_style)
            )
            ai_lines = split_lines(st.session_state.ai_resume)
            for line in ai_lines:
                line = clean_text(line)
                if line:
                    story.append(
                        Paragraph(pdf_escape(line), body_style)
                    )

        # --------------------------------------------------
        # FOOTER
        # --------------------------------------------------

        story.append(Spacer(1, 14))
        story.append(
            Paragraph(
                "Generated using AI Resume Generator",
                footer_style
            )
        )

        # --------------------------------------------------
        # BUILD
        # --------------------------------------------------

        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

    # ======================================================
    # DOWNLOAD
    # ======================================================

    st.markdown("---")

    st.subheader("⬇️ Download Your Resume")

    col_a, col_b = st.columns(2)

    with col_a:

        if st.button(
            "🖨️ Generate PDF",
            use_container_width=True
        ):
            try:
                st.session_state.pdf_data = build_resume_pdf()
                st.success("✅ PDF created successfully! Click Download below.")
            except Exception as e:
                st.error("⚠️ PDF creation failed.")
                st.caption(str(e))

    with col_b:

        if st.session_state.pdf_data:
            fname = (
                clean_text(st.session_state.name).replace(" ", "_")
                or "Resume"
            )
            st.download_button(
                label="⬇️ Download Resume PDF",
                data=st.session_state.pdf_data,
                file_name=f"{fname}_Resume.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        else:
            st.info("Generate PDF first to enable download.")

    # ======================================================
    # NAVIGATION
    # ======================================================

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "← Back: Choose Design",
            use_container_width=True
        ):
            st.session_state.step = 6
            st.rerun()

    with col2:
        if st.button(
            "🔄 Start Again",
            use_container_width=True
        ):
            for key, value in defaults.items():
                st.session_state[key] = value
            st.rerun()


# ==========================================================
# FOOTER
# ==========================================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#94a3b8;
        padding:20px;
        font-size:13px;
    ">
        <b>AI Resume Generator</b> — Create professional resumes with the power of AI
    </div>
    """,
    unsafe_allow_html=True
)