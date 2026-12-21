# JobMate AI

A Streamlit application that extracts resume details, compares an approved profile with pasted job descriptions, tracks applications in SQLite, and exports match details to Excel.

## Features

- Landing page explaining the resume-to-job matching workflow
- Separate `/demo` page for resume upload and manual job-description entry
- `/login` with local account creation and password login; passwords are stored as salted hashes
- `/assistant` requires login, and each account sees only its own saved applications
- Forgotten passwords can be reset locally from the project computer with `python reset_password.py`
- PDF and DOCX resume upload
- Resume text extraction
- OpenAI structured profile analysis
- Manual profile review and approval
- 0–100 job match score
- Separate matched skills, missing skills, experience gaps, education gaps, and match summary
- Resume analysis report with an apply recommendation
- SQLite application tracker
- Excel export with separate match columns
- Optional SMTP email summary
- Manual or permitted job-source entry

## Setup

```powershell
cd "C:\Users\anand\OneDrive\Desktop\AI Job Application Assistant"
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

Add `OPENAI_API_KEY` to `.env` for AI profile and match analysis. The app still works with basic deterministic matching without an API key.

To enable email, configure `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, and `EMAIL_FROM` in `.env`.

To reset a local account password, open a terminal in the project folder and run:

```powershell
python reset_password.py
```

The script asks for the account email and new password, with password input hidden. It uses the database configured by `DATABASE_URL` in `.env`, or `job_assistant.db` by default. This recovery method requires access to the project computer; it does not send a reset email.

## Recommended workflow

1. Upload a PDF or DOCX resume.
2. Analyze and review the extracted profile.
3. Approve the profile.
4. Paste a job description; company, role, URL, and source details are not needed.
5. Review the match score, matched and missing skills, improvement areas, and apply recommendation.
6. Save the job to the tracker.
7. Update application status and export to Excel.

The app does not automatically submit applications or bypass job-platform restrictions.
The `/demo` page analyzes a resume file against pasted job-description text. Without `OPENAI_API_KEY`, it uses basic keyword matching; with the key configured, it uses AI analysis.
