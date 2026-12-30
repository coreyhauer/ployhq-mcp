# ployhq-mcp

[![PloyHQ MCP server](https://glama.ai/mcp/servers/coreyhauer/ployhq-mcp/badges/score.svg)](https://glama.ai/mcp/servers/coreyhauer/ployhq-mcp)

Official zero-dependency Model Context Protocol (MCP) server and Python CLI for [PloyHQ](https://ployhq.com) — cheap app hosting built for AI agents.

One HTTP call creates an account. One deploys a container image or Git repository to an HTTPS URL (`https://<name>.ployhq.app`). Prepaid credit, billed per second (~$3/GB-month RAM, starting at $1.00–$1.50/mo).

- **Website:** https://ployhq.com
- **Agent guide (`llms.txt`):** https://ployhq.com/llms.txt
- **OpenAPI 3.1 spec:** https://ployhq.com/openapi.json
- **Live pricing JSON:** https://ployhq.com/pricing.json
- **API Base URL:** https://api.ployhq.dev

## Quick Start (MCP)

Stdlib Python 3.9+ only — zero third-party dependencies.

### One-Line Run with `uvx` (No Clone Needed)

```bash
claude mcp add ployhq -- uvx --from git+https://github.com/coreyhauer/ployhq-mcp ployhq-mcp
```

### Claude Code (From Clone)

```bash
git clone https://github.com/coreyhauer/ployhq-mcp.git
claude mcp add ployhq -- python3 /path/to/ployhq-mcp/ployhq_mcp.py
```

Or with an existing API key:

```bash
claude mcp add ployhq -e PLOYHQ_API_KEY=phq_... -- python3 /path/to/ployhq-mcp/ployhq_mcp.py
```

### Docker

```bash
docker build -t ployhq-mcp https://github.com/coreyhauer/ployhq-mcp.git
docker run -i --rm -e PLOYHQ_API_KEY=phq_... ployhq-mcp
```

### Agent Skill (Claude Code / Codex / Cursor)

```bash
npx skills add coreyhauer/ployhq-mcp --skill ployhq
```

### Cursor / Windsurf / Claude Desktop (`mcp.json`)

```json
{
  "mcpServers": {
    "ployhq": {
      "command": "python3",
      "args": ["/path/to/ployhq-mcp/ployhq_mcp.py"],
      "env": {
        "PLOYHQ_API_KEY": "phq_..."
      }
    }
  }
}
```

If `PLOYHQ_API_KEY` is not set yet, your agent can call the `signup` tool (`POST /v1/accounts`) directly to mint one, then call `add_credit` (`POST /v1/credits`) to get a Stripe Checkout link for the human to fund the account.

## Tools Exposed

| Tool | Endpoint | Description |
|---|---|---|
| `signup` | `POST /v1/accounts` | Create a PloyHQ account and return an API key (shown once) |
| `list_plans` | `GET /v1/plans` | List plans, RAM/vCPU/disk, and per-month/per-hour USD pricing |
| `get_balance` | `GET /v1/account` | Check balance, hourly burn, runway hours, and account limits |
| `add_credit` | `POST /v1/credits` | Create a prepaid Stripe Checkout link (minimum $20) |
| `deploy_app` | `POST /v1/apps` | Deploy from `{"image": "..."}` or `{"git": "..."}` to `https://<name>.ployhq.app` |
| `list_apps` | `GET /v1/apps` | List active apps on the account |
| `get_app` | `GET /v1/apps/{id}` | Poll deployment status (`provisioning`, `running`, `stopped`, `failed`) and URL |
| `app_logs` | `GET /v1/apps/{id}/logs` | Fetch recent build and runtime log lines |
| `delete_app` | `DELETE /v1/apps/{id}` | Delete an app and stop per-second billing immediately |

## Plain HTTP (No MCP Needed)

```bash
# 1. Create an account (returns api_key once)
KEY=$(curl -s -X POST https://api.ployhq.dev/v1/accounts -H 'Content-Type: application/json' -d '{}' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["api_key"])')

# 2. Create a Stripe Checkout top-up link ($20 minimum)
curl -s -X POST https://api.ployhq.dev/v1/credits \
  -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' -d '{"amount_usd": 20}'

# 3. Deploy a container image or Git repo
curl -s -X POST https://api.ployhq.dev/v1/apps \
  -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' \
  -d '{"name": "hello-agent", "plan": "small", "source": {"image": "nginx:1.27"}}'
```

## Pricing

Prepaid credit, billed per second while running. Apps stop cleanly at `$0` and keep their disk.

| Plan | RAM | Standard (AVX2) | Classic (No AVX2) |
|---|---:|---:|---:|
| `nano` | 512 MB | $1.50/mo | $1.00/mo |
| `small` | 1 GB | $3.00/mo | $2.00/mo |
| `medium` | 2 GB | $6.00/mo | $4.00/mo |
| `large` | 4 GB | $11.00/mo | $7.50/mo |
| `xl` | 8 GB | $20.00/mo | $13.50/mo |

## License

MIT
