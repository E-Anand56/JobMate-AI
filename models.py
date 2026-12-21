from pydantic import BaseModel, Field
from typing import List, Optional


class CandidateProfile(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    professional_summary: Optional[str] = None
    experience_years: Optional[float] = None
    skills: List[str] = Field(default_factory=list)
    work_experience: List[str] = Field(default_factory=list)
    education: List[str] = Field(default_factory=list)
    projects: List[str] = Field(default_factory=list)
    technologies: List[str] = Field(default_factory=list)


class JobMatch(BaseModel):
    company_name: str = ""
    job_title: str = ""
    job_url: str = ""
    job_description: str = ""
    source: str = "User provided"
    overall_match_percentage: int = 0
    match_category: str = "Low"
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    matched_experience: str = ""
    missing_experience: str = ""
    education_match: str = ""
    location_work_mode_match: str = ""
    match_reasons: str = ""
    other_gaps: str = ""
    match_summary: str = ""

