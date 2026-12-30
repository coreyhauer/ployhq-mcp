"""MCP server over stdio (newline-delimited JSON-RPC 2.0), stdlib only.
Each tool is a thin call to the HTTP API, so the API stays the one source of truth.

  PLOYHQ_API_URL=http://127.0.0.1:8790 PLOYHQ_API_KEY=phq_... python3 -m ployhq.mcp_server

Claude Code:  claude mcp add ployhq -e PLOYHQ_API_KEY=phq_... -- python3 -m ployhq.mcp_server
"""

import json
import os
import sys
import urllib.error
import urllib.request

PROTOCOL = "2025-06-18"
API = os.environ.get("PLOYHQ_API_URL", "https://api.ployhq.dev").rstrip("/")


def _key():
    return os.environ.get("PLOYHQ_API_KEY")


APP_ID = {"type": "string", "description": "App id, e.g. app_1a2b3c4d5e6f"}

TOOLS = [
    {"name": "signup",
     "description": "Create a PloyHQ account. Returns an api_key that is shown once: tell the user to "
                    "save it as PLOYHQ_API_KEY. Only needed if PLOYHQ_API_KEY is not set.",
     "inputSchema": {"type": "object", "properties": {"email": {"type": "string"}}},
     "call": ("POST", "/v1/accounts", None)},
    {"name": "list_plans", "description": "Plans and prices per CPU tier (RAM, shared vCPU, disk, USD per month and hour).",
     "inputSchema": {"type": "object", "properties": {}}, "call": ("GET", "/v1/plans", None)},
    {"name": "get_balance", "description": "Credit balance, spend per hour, and hours of runway left.",
     "inputSchema": {"type": "object", "properties": {}}, "call": ("GET", "/v1/account", None)},
    {"name": "add_credit",
     "description": "Add prepaid credit (minimum $20). Returns a checkout link the human must open and pay.",
     "inputSchema": {"type": "object", "required": ["amount_usd"],
                     "properties": {"amount_usd": {"type": "number", "minimum": 20}}},
     "call": ("POST", "/v1/credits", None)},
    {"name": "deploy_app",
     "description": "Deploy an app from a git repo or a container image. Returns its HTTPS url; poll "
                    "get_app until status is 'running'.",
     "inputSchema": {"type": "object", "required": ["name", "source"], "properties": {
         "name": {"type": "string", "description": "3-32 chars, lowercase letters, digits, hyphens"},
         "plan": {"type": "string", "enum": ["nano", "small", "medium", "large", "xl"], "default": "small"},
         "tier": {"type": "string", "enum": ["standard", "classic"], "default": "standard",
                  "description": "standard = AVX2 CPU, runs anything. classic = about a third cheaper, "
                                 "no AVX2; only for apps already known to run without it."},
         "source": {"type": "object", "description": '{"git": "<repo url>"} or {"image": "<image:tag>"}',
                    "properties": {"git": {"type": "string"}, "image": {"type": "string"}}}}},
     "call": ("POST", "/v1/apps", None)},
    {"name": "list_apps", "description": "List this account's apps and their status.",
     "inputSchema": {"type": "object", "properties": {}}, "call": ("GET", "/v1/apps", None)},
    {"name": "get_app", "description": "One app's status and url.",
     "inputSchema": {"type": "object", "required": ["id"], "properties": {"id": APP_ID}},
     "call": ("GET", "/v1/apps/{id}", "id")},
    {"name": "app_logs", "description": "Recent log lines for an app.",
     "inputSchema": {"type": "object", "required": ["id"], "properties": {"id": APP_ID}},
     "call": ("GET", "/v1/apps/{id}/logs", "id")},
    {"name": "delete_app", "description": "Delete an app and stop billing for it. Cannot be undone.",
     "inputSchema": {"type": "object", "required": ["id"], "properties": {"id": APP_ID}},
     "call": ("DELETE", "/v1/apps/{id}", "id")},
]
BY_NAME = {t["name"]: t for t in TOOLS}


def http(method, path, body=None):
    data = json.dumps(body).encode() if body is not None and method != "GET" else None
    headers = {"Content-Type": "application/json"}
    if _key():
        headers["Authorization"] = "Bearer " + _key()
    req = urllib.request.Request(API + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return False, json.load(r)
    except urllib.error.HTTPError as e:
        return True, json.loads(e.read() or b"{}")
    except urllib.error.URLError as e:
        return True, {"error": {"code": "unreachable", "message": str(e.reason),
                                "fix": f"Check PLOYHQ_API_URL ({API}) and your network."}}


def call_tool(name, args):
    tool = BY_NAME.get(name)
    if not tool:
        return True, {"error": {"code": "unknown_tool", "message": name}}
    method, path, path_arg = tool["call"]
    args = dict(args or {})
    if path_arg:
        path = path.replace("{%s}" % path_arg, str(args.pop(path_arg, "")))
    return http(method, path, args if method == "POST" else None)


def handle(msg):
    method, mid = msg.get("method"), msg.get("id")
    if mid is None:  # notification, e.g. notifications/initialized
        return None
    if method == "initialize":
        result = {"protocolVersion": msg.get("params", {}).get("protocolVersion", PROTOCOL),
                  "capabilities": {"tools": {}},
                  "serverInfo": {"name": "ployhq", "version": "0.1.0"},
                  "instructions": "Deploy apps to PloyHQ. Flow: signup (if no key) -> add_credit -> "
                                  "deploy_app -> get_app until running."}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [{k: t[k] for k in ("name", "description", "inputSchema")} for t in TOOLS]}
    elif method == "resources/list":
        result = {"resources": []}
    elif method == "prompts/list":
        result = {"prompts": []}
    elif method == "tools/call":
        p = msg.get("params", {})
        is_err, body = call_tool(p.get("name"), p.get("arguments"))
        result = {"content": [{"type": "text", "text": json.dumps(body, indent=2)}], "isError": is_err}
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"unknown method {method}"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            reply = handle(json.loads(line))
        except ValueError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
