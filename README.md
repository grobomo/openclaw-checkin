# openclaw-checkin

Standalone Python script for reporting status from Claude Code sessions to an OpenAI-compatible chat completions API (e.g. OpenClaw, any LLM gateway).

Zero dependencies beyond Python 3 stdlib. Designed for hook modules, shell scripts, or manual use.

## Usage

```bash
# Report task completion
python openclaw-checkin.py --status done --task T035 --detail "PR merged, 12/12 tests pass"

# Report a blocker
python openclaw-checkin.py --status blocked --task T036 --detail "API token expired"

# Report progress
python openclaw-checkin.py --status progress --task T035 --detail "tests running"

# Fire-and-forget (best for hooks — 5s timeout, non-blocking)
python openclaw-checkin.py --status done --task T035 --detail "done" --fire-and-forget

# Free-form message
python openclaw-checkin.py --message "Starting work on project"
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENCLAW_URL` | `http://localhost:18789/v1/chat/completions` | API endpoint |
| `OPENCLAW_TOKEN` | Read from `~/.openclaw/openclaw.json` | Bearer token |
| `OPENCLAW_MODEL` | `openclaw` | Model name in API request |

### Config file (`~/.openclaw/openclaw.json`)

```json
{ "gateway": { "auth": { "token": "your-token-here" } } }
```

## Statuses

| Status | Meaning |
|--------|---------|
| `done` | Task completed |
| `blocked` | Cannot proceed |
| `progress` | Work in progress |
| `tests` | Test results |
| `error` | Something went wrong |

## License

MIT
