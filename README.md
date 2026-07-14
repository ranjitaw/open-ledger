# Open Ledger

**Discover the impact you or your team made this sprint or quarter. Recognition backed by evidence, not memory.**

Submitted for the Slack "Agent for Good" track.

Open Ledger is a Slack AI agent that helps managers and employees find grounded, cited evidence of meaningful workplace contributions across Slack, GitHub, and Jira — to support retros, 1:1s, and performance conversations, without ever ranking people against each other.

---

## Design principles

- **Evidence-first** — every result links back to the original Slack message, GitHub PR/review, or Jira ticket. Nothing is invented.
- **No ranking of people** — Open Ledger never scores, rates, or compares employees. It surfaces facts, not verdicts.
- **Shared ledger** — the same tool works for a manager asking about a report, or anyone asking about their own contributions.
- **Authorization built in** — every request is checked in code: you can only search your own contributions, or your direct reports'.
- **Genuinely multi-source** — Slack, GitHub, and Jira through one consistent, cited response format.

See `architecture.svg` for the full request flow.

---

## How it works

A Slack DM or slash command goes to an LLM planner that extracts intent, source, person, and time window. That passes through an authorization gate (self or direct-report only), then routes to exactly one source:

- **Slack** — via Slack's own Real-Time Search API (public channels)
- **GitHub** — via GitHub's official, vendor-hosted MCP server (pull requests, reviews, comments)
- **Jira** — via Atlassian's official Rovo MCP server (issues assigned to the person, with status)

A second LLM call selects and formats the strongest evidence — capped, numbered, cited — before it's sent back privately in the same Slack DM. A short-lived, in-memory cache (cleared after 15 minutes) remembers the last topic and evidence per channel, so you can ask a natural follow-up ("are you sure?", "what about last month?") without repeating yourself.

---

## Setup

**Requirements:** Python 3.11+, a Slack app (Socket Mode enabled), an OpenAI API key, a GitHub personal access token, and an Atlassian API token.

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Create a `.env` file in the project root with:
   ```
   SLACK_APP_TOKEN=
   SLACK_BOT_TOKEN=
   OPENAI_API_KEY=
   GITHUB_TOKEN=
   GITHUB_REPO=
   JIRA_EMAIL=
   JIRA_API_TOKEN=
   JIRA_CLOUD_ID=
   ```

   - `SLACK_APP_TOKEN` / `SLACK_BOT_TOKEN` — from your Slack app's Socket Mode and OAuth settings.
   - `GITHUB_TOKEN` — a read-only-scoped GitHub personal access token; `GITHUB_REPO` is the `owner/repo` to search.
   - `JIRA_EMAIL` / `JIRA_API_TOKEN` — an Atlassian API token created with the MCP-scoped token flow (`id.atlassian.com/manage-profile/security/api-tokens`, using the "modern" scoped option, not a classic unscoped token). `JIRA_CLOUD_ID` is your site's cloud ID (found in your Jira site URL).
   - Your Jira site admin must also have API-token authentication enabled for the Rovo MCP server under Administration → Security → Rovo MCP Server.

3. Run it:
   ```
   python app.py
   ```

---

## Using it

**In a Slack DM** (natural language, works for all three sources):
- "Find peer recognition for Sue from the last 2 weeks."
- "What has James contributed this month?"
- "Show me my own GitHub work this sprint."
- "What Jira tickets has Alex worked on?"

**Slash commands** (GitHub and Jira, DM channel only):
```
/open-ledger github <person> <days>
/open-ledger jira <person> <days>
```

---

## Testing instructions for judges

See [`TESTING.md`](./TESTING.md) for the test account directory and suggested test sequences.

---

## Current limitations

- Slack search currently covers public channels only (not private channels or group DMs).
- Conversation memory is short-lived and in-memory (not a database) — it resets after 15 minutes or an app restart.
- Jira results are reported as-is (ticket + status); Jira doesn't expose comment reactions, so peer-recognition scoring isn't attempted for that source.

## What's next

Confluence integration, wider Slack search coverage, deeper multi-turn conversation memory, and factoring Slack reaction counts into peer-recognition signal strength.
