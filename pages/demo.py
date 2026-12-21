import hashlib
import os

import streamlit as st
from dotenv import load_dotenv
from openai import APIError

from services import (
    ai_match,
    analyze_resume,
    application_recommendation,
    extract_resume_text,
    validate_resume,
)

from site_ui import render_navigation


load_dotenv()
st.set_page_config(
    page_title="Analyze Your Resume",
    layout="wide",
    initial_sidebar_state="collapsed",
)
render_navigation()

st.markdown(
    """
    <style>
    .stApp {
        background:radial-gradient(ellipse at 82% 86%,#34206e 0,transparent 48%),
                   linear-gradient(120deg,#0b1026 0%,#11143b 58%,#0d102c 100%);
        color:#f8fafc;
        font-family:Inter,"Segoe UI",sans-serif;
    }
    .stApp [data-testid="stVerticalBlockBorderWrapper"] {
        background:linear-gradient(145deg,#302354,#211a40) !important;
        border:1px solid #6b55a5 !important;
        border-radius:16px;
        box-shadow:0 8px 26px rgba(9,7,24,.25);
        color:#f8fafc;
    }
    .stApp h1, .stApp h2, .stApp h3, .stApp label,
    .stApp [data-testid="stWidgetLabel"] p,
    .stApp [data-testid="stMarkdownContainer"] {
        color:#f8fafc !important;
    }
    .stApp [data-testid="stCaptionContainer"] {color:#d9d7e8 !important;}
    .stApp [data-testid="stFileUploaderDropzone"] {
        background:#211a40 !important;
        border:1px dashed #a879ff !important;
    }
    .stApp [data-testid="stFileUploaderDropzone"] * {color:#f8fafc !important;}
    .stApp [data-testid="stFileUploaderDropzone"] button,
    .stApp button[kind="primary"] {
        background:linear-gradient(100deg,#9333ea,#7c3aed) !important;
        border-color:transparent !important;
        color:#fff !important;
    }
    .stApp textarea {
        color:#f8fafc !important;
        background:#211a40 !important;
        border-color:#6b55a5 !important;
    }
    .stApp textarea::placeholder {color:#bcb2d8 !important; opacity:1;}
    .stApp textarea:focus {border-color:#a879ff !important; box-shadow:0 0 0 1px #a879ff !important;}
    .st-key-demo-report {
        position:relative;
        padding:22px;
        border:1px solid #8b5cf6;
        border-radius:20px;
        background:linear-gradient(145deg,rgba(48,35,84,.9),rgba(27,22,57,.95));
        box-shadow:0 12px 30px rgba(9,7,24,.24);
    }
    .st-key-demo-report::after {
        content:"✦";
        position:absolute;
        top:14px;
        right:18px;
        color:#f0abfc;
        font-size:22px;
        pointer-events:none;
        animation:report-sparkle 2.8s ease-in-out infinite;
    }
    @keyframes report-sparkle {
        0%,100% {opacity:.45; transform:scale(.85) rotate(-8deg);}
        50% {opacity:1; transform:scale(1.15) rotate(12deg);}
    }
    .st-key-demo-report h2,
    .st-key-demo-report h3 {color:#e9d5ff !important;}
    .st-key-demo-report [data-testid="stMetric"] {
        padding:16px;
        border:1px solid #6b55a5;
        border-radius:14px;
        background:rgba(33,26,64,.85);
    }
    .st-key-demo-report [data-testid="stMetricLabel"] p {color:#c4b5fd !important;}
    .st-key-demo-report [data-testid="stMetricValue"] {color:#f8fafc !important;}
    .st-key-demo-report [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius:14px;
    }
    .st-key-demo-match-summary [data-testid="stVerticalBlockBorderWrapper"] {
        background:#30224b !important;
        border:1px solid #8b5cf6 !important;
        box-shadow:inset 0 0 18px rgba(167,139,250,.08);
    }
    .st-key-demo-match-summary h4 {color:#d8b4fe !important;}
    .st-key-demo-matched-skills [data-testid="stVerticalBlockBorderWrapper"] {
        background:#35264f !important;
        border:1px solid #a78bfa !important;
        box-shadow:inset 0 0 18px rgba(167,139,250,.08);
    }
    .st-key-demo-matched-skills h4 {color:#e9d5ff !important;}
    .st-key-demo-missing-skills [data-testid="stVerticalBlockBorderWrapper"] {
        background:#3a254b !important;
        border:1px solid #c084fc !important;
        box-shadow:inset 0 0 18px rgba(192,132,252,.08);
    }
    .st-key-demo-missing-skills h4 {color:#f0abfc !important;}
    .st-key-demo-improvements h4 {color:#fcdba5 !important;}
    .st-key-demo-recommendation h4 {color:#c4b5fd !important;}
    .st-key-demo-report [data-testid="stAlertContentSuccess"],
    .st-key-demo-report [data-testid="stAlertContentWarning"],
    .st-key-demo-report [data-testid="stAlertContentInfo"] {
        background:#34264f !important;
        border:1px solid #a78bfa !important;
        border-left:4px solid #e879f9 !important;
    }
    .st-key-demo-report [data-testid="stAlertContentSuccess"] p,
    .st-key-demo-report [data-testid="stAlertContentWarning"] p,
    .st-key-demo-report [data-testid="stAlertContentInfo"] p {
        color:#fff !important;
        opacity:1 !important;
    }
    .st-key-demo-report [data-testid="stAlertContentSuccess"] svg,
    .st-key-demo-report [data-testid="stAlertContentWarning"] svg,
    .st-key-demo-report [data-testid="stAlertContentInfo"] svg {
        color:#f0abfc !important;
        fill:#f0abfc !important;
        stroke:#f0abfc !important;
    }
    @media (prefers-reduced-motion:reduce) {
        .st-key-demo-report::after {animation:none !important;}
    }
    .demo-intro {max-width:760px; margin:0 auto 24px; text-align:center;}
    .demo-intro h1 {color:#f8fafc; font-size:38px; margin-bottom:8px;}
    .demo-intro p {color:#dedcf0; font-size:16px;}
    .stApp hr {border-color:#51457c !important;}
    @media (max-width:650px) {
        .demo-intro h1 {font-size:30px;}
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if st.button("← Back to Home", type="primary", key="demo_back_home"):
    st.switch_page("app.py")

st.markdown(
    """
    <div class="demo-intro">
      <h1>Analyze Your Resume</h1>
      <p>Upload your resume and paste a job description to get a match report.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "resume_upload_version" not in st.session_state:
    st.session_state["resume_upload_version"] = 0

resume_col, job_col = st.columns(2, gap="large")
with resume_col:
    with st.container(border=True):
        st.subheader("Resume Upload")
        resume_file = st.file_uploader(
            "Choose a PDF or DOCX resume",
            type=["pdf", "docx"],
            key=f"resume_upload_{st.session_state.resume_upload_version}",
        )
        if resume_file:
            st.success(f"Uploaded: {resume_file.name}")
            if st.button("Remove resume", key="remove_resume"):
                st.session_state.resume_upload_version += 1
                st.rerun()
        else:
            st.caption("PDF or DOCX · Drag and drop or browse")

with job_col:
    with st.container(border=True):
        st.subheader("Job Description")
        job_description = st.text_area(
            "Paste the job description",
            height=76,
            placeholder="Paste the full job description here...",
            key="demo_job_description",
        )
        st.caption("Paste text directly; no job-description file upload is needed.")

st.divider()
resume_content = resume_file.getvalue() if resume_file else b""
clean_job_description = job_description.strip()
input_key = None
if resume_file and clean_job_description:
    input_key = hashlib.sha256(
        resume_file.name.encode("utf-8")
        + b"\0"
        + resume_content
        + b"\0"
        + clean_job_description.encode("utf-8")
    ).hexdigest()

if st.button(
    "Analyze My Resume",
    type="primary",
    use_container_width=True,
    disabled=input_key is None,
):
    st.session_state.pop("demo_match_result", None)
    if resume_file is None or not clean_job_description or input_key is None:
        st.error("Upload a resume and paste a job description before analyzing.")
    else:
        try:
            with st.spinner("Analyzing your resume and matching it to the job description..."):
                validate_resume(
                    resume_file.name,
                    resume_content,
                    int(os.getenv("MAX_RESUME_SIZE_MB", "10")),
                )
                resume_text = extract_resume_text(resume_file.name, resume_content)
                profile = analyze_resume(resume_text)
                match = ai_match(profile, clean_job_description)
        except ValueError as exc:
            st.error(str(exc))
        except APIError as exc:
            st.error(f"OpenAI analysis failed: {exc}")
        else:
            st.session_state["demo_match_result"] = {
                "input_key": input_key,
                "match": match,
            }

result = st.session_state.get("demo_match_result")
if result and result["input_key"] == input_key:
    match = result["match"]
    with st.container(key="demo-report"):
        st.subheader("Resume Analysis Report")
        if not os.getenv("OPENAI_API_KEY"):
            st.info("OPENAI_API_KEY is not configured, so this report uses basic keyword matching.")

        score_col, category_col = st.columns(2)
        score_col.metric("Match score", f"{match.overall_match_percentage}%")
        category_col.metric("Match category", match.match_category)

        with st.container(border=True, key="demo-match-summary"):
            st.markdown("#### Match summary")
            st.write(match.match_summary)

        skills_col, missing_col = st.columns(2)
        with skills_col:
            with st.container(border=True, key="demo-matched-skills"):
                st.markdown("#### Matching skills")
                st.write(", ".join(match.matched_skills) or "No matching skills identified")
        with missing_col:
            with st.container(border=True, key="demo-missing-skills"):
                st.markdown("#### Missing skills")
                st.write(", ".join(match.missing_skills) or "No specific missing skills identified")

        improvement_areas = [
            item.strip()
            for item in (match.missing_experience, match.other_gaps)
            if item
            and item.strip()
            and item.strip().lower() not in {"not specified", "none identified"}
            and "full ai analysis requires an openai api key" not in item.lower()
        ]
        with st.container(key="demo-improvements"):
            st.markdown("#### Areas to improve")
            if improvement_areas:
                for area in improvement_areas:
                    st.write(f"- {area}")
            else:
                st.write("No specific improvement areas identified")

        recommendation = application_recommendation(match.overall_match_percentage)
        with st.container(key="demo-recommendation"):
            st.markdown("#### Should you apply?")
            if recommendation == "Recommended to apply":
                st.success(recommendation)
            elif recommendation == "Consider applying":
                st.warning(recommendation)
            else:
                st.info(recommendation)
            st.caption("Use this score as a guide; review the job requirements before deciding.")
elif result:
    st.info("Your inputs changed. Click Analyze My Resume again to generate an updated report.")

st.caption("To use the existing analysis features, open the current assistant:")
st.page_link("pages/assistant.py", label="Open Existing Assistant")
