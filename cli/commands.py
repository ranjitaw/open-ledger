# commands.py
import re

from .formatter import format_help, format_evidence_response
from services.github_service import get_github_evidence_response
from services.jira_service import get_jira_evidence_response
from utils.authz import is_authorized
from utils.team import resolve_person_key, resolve_github_login, resolve_jira_account, resolve_display_name
import logging
logger = logging.getLogger(__name__)


def extract_max_results(text: str, default: int = 3) -> int:
    match = re.search(r"top\s*(\d+)", text.lower())
    return int(match.group(1)) if match else default


def register_commands(app):
    @app.command("/open-ledger")
    def handle_open_ledger_command(ack, respond, command, client):
        ack()

        channel_id = command.get("channel_id", "")
        if not channel_id.startswith("D"):
            respond(
                text=(
                    "📘 *Open Ledger only works in a direct message with the app.*\n\n"
                    "*Search using a DM*\n"
                    "Send Open Ledger a direct message to search *Slack, GitHub, or Jira*.\n\n"

                    "*Examples*\n"
                    "• Find Slack evidence for @Sue from the last 14 days.\n"
                    "• Find GitHub contributions for @Sue from the last 14 days.\n"
                    "• Find Jira contributions for @Sue from the last 14 days.\n\n"
                    "*Or use slash commands for GitHub and Jira*\n"
                    "• /open-ledger github @Sue 14\n"
                    "• /open-ledger jira @Sue 14"
                ),
                response_type="ephemeral",
            )

            return

        text = command.get("text", "").strip()
        logger.info("Raw command text: %r", text)
        args = text.split()

        # Echoed at the top of every response, since a slash command's own
        # typed text doesn't stay visible in the channel the way a DM does -
        # without this, there'd be no record of what was actually run once
        # the response replaces it.
        command_echo = f"`/open-ledger {text}`" if text else "`/open-ledger`"

        def respond_with_echo(message: str, **kwargs):
            respond(text=f"{command_echo}\n{message}", **kwargs)

        if not args or args[0] == "help":
            respond_with_echo(format_help(), response_type="in_channel")
            return

        intent = args[0].lower()

        if intent == "hello":
            respond_with_echo("👋 Hello from Open Ledger!", response_type="in_channel")
            return

        if intent == "github":
            if len(args) < 2:
                respond_with_echo("Please specify a person. Example: `/open-ledger github alex 30d`", response_type="in_channel")
                return
            days = parse_days(args, default=14)
            max_results = extract_max_results(text)
            raw_person = args[1]
            requester_id = command["user_id"]

            if raw_person.strip().lower() in {"me", "my", "myself", "i"}:
                person_key = resolve_person_key(requester_id)
            else:
                person_key = resolve_person_key(raw_person)
            if not person_key:
                respond_with_echo(f"I don't recognize `{raw_person}`. Try @mentioning them using their Slack handle.", response_type="in_channel")
                return

            display_name = resolve_display_name(person_key, client)
            if not is_authorized(requester_id, person_key):
                respond_with_echo(f"You don't have permission to search for evidence about `{display_name}`. "
                                  f"You can search your own contributions, or your direct reports'.", response_type="in_channel")
                return

            github_login = resolve_github_login(person_key)
            if not github_login:
                respond_with_echo(f"`{display_name}` doesn't have a linked GitHub account.", response_type="in_channel")
                return

            respond_with_echo(f"🔍 Searching GitHub for {display_name}'s contributions...", response_type="in_channel")
            try:
                evidence_response = get_github_evidence_response(github_login, days, max_results)
                final_text = format_evidence_response(evidence_response, source_label="GitHub evidence",
                                                      person=display_name, days=days)
            except Exception:
                final_text = "GitHub search failed. Check the application logs."
            respond_with_echo(final_text, replace_original=True, response_type="in_channel")
            return

        if intent == "jira":
            if len(args) < 2:
                respond_with_echo("Please specify a person. Example: `/open-ledger jira alex 30d`", response_type="in_channel")
                return
            days = parse_days(args, default=14)
            max_results = extract_max_results(text)
            raw_person = args[1]
            requester_id = command["user_id"]

            if raw_person.strip().lower() in {"me", "my", "myself", "i"}:
                person_key = resolve_person_key(requester_id)
            else:
                person_key = resolve_person_key(raw_person)
            if not person_key:
                respond_with_echo(f"I don't recognize `{raw_person}`. Try @mentioning them using their Slack handle.", response_type="in_channel")
                return

            display_name = resolve_display_name(person_key, client)
            if not is_authorized(requester_id, person_key):
                respond_with_echo(f"You don't have permission to search for evidence about `{display_name}`. "
                                  f"You can search your own contributions, or your direct reports'.", response_type="in_channel")
                return

            jira_account = resolve_jira_account(person_key)
            if not jira_account:
                respond_with_echo(f"`{display_name}` doesn't have a linked Jira account.", response_type="in_channel")
                return

            respond_with_echo(f"🔍 Searching Jira for {display_name}'s tickets...", response_type="in_channel")
            try:
                evidence_response = get_jira_evidence_response(jira_account, days, max_results)
                final_text = format_evidence_response(evidence_response, source_label="Jira evidence",
                                                      person=display_name, days=days)
            except Exception:
                final_text = "Jira search failed. Check the application logs."
            respond_with_echo(final_text, replace_original=True, response_type="in_channel")
            return

        respond_with_echo(format_help(), response_type="in_channel")


def parse_days(args, default=14):
    for arg in args:
        if arg.endswith("d") and arg[:-1].isdigit():
            return int(arg[:-1])
        if arg.isdigit():
            return int(arg)
    return default
