# Architecture

Freelance Hunter is backend-first. The API owns discovery, persistence, filtering, scoring, AI analysis, notifications, audit logs, and user settings. Telegram and the web dashboard are replaceable client layers.

## Flow

1. Scheduler invokes platform agents.
2. Agents collect and normalize opportunities.
3. Duplicate detection runs before filtering.
4. Local filters reject irrelevant, low-value, or high-risk jobs.
5. Weighted scoring ranks qualified jobs.
6. Only qualified jobs above the AI threshold reach OpenAI.
7. AI responses are cached by model and content hash.
8. Alerts are delivered to users that match settings.

## Expansion

Add a platform by implementing `PlatformAgent`, returning `NormalizedOpportunity` records, and registering it in `app/agents/registry.py`.

