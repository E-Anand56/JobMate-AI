import json
import sqlite3
from types import SimpleNamespace

import pytest

from database import AccountAlreadyExistsError, Database
from models import CandidateProfile
import services
import reset_password
from services import (
    analyze_resume,
    ai_match,
    application_recommendation,
    deterministic_match,
    validate_resume,
)


def test_validate_resume_accepts_pdf():
    assert validate_resume("resume.pdf", b"pdf-content", 10) == ".pdf"


def test_validate_resume_rejects_unknown_format():
    try:
        validate_resume("resume.txt", b"content", 10)
    except ValueError:
        pass
    else:
        raise AssertionError("Unsupported file format should be rejected")


def test_deterministic_match_separates_skills():
    profile = CandidateProfile(
        skills=["Python", "SQL"],
        technologies=["python", "FastAPI"],
    )
    match = deterministic_match(
        profile,
        "Python developer needed with FastAPI, Docker, and SQL.",
    )
    assert match.matched_skills == ["Python", "SQL", "FastAPI"]
    assert "Docker" in match.missing_skills


def test_application_recommendation_uses_match_score_bands():
    assert application_recommendation(80) == "Recommended to apply"
    assert application_recommendation(60) == "Consider applying"
    assert application_recommendation(59) == "Review gaps before applying"


def test_openai_requests_json_for_resume_and_job_match(monkeypatch):
    class FakeResponses:
        def __init__(self):
            self.requests = []

        def create(self, **kwargs):
            self.requests.append(kwargs)
            if len(self.requests) == 1:
                output = {
                    "skills": ["Python"],
                    "technologies": [],
                }
            else:
                output = {
                    "overall_match_percentage": 80,
                    "match_category": "Strong",
                    "matched_skills": ["Python"],
                    "missing_skills": [],
                    "match_summary": "Strong match.",
                }
            return SimpleNamespace(output_text=json.dumps(output))

    responses = FakeResponses()
    monkeypatch.setattr(
        services,
        "OpenAI",
        lambda api_key: SimpleNamespace(responses=responses),
    )

    profile = analyze_resume("Python developer", api_key="test-key")
    match = ai_match(profile, "Python developer", api_key="test-key")

    assert profile.skills == ["Python"]
    assert match.overall_match_percentage == 80
    assert all(
        request["text"] == {"format": {"type": "json_object"}}
        for request in responses.requests
    )


def test_analyze_resume_formats_structured_experience_education_and_projects(monkeypatch):
    profile_data = {
        "work_experience": [{"title": "Data Gathering", "outcomes": ["Improved accuracy"]}],
        "education": [{"degree": "Bachelor of Engineering", "year": 2022}],
        "projects": [{"title": "Sentiment Analysis", "description": "Built a classifier"}],
    }
    monkeypatch.setattr(
        services,
        "OpenAI",
        lambda api_key: SimpleNamespace(
            responses=SimpleNamespace(
                create=lambda **kwargs: SimpleNamespace(
                    output_text=json.dumps(profile_data)
                )
            )
        ),
    )

    profile = analyze_resume("Resume text", api_key="test-key")

    assert profile.work_experience == ["Title: Data Gathering; Outcomes: Improved accuracy"]
    assert profile.education == ["Degree: Bachelor of Engineering; Year: 2022"]
    assert profile.projects == ["Title: Sentiment Analysis; Description: Built a classifier"]


