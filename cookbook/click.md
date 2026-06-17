# Click

## Context

Use this when Telegram shows an inline keyboard or button that must be clicked, especially OpenClaw approval prompts such as `Allow`, `Deny`, mode selectors, or Telegram managed selects.

## Input

- Chat name.
- Button text.
- Optional `wait_contains` text to confirm the click had an effect.

## Steps

### 1. Inspect First

Open the chat and confirm the button text is visible:

```bash
scripts/telegram-web-probe.py open-chat \
  --chat "Wretch Vaultcrack" \
  --out-dir /tmp/openclaw-telegram-web
```

### 2. Click The Button

Run:

```bash
scripts/telegram-web-probe.py click-text \
  --chat "Wretch Vaultcrack" \
  --text "Allow" \
  --wait-contains "Allowed pending prompt." \
  --timeout-ms 120000 \
  --out-dir /tmp/openclaw-telegram-web \
  --max-text 20000
```

The script tries button locators before text locators, so it avoids clicking a plain message label when an actual Telegram inline button exists.

### 3. Verify The Result

Read `clickMethod`, `matched`, and `screenshot`. If the click does not produce a visible change, check Bot API callback updates or gateway logs as secondary evidence, but do not claim user-visible success without Telegram Web proof.

## Done

Tell the user:
- Button clicked.
- Click method.
- Visible confirmation.
- Screenshot path.
