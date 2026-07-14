from services.agent_service import handle_user_message
import logging

logger = logging.getLogger(__name__)

def register_listeners(app):
    @app.event("message")
    def handle_dm_message(event, client, say):
        if event.get("channel_type") != "im":
            return
        if event.get("bot_id") or event.get("subtype"):
            return

        user_message = event.get("text", "").strip()
        if not user_message:
            return

        try:
            response = handle_user_message(
                user_message=user_message,
                client=client,
                action_token=event.get("action_token"),
                requesting_user_id=event["user"],
                channel=event.get("channel"),
                thread_ts=event.get("thread_ts") or event.get("ts"),
            )
            logger.info("Final response generated")
            say(response)
        except Exception:
            logger.exception("Open Ledger agent request failed")
            say("I couldn't complete that request. Please try again.")