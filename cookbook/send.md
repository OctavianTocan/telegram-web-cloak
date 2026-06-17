# Send

## Context

Use this when you need to send a real Telegram Web message as the authenticated user and optionally wait for a visible bot reply.

## Input

- Chat name.
- Message text.
- Optional `wait_contains` sentinel text.
- Optional timeout.

## Steps

### 1. Choose A Safe Sentinel

For bot verification, use a unique, harmless sentinel such as:

```text
WRETCH_POST_FIX_OFFSET_OK_20260617
```

Do not include secrets, tokens, destructive commands, or private credentials in probe text.

### 2. Send The Message

Run:

```bash
scripts/telegram-web-probe.py send \
  --chat "Wretch Vaultcrack" \
  --text "Reply with exactly WRETCH_SENTINEL_YYYYMMDD_HHMM." \
  --wait-contains "WRETCH_SENTINEL_YYYYMMDD_HHMM" \
  --timeout-ms 120000 \
  --out-dir /tmp/openclaw-telegram-web \
  --max-text 20000
```

### 3. Interpret Result

- `ok: true` means the expected text was visible in Telegram Web before timeout.
- `outboundSeen: true` means Telegram Web showed the sent user message.
- `screenshot` points to the final captured UI.

If `ok` is false but logs show backend activity, do not claim user-visible success. Inspect the screenshot and chat text first.

## Done

Tell the user:
- Whether outbound message appeared.
- Whether expected reply text appeared.
- Screenshot path.
