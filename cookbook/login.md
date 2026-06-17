# Login

## Context

Use this when Telegram Web needs to be authenticated or when you need to confirm the persistent profile still opens the user's Telegram account.

## Input

- Optional `--profile` path. Default: `$HOME/.agent/state/telegram-web-cloak/profile`.
- Optional `--headed` when the user needs to complete QR, phone, or 2FA login.

## Steps

### 1. Check Current Profile State

Run:

```bash
scripts/telegram-web-probe.py status \
  --out-dir /tmp/openclaw-telegram-web
```

If the JSON says `loggedIn: true`, continue with the requested operation.

### 2. Start User-Assisted Login If Needed

If `loggedIn` is false, run headed mode:

```bash
scripts/telegram-web-probe.py status \
  --headed \
  --timeout-ms 120000 \
  --settle-ms 5000 \
  --out-dir /tmp/openclaw-telegram-web
```

Ask the user to complete the Telegram Web login in the browser. Do not ask for Telegram codes in chat unless the user volunteers them as part of the browser flow.

### 3. Verify Login Persisted

Run `status` again without `--headed`. Confirm `loggedIn: true` and record the screenshot path.

## Done

Tell the user:
- Whether Telegram Web is logged in.
- The profile path used.
- The screenshot path.
