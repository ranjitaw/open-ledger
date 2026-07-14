# llm_service.py
import json
from openai import OpenAI
from utils.prompt_loader import load_prompt
from models.agent import AgentPlan
from models.evidence import EvidenceResponse

client = OpenAI()

def generate_kudos(item):
    # client = get_client()
    prompt = f"""
Write a thoughtful, specific kudos message for an engineering retro.

Person: {item["person"]}
Contribution theme: {item["theme"]}
Evidence:
{chr(10).join("- " + s for s in item["signals"])}

Requirements:
- 2 to 3 sentences
- sincere, not exaggerated
- mention specific impact
- do not invent facts
"""

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt,
    )

    return response.output_text

def create_plan(user_message: str, prior_context: str | None = None) -> AgentPlan:

    planner_prompt = load_prompt("planner_v2")
    user_content = user_message
    if prior_context:
        user_content = (
            f"Prior conversation context:\n{prior_context}\n\n"
            f"New message: {user_message}"
        )

    response = client.responses.parse(
        model="gpt-4.1-mini",
        input=[
            {
                "role": "system",
                "content": planner_prompt,
            },
            {
                "role": "user",
                "content": user_content,
            },
        ],
        text_format=AgentPlan,
    )

    return response.output_parsed


def generate_context_answer(user_message: str, prior_evidence, source_label: str) -> str:
    """Answers a follow-up question using only evidence already shown in a
    prior turn - no new search. Kept to a single lightweight call, and
    grounded strictly in the cached evidence (same Evidence First rule as
    everywhere else: no inventing facts beyond what's listed)."""
    items_text = "\n".join(
        f"{item.rank}. [{item.category.value}] {item.headline} - {item.detail} "
        f"(source: {item.url}, reaction_score: {item.reaction_score})"
        for item in prior_evidence.items
    ) or "(no items were found in the previous search)"

    prompt = (
        "You are Open Ledger, continuing a conversation with a manager or employee. "
        "The user is asking a follow-up question about evidence you already showed them "
        "in the previous turn. Do not search again and do not invent facts - answer only "
        "using the evidence listed below. If the question can't be answered from this "
        "evidence, say so plainly and suggest they ask a new question instead.\n\n"
        f"Previously shown ({source_label}):\n{items_text}\n\n"
        f"Follow-up question: {user_message}"
    )

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt,
    )
    return response.output_text

def generate_evidence_response(
    user_message: str,
    evidence: list[dict],
    max_results: int = 3,
) -> EvidenceResponse:
    final_response_prompt = load_prompt("final_response")
    response = client.responses.parse(
        model="gpt-4.1-mini",
        input=[
            {"role": "system", "content": final_response_prompt},
            {
                "role": "user",
                "content": (
                    f"Original request:\n{user_message}\n\n"
                    f"Select at most {max_results} of the strongest items.\n\n"
                    f"Retrieved evidence:\n{json.dumps(evidence, indent=2)}"
                ),
            },
        ],
        text_format=EvidenceResponse,
    )
    return response.output_parsed