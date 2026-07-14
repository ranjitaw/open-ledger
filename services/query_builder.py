from models.agent import AgentPlan, SearchIntent

# def build_rts_query(plan: AgentPlan) -> str:
#     days = plan.days
#     person = plan.person
#
#     if plan.intent == SearchIntent.PERSON_CONTRIBUTIONS:
#         return (
#             f"Find Slack messages from the last {days} days showing meaningful "
#             f"workplace contributions by {person}. Include peer recognition, "
#             f"demonstrated impact, collaboration, ownership, problem-solving, "
#             f"mentoring, useful insights, and well-received ideas. "
#             f"Exclude routine updates, scheduling, logistics, and unrelated mentions."
#         )
#
#     if plan.intent == SearchIntent.PEER_RECOGNITION:
#         return (
#             f"Find Slack messages from the last {days} days where coworkers explicitly "
#             f"recognized, thanked, praised, or credited {person} for meaningful work. "
#             f"Exclude messages authored by {person} when they are praising someone else."
#         )
#
#     if plan.intent == SearchIntent.COLLABORATION:
#         target = f" by {person}" if person else ""
#         return (
#             f"Find Slack messages from the last {days} days showing meaningful "
#             f"collaboration{target}, including helping teammates, sharing knowledge, "
#             f"mentoring, coordinating work, or unblocking others."
#         )
#
#     if plan.intent == SearchIntent.RETRO_PREP:
#         return (
#             f"Find Slack messages from the last {days} days showing meaningful workplace "
#             f"contributions that may deserve recognition in a retrospective. Include "
#             f"peer recognition, demonstrated impact, collaboration, ownership, useful "
#             f"insights, and highly engaged contributions. Exclude routine updates, "
#             f"logistics, generic thanks, and casual conversation."
#         )
#
#     return (
#         f"Find Slack messages from the last {days} days showing meaningful workplace "
#         f"contributions, impact, collaboration, ownership, problem-solving, mentoring, "
#         f"or valuable insights. Exclude routine updates and unrelated content."
#     )

# services/query_builder.py

from models.agent import AgentPlan, SearchIntent
from utils.team import slack_mention

def build_rts_query(plan: AgentPlan) -> str:
    days = plan.days
    person = slack_mention(plan.person) if plan.person else None

    if plan.intent == SearchIntent.PEER_RECOGNITION:
        return (
            f"Can you find messages from the last {days} days where teammates "
            f"recognized {person} for meaningful workplace contributions?"
        )

    if plan.intent == SearchIntent.PERSON_CONTRIBUTIONS:
        return (
            f"What meaningful workplace contributions did {person} make "
            f"during the last {days} days?"
        )

    if plan.intent == SearchIntent.COLLABORATION:
        if person:
            return (
                f"Can you find messages from the last {days} days showing "
                f"{person} helping or collaborating with teammates?"
            )

        return (
            f"Can you find messages from the last {days} days showing teammates "
            f"helping or collaborating with each other?"
        )

    if plan.intent == SearchIntent.RETRO_PREP:
        return (
            f"Can you find messages from the last {days} days where teammates "
            f"recognized meaningful workplace contributions?"
        )

    return (
        f"Can you find messages from the last {days} days about meaningful "
        f"workplace contributions?"
    )