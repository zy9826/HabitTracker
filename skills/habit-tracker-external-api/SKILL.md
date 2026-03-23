---
name: habit-tracker-external-api
description: Use when Codex or another AI agent needs to read or write Habit Tracker business data through the external Bearer Token API, including listing items, categories, tags, checkins, and calendar aggregates, or generating API client code, curl commands, and integration scripts for PAT-based access.
---

# Habit Tracker External API

Use the external API with a personal access token (PAT).

## Workflow

1. Read `references/api.md` before producing integration code or calling endpoints.
2. Assume the base URL is `http://localhost:8000/api/v1` unless the user provides another URL.
3. Send the PAT with `Authorization: Bearer <PAT>`.
4. Use only business-data endpoints:
   - `/users/me`
   - `/items`
   - `/categories`
   - `/tags`
   - `/checkins`
   - `/calendar/*`
5. Do not use PAT for sensitive account operations such as:
   - privacy password changes
   - privacy unlock
   - PAT creation / revocation
6. When creating checkins, prefer timezone-aware ISO timestamps such as `2026-03-22T20:30:00+08:00`.
7. If the integration may touch private items, state that the PAT itself must have private-item permission; do not rely on web-session privacy unlock.

## Output rules

- Prefer short runnable examples over long explanations.
- Include the exact HTTP method, path, headers, and JSON body.
- If the user asks for code, default to Python `requests` or JavaScript `fetch` unless another stack is specified.
- When examples create or delete data, label them clearly as write operations.

## References

- API reference and examples: `references/api.md`
