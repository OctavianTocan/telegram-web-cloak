# Telegram Web Cloak

> Drive authenticated Telegram Web through CloakBrowser for user-visible bot verification.

## What It Does

This skill gives agents a reusable way to inspect Telegram chats, send messages, click inline keyboards, and capture screenshots using a persistent CloakBrowser profile. Use it when Bot API, logs, or database state are not enough because the question is what a Telegram user actually sees.

## Layout

```text
.
├── SKILL.md
├── cookbook/
│   ├── click.md
│   ├── inspect.md
│   ├── login.md
│   ├── send.md
│   └── verify-bot.md
└── scripts/
    └── telegram-web-probe.py
```

## Commands

| Command | Purpose |
| --- | --- |
| `/telegram-web-cloak login` | Check or complete Telegram Web authentication. |
| `/telegram-web-cloak inspect` | Open a chat and capture visible text plus screenshot. |
| `/telegram-web-cloak send` | Send a message and wait for visible text. |
| `/telegram-web-cloak click` | Click inline keyboard buttons. |
| `/telegram-web-cloak verify-bot` | Run a sentinel-based end-to-end bot check. |

## Installation

Local:

```bash
npx skills add <path-to-telegram-web-cloak> --list
```

Public:

```bash
npx skills add OctavianTocan/telegram-web-cloak
```

Manual copy:

```bash
mkdir -p ~/.agents/skills
cp -R telegram-web-cloak ~/.agents/skills/
```

## Usage

```bash
scripts/telegram-web-probe.py status
scripts/telegram-web-probe.py open-chat --chat "Wretch Vaultcrack"
scripts/telegram-web-probe.py send --chat "Wretch Vaultcrack" --text "Reply with exactly WRETCH_TEST." --wait-contains "WRETCH_TEST"
scripts/telegram-web-probe.py click-text --chat "Wretch Vaultcrack" --text "Allow" --wait-contains "Allowed pending prompt."
```

## License

MIT
