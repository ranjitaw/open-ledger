import re
_MENTION_RE = re.compile(r"^<@([A-Z0-9]+)(\|[^>]+)?>$")

TEAM = {
    # jira_email = the address the person was invited to your Jira site with.
    # Fill these in once you've created tickets/assignees in Jira.
    "sd0bg6rh1xtm_user": {"slack_user_id": "U0BFYMH79AT", "github_login": "ranjitaw", "jira_email": "ranjitapurwar@gmail.com", "manager": None},
    "jpwilling":  {"slack_user_id": "U0BGCJ8NLLE",  "github_login": None,  "jira_email": "jpwilling@gmail.com", "manager": "sd0bg6rh1xtm_user"},
    "tim_smith":    {"slack_user_id": "U0BFYMEQBB9",    "github_login": "timsmith34", "jira_email": "tushi238@gmail.com", "manager": "sd0bg6rh1xtm_user"},
    "phillip_lim": {"slack_user_id": "U0BGE2U3CR0", "github_login": "philiplim23", "jira_email": None, "manager": "sd0bg6rh1xtm_user"},
    "testing@devpost.com":    {"slack_user_id": "U0BHY5CDZS4",    "github_login": None,    "jira_email": None, "manager": None},
    "slackhack@salesforce.com":   {"slack_user_id": "U0BH7GVV276",   "github_login": None,   "jira_email": None, "manager": None},
    "rosario_bennet":   {"slack_user_id": "U0BGE2RNFNE",   "github_login": None, "jira_email": None, "manager": None},
    "sue_marketing":    {"slack_user_id": "U0BGAPE5YDT",    "github_login": None, "jira_email": None, "manager": "sd0bg6rh1xtm_user"},
}

def resolve_person_key(identifier: str) -> str | None:
    """
    Resolve a Slack user ID ('U8063373'), a raw Slack mention
    ('<@U8063373>' or '<@U8063373|tim>'), or a plain typed name ('sue', '@sue')
    into the canonical TEAM key. Returns None if nothing matches.
    """
    if not identifier:
        return None

    identifier = identifier.strip().lstrip("@")

    match = _MENTION_RE.match(identifier)
    if match:
        identifier = match.group(1)

    # Slack user ID match
    for key, info in TEAM.items():
        if info.get("slack_user_id") == identifier:
            return key

    # Plain name match
    if identifier.lower() in TEAM:
        return identifier.lower()

    return None

def slack_mention(person_key: str) -> str | None:
    """Returns '<@U12345>' for embedding in RTS search queries — matches
    Slack's own search-filter syntax, and is unambiguous even if two
    people share a display name."""
    info = TEAM.get(person_key)
    slack_user_id = info.get("slack_user_id") if info else None
    return f"<@{slack_user_id}>" if slack_user_id else None

def resolve_display_name(person_key: str, client) -> str:
    info = TEAM.get(person_key)
    if not info:
        return person_key

    slack_user_id = info.get("slack_user_id")
    if slack_user_id:
        try:
            response = client.users_info(user=slack_user_id)
            profile = response["user"]["profile"]
            return profile.get("display_name") or profile.get("real_name") or person_key
        except Exception:
            pass

    return person_key.capitalize()

def resolve_github_login(person_key: str) -> str | None:
    info = TEAM.get(person_key.lower())
    return info.get("github_login") if info else None

def resolve_jira_account(person_key: str) -> str | None:
    info = TEAM.get(person_key.lower())
    return info.get("jira_email") if info else None