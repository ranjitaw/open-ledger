from enum import Enum

from pydantic import BaseModel


class EvidenceSource(str, Enum):
    SLACK = "slack"
    GITHUB = "github"
    GOOGLE_DOCS = "google_docs"


class EvidenceCategory(str, Enum):
    PEER_RECOGNITION = "peer_recognition"
    DEMONSTRATED_CONTRIBUTION = "demonstrated_contribution"
    COMMUNITY_VALIDATION = "community_validation"
    COLLABORATION = "collaboration"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class ContributionEvidence(BaseModel):
    source: EvidenceSource

    author: str
    subject: str | None = None

    title: str
    text: str
    permalink: str

    timestamp: str

    reaction_count: int = 0
    reply_count: int = 0

    category: EvidenceCategory | None = None
    confidence: str | None = None
    summary: str | None = None

class SelectedEvidence(BaseModel):
    rank: int
    category: EvidenceCategory
    headline: str
    detail: str
    url: str
    reaction_score: int = 0


class EvidenceResponse(BaseModel):
    items: list[SelectedEvidence]
    note: str | None = None