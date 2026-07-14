import logging
import re

from models.agent import Action
from cli.formatter import format_evidence_response
from services.llm_service import create_plan, generate_evidence_response, generate_context_answer
from services.query_builder import build_rts_query
from services.slack_service import search_slack
from services.github_service import get_github_evidence_response
from services.jira_service import get_jira_evidence_response
from services import conversation_store
from utils.authz import is_authorized
from cli.formatter import format_capabilities
from utils.team import resolve_person_key, resolve_display_name, resolve_github_login, resolve_jira_account

CAPABILITY_PHRASES = {
    "help", "what can you do", "what can you do?", "how does this work",
    "how does this work?", "what tools do you have", "what tools can you use",
    "what integrations do you support", "what sources can you search",
}

logger = logging.getLogger(__name__)


def extract_max_results(text: str, default: int = 3) -> int:
    match = re.search(r"top\s*(\d+)", text.lower())
    if match:
        return int(match.group(1))
    return default


def handle_user_message(user_message: str, client, action_token: str | None, requesting_user_id: str, channel: str | None = None, thread_ts: str | None = None) -> str:
    logger.info("User message: %s", user_message)

    normalized = user_message.strip().lower().rstrip("?")
    if normalized in CAPABILITY_PHRASES:
        return format_capabilities()

    prior_context = conversation_store.get_context(channel, thread_ts)
    prior_context_text = conversation_store.format_context_for_planner(prior_context)

    plan = create_plan(user_message, prior_context=prior_context_text)
    max_results = extract_max_results(user_message)

    logger.info("Planner action=%s intent=%s person=%s max_results=%s", plan.action, plan.intent, plan.person, max_results)

    if plan.action == Action.RESPOND:
        return plan.direct_response or "What workplace contribution would you like me to find?"

    if plan.action == Action.ANSWER_FROM_CONTEXT:
        cached_evidence = (prior_context or {}).get("evidence")
        if not cached_evidence:
            return "I don't have anything from earlier in this conversation to refer back to - what would you like me to search for?"
        return generate_context_answer(user_message, cached_evidence["evidence_response"], cached_evidence["source_label"])

    source_label_by_action = {
        Action.SEARCH_GITHUB: "GitHub evidence",
        Action.SEARCH_JIRA: "Jira evidence",
        Action.SEARCH_SLACK: "Slack evidence",
    }
    if plan.action in source_label_by_action:
        # Remember the topic as soon as we know it, even before we know if
        # the specific person resolves or passes authorization - so "how
        # about Sue?" after a denial still continues the same search kind.
        conversation_store.save_topic(channel, source_label_by_action[plan.action], plan)

    display_name = None
    if plan.person:
        if plan.person.strip().lower() in {"me", "my", "myself", "i"}:
            person_key = resolve_person_key(requesting_user_id)
        else:
            person_key = resolve_person_key(plan.person)
        if not person_key:
            conversation_store.clear_evidence(channel)
            return f"I couldn't match `{plan.person}` to anyone in the directory. Try @mentioning them using their Slack handle."
        display_name = resolve_display_name(person_key, client)
        if not is_authorized(requesting_user_id, person_key):
            conversation_store.clear_evidence(channel)
            return (f"You don't have permission to search for evidence about `{display_name}`. "
                    f"You can ask about your own contributions, or your direct reports'.")
        plan.person = person_key

    if plan.action == Action.SEARCH_GITHUB:
        if not plan.person:
            conversation_store.clear_evidence(channel)
            return "Who would you like me to find GitHub contributions for?"

        github_login = resolve_github_login(plan.person)
        if not github_login:
            conversation_store.clear_evidence(channel)
            return f"`{display_name}` doesn't have a linked GitHub account."

        if channel and thread_ts:
            try:
                client.assistant_threads_setStatus(channel_id=channel, thread_ts=thread_ts, status="is searching GitHub for evidence...")
            except Exception:
                logger.exception("Failed to set assistant status")

        try:
            evidence_response = get_github_evidence_response(github_login, plan.days, max_results)
            final_text = format_evidence_response(evidence_response, source_label="GitHub evidence", person=display_name, days=plan.days)
            conversation_store.save_evidence(channel, user_message, plan, evidence_response, "GitHub evidence")
        except Exception:
            logger.exception("GitHub evidence retrieval failed")
            final_text = "GitHub search failed. Check the application logs."

        if channel and thread_ts:
            try:
                client.assistant_threads_setStatus(channel_id=channel, thread_ts=thread_ts, status="")
            except Exception:
                logger.exception("Failed to clear assistant status")

        return final_text

    if plan.action == Action.SEARCH_JIRA:
        if not plan.person:
            conversation_store.clear_evidence(channel)
            return "Who would you like me to find Jira tickets for?"

        jira_account = resolve_jira_account(plan.person)
        if not jira_account:
            conversation_store.clear_evidence(channel)
            return f"`{display_name}` doesn't have a linked Jira account."

        if channel and thread_ts:
            try:
                client.assistant_threads_setStatus(channel_id=channel, thread_ts=thread_ts, status="is searching Jira for evidence...")
            except Exception:
                logger.exception("Failed to set assistant status")

        try:
            evidence_response = get_jira_evidence_response(jira_account, plan.days, max_results)
            final_text = format_evidence_response(evidence_response, source_label="Jira evidence", person=display_name, days=plan.days)
            conversation_store.save_evidence(channel, user_message, plan, evidence_response, "Jira evidence")
        except Exception:
            logger.exception("Jira evidence retrieval failed")
            final_text = "Jira search failed. Check the application logs."

        if channel and thread_ts:
            try:
                client.assistant_threads_setStatus(channel_id=channel, thread_ts=thread_ts, status="")
            except Exception:
                logger.exception("Failed to clear assistant status")

        return final_text

    if not action_token:
        conversation_store.clear_evidence(channel)
        return "Slack search is unavailable for this message."

    if channel and thread_ts:
        try:
            client.assistant_threads_setStatus(channel_id=channel, thread_ts=thread_ts, status="is searching Slack for evidence...")
        except Exception:
            logger.exception("Failed to set assistant status")

    query = build_rts_query(plan)
    logger.info("RTS query: %s", query)
    evidence = search_slack(client=client, action_token=action_token,
                            query=query,
                            days=plan.days)

    evidence_response = generate_evidence_response(user_message=user_message, evidence=evidence, max_results=max_results)
    final_text = format_evidence_response(evidence_response, source_label="Slack evidence", person=display_name,
                                          days=plan.days)
    conversation_store.save_evidence(channel, user_message, plan, evidence_response, "Slack evidence")

    if channel and thread_ts:
        try:
            client.assistant_threads_setStatus(channel_id=channel, thread_ts=thread_ts, status="")
        except Exception:
            logger.exception("Failed to clear assistant status")

    return final_text