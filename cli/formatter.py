def format_help():
    return (
        "📘 *Try one of these:*\n\n"
        "*Slash Commands*\n"
        "• /open-ledger github alex 30d — GitHub contributions for Alex (last 30 days)\n"
        "• /open-ledger jira alex 30d — Jira tickets for Alex (last 30 days)\n\n"
        "*Or send me a direct message in the app*\n"
        "Examples:\n"
        "• Find praise for Sue from the last 2 weeks.\n"
        "• Find Alex's GitHub contributions this month.\n"
        "• What Jira tickets has Sue worked on?\n"
    )

def format_retro_response(evidence, days):
    lines = [
        "*Open Ledger: Retro Prep*",
        f"_Looking at the last {days} days._",
        "",
    ]

    for index, item in enumerate(evidence, start=1):
        lines.append(f"*{index}. {item['person']} — {item['theme']}*")
        lines.append("*Evidence:*")

        for signal in item["signals"]:
            lines.append(f"• {signal}")

        lines.append("*Sources:*")
        for source in item["sources"]:
            lines.append(f"• {source}")

        lines.append("*Suggested kudos:*")
        lines.append(item["kudos"])
        lines.append("")

    return "\n".join(lines)


def format_person_response(person, evidence, days):
    if not evidence:
        return f"No evidence found for `{person}` in the last {days} days."

    return format_retro_response(evidence, days)

def format_search_results(results):
    if not results:
        return f"No matching Slack evidence found."

    lines = ["*Slack evidence found:*"]

    for result in results[:5]:
        lines.append(
            f"• {result.get('author_name', 'Unknown')}: "
            f"{result.get('content', '')}\n"
            f"  {result.get('permalink', '')}"
        )

    return "\n".join(lines)

from models.evidence import EvidenceResponse, EvidenceCategory

CATEGORY_EMOJI = {
    EvidenceCategory.PEER_RECOGNITION: "🏆",
    EvidenceCategory.DEMONSTRATED_CONTRIBUTION: "💡",
    EvidenceCategory.COLLABORATION: "🤝",
    EvidenceCategory.COMMUNITY_VALIDATION: "👍",
    EvidenceCategory.INSUFFICIENT_EVIDENCE: "❓",
}

def format_evidence_response(evidence_response: EvidenceResponse, source_label: str, person: str | None, days: int) -> str:
    header = f"*{source_label}*" + (f" for `{person}`" if person else "") + f" — last {days} days"

    if not evidence_response.items:
        note = evidence_response.note or "No meaningful evidence found."
        return f"{header}\n\n{note}"

    lines = [header, ""]
    for item in evidence_response.items:
        emoji = CATEGORY_EMOJI.get(item.category, "•")
        reaction_note = f"  _{item.reaction_score} reactions_" if item.reaction_score else ""
        lines.append(f"*{item.rank}. {emoji} {item.headline}*{reaction_note}")
        lines.append(item.detail)
        lines.append(f"<{item.url}|View source>")
        lines.append("")

    return "\n".join(lines).rstrip()

def format_capabilities() -> str:
    return (
        "I can help you find evidence of meaningful workplace contributions - "
        "peer recognition, collaboration, and impact - so you can prepare for "
        "retros, 1:1s, and performance conversations.\n\n"
        "*Working now:*\n"
        "• *Slack* (DM me) - search messages for recognition, contributions, and collaboration\n"
        "• *GitHub* (DM me, or `/open-ledger github <person> <days>`) - pull requests, reviews, and peer comments\n"
        "• *Jira* (DM me, or `/open-ledger jira <person> <days>`) - tickets worked on and their status\n\n"
        "*Coming soon:* Confluence"
    )