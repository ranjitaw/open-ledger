from enum import Enum
from pydantic import BaseModel, Field

class Action(str, Enum):
    RESPOND = "respond"
    SEARCH_SLACK = "search_slack"
    SEARCH_GITHUB = "search_github"
    SEARCH_JIRA = "search_jira"
    ANSWER_FROM_CONTEXT = "answer_from_context"

class SearchIntent(str, Enum):
    PERSON_CONTRIBUTIONS = "person_contributions"
    RETRO_PREP = "retro_prep"
    PEER_RECOGNITION = "peer_recognition"
    COLLABORATION = "collaboration"
    GENERAL_CONTRIBUTIONS = "general_contributions"


class AgentPlan(BaseModel):
    action: Action
    intent: SearchIntent | None = None
    person: str | None = None
    days: int = Field(default=14, ge=1, le=365)
    direct_response: str | None = None