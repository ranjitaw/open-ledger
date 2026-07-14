# intent_classifier.py
from dataclasses import dataclass
from enum import Enum


class Intent(str, Enum):
    GREETING = "greeting"
    HELP = "help"
    RETRO_PREP = "retro_prep"
    PERSON_SEARCH = "person_search"
    SLACK_SEARCH = "slack_search"
    GITHUB_SEARCH = "github_search"
    DOCS_SEARCH = "docs_search"
    UNSUPPORTED = "unsupported"


@dataclass
class ClassifiedIntent:
    intent: Intent
    query: str
    person: str | None = None
    days: int = 14

def classify_intent(text: str) -> ClassifiedIntent:
    normalized = " ".join(text.lower().strip().split())

    if normalized in {"hi", "hello", "hey", "good morning", "good afternoon"}:
        return ClassifiedIntent(
            intent=Intent.GREETING,
            query=text,
        )

    if normalized in {"help", "what can you do", "how does this work"}:
        return ClassifiedIntent(
            intent=Intent.HELP,
            query=text,
        )

    if any(word in normalized for word in {"retro", "retrospective", "kudos"}):
        return ClassifiedIntent(
            intent=Intent.RETRO_PREP,
            query=text,
            days=extract_days(normalized),
        )

    if any(word in normalized for word in {"github", "pull request", "pr review", "merge request", "mr"}):
        return ClassifiedIntent(
            intent=Intent.GITHUB_SEARCH,
            query=text,
            person=extract_person(normalized),
            days=extract_days(normalized),
        )

    if any(word in normalized for word in {"google doc", "design doc", "document", "rfc"}):
        return ClassifiedIntent(
            intent=Intent.DOCS_SEARCH,
            query=text,
            person=extract_person(normalized),
            days=extract_days(normalized),
        )

    if any(word in normalized for word in {"slack", "message", "praise", "contribution", "recognition", "impact"}):
        person = extract_person(normalized)

        return ClassifiedIntent(
            intent=Intent.PERSON_SEARCH if person else Intent.SLACK_SEARCH,
            query=text,
            person=person,
            days=extract_days(normalized),
        )

    return ClassifiedIntent(
        intent=Intent.UNSUPPORTED,
        query=text,
    )


def extract_days(text: str) -> int:
    tokens = text.split()

    for index, token in enumerate(tokens):
        if token.endswith("d") and token[:-1].isdigit():
            return int(token[:-1])

        if token.isdigit() and index + 1 < len(tokens):
            next_token = tokens[index + 1]

            if next_token.startswith("day"):
                return int(token)

            if next_token.startswith("week"):
                return int(token) * 7

    return 14


def extract_person(text: str) -> str | None:
    tokens = text.split()

    for token in tokens:
        if token.startswith("@") and len(token) > 1:
            return token[1:]

    return None