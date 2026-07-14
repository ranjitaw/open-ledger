# slack_service.py
from datetime import datetime, timedelta, timezone
import re
import logging
logger = logging.getLogger(__name__)

def search_slack(client, action_token: str, query: str, days: int = 14) -> list[dict]:
    after = int(
        (datetime.now(timezone.utc) - timedelta(days=days)).timestamp()
    )
    logger.info(
        "Searching Slack: %s",
        query,
    )
    response = client.api_call(
        api_method="assistant.search.context",
        json={
            "query": query,
            "action_token": action_token,
            "content_types": ["messages"],
            "channel_types": ["public_channel"],
            "include_context_messages": True,
            "include_bots": False,
            "after": after,
            "limit": 20,
        },
    )
    messages = response.data.get("results", {}).get("messages", [])
    logger.info(
        "RTS returned %d messages",
        len(messages),
    )
    return messages

def normalize_mentions(text: str, client, logger) -> str:
    """
    Replaces Slack user mentions like <@U123ABC> with the user's display name.
    """

    pattern = r"<@([A-Z0-9]+)>"

    def replace(match):
        user_id = match.group(1)

        try:
            response = client.users_info(user=user_id)
            profile = response["user"]["profile"]

            return "@" + (
                profile.get("display_name")
                or profile.get("real_name")
                or response["user"]["name"]
            )

        except Exception:
            logger.exception("User lookup failed")
            return match.group(0)

    return re.sub(pattern, replace, text)