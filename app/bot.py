from __future__ import annotations

import datetime
import random
from dataclasses import dataclass


@dataclass
class BotResponse:
    text: str


HELP_TEXT = """Commands:
- hi / hello: greet
- help: show this help
- time: show server time (UTC)
- joke: tell a tiny joke
- echo <text>: repeat back your text
"""


def route_message(text: str) -> BotResponse:
    """
    Very small command router for clarity.
    """
    t = (text or "").strip()
    low = t.lower()

    if low in {"hi", "hello", "hey"}:
        return BotResponse("Hi! 👋 Type 'help' to see what I can do.")
    if low == "help":
        return BotResponse(HELP_TEXT)
    if low == "time":
        now = datetime.datetime.now(datetime.timezone.utc)
        return BotResponse(f"Current UTC time: {now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    if low == "joke":
        jokes = [
            "Why do programmers like dark mode? Because light attracts bugs. 🐛",
            "I told my computer I needed a break… it said: 'No problem, I'll go to sleep.' 😴",
            "There are 10 types of people: those who understand binary and those who don't. 🤖",
        ]
        return BotResponse(random.choice(jokes))
    if low.startswith("echo "):
        return BotResponse(t[5:].strip() or "Nothing to echo 😅")

    return BotResponse("I didn't catch that. Type 'help' for commands.")
