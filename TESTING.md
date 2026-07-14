# Testing instructions for judges

The workspace has a small directory of test accounts pre-wired with different combinations of linked GitHub/Jira accounts and reporting relationships, so you can exercise authorization, missing-account handling, and cross-source search without any extra setup.

| Person | Slack | GitHub | Jira | Reports to   |
|---|---|---|---|--------------|
| Ranjita | ✅ | ✅ | ✅ | (no manager) |
| James | ✅ | — | ✅ | Ranjita      |
| Tim Smith | ✅ | ✅ | ✅ | Ranjita      |
| Phillip Lim | ✅ | ✅ | — | Ranjita      |
| Rosario Bennet | ✅ | — | — | (no manager) |
| Sue | ✅ | — | — | Ranjita      |
| Judge account (`testing@devpost.com`) | ✅ | — | — | (no manager) |
| Judge account (`slackhack@salesforce.com`) | ✅ | — | — | (no manager) |

**To test manager-of-report access under your own judge account:** the two judge accounts above start with no direct reports, so by default you can only test the "no permission" denial case. To exercise manager-level access as yourself, open `utils/team.py` and set your account's key as the `"manager"` value for one or more of the other test entries — for example, changing `tim_smith`'s `"manager"` from `"sd0bg6rh1xtm_user"` to your own key. Once saved, you (as that judge account) can search Tim's Slack, GitHub, and Jira contributions directly, covering the full range of authorized scenarios without needing anyone else's Slack login.

## Suggested test sequences

Run these as whichever user is logged into the test Slack workspace:

1. **Self-service** — DM: "What have I contributed this month?" — should resolve to your own identity with no need to name yourself.
2. **Manager-of-report access** — as Ranjita, DM: "Find GitHub contributions for Tim from the last 30 days." — should succeed (direct report).
3. **Authorization denial** — as Ranjita, DM: "Find evidence for Rosario." — should be denied (no reporting relationship either way).
4. **No linked account** — DM: "Find Jira tickets for Phillip." — should return a clear "doesn't have a linked Jira account" message rather than an error.
5. **Cross-source, same person** — DM the same person's name for Slack, then GitHub, then Jira, and confirm all three return in the same cited format.
6. **Conversational follow-up** — after any successful search, ask a vague follow-up like "are you sure?" or "what about the second one?" and confirm it answers from the evidence already shown rather than searching again.
7. **Slash commands** — try `/open-ledger github tim 30` and `/open-ledger jira tim 30` in a DM with the app; try the same slash command in a regular channel and confirm it explains DM-only usage instead.
8. **Unrecognized person** — DM: "Find evidence for @nobody" — should ask you to @mention using their Slack handle rather than silently failing.
