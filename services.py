import io
import json
import os
import re
import smtplib
from email.message import EmailMessage
from pathlib import Path
from typing import Iterable, List, Optional

import fitz
from docx import Document
from openai import OpenAI
from openpyxl.styles import Font
from pandas import ExcelWriter
import pandas as pd

from models import CandidateProfile, JobMatch


def _format_profile_value(value: object) -> str:
    if isinstance(value, dict):
        return "; ".join(
            f"{key.replace('_', ' ').title()}: {_format_profile_value(item)}"
            for key, item in value.items()
            if item is not None
        )
    if isinstance(value, list):
        return "; ".join(
            formatted for item in value
            if (formatted := _format_profile_value(item))
        )
    return "" if value is None else str(value).strip()


def validate_resume(filename: str, content: bytes, max_mb: int = 10) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in {".pdf", ".docx"}:
        raise ValueError("Only PDF and DOCX resume formats are supported.")
    if not content:
        raise ValueError("The uploaded resume is empty.")
    if len(content) > max_mb * 1024 * 1024:
        raise ValueError(f"Resume exceeds the {max_mb} MB size limit.")
    return suffix


def extract_resume_text(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        text_parts = []
        with fitz.open(stream=content, filetype="pdf") as document:
            for page in document:
                text_parts.append(page.get_text())
        text = "\n".join(text_parts)
    else:
        document = Document(io.BytesIO(content))
        text = "\n".join(
            paragraph.text for paragraph in document.paragraphs
            if paragraph.text.strip()
        )
    text = re.sub(r"[ \t]+", " ", text).strip()
    if not text:
        raise ValueError("No readable text could be extracted from the resume.")
    return text


def analyze_resume(resume_text: str, api_key: Optional[str] = None, model: Optional[str] = None) -> CandidateProfile:
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        common_skills = [
            "Python", "SQL", "Java", "JavaScript", "TypeScript", "React", "FastAPI",
            "Django", "Flask", "Docker", "Kubernetes", "AWS", "Azure", "GCP",
            "Machine Learning", "Data Analysis", "Excel", "Git", "Linux",
        ]
        lowered = resume_text.lower()
        found = [skill for skill in common_skills if skill.lower() in lowered]
        return CandidateProfile(
            professional_summary="Profile extracted without OpenAI. Please review and edit all fields.",
            skills=found,
            technologies=found,
        )

    client = OpenAI(api_key=api_key)
    model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "system",
                "content": (
                    "Extract candidate information only from the supplied resume text. "
                    "Never invent facts. Return JSON matching this schema: "
                    '{"name":null,"email":null,"phone":null,"professional_summary":null,'
                    '"experience_years":null,"skills":[],"work_experience":[],"education":[],' 
                    '"projects":[],"technologies":[]}'
                ),
            },
            {"role": "user", "content": resume_text},
        ],
        text={"format": {"type": "json_object"}},
    )
    raw = response.output_text
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("OpenAI returned invalid profile JSON.") from exc
    for field in ("skills", "work_experience", "education", "projects", "technologies"):
        items = data.get(field)
        if isinstance(items, list):
            data[field] = [_format_profile_value(item) for item in items if item is not None]
    return CandidateProfile.model_validate(data)


def tokenize(text: str) -> set[str]:
    return {
        token.lower()
        for token in re.findall(r"[A-Za-z][A-Za-z0-9+#.-]{1,}", text)
        if len(token) > 1
    }


def application_recommendation(match_percentage: int) -> str:
    if match_percentage >= 80:
        return "Recommended to apply"
    if match_percentage >= 60:
        return "Consider applying"
    return "Review gaps before applying"


def deterministic_match(profile: CandidateProfile, job_description: str, company_name: str = "",
                        job_title: str = "", job_url: str = "", source: str = "User provided") -> JobMatch:
    profile_skills: list[str] = []
    seen_skills: set[str] = set()
    for skill in profile.skills + profile.technologies:
        normalized_skill = skill.strip()
        if normalized_skill and normalized_skill.casefold() not in seen_skills:
            seen_skills.add(normalized_skill.casefold())
            profile_skills.append(normalized_skill)
    profile_text = " ".join(
        [profile.professional_summary or "", *profile.work_experience,
         *profile.education, *profile.projects, *profile_skills]
    )
    profile_tokens = tokenize(profile_text)
    jd_tokens = tokenize(job_description)
    matched = [
        skill for skill in profile_skills
        if skill.lower() in job_description.lower()
    ]
    known_skills = [
        "Python", "SQL", "Java", "JavaScript", "TypeScript", "React", "FastAPI",
        "Django", "Flask", "Docker", "Kubernetes", "AWS", "Azure", "GCP",
        "Machine Learning", "Data Analysis", "Excel", "Git", "Linux",
        "C++", "C#", "Node.js", "PostgreSQL", "MongoDB", "Redis", "Terraform",
    ]
    missing = [
        skill for skill in known_skills
        if skill.lower() in job_description.lower()
        and skill.lower() not in {item.lower() for item in profile_skills}
    ]

    overlap = len(jd_tokens & profile_tokens)
    score = min(100, round((overlap / max(len(jd_tokens), 1)) * 100))
    category = "Strong" if score >= 80 else "Moderate" if score >= 60 else "Low"

    summary = (
        f"{category} match at {score}% based on the resume and job description. "
        f"{len(matched)} matching skills were identified."
    )
    if missing:
        summary += f" Unconfirmed requirements include: {', '.join(missing[:5])}."

    return JobMatch(
        company_name=company_name,
        job_title=job_title,
        job_url=job_url,
        job_description=job_description,
        source=source,
        overall_match_percentage=score,
        match_category=category,
        matched_skills=matched,
        missing_skills=missing,
        matched_experience="Relevant experience could not be verified in fallback matching.",
        missing_experience="Experience requirements should be reviewed manually.",
        education_match="Education requirements should be reviewed manually.",
        match_reasons=f"{len(matched)} resume skills are mentioned in the job description.",
        other_gaps="Full AI analysis requires an OpenAI API key.",
        match_summary=summary,
    )


