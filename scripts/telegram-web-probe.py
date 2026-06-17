#!/usr/local/bin/cloakbrowser-python
"""Probe Telegram Web through an authenticated CloakBrowser profile.

The script emits JSON and writes screenshots for user-visible verification.
Run it directly or through /usr/local/bin/cloakbrowser-python, not python3.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Callable

from cloakbrowser import launch_persistent_context


DEFAULT_PROFILE = os.environ.get(
    "TELEGRAM_WEB_PROFILE",
    str(Path.home() / ".agent" / "state" / "telegram-web-cloak" / "profile"),
)
DEFAULT_OUT_DIR = os.environ.get("TELEGRAM_WEB_OUT_DIR", "/tmp/openclaw-telegram-web")
TELEGRAM_WEB_URL = os.environ.get("TELEGRAM_WEB_URL", "https://web.telegram.org/a/")


def emit(value: dict[str, Any]) -> None:
    print(json.dumps(value, ensure_ascii=False), flush=True)


def slugify(value: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "-", value.strip()).strip("-")
    return slug or "telegram-web"


def body_text(page: Any, timeout_ms: int = 5000) -> str:
    return page.locator("body").inner_text(timeout=timeout_ms)


def launch_page(args: argparse.Namespace) -> tuple[Any, Any]:
    ctx = launch_persistent_context(
        args.profile,
        headless=not args.headed,
        humanize=True,
    )
    page = ctx.new_page()
    page.goto(TELEGRAM_WEB_URL, wait_until="domcontentloaded", timeout=args.timeout_ms)
    page.wait_for_timeout(args.settle_ms)
    return ctx, page


def is_login_screen(text: str) -> bool:
    return (
        "Log in to Telegram by QR Code" in text
        or "LOG IN BY PHONE NUMBER" in text
        or "LOG IN WITH PASSKEY" in text
    )


def require_logged_in(page: Any) -> None:
    text = body_text(page)
    if is_login_screen(text):
        raise SystemExit("Telegram Web profile is not logged in.")


def screenshot(page: Any, out_dir: Path, name: str) -> str:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{slugify(name)}.png"
    page.screenshot(path=str(path), full_page=True)
    return str(path)


def open_chat(page: Any, chat: str, timeout_ms: int) -> None:
    require_logged_in(page)
    page.get_by_text(chat, exact=False).first.click(timeout=timeout_ms)
    page.wait_for_timeout(3000)


def send_text(page: Any, text: str, timeout_ms: int) -> None:
    editors = page.locator('[contenteditable="true"]')
    count = editors.count()
    if count < 1:
        raise SystemExit("No Telegram Web message composer found.")
    editor = editors.nth(count - 1)
    editor.click(timeout=timeout_ms)
    page.keyboard.press("Control+A")
    page.keyboard.press("Backspace")
    page.keyboard.type(text, delay=10)
    page.wait_for_timeout(500)
    page.keyboard.press("Enter")


def occurrence_count(text: str, needle: str) -> int:
    if not needle:
        return 0
    return text.count(needle)


def wait_for_text(
    page: Any,
    needle: str,
    timeout_s: float,
    poll_s: float,
    min_occurrences: int = 1,
) -> tuple[bool, int, str]:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        text = body_text(page, timeout_ms=3000)
        occurrences = occurrence_count(text, needle)
        if occurrences >= min_occurrences:
            return True, occurrences, text
        page.wait_for_timeout(int(poll_s * 1000))
    text = body_text(page, timeout_ms=3000)
    occurrences = occurrence_count(text, needle)
    return occurrences >= min_occurrences, occurrences, text


def click_text(page: Any, text: str, timeout_ms: int) -> str:
    candidates: list[tuple[str, Callable[[], Any]]] = [
        ("role-button", lambda: page.get_by_role("button", name=text, exact=True)),
        ("button", lambda: page.locator("button", has_text=text)),
        ("aria-button", lambda: page.locator('[role="button"]', has_text=text)),
        ("text", lambda: page.get_by_text(text, exact=True)),
        ("text-fuzzy", lambda: page.get_by_text(text, exact=False)),
    ]
    errors: list[str] = []
    for name, build in candidates:
        try:
            locator = build()
            count = locator.count()
            if count < 1:
                continue
            locator.nth(count - 1).click(timeout=timeout_ms)
            page.wait_for_timeout(2000)
            return name
        except Exception as exc:  # pragma: no cover - probe diagnostics
            errors.append(f"{name}: {exc}")
    raise SystemExit("Could not click text: " + "; ".join(errors))


def command_status(args: argparse.Namespace) -> int:
    ctx, page = launch_page(args)
    try:
        text = body_text(page)
        path = screenshot(page, Path(args.out_dir), "telegram-web-status")
        emit(
            {
                "ok": True,
                "loggedIn": not is_login_screen(text),
                "url": page.url,
                "title": page.title(),
                "text": text[: args.max_text],
                "screenshot": path,
            }
        )
        return 0
    finally:
        ctx.close()


def command_open(args: argparse.Namespace) -> int:
    ctx, page = launch_page(args)
    try:
        open_chat(page, args.chat, args.timeout_ms)
        text = body_text(page)
        path = screenshot(page, Path(args.out_dir), f"{args.chat}-open")
        emit({"ok": True, "chat": args.chat, "text": text[: args.max_text], "screenshot": path})
        return 0
    finally:
        ctx.close()


def command_send(args: argparse.Namespace) -> int:
    ctx, page = launch_page(args)
    try:
        open_chat(page, args.chat, args.timeout_ms)
        before_text = body_text(page, timeout_ms=3000)
        before_count = occurrence_count(before_text, args.text)
        send_text(page, args.text, args.timeout_ms)
        outbound_seen, outbound_occurrences, outbound_text = wait_for_text(
            page,
            args.text,
            args.outbound_wait_s,
            args.poll_s,
            before_count + 1,
        )
        if not outbound_seen:
            path = screenshot(page, Path(args.out_dir), f"{args.chat}-send-failed-outbound")
            emit(
                {
                    "ok": False,
                    "chat": args.chat,
                    "sent": args.text,
                    "phase": "outbound",
                    "beforeOccurrences": before_count,
                    "occurrences": outbound_occurrences,
                    "text": outbound_text[: args.max_text],
                    "screenshot": path,
                }
            )
            return 2
        waited_for = args.wait_contains or args.text
        matched, matched_occurrences, matched_text = wait_for_text(
            page, waited_for, args.wait_s, args.poll_s, args.min_occurrences
        )
        final_text = body_text(page)
        path = screenshot(page, Path(args.out_dir), f"{args.chat}-send")
        emit(
            {
                "ok": matched,
                "chat": args.chat,
                "sent": args.text,
                "outboundSeen": outbound_seen,
                "outboundBeforeOccurrences": before_count,
                "outboundOccurrences": outbound_occurrences,
                "waitContains": waited_for,
                "minOccurrences": args.min_occurrences,
                "occurrences": matched_occurrences,
                "finalOccurrences": occurrence_count(final_text, waited_for),
                "matched": matched,
                "text": matched_text[: args.max_text],
                "finalText": final_text[: args.max_text],
                "screenshot": path,
            }
        )
        return 0 if matched else 3
    finally:
        ctx.close()


def command_wait(args: argparse.Namespace) -> int:
    ctx, page = launch_page(args)
    try:
        open_chat(page, args.chat, args.timeout_ms)
        matched, occurrences, text = wait_for_text(
            page, args.text, args.wait_s, args.poll_s, args.min_occurrences
        )
        path = screenshot(page, Path(args.out_dir), f"{args.chat}-wait")
        emit(
            {
                "ok": matched,
                "chat": args.chat,
                "waitContains": args.text,
                "minOccurrences": args.min_occurrences,
                "occurrences": occurrences,
                "text": text[: args.max_text],
                "screenshot": path,
            }
        )
        return 0 if matched else 3
    finally:
        ctx.close()


def command_click(args: argparse.Namespace) -> int:
    ctx, page = launch_page(args)
    try:
        open_chat(page, args.chat, args.timeout_ms)
        method = click_text(page, args.text, args.timeout_ms)
        waited_for = args.wait_contains or args.text
        matched, occurrences, text = wait_for_text(
            page, waited_for, args.wait_s, args.poll_s, args.min_occurrences
        )
        final_text = body_text(page)
        path = screenshot(page, Path(args.out_dir), f"{args.chat}-click")
        emit(
            {
                "ok": matched,
                "chat": args.chat,
                "clicked": args.text,
                "clickMethod": method,
                "waitContains": waited_for,
                "minOccurrences": args.min_occurrences,
                "occurrences": occurrences,
                "finalOccurrences": occurrence_count(final_text, waited_for),
                "matched": matched,
                "text": text[: args.max_text],
                "finalText": final_text[: args.max_text],
                "screenshot": path,
            }
        )
        return 0 if matched else 3
    finally:
        ctx.close()


def add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--profile", default=DEFAULT_PROFILE)
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    parser.add_argument("--headed", action="store_true")
    parser.add_argument("--timeout-ms", type=int, default=60000)
    parser.add_argument("--settle-ms", type=int, default=3000)
    parser.add_argument("--max-text", type=int, default=12000)


def add_wait_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--wait-s", type=float, default=60.0)
    parser.add_argument("--poll-s", type=float, default=2.0)
    parser.add_argument("--min-occurrences", type=int, default=1)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status")
    add_common(status)
    status.set_defaults(func=command_status)

    open_parser = sub.add_parser("open-chat")
    add_common(open_parser)
    open_parser.add_argument("--chat", required=True)
    open_parser.set_defaults(func=command_open)

    send = sub.add_parser("send")
    add_common(send)
    add_wait_options(send)
    send.add_argument("--chat", required=True)
    send.add_argument("--text", required=True)
    send.add_argument("--wait-contains")
    send.add_argument("--outbound-wait-s", type=float, default=15.0)
    send.set_defaults(func=command_send)

    wait = sub.add_parser("wait-for")
    add_common(wait)
    add_wait_options(wait)
    wait.add_argument("--chat", required=True)
    wait.add_argument("--text", required=True)
    wait.set_defaults(func=command_wait)

    click = sub.add_parser("click-text")
    add_common(click)
    add_wait_options(click)
    click.add_argument("--chat", required=True)
    click.add_argument("--text", required=True)
    click.add_argument("--wait-contains")
    click.set_defaults(func=command_click)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
