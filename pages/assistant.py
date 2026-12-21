import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from database import Database
from models import CandidateProfile
from services import (
    ai_match,
    application_recommendation,
    export_applications,
    extract_resume_text,
    send_email,
    validate_resume,
)
from site_ui import render_navigation
from workflow import process_resume


load_dotenv()
st.set_page_config(
    page_title="JobMate AI",
    layout="wide",
    initial_sidebar_state="collapsed",
)
database = Database(os.getenv("DATABASE_URL", "job_assistant.db"))
authenticated_user = st.session_state.get("authenticated_user")
if not isinstance(authenticated_user, dict) or not isinstance(
    authenticated_user.get("user_id"), int
):
    st.session_state["auth_view"] = "login"
    st.switch_page("pages/login.py")
    st.stop()
user_id = authenticated_user["user_id"]


def render_landing_page():
    st.markdown(
        """
        <style>
        .block-container {max-width: 1280px; padding-top: 6rem; padding-bottom: 3rem;}
        .landing-page {
            color: #f7f5ff; padding: 22px 4.5% 34px; border-radius: 24px;
            font-family: Inter, "Segoe UI", sans-serif;
            background: radial-gradient(ellipse at 82% 86%, #34206e 0, transparent 48%),
                        linear-gradient(120deg, #080f27 0%, #11143b 58%, #0d102c 100%);
            box-shadow: 0 18px 55px rgba(27, 16, 71, .22);
        }
        .landing-page a, .landing-page a:visited {text-decoration:none !important; color:#fff !important;}
        .hero-primary, .hero-secondary {
            display:inline-block; padding:11px 20px; border-radius:12px; color:#fff !important;
            background:linear-gradient(100deg,#9333ea,#7c3aed); text-decoration:none; font-weight:700;
            box-shadow:0 6px 22px rgba(158,61,241,.3);
        }
        .hero-secondary {background:transparent; border:1px solid #d6d5ff;}
        .landing-hero {display:grid; grid-template-columns:1.2fr 1fr; align-items:center; gap:24px; padding:26px 0 18px;}
        .hero-badge {display:inline-block; padding:8px 14px; border:1px solid #a86cff; border-radius:30px; background:#28214d; color:#f0e9ff; font-size:14px;}
        .landing-hero h1 {margin:18px 0 14px; color:#fff; font-size:clamp(34px,3.5vw,48px); font-weight:700; line-height:1.06; letter-spacing:-1.6px;}
        .landing-hero h1 span {color:#b76cff;}
        .landing-hero p {max-width:570px; color:#dedcf0; font-size:20px; line-height:1.55;}
        .hero-actions {display:flex; align-items:center; gap:14px; margin-top:24px;}
        .hero-benefits {display:flex; flex-wrap:wrap; gap:20px; margin-top:24px; color:#eeeafa; font-size:14px;}
        .hero-benefits span:before {content:"✓"; display:inline-grid; place-items:center; width:19px; height:19px; margin-right:7px; border-radius:50%; background:#38df79; color:#092219; font-weight:900;}
        .match-preview {padding:17px; border:1px solid #c17aff; border-radius:24px; background:linear-gradient(145deg,rgba(63,40,128,.8),rgba(17,26,63,.95)); box-shadow:0 0 26px rgba(170,76,255,.35);}
        .preview-files {display:grid; grid-template-columns:1fr auto 1fr; align-items:center; gap:10px; margin-bottom:18px;}
        .preview-file {min-height:62px; display:flex; flex-direction:column; justify-content:center; padding:10px 13px; border-radius:14px; background:#f6f3ff; color:#17152b; font-size:13px;}
        .preview-file strong {font-size:14px;}
        .preview-arrow {color:#fff; font-size:24px;}
        .preview-report {display:grid; grid-template-columns:155px 1fr; align-items:center; gap:20px; padding:19px; border:1px solid #5b5693; border-radius:18px; background:rgba(9,15,43,.78);}
        .score-ring {width:140px; height:140px; display:flex; flex-direction:column; align-items:center; justify-content:center; border:10px solid #23dc78; border-right-color:#178d62; border-radius:50%; color:#fff; box-shadow:0 0 20px rgba(36,221,120,.2);}
        .score-ring strong {font-size:35px; line-height:1;}
        .score-ring span {margin-top:5px; font-size:12px; color:#d9d7e8;}
        .preview-lines {display:grid; gap:14px;}
        .preview-line {display:flex; flex-wrap:wrap; align-items:center; gap:8px; padding-bottom:11px; border-bottom:1px solid #34365f; color:#f2efff; font-size:14px;}
        .preview-line:last-child {padding-bottom:0; border:0;}
        .preview-tag {padding:5px 9px; border-radius:18px; background:#33355d; color:#e7e4ff; font-size:12px;}
        .preview-apply {margin-left:auto; padding:7px 13px; border-radius:20px; background:#43df71; color:#092312; font-weight:800;}
        .how-section {margin-top:20px; padding:28px 4.5%; border-radius:22px; background:#fff; color:#11152d;}
        .how-section h2 {margin:0 0 22px; text-align:center; font-size:36px;}
        .steps-grid {display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:14px;}
        .step-card {position:relative; min-height:112px; display:flex; align-items:center; gap:10px; padding:12px; border:1px solid #ecebfa; border-radius:16px; background:#fafaff; box-shadow:0 5px 14px rgba(36,34,83,.08); transition:transform .2s ease, box-shadow .2s ease;}
        .step-card:hover {transform:translateY(-3px); box-shadow:0 9px 22px rgba(124,58,237,.14);}
        .step-card:not(:last-child)::after {content:"→"; position:absolute; right:-15px; z-index:2; color:#9333ea; font-size:21px; font-weight:800;}
        .step-number {flex:0 0 34px; display:grid; place-items:center; width:34px; height:34px; border-radius:50%; background:#923bfa; color:#fff; font-weight:800;}
        .step-icon {font-size:26px;}
        .step-card strong {display:block; margin-bottom:5px; font-size:14px;}
        .step-card small {color:#44465a; font-size:12px; line-height:1.4;}
        .feature-strip {display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin-top:18px; padding:20px 4.5%; border-radius:22px; background:#eee9ff; color:#15152f;}
        .feature-item {padding:4px 12px; border-right:1px solid #d3c8ff;}
        .feature-item:last-child {border:0;}
        .feature-item strong {display:block; margin-bottom:5px;}
        .feature-item span {color:#41415c; font-size:13px;}
        .pricing-section {margin-top:18px; padding:30px; border-radius:22px; background:#fff; color:#11152d; text-align:center;}
        .pricing-section h2 {margin-top:0; font-size:36px;}
        .pricing-section p {max-width:720px; margin:0 auto 18px; color:#45465a; line-height:1.6;}
        .pricing-section a {display:inline-block; padding:10px 18px; border-radius:11px; background:#9333ea; color:#fff !important; font-weight:700;}
        @media (max-width: 850px) {
            .landing-hero {grid-template-columns:1fr; gap:28px; padding-top:36px;}
            .steps-grid {grid-template-columns:repeat(2,minmax(0,1fr));}
            .feature-strip {grid-template-columns:repeat(2,minmax(0,1fr));}
        }
        @media (max-width: 560px) {
            .landing-page {padding:18px 5% 26px;}
            .landing-hero h1 {font-size:34px;}
            .landing-hero p {font-size:15px;}
            .preview-report {grid-template-columns:1fr; justify-items:center;}
            .preview-lines {width:100%;}
            .steps-grid, .feature-strip {grid-template-columns:1fr;}
            .step-card:not(:last-child)::after {content:"↓"; right:50%; top:auto; bottom:-21px;}
            .feature-item {border-right:0; border-bottom:1px solid #d3c8ff; padding:10px 4px;}
            .feature-item:last-child {border:0;}
            .pricing-section {padding:24px 16px;}
        }
        </style>
        <div class="landing-page" id="home">
          <section class="landing-hero">
            <div>
              <span class="hero-badge">✦ &nbsp; AI-powered job match and resume review</span>
              <h1>Boost Your Job Application<br><span>with AI</span></h1>
              <p>Upload your resume and job description to get an AI-powered matching score, skill gap analysis, and personalized recommendations. Know whether you should apply before you hit submit!</p>
              <div class="hero-actions">
                <a class="hero-primary" href="/demo">▶ &nbsp; Try Demo</a>
                <a class="hero-secondary" href="/login">Login / Sign Up</a>
              </div>
              <div class="hero-benefits"><span>Instant match score</span><span>Skill gap analysis</span><span>Apply recommendation</span></div>
            </div>
            <div class="match-preview" aria-label="Example match report preview">
              <div class="preview-files">
                <div class="preview-file"><strong>Resume</strong><span>Your uploaded resume</span></div>
                <span class="preview-arrow">⇄</span>
                <div class="preview-file"><strong>Job Description</strong><span>Paste a role description</span></div>
              </div>
              <div class="preview-report">
                <div class="score-ring"><strong>82%</strong><span>Example match</span></div>
                <div class="preview-lines">
                  <div class="preview-line"><strong>✓ Matching skills</strong><span class="preview-tag">Python</span><span class="preview-tag">SQL</span><span class="preview-tag">NLP</span></div>
                  <div class="preview-line"><strong>! Missing skills</strong><span class="preview-tag">Docker</span><span class="preview-tag">Kubernetes</span></div>
                  <div class="preview-line"><strong>Recommendation</strong><span class="preview-apply">Recommended to apply</span></div>
                </div>
              </div>
            </div>
          </section>
        </div>
        <section class="how-section" id="how-it-works">
          <h2>How It Works</h2>
          <div class="steps-grid">
            <div class="step-card"><span class="step-number">1</span><span class="step-icon">📤</span><div><strong>Upload Resume</strong><small>Add your resume (PDF or DOCX)</small></div></div>
            <div class="step-card"><span class="step-number">2</span><span class="step-icon">📄</span><div><strong>Add Job Description</strong><small>Paste the job requirements</small></div></div>
            <div class="step-card"><span class="step-number">3</span><span class="step-icon">🔎</span><div><strong>Extract Information</strong><small>Identify skills, experience, and education</small></div></div>
            <div class="step-card"><span class="step-number">4</span><span class="step-icon">🧠</span><div><strong>AI Matching Analysis</strong><small>Compare your profile with job requirements</small></div></div>
            <div class="step-card"><span class="step-number">5</span><span class="step-icon">📊</span><div><strong>Get Results</strong><small>Review score, gaps, suggestions, and guidance</small></div></div>
          </div>
        </section>
        <section class="feature-strip" id="features">
          <div class="feature-item"><strong>🎯 &nbsp; Resume–JD Matching</strong><span>See how your resume fits a role</span></div>
          <div class="feature-item"><strong>▱ &nbsp; Skill Gap Analysis</strong><span>Find missing skills and experience</span></div>
          <div class="feature-item"><strong>✨ &nbsp; Resume Insights</strong><span>Review suggestions for improvement</span></div>
          <div class="feature-item"><strong>✓ &nbsp; Apply with Confidence</strong><span>Use the report to guide your decision</span></div>
        </section>
        <section class="pricing-section" id="pricing">
          <h2>Simple, transparent pricing</h2>
          <p>This project currently has no subscription or payment system. If you use AI analysis, charges may apply to the API account configured for the app.</p>
          <a href="/demo">Try Demo</a>
        </section>
        """,
        unsafe_allow_html=True,
    )


