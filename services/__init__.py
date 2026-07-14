# services/__init__.py

# Explicitly expose your main entry point functions
from .agent_service import create_plan, generate_evidence_response
from .evidence_service import get_retro_evidence, get_person_evidence
from .llm_service import generate_kudos
from .slack_service import search_slack
from .query_builder import build_rts_query

# Define what is accessible when using 'from cli import *'
__all__ = [
    "create_plan",
    "generate_evidence_response",
    "get_retro_evidence",
    "get_person_evidence",
    "generate_kudos",
    "search_slack",
    "build_rts_query"
]
