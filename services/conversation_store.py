# conversation_store.py
"""Short-lived, in-memory conversation memory - not a database or cache.
Holds only the single most recent turn per DM channel so a back-and-forth
can support 2-3 turns of follow-up ("tell me more about #2", "what about
last month") without persisting anything across restarts. Entries expire
after a short TTL so stale context never bleeds into an unrelated later
request.

Keyed by channel alone, not (channel, thread_ts): a plain sequential DM
(not an explicit Slack thread reply) gets a brand new thread_ts on every
top-level message, so keying on thread_ts would never actually match
across turns. A DM channel is inherently one person talking to the bot,
so channel alone is the stable, correct key here.

Topic vs. evidence, stored separately:
- "topic" (source/intent/days) survives a denial or "no linked account"
  outcome, so a follow-up naming a *different* person ("how about Sue?")
  still knows to continue the same kind of search instead of falling
  back to a default source.
- "evidence" (the actual retrieved items) is cleared on any turn that
  doesn't end in a fresh successful search, so a vague follow-up like
  "are you sure?" can never misfire onto stale evidence from an earlier,
  unrelated query.
"""
import time
import logging

logger = logging.getLogger(__name__)

_CONTEXT_TTL_SECONDS = 15 * 60  # 15 minutes

_store: dict[str, dict] = {}


def get_context(channel: str | None, thread_ts: str | None = None) -> dict | None:
    if not channel:
        return None

    entry = _store.get(channel)
    if not entry:
        return None

    if time.time() - entry["timestamp"] > _CONTEXT_TTL_SECONDS:
        _store.pop(channel, None)
        return None

    return entry


def save_topic(channel: str | None, source_label: str, plan) -> None:
    """Remembers just the kind of search being done - call this as soon as
    the source/intent is known, even before a specific person resolves or
    passes authorization."""
    if not channel:
        return

    entry = _store.setdefault(channel, {})
    entry["topic"] = {"source_label": source_label, "intent": plan.intent, "days": plan.days}
    entry["timestamp"] = time.time()


def save_evidence(channel: str | None, user_message: str, plan, evidence_response, source_label: str) -> None:
    """Call only on a genuinely successful search - persists the actual
    evidence for answer_from_context follow-ups."""
    if not channel:
        return

    entry = _store.setdefault(channel, {})
    entry["topic"] = {"source_label": source_label, "intent": plan.intent, "days": plan.days}
    entry["evidence"] = {
        "user_message": user_message,
        "plan": plan,
        "evidence_response": evidence_response,
        "source_label": source_label,
    }
    entry["timestamp"] = time.time()
    logger.info("Saved conversation evidence for %s", channel)


def clear_evidence(channel: str | None) -> None:
    """Wipes cached evidence (so stale results can't bleed into a later,
    unrelated follow-up) while keeping the topic, so a follow-up naming a
    new person still continues the same kind of search."""
    if channel and channel in _store:
        _store[channel].pop("evidence", None)
        _store[channel]["timestamp"] = time.time()
        logger.info("Cleared conversation evidence (kept topic) for %s", channel)


def format_context_for_planner(context: dict | None) -> str | None:
    """Renders stored context as text for the planner prompt."""
    if not context:
        return None

    topic = context.get("topic")
    evidence = context.get("evidence")

    if not topic and not evidence:
        return None

    lines = []
    if topic:
        lines.append(f"Previous topic: source={topic['source_label']}, intent={topic['intent']}, days={topic['days']}")

    if evidence:
        plan = evidence["plan"]
        evidence_response = evidence["evidence_response"]
        headlines = "\n".join(
            f"{item.rank}. [{item.category.value}] {item.headline}"
            for item in evidence_response.items
        ) or "(no items were found)"
        lines.append(f"Previous request: \"{evidence['user_message']}\"")
        lines.append(f"Evidence shown (person={plan.person}):\n{headlines}")
    else:
        lines.append("No evidence is currently cached (the last attempt didn't complete a search) - "
                      "do not use answer_from_context, there is nothing to answer from.")

    return "\n".join(lines)
