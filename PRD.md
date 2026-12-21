# JobMate AI – PRD

## 1. Project Overview

**Project Name:** JobMate AI

**Objective:**

Build an AI-powered application that helps job seekers find relevant job opportunities based on their resumes, understand job suitability, track applications, and receive email notifications.

The web interface has these routes:
- `/` — landing page.
- `/demo` — resume and job-description upload interface; analysis is a future phase.
- `/login` — local account creation and login using the SQLite database.
- `/assistant` — existing resume analysis, job matching, and application tracking tools; login required.

Passwords are stored as salted scrypt hashes. Password reset email is not configured.
Saved application records are associated with the signed-in local account.

## 2. Project Workflow

### Step 1: Resume Upload
- User uploads their resume in PDF or DOCX format.
- Extract text from the uploaded resume.

### Step 2: Resume Analysis
Use OpenAI LLM to extract:
- Skills
- Work experience
- Education
- Projects
- Technologies
- Professional summary

### Step 3: Job Matching
- Compare the candidate profile with job descriptions.
- Calculate a job matching score (0–100).
- Identify matching and missing skills.
- Show areas to improve and recommend whether the candidate should apply.
- Use the score bands: 80–100 recommends applying, 60–79 suggests considering it, and below 60 recommends reviewing gaps first.

### Step 4: Job Search

Search for relevant job opportunities from:
- Naukri
- Indeed
- Cutshort
- LinkedIn

Use permitted APIs, integrations, or user-provided job listings.

### Step 5: Application Tracking

Maintain an Excel sheet with:
- Company name
- Job role
- Applied date
- Job portal
- Application status
- Job URL

### Step 6: Email Notification

- Send job recommendation summaries.
- Send application activity summaries.
- Send application follow-up reminders.
- Use Gmail API or another supported email service.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| OpenAI API | Resume and job analysis |
| LangGraph | AI workflow orchestration |
| Streamlit | User interface |
| PyMuPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| Pydantic | Data validation |
| SQLite | Database |
| Pandas / OpenPyXL | Excel tracking |
| Gmail API | Email notifications |

## 4. LangGraph Workflow

```text
START
  |
  v
Resume Upload
  |
  v
Resume Text Extraction
  |
  v
Resume Analysis (OpenAI)
  |
  v
Candidate Profile Creation
  |
  v
Job Search
  |
  v
Job Matching
  |
  v
Job Ranking
  |
  v
Application Tracking
  |
  v
Email Notification
  |
  v
END
```

## 5. Main Features

1. Landing page with Features, How It Works, and Pricing navigation.
2. Resume and job-description upload interface at `/demo`.
3. Local account creation and password login at `/login`; password-reset email is not configured.
4. Resume upload and analysis in the existing assistant.
5. Automatic skill extraction.
6. AI-based job recommendations.
7. Job matching score and missing-skill identification.
8. Job application tracking and Excel report generation.
9. Email notifications.

## 6. Development Phases

| Phase | Development Task |
|---|---|
| Phase 1 | Resume Upload |
| Phase 2 | Resume Text Extraction |
| Phase 3 | OpenAI Resume Analysis |
| Phase 4 | LangGraph Workflow |
| Phase 5 | Job Search Integration |
| Phase 6 | Job Matching |
| Phase 7 | Excel Application Tracker |
| Phase 8 | Email Notifications |

## 7. Business Rules

- AI must not invent skills or work experience.
- User must review the extracted resume information.
- Job recommendations must include matching explanations.
- The `/demo` upload-only page must not display fabricated match results.
- Login and account forms must not claim success until authentication is integrated.
- User approval is required before submitting any job application.
- Job portals must be accessed through permitted methods.
- Application records must be stored reliably.

## 8. Expected Final Output

The user should be able to:

1. Upload a resume.
2. View an AI-generated candidate profile.
3. Discover relevant job opportunities.
4. Understand job matching scores.
5. Identify missing skills.
6. Review improvement areas and an apply recommendation.
7. Track applications in Excel.
8. Receive email notifications.

## 9. Project Outcome

Build an end-to-end Agentic AI application using Python, OpenAI API, and LangGraph that simplifies the job-search and application-management process.