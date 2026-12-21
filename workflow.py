from typing import TypedDict
try:
    from langgraph.graph import END, START, StateGraph
except ImportError:
    StateGraph = None
    START = "START"
    END = "END"

from models import CandidateProfile, JobMatch
from services import analyze_resume, ai_match


class AssistantState(TypedDict, total=False):
    resume_text: str
    candidate_profile: CandidateProfile
    profile_approved: bool
    job_description: str
    job_match: JobMatch
    errors: list[str]


def process_resume(resume_text: str, api_key: str | None = None) -> CandidateProfile:
    return analyze_resume(resume_text, api_key)


def match_job(profile: CandidateProfile, job_description: str, **details: str) -> JobMatch:
    return ai_match(profile, job_description, api_key=details.pop("api_key", None),
                    model=details.pop("model", None), **details)


def build_assistant_graph():
    if StateGraph is None:
        return None

    graph = StateGraph(AssistantState)

    def resume_node(state: AssistantState) -> AssistantState:
        state["candidate_profile"] = process_resume(state["resume_text"])
        return state

    def approval_node(state: AssistantState) -> AssistantState:
        state["profile_approved"] = bool(state.get("candidate_profile"))
        return state

    def match_node(state: AssistantState) -> AssistantState:
        if state.get("profile_approved"):
            state["job_match"] = match_job(
                state["candidate_profile"],
                state["job_description"],
            )
        return state

    graph.add_node("analyze_resume", resume_node)
    graph.add_node("review_profile", approval_node)
    graph.add_node("match_job", match_node)
    graph.add_edge(START, "analyze_resume")
    graph.add_edge("analyze_resume", "review_profile")
    graph.add_edge("review_profile", "match_job")
    graph.add_edge("match_job", END)
    return graph.compile()