def initialize_session():
    defaults = {
        "resume_text": "",
        "profile": None,
        "job_matches": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


initialize_session()
render_navigation()
st.header("JobMate AI")
st.caption("Upload and approve your resume profile, then paste a job description to get a report.")

tabs = st.tabs([
    "1. Resume",
    "2. Job Matching",
    "3. Application Tracker",
    "4. Email",
])

with tabs[0]:
    st.subheader("Resume upload and profile")
    uploaded = st.file_uploader("Upload resume", type=["pdf", "docx"])
    if uploaded:
        try:
            content = uploaded.getvalue()
            validate_resume(uploaded.name, content, int(os.getenv("MAX_RESUME_SIZE_MB", "10")))
            resume_text = extract_resume_text(uploaded.name, content)
            st.session_state.resume_text = resume_text
            st.success("Resume text extracted successfully.")

            if st.button("Analyze resume with AI"):
                with st.spinner("Analyzing resume..."):
                    st.session_state.profile = process_resume(resume_text)
                if os.getenv("OPENAI_API_KEY"):
                    st.success("Candidate profile created. Review it before matching jobs.")
                else:
                    st.warning("OpenAI key is not configured. A basic profile was extracted; review and edit it before matching.")
        except ValueError as exc:
            st.error(str(exc))

    if st.session_state.resume_text:
        with st.expander("Preview extracted resume text"):
            st.text_area("Resume text", st.session_state.resume_text, height=250)

    profile = st.session_state.profile
    if isinstance(profile, CandidateProfile):
        st.markdown("### Review and edit candidate profile")
        name = st.text_input("Name", profile.name or "")
        email = st.text_input("Email", profile.email or "")
        phone = st.text_input("Phone", profile.phone or "")
        summary = st.text_area("Professional summary", profile.professional_summary or "")
        experience = st.number_input(
            "Experience years",
            min_value=0.0,
            max_value=60.0,
            value=float(profile.experience_years or 0),
            step=0.5,
        )
        skills = st.text_area("Skills (comma separated)", ", ".join(profile.skills))
        technologies = st.text_area("Technologies (comma separated)", ", ".join(profile.technologies))
        education = st.text_area("Education (one item per line)", "\n".join(profile.education))
        projects = st.text_area("Projects (one item per line)", "\n".join(profile.projects))
        work = st.text_area("Work experience (one item per line)", "\n".join(profile.work_experience))

        if st.button("Approve profile"):
            st.session_state.profile = CandidateProfile(
                name=name or None,
                email=email or None,
                phone=phone or None,
                professional_summary=summary or None,
                experience_years=experience or None,
                skills=[item.strip() for item in skills.split(",") if item.strip()],
                technologies=[item.strip() for item in technologies.split(",") if item.strip()],
                education=[item.strip() for item in education.splitlines() if item.strip()],
                projects=[item.strip() for item in projects.splitlines() if item.strip()],
                work_experience=[item.strip() for item in work.splitlines() if item.strip()],
            )
            st.session_state.profile_approved = True
            st.success("Profile approved. You can now match job descriptions.")

with tabs[1]:
    st.subheader("Job matching")
    if not st.session_state.get("profile_approved"):
        st.info("Upload, analyze, review, and approve the candidate profile first.")
    else:
        job_description = st.text_area("Paste job description", height=220)

        if st.button("Calculate match"):
            if not job_description.strip():
                st.error("Paste a job description before matching.")
            else:
                with st.spinner("Matching candidate profile with job description..."):
                    match = ai_match(st.session_state.profile, job_description)
                st.session_state.job_matches.insert(0, match)

        if st.session_state.job_matches:
            for index, match in enumerate(st.session_state.job_matches):
                st.markdown("---")
                st.subheader("Resume Analysis Report")
                st.metric("Match score", f"{match.overall_match_percentage}%")
                st.caption("Estimated from the approved resume profile and job description.")

                st.markdown("**Matching skills**")
                st.write(", ".join(match.matched_skills) or "No matching skills identified")

                st.markdown("**Missing skills**")
                st.write(", ".join(match.missing_skills) or "No specific missing skills identified")

                st.markdown("**Areas to improve**")
                improvement_areas = [
                    item.strip()
                    for item in (match.missing_experience, match.other_gaps)
                    if item and item.strip()
                    and item.strip().lower() not in {"not specified", "none identified"}
                    and "full ai analysis requires an openai api key" not in item.lower()
                ]
                if improvement_areas:
                    for area in improvement_areas:
                        st.write(f"- {area}")
                else:
                    st.write("No specific improvement areas identified")

                st.markdown("**Should you apply?**")
                recommendation = application_recommendation(match.overall_match_percentage)
                if recommendation == "Recommended to apply":
                    st.success(recommendation)
                elif recommendation == "Consider applying":
                    st.warning(recommendation)
                else:
                    st.info(recommendation)
                st.caption("Use this score as a guide; review the job requirements before deciding.")

                if st.button("Save as application", key=f"save_match_{index}"):
                    database.create_application({
                        "company_name": match.company_name or "Unknown company",
                        "job_role": match.job_title or "Job",
                        "applied_date": None,
                        "job_portal": match.source,
                        "job_url": match.job_url,
                        "application_status": "Saved",
                        "notes": "",
                        "match_percentage": match.overall_match_percentage,
                        "matched_skills": ", ".join(match.matched_skills),
                        "missing_skills": ", ".join(match.missing_skills),
                        "matched_experience": match.matched_experience,
                        "missing_experience": match.missing_experience,
                        "education_match": match.education_match,
                        "location_work_mode_match": match.location_work_mode_match,
                        "match_summary": match.match_summary,
                        "user_id": user_id,
                    })
                    st.success("Job saved to the application tracker.")

with tabs[2]:
    st.subheader("Application tracker")
    records = database.list_applications(user_id)
    search = st.text_input("Search company or role")
    if search:
        search_lower = search.lower()
        records = [
            row for row in records
            if search_lower in str(row["company_name"]).lower()
            or search_lower in str(row["job_role"]).lower()
        ]

    if records:
        st.dataframe(records, use_container_width=True, hide_index=True)
        selected_id = st.selectbox(
            "Select application",
            [row["application_id"] for row in records],
            format_func=lambda value: next(
                f"{row['company_name']} - {row['job_role']}"
                for row in records if row["application_id"] == value
            ),
        )
        selected = next(row for row in records if row["application_id"] == selected_id)
        with st.expander("Edit selected application"):
            company = st.text_input("Company", selected["company_name"], key="edit_company")
            role = st.text_input("Job role", selected["job_role"], key="edit_role")
            applied_date = st.text_input("Applied date (YYYY-MM-DD)", selected["applied_date"] or "", key="edit_date")
            portal = st.text_input("Job portal", selected["job_portal"] or "", key="edit_portal")
            job_url = st.text_input("Job URL", selected["job_url"] or "", key="edit_url")
            status = st.selectbox(
                "Application status",
                ["Interested", "Saved", "Ready to Apply", "Applied", "Assessment",
                 "Interview", "Offer", "Rejected", "Withdrawn", "No Update"],
                index=["Interested", "Saved", "Ready to Apply", "Applied", "Assessment",
                       "Interview", "Offer", "Rejected", "Withdrawn", "No Update"].index(
                    selected["application_status"]
                ) if selected["application_status"] in ["Interested", "Saved", "Ready to Apply", "Applied",
                                                        "Assessment", "Interview", "Offer", "Rejected",
                                                        "Withdrawn", "No Update"] else 0,
                key="edit_status",
            )
            notes = st.text_area("Notes", selected["notes"] or "", key="edit_notes")
            if st.button("Update application"):
                database.update_application(selected_id, user_id, {
                    "company_name": company,
                    "job_role": role,
                    "applied_date": applied_date or None,
                    "job_portal": portal,
                    "job_url": job_url,
                    "application_status": status,
                    "notes": notes,
                    "match_percentage": selected["match_percentage"],
                    "matched_skills": selected["matched_skills"],
                    "missing_skills": selected["missing_skills"],
                    "matched_experience": selected["matched_experience"],
                    "missing_experience": selected["missing_experience"],
                    "education_match": selected["education_match"],
                    "location_work_mode_match": selected["location_work_mode_match"],
                    "match_summary": selected["match_summary"],
                })
                st.success("Application updated.")
                st.rerun()
            if st.button("Delete application", type="secondary"):
                database.delete_application(selected_id, user_id)
                st.success("Application deleted.")
                st.rerun()
    else:
        st.info("No application records yet.")

    if st.button("Export tracker to Excel"):
        try:
            output = export_applications(
                database.list_applications(user_id),
                "exports/application_tracker.xlsx",
            )
            with open(output, "rb") as file:
                st.download_button(
                    "Download Excel file",
                    file.read(),
                    file_name="application_tracker.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
        except ValueError as exc:
            st.error(str(exc))

with tabs[3]:
    st.subheader("Email notifications")
    recipient = st.text_input("Recipient email")
    subject = st.text_input("Email subject", "Your Job Application Activity Summary")
    records = database.list_applications(user_id)
    if st.button("Send summary email"):
        if not recipient:
            st.error("Enter a recipient email.")
        else:
            applied = sum(row["application_status"] == "Applied" for row in records)
            interviews = sum(row["application_status"] == "Interview" for row in records)
            body = (
                "Here is your job-search summary:\n\n"
                f"Applications recorded: {len(records)}\n"
                f"Applied: {applied}\n"
                f"Interviews: {interviews}\n"
                "Sign in to review your latest job matches and application statuses.\n"
            )
            try:
                send_email(subject, body, recipient)
                st.success("Summary email sent.")
            except (ValueError, OSError) as exc:
                st.error(str(exc))
