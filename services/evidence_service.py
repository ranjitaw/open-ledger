# evidence_service.py
from models.agent import AgentPlan, Action, SearchIntent
from services.query_builder import build_rts_query
from services.slack_service import search_slack

def get_person_evidence(
    *,
    client,
    action_token: str,
    person: str,
    days: int = 14,
) -> list[dict]:
    plan = AgentPlan(
        action=Action.SEARCH_SLACK,
        intent=SearchIntent.PERSON_CONTRIBUTIONS,
        person=person,
        days=days,
    )

    query = build_rts_query(plan)

    return search_slack(
        client=client,
        action_token=action_token,
        query=query,
        days=days,
    )


def get_retro_evidence(
    *,
    client,
    action_token: str,
    days: int = 14,
) -> list[dict]:
    plan = AgentPlan(
        action=Action.SEARCH_SLACK,
        intent=SearchIntent.RETRO_PREP,
        days=days,
    )

    query = build_rts_query(plan)

    return search_slack(
        client=client,
        action_token=action_token,
        query=query,
        days=days,
    )
# def get_retro_evidence(days=14):


    # return [
    #     {
    #         "person": "James",
    #         "theme": "Checkout incident leadership",
    #         "signals": [
    #             "Helped debug the checkout timeout issue",
    #             "Two teammates referenced her analysis in Slack",
    #             "Related PR fixed retry handling",
    #         ],
    #         "sources": [
    #             "Slack thread: #checkout-incidents",
    #             "GitHub PR #412",
    #         ],
    #         "kudos": (
    #             "James, I want to recognize your leadership during the checkout incident. "
    #             "Your debugging approach helped the team narrow down the issue quickly, "
    #             "and the follow-up fix made the system more resilient."
    #         ),
    #     },
    #     {
    #         "person": "Ranjita",
    #         "theme": "Strong design review contribution",
    #         "signals": [
    #             "Left detailed comments on the caching design",
    #             "Feedback influenced the final design direction",
    #         ],
    #         "sources": [
    #             "Design discussion in #payments-platform",
    #             "GitHub PR #389",
    #         ],
    #         "kudos": (
    #             "Ranjita, thank you for the thoughtful design review. "
    #             "Your feedback helped improve the caching approach before implementation."
    #         ),
    #     },
    # ]
#
#
# def get_person_evidence(person, days=14):
#     all_evidence = get_retro_evidence(days)
#     return [item for item in all_evidence if item["person"].lower() == person]