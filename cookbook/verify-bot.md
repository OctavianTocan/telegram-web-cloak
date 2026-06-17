# Verify Bot

## Context

Use this for end-to-end bot checks where the final proof must be what a Telegram user sees. This is the right operation for OpenClaw Wretch/Alaric verification after code, config, provider, heartbeat, reminder, approval, or routing changes.

## Input

- Chat name.
- Expected behavior.
- Unique sentinel.
- Optional backend checks, such as OpenClaw logs, Bot API backlog, or SQLite state.

## Steps

### 1. Establish Baseline

Inspect the chat:

```bash
scripts/telegram-web-probe.py open-chat \
  --chat "Wretch Vaultcrack" \
  --out-dir /tmp/openclaw-telegram-web \
  --max-text 20000
```

Record the screenshot and visible recent messages.

### 2. Send A Short Probe

Use a unique sentinel and a narrow instruction:

```bash
scripts/telegram-web-probe.py send \
  --chat "Wretch Vaultcrack" \
  --text "Reply with exactly WRETCH_E2E_SENTINEL_YYYYMMDD_HHMM." \
  --wait-contains "WRETCH_E2E_SENTINEL_YYYYMMDD_HHMM" \
  --timeout-ms 120000 \
  --out-dir /tmp/openclaw-telegram-web \
  --max-text 20000
```

### 3. Confirm User-Visible Outcome

Check:

- `ok` is true.
- `outboundSeen` is true.
- The final visible text contains the sentinel.
- The screenshot shows the chat after the reply.

### 4. Correlate Backend Evidence If Needed

If the user asks why something failed, correlate with logs/state only after Telegram Web proof:

```bash
journalctl -u openclaw-gateway --since "10 minutes ago" --no-pager
```

For OpenClaw Telegram work, check durable queue state and Bot API backlog only as supporting evidence. Do not use them as a substitute for the Telegram Web snapshot.

## Done

Tell the user:
- The exact sentinel used.
- Whether it appeared in Telegram Web.
- Screenshot path.
- Any backend correlation used.
