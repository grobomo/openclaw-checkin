#!/usr/bin/env python3
"""Claude Code → OpenClaw checkin API.

Standalone script that any Claude Code session can call to report status
back to OpenClaw in real-time. Designed to be called from hook modules,
CLAUDE.md instructions, or manually.

Usage:
    # Report task completion
    python openclaw-checkin.py --status done --task T035 --detail "PR #17, 12/12 tests pass"

    # Report a blocker
    python openclaw-checkin.py --status blocked --task T036 --detail "MS Graph token expired"

    # Report progress mid-task
    python openclaw-checkin.py --status progress --task T035 --detail "watchdog installed, running tests"

    # Report test results
    python openclaw-checkin.py --status tests --task T035 --detail "12/12 pass, 0 fail"

    # Free-form message
    python openclaw-checkin.py --message "Starting work on openclaw project, 3 tasks queued"

Environment:
    OPENCLAW_URL     API endpoint (default: http://localhost:18789/v1/chat/completions)
    OPENCLAW_TOKEN   Auth token (default: read from ~/.openclaw/openclaw.json)
    OPENCLAW_MODEL   Model name (default: openclaw)

Exit codes:
    0  Message delivered and OpenClaw responded
    1  OpenClaw unreachable or error
    2  Invalid arguments
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request


def read_token():
    """Read gateway auth token from openclaw.json."""
    config_path = os.path.expanduser("~/.openclaw/openclaw.json")
    try:
        with open(config_path) as f:
            config = json.load(f)
        return config.get("gateway", {}).get("auth", {}).get("token", "")
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        return ""


def send_to_openclaw(message, url=None, token=None, model=None, timeout=120,
                     fire_and_forget=False):
    """POST a message to OpenClaw's chat API. Returns reply text or None.

    If fire_and_forget=True, sends the request with a 5s timeout and doesn't
    care about the response. This is best for status reports where Claude Code
    shouldn't block waiting for Opus to think.
    """
    url = url or os.environ.get(
        "OPENCLAW_URL", "http://localhost:18789/v1/chat/completions"
    )
    token = token or os.environ.get("OPENCLAW_TOKEN") or read_token()
    model = model or os.environ.get("OPENCLAW_MODEL", "openclaw")

    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": message}],
        "max_tokens": 512,
    }).encode()

    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")

    if fire_and_forget:
        # Just confirm OpenClaw received the request (connection accepted)
        # Don't wait for the LLM response — Opus thinking can take 60s+
        try:
            urllib.request.urlopen(req, timeout=5)
        except Exception:
            pass  # best-effort delivery
        return "sent"

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            result = json.loads(resp.read())
            return result["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        print(f"OpenClaw HTTP error: {e.code}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"OpenClaw error: {e}", file=sys.stderr)
        return None


def format_status(status, task, detail, project=None):
    """Format a structured status message for OpenClaw."""
    project = project or os.environ.get("CLAUDE_PROJECT_DIR", "")
    if project:
        project = os.path.basename(project)

    parts = [f"[CLAUDE-CHECKIN] status={status}"]
    if task:
        parts.append(f"task={task}")
    if project:
        parts.append(f"project={project}")
    if detail:
        parts.append(f"detail={detail}")
    return " | ".join(parts)


def main():
    parser = argparse.ArgumentParser(
        description="Report status from Claude Code to OpenClaw"
    )
    parser.add_argument("--status", choices=["done", "blocked", "progress", "tests", "error"],
                        help="Status type")
    parser.add_argument("--task", help="Task ID (e.g. T035)")
    parser.add_argument("--detail", help="Details about the status")
    parser.add_argument("--project", help="Project name (default: from CLAUDE_PROJECT_DIR)")
    parser.add_argument("--message", help="Free-form message (overrides --status)")
    parser.add_argument("--quiet", "-q", action="store_true",
                        help="Suppress OpenClaw's reply output")
    parser.add_argument("--fire-and-forget", "-f", action="store_true",
                        help="Send without waiting for response (best for hooks)")
    parser.add_argument("--timeout", type=int, default=120,
                        help="Request timeout in seconds (default 120 for opus thinking)")
    args = parser.parse_args()

    if not args.message and not args.status:
        parser.error("Either --status or --message is required")

    if args.message:
        message = args.message
    else:
        message = format_status(args.status, args.task, args.detail, args.project)

    reply = send_to_openclaw(message, timeout=args.timeout,
                             fire_and_forget=args.fire_and_forget)

    if reply is None:
        print("CHECKIN FAILED: OpenClaw unreachable", file=sys.stderr)
        sys.exit(1)

    if not args.quiet:
        print(f"OpenClaw: {reply}")

    sys.exit(0)


if __name__ == "__main__":
    main()
