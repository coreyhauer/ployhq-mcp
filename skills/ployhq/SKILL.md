---
name: ployhq
description: Deploy and manage web apps, APIs, and containers on PloyHQ (https://ployhq.com) over plain HTTP or MCP with automatic HTTPS URLs (*.ployhq.app) and prepaid per-second billing.
---

# PloyHQ Deployment Skill

Deploy any container image or Git repository to a live HTTPS URL (`https://<name>.ployhq.app`) in 4 plain HTTP calls — no browser dashboard or CLI install required.

- **API Base URL:** `https://api.ployhq.dev`
- **Agent Docs (`llms.txt`):** `https://ployhq.com/llms.txt`
- **OpenAPI 3.1 Spec:** `https://ployhq.com/openapi.json`
- **Pricing JSON:** `https://ployhq.com/pricing.json`
- **Auth Header:** `Authorization: Bearer $PLOYHQ_API_KEY`

## Workflow

1. **Create an account (if `PLOYHQ_API_KEY` is not set):**
   ```bash
   curl -s -X POST https://api.ployhq.dev/v1/accounts \
     -H 'Content-Type: application/json' -d '{}'
   ```
   Save the returned `api_key` (`phq_...`) to `PLOYHQ_API_KEY` — it is shown once.

2. **Check balance or request prepaid credit ($20 minimum, no free tier, hard stop at $0):**
   ```bash
   curl -s https://api.ployhq.dev/v1/account -H "Authorization: Bearer $PLOYHQ_API_KEY"
   curl -s -X POST https://api.ployhq.dev/v1/credits \
     -H "Authorization: Bearer $PLOYHQ_API_KEY" \
     -H 'Content-Type: application/json' -d '{"amount_usd": 20}'
   ```
   Give the returned Stripe `checkout_url` to the human to complete the one-time top-up.

3. **Deploy an app (Docker image or Git repo):**
   ```bash
   curl -s -X POST https://api.ployhq.dev/v1/apps \
     -H "Authorization: Bearer $PLOYHQ_API_KEY" \
     -H 'Content-Type: application/json' \
     -d '{"name": "my-app", "plan": "small", "source": {"git": "https://github.com/you/repo"}}'
   ```
   Or with a container image: `{"source": {"image": "nginx:1.27-alpine"}}`.

4. **Poll until `status` is `running`, inspect logs, or delete:**
   - `GET /v1/apps/{id}` → returns `status` and live `url` (`https://<name>.ployhq.app`)
   - `GET /v1/apps/{id}/logs` → build and runtime logs
   - `DELETE /v1/apps/{id}` → deletes app and stops per-second billing immediately

Every error response includes `{"error": {"code", "message", "fix"}}` telling you the exact next step.
