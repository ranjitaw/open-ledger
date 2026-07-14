# jira_service.py
"""Jira evidence retrieval via Atlassian's official Rovo MCP server
(mcp.atlassian.com), using OpenAI's native MCP tool support. Unlike the
GitHub/Slack sources, Jira comment reactions aren't reliably available
through any public API, so this intentionally stays literal: a list of
tickets the person worked on and their current status, not a subjective
"peer recognition" judgment.
"""
import os
import base64
import logging
from datetime import datetime, timedelta, timezone

from openai import OpenAI

from models.evidence import EvidenceResponse
from utils.prompt_loader import load_prompt

logger = logging.getLogger(__name__)
client = OpenAI()

JIRA_EMAIL = os.environ.get("JIRA_EMAIL")
JIRA_API_TOKEN = os.environ.get("JIRA_API_TOKEN")
JIRA_CLOUD_ID = os.environ.get("JIRA_CLOUD_ID")
JIRA_MCP_URL = "https://mcp.atlassian.com/v1/mcp"


def _auth_header() -> str:
    raw = f"{JIRA_EMAIL}:{JIRA_API_TOKEN}".encode("utf-8")
    return "Basic " + base64.b64encode(raw).decode("utf-8")


def get_jira_evidence_response(jira_account: str, days: int = 14, max_results: int = 5) -> EvidenceResponse:
    if not (JIRA_EMAIL and JIRA_API_TOKEN and JIRA_CLOUD_ID):
        logger.warning("Jira credentials not set; skipping Jira search")
        return EvidenceResponse(items=[], note="Jira search is not configured.")

    now = datetime.now(timezone.utc)
    since = now - timedelta(days=days)
    # JQL only accepts these hardcoded date formats: yyyy-MM-dd, yyyy-MM-dd HH:mm,
    # yyyy/MM/dd, yyyy/MM/dd HH:mm - NOT ISO 8601 with 'T'/'Z'/seconds. Using the
    # wrong format doesn't error, it just silently matches nothing.
    from_jql = since.strftime("%Y-%m-%d %H:%M")
    to_jql = now.strftime("%Y-%m-%d %H:%M")

    base_prompt = load_prompt("final_response")
    instructions = (
        f"{base_prompt}\n\n"
        f"You have Jira MCP tools available. Cloud ID: {JIRA_CLOUD_ID}.\n"
        f"Find Jira issues assigned to \"{jira_account}\" updated between \"{from_jql}\" and \"{to_jql}\". "
        f"In any JQL you construct, the assignee value must be wrapped in double quotes exactly like this: "
        f"assignee = \"{jira_account}\" - the '@' in the email address needs no escaping, it just needs to "
        f"stay inside double quotes, not single quotes. When building any JQL date comparisons, "
        f"use exactly this format: \"yyyy-MM-dd HH:mm\" (e.g. \"{to_jql}\") - JQL does not accept "
        f"ISO 8601 timestamps with 'T', 'Z', or seconds; using the wrong format silently matches "
        f"zero issues instead of erroring, so use these exact literal values, do not reformat them. "
        f"For each issue, report: the issue key and summary as the headline, the issue's description "
        f"and current status (e.g. Done, In Review, In Progress) as the detail, and the issue URL. "
        f"Use category 'demonstrated_contribution' for all items - do not attempt to judge peer "
        f"recognition, since Jira doesn't expose comment reactions. Leave reaction_score at 0. "
        f"Do not invent issues, descriptions, or statuses - only report what the tool actually returns. "
        f"Select at most {max_results} issues, most recently updated first."
    )

    try:
        response = client.responses.parse(
            model="gpt-4.1-mini",
            tools=[{
                "type": "mcp",
                "server_label": "jira",
                "server_url": JIRA_MCP_URL,
                "headers": {"Authorization": _auth_header()},
                "require_approval": "never",
            }],
            input=instructions,
            text_format=EvidenceResponse,
        )

        for item in response.output:
            if getattr(item, "type", None) == "mcp_call":
                logger.info(
                    "MCP call: name=%s arguments=%s status=%s error=%s output=%s",
                    getattr(item, "name", None),
                    getattr(item, "arguments", None),
                    getattr(item, "status", None),
                    getattr(item, "error", None),
                    getattr(item, "output", None),
                )

        result = response.output_parsed
    except Exception:
        logger.exception("Jira MCP evidence retrieval failed")
        return EvidenceResponse(items=[], note="Jira search failed. Check application logs.")

    logger.info("Jira MCP evidence for %s: %d items", jira_account, len(result.items))
    return result
