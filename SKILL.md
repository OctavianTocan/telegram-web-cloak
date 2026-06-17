---
name: telegram-web-cloak
description: Use Telegram Web through CloakBrowser for real user-visible testing, screenshots, inline keyboard clicks, message sending, and OpenClaw bot verification. Trigger when the user asks to test Telegram itself, verify what Telegram users see, inspect Wretch/Alaric chats, click Telegram inline buttons, or use CloakBrowser with Telegram Web.
stages: [debug, test, verify]
benefits-from: [cloakbrowser, systematic-debugging]
---

# Telegram Web Cloak

Use an authenticated Telegram Web session in CloakBrowser to verify what a real Telegram user can see and do. Prefer this over Bot API or logs when the question is user-visible chat behavior, inline keyboard behavior, message ordering, or whether a bot actually replied.

## Variables

- **PROFILE_DIR**: `$HOME/.agent/state/telegram-web-cloak/profile`
- **OUT_DIR**: `/tmp/openclaw-telegram-web`
- **TELEGRAM_WEB_URL**: `https://web.telegram.org/a/`
- **PROBE_SCRIPT**: `scripts/telegram-web-probe.py`

## How It Works

The bundled probe launches a persistent CloakBrowser profile, opens Telegram Web, and drives it through Playwright-style APIs. It emits JSON with visible page text and a screenshot path so the agent can prove the actual Telegram surface, not just backend logs.

## Commands

| Command | Purpose |
| --- | --- |
| `/telegram-web-cloak login` | Open/verify the persistent Telegram Web session and handle user-assisted login. |
| `/telegram-web-cloak inspect` | Open a chat, capture visible text, and save a screenshot. |
| `/telegram-web-cloak send` | Send a message and optionally wait for visible reply text. |
| `/telegram-web-cloak click` | Click an inline keyboard/text button such as `Allow` or `Deny`. |
| `/telegram-web-cloak verify-bot` | Run an end-to-end bot-visible tracer with a unique sentinel. |

## Cookbook

Each command has a detailed step-by-step guide. **Read the relevant cookbook file before executing a command.**

| Command | Cookbook | Use When |
| --- | --- | --- |
| login | [cookbook/login.md](cookbook/login.md) | Telegram Web needs authentication or a profile sanity check. |
| inspect | [cookbook/inspect.md](cookbook/inspect.md) | You need exact current Telegram chat text or a screenshot. |
| send | [cookbook/send.md](cookbook/send.md) | You need to send a user-like Telegram message and wait for visible text. |
| click | [cookbook/click.md](cookbook/click.md) | You need to press Telegram inline buttons, approval prompts, or keyboards. |
| verify-bot | [cookbook/verify-bot.md](cookbook/verify-bot.md) | You need an end-to-end proof that a Telegram bot replied in the chat UI. |

## Rules

1. Run `scripts/telegram-web-probe.py` directly or with `/usr/local/bin/cloakbrowser-python`; do not run it with plain `python3`.
2. Use a persistent profile. Do not create disposable profiles for verification unless the user explicitly asks to test first-login.
3. Save screenshots for every final proof. Include the screenshot path in working notes or final summaries.
4. Use unique sentinel strings for bot verification, and avoid secrets or destructive commands in Telegram messages.
5. Prefer visible Telegram Web proof over Bot API proof for user-facing behavior; use logs/Bot API only to explain backend state.
6. If sandboxed Chromium fails with `SIGTRAP`, `EPERM`, or browser launch errors, rerun the probe with escalated execution rather than changing the script.

## Related Skills

**Works with:** /cloakbrowser, /systematic-debugging, /openclaw-agent-ops-check
