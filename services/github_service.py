# github_service.py
"""GitHub evidence retrieval via GitHub's official remote MCP server
(api.githubcopilot.com/mcp/), using OpenAI's native MCP tool support.
The model searches GitHub directly (issues/PRs, reviews, comments) and
returns a structured, ranked EvidenceResponse - no bespoke REST client.
"""
import os
import logging

from openai import OpenAI

from models.evidence import EvidenceResponse
from utils.prompt_loader import load_prompt

logger = logging.getLogger(__name__)
client = OpenAI()

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")  # use a read-only-scoped PAT for this
GITHUB_REPO = os.environ.get("GITHUB_REPO")    # e.g. "your-username/pulsemetrics-api"
GITHUB_MCP_URL = "https://api.githubcopilot.com/mcp/"


def get_github_evidence_response(person: str, days: int = 14, max_results: int = 3) -> EvidenceResponse:
    if not GITHUB_TOKEN or not GITHUB_REPO:
        logger.warning("GITHUB_TOKEN or GITHUB_REPO not set; skipping GitHub search")
        return EvidenceResponse(items=[], note="GitHub search is not configured.")

    base_prompt = load_prompt("final_response")
    instructions = (
        f"{base_prompt}\n\n"
        f"You have GitHub MCP tools available. Repository: {GITHUB_REPO}.\n"
        f"Find evidence of meaningful contribution by GitHub user '{person}' from the "
        f"last {days} days: pull requests they authored; reviews and comments they left "
        f"on others' PRs (their own collaboration); and - most importantly - reviews and "
        f"comments OTHERS left on {person}'s own PRs (peer recognition). Check each "
        f"comment's reaction counts where available and prioritize highly-reacted peer "
        f"recognition. Select at most {max_results} of the strongest items."
    )

    try:
        response = client.responses.parse(
            model="gpt-4.1-mini",
            tools=[{
                "type": "mcp",
                "server_label": "github",
                "server_url": GITHUB_MCP_URL,
                "headers": {"Authorization": f"Bearer {GITHUB_TOKEN}"},
                "require_approval": "never",
            }],
            input=instructions,
            text_format=EvidenceResponse,
        )
        result = response.output_parsed
    except Exception:
        logger.exception("GitHub MCP evidence retrieval failed")
        return EvidenceResponse(items=[], note="GitHub search failed. Check application logs.")

    logger.info("GitHub MCP evidence for %s: %d items", person, len(result.items))
    return result