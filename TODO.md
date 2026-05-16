# openclaw-checkin TODO

## In Progress
- [x] T001: Initial project setup — copy script, add README, publish.json, push to grobomo/openclaw-checkin (direct push to main, no PR)

## Open
- [x] T204: **Fix embedded agent context growth** — Fixed 2026-05-16. Changes: (a) heartbeat frequency 60m→360m (6x cost reduction), (b) compaction mode safeguard→default (enables actual truncation), (c) cleared bloated 3.7MB/2049-msg session for agent:main:main. Gateway restarted cleanly. Backup at `~/.openclaw/openclaw.json.bak-pre-heartbeat-fix-20260516`.
- [x] T205: **Disable OpenClaw services** — Cron jobs already commented out, gateway stopped + disabled (`systemctl --user disable openclaw-gateway`). Zero token costs. To re-enable: `systemctl --user enable --now openclaw-gateway`.
- [x] T206: **Prevent gateway auto-start** — Disabled + added `99-never-start.conf` override with `ConditionPathExists=/dev/null-openclaw-disabled` (always fails). Heartbeat also removed from config. To undo: remove the override, daemon-reload, enable --now.
