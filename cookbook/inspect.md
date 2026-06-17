# Inspect

## Context

Use this when the user asks what is currently visible in a Telegram chat, or when you need proof of message layout, thinking/tool event messages, reminders, heartbeat messages, or approval prompts.

## Input

- Chat name as it appears in Telegram Web, for example `Wretch Vaultcrack`.
- Optional output directory. Default: `/tmp/openclaw-telegram-web`.

## Steps

### 1. Open The Chat

Run:

```bash
scripts/telegram-web-probe.py open-chat \
  --chat "Wretch Vaultcrack" \
  --out-dir /tmp/openclaw-telegram-web \
  --max-text 20000
```

### 2. Read The JSON

Use the `text` field as the exact visible Telegram Web text snapshot. Use the `screenshot` field as the visual proof path.

### 3. Compare Against Expected UI

For OpenClaw provider verification, check for separate visible message blocks such as:

- user prompt
- `Thinking`
- tool call title
- tool result or failure
- final answer
- inline keyboard buttons
- reminder/heartbeat text

Do not infer UI behavior from backend logs when Telegram Web text contradicts it.

## Done

Tell the user:
- What was visible.
- Whether the expected item was present.
- Screenshot path.