def ai_match(profile: CandidateProfile, job_description: str, company_name: str = "",
             job_title: str = "", job_url: str = "", source: str = "User provided",
             api_key: Optional[str] = None, model: Optional[str] = None) -> JobMatch:
    api_key = api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        return deterministic_match(profile, job_description, company_name, job_title, job_url, source)

    client = OpenAI(api_key=api_key)
    model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    prompt = (
        "Compare only the supplied approved candidate profile and job description. "
        "Do not invent skills or experience. Return a JSON object with: "
        "overall_match_percentage (0-100), match_category, matched_skills, missing_skills, "
        "matched_experience, missing_experience, education_match, location_work_mode_match, "
        "match_reasons, other_gaps, match_summary."
    )
    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": json.dumps({
                "candidate_profile": profile.model_dump(),
                "company_name": company_name,
                "job_title": job_title,
                "job_description": job_description,
            })},
        ],
        text={"format": {"type": "json_object"}},
    )
    try:
        data = json.loads(response.output_text)
    except json.JSONDecodeError as exc:
        raise ValueError("OpenAI returned invalid job-match JSON.") from exc
    for field in (
        "match_category",
        "matched_experience",
        "missing_experience",
        "education_match",
        "location_work_mode_match",
        "match_reasons",
        "other_gaps",
        "match_summary",
    ):
        if field in data:
            data[field] = _format_profile_value(data[field])
    for field in ("matched_skills", "missing_skills"):
        items = data.get(field)
        if isinstance(items, list):
            data[field] = [_format_profile_value(item) for item in items if item is not None]
    data.update({
        "company_name": company_name,
        "job_title": job_title,
        "job_url": job_url,
        "job_description": job_description,
        "source": source,
    })
    return JobMatch.model_validate(data)


def export_applications(rows: list[dict], output_path: str) -> str:
    if not rows:
        raise ValueError("There are no application records to export.")
    columns = {
        "company_name": "Company Name",
        "job_role": "Job Role",
        "job_portal": "Job Source",
        "job_url": "Job URL",
        "match_percentage": "Overall Match Percentage",
        "matched_skills": "Matched Skills",
        "missing_skills": "Missing/Unverified Skills",
        "matched_experience": "Matched Experience",
        "missing_experience": "Missing/Gap Experience",
        "education_match": "Education/Certification Match",
        "location_work_mode_match": "Location/Work-Mode Match",
        "match_summary": "Match Summary",
        "application_status": "Application Status",
        "applied_date": "Applied Date",
        "notes": "Notes",
        "updated_at": "Last Updated",
    }
    frame = pd.DataFrame(rows)
    frame = frame.rename(columns=columns)
    frame = frame[[name for name in columns.values() if name in frame.columns]]
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        frame.to_excel(writer, index=False, sheet_name="Applications")
        worksheet = writer.sheets["Applications"]
        for cell in worksheet[1]:
            cell.font = Font(bold=True)
        worksheet.freeze_panes = "A2"
        for column in worksheet.columns:
            width = min(max(len(str(cell.value or "")) for cell in column) + 2, 50)
            worksheet.column_dimensions[column[0].column_letter].width = width
    return output_path


def send_email(subject: str, body: str, recipient: str) -> None:
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "587"))
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("EMAIL_FROM", username or "")
    if not host or not recipient or not sender:
        raise ValueError("Configure SMTP_HOST, EMAIL_FROM, and recipient email settings.")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = recipient
    message.set_content(body)
    with smtplib.SMTP(host, port, timeout=20) as smtp:
        smtp.starttls()
        if username:
            smtp.login(username, password or "")
        smtp.send_message(message)