def test_ai_match_formats_list_explanations_as_text(monkeypatch):
    match_data = {
        "overall_match_percentage": 80,
        "match_category": "Strong",
        "matched_skills": ["Python"],
        "missing_skills": [],
        "matched_experience": ["Relevant project experience"],
        "missing_experience": ["No industry experience listed"],
        "match_reasons": ["Strong foundation in AI"],
        "other_gaps": ["No experience with AI governance"],
        "match_summary": "Strong match.",
    }
    monkeypatch.setattr(
        services,
        "OpenAI",
        lambda api_key: SimpleNamespace(
            responses=SimpleNamespace(
                create=lambda **kwargs: SimpleNamespace(
                    output_text=json.dumps(match_data)
                )
            )
        ),
    )

    match = ai_match(
        CandidateProfile(skills=["Python"]),
        "Python developer",
        api_key="test-key",
    )

    assert match.matched_experience == "Relevant project experience"
    assert match.missing_experience == "No industry experience listed"
    assert match.match_reasons == "Strong foundation in AI"
    assert match.other_gaps == "No experience with AI governance"


def test_local_accounts_hash_passwords_and_isolate_applications(tmp_path):
    database = Database(str(tmp_path / "accounts.db"))
    first_user_id = database.create_user("Anand", "Anand@example.com", "safe-pass-123")
    second_user_id = database.create_user("Other User", "other@example.com", "another-pass-456")

    authenticated_user = database.authenticate_user(
        "ANAND@example.com",
        "safe-pass-123",
    )
    assert authenticated_user == {
        "user_id": first_user_id,
        "name": "Anand",
        "email": "anand@example.com",
    }
    assert database.authenticate_user("anand@example.com", "wrong-password") is None

    with sqlite3.connect(database.db_path) as connection:
        stored_hash = connection.execute(
            "SELECT password_hash FROM users WHERE user_id=?",
            (first_user_id,),
        ).fetchone()[0]
    assert stored_hash != "safe-pass-123"
    assert stored_hash.startswith("scrypt$")

    application_id = database.create_application({
        "company_name": "Example Co",
        "job_role": "Engineer",
        "user_id": first_user_id,
    })
    assert [row["application_id"] for row in database.list_applications(first_user_id)] == [
        application_id
    ]
    assert database.list_applications(second_user_id) == []
    database.delete_application(application_id, second_user_id)
    assert len(database.list_applications(first_user_id)) == 1

    with pytest.raises(AccountAlreadyExistsError):
        database.create_user("Duplicate", "ANAND@example.com", "another-pass-789")


def test_local_account_rejects_short_password(tmp_path):
    database = Database(str(tmp_path / "accounts.db"))

    with pytest.raises(ValueError, match="at least 8 characters"):
        database.create_user("Anand", "anand@example.com", "short")


def test_local_password_reset_updates_hash_and_authentication(tmp_path):
    database = Database(str(tmp_path / "accounts.db"))
    database.create_user("Anand", "anand@example.com", "old-pass-123")

    assert database.reset_user_password("ANAND@example.com", "new-pass-456")
    assert database.authenticate_user("anand@example.com", "old-pass-123") is None
    assert database.authenticate_user("anand@example.com", "new-pass-456") is not None


def test_local_password_reset_rejects_invalid_password_and_unknown_account(tmp_path):
    database = Database(str(tmp_path / "accounts.db"))
    database.create_user("Anand", "anand@example.com", "old-pass-123")

    with pytest.raises(ValueError, match="at least 8 characters"):
        database.reset_user_password("anand@example.com", "short")
    assert not database.reset_user_password("other@example.com", "new-pass-456")
    assert database.authenticate_user("anand@example.com", "old-pass-123") is not None


def test_local_password_reset_command_uses_configured_database(tmp_path, monkeypatch):
    database_path = tmp_path / "accounts.db"
    database = Database(str(database_path))
    database.create_user("Anand", "anand@example.com", "old-pass-123")
    monkeypatch.setenv("DATABASE_URL", str(database_path))
    monkeypatch.setattr("builtins.input", lambda prompt: "anand@example.com")
    passwords = iter(["new-pass-456", "new-pass-456"])
    monkeypatch.setattr(reset_password.getpass, "getpass", lambda prompt: next(passwords))

    assert reset_password.main() == 0
    assert database.authenticate_user("anand@example.com", "new-pass-456") is not None
