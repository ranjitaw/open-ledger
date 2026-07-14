from utils.team import TEAM, resolve_person_key
def _find_person_key(slack_user_id: str) -> str | None:
    for key, info in TEAM.items():
        if info.get("slack_user_id") == slack_user_id:
            return key
    return None

def is_authorized(requesting_slack_user_id: str, target_person: str) -> bool:
    requester_key = resolve_person_key(requesting_slack_user_id)
    if requester_key is None:
        return False

    target_key = resolve_person_key(target_person)
    if target_key is None:
        return False

    if requester_key == target_key:
        return True

    target_info = TEAM.get(target_key)
    return target_info.get("manager") == requester_key