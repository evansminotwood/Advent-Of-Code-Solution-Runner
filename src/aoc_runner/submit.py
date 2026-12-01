"""Submit answers to adventofcode.com, without repeating guesses or ignoring wait timers.

Every answer sent is logged next to the input (<year>/inputs/dayNN.answers.json), so the
same answer is never sent twice. When Advent of Code says to wait, the end of the wait is
saved in the user config folder, and nothing is sent until it has passed.
"""
import json
import os
import re
import time
from pathlib import Path

import requests

from .config import config_path, user_agent
from .inputs import input_path

AOC_URL = "https://adventofcode.com/{year}/day/{day}/answer"


def answers_path(root: Path, year: int, day: int) -> Path:
    return input_path(root, year, day).with_suffix(".answers.json")


def load_answers(root: Path, year: int, day: int) -> dict:
    path = answers_path(root, year, day)
    return json.loads(path.read_text()) if path.exists() else {}


def record_answer(root: Path, year: int, day: int, level: int, answer: str, verdict: str):
    log = load_answers(root, year, day)
    log.setdefault(str(level), {})[answer] = verdict
    path = answers_path(root, year, day)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(log, indent=2) + "\n")


def cooldown_path() -> Path:
    return config_path().parent / "submit_cooldown"


def cooldown_remaining() -> float:
    """Seconds left before Advent of Code accepts another answer (0 if none)."""
    path = cooldown_path()
    if not path.exists():
        return 0.0
    return max(0.0, float(path.read_text()) - time.time())


def set_cooldown(seconds: float):
    path = cooldown_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(str(time.time() + seconds))


def parse_wait(text: str) -> float | None:
    """Wait time stated in a response: "You have 1m 34s left to wait" or "please wait 5 minutes"."""
    m = re.search(r"You have (?:(\d+)m )?(\d+)s left to wait", text)
    if m:
        return int(m.group(1) or 0) * 60 + int(m.group(2))
    m = re.search(r"please wait (\w+) minutes?", text)
    if m:
        n = m.group(1)
        return (int(n) if n.isdigit() else 1) * 60  # "one minute" is spelled out
    return None


def parse_response(html: str) -> tuple[str, float | None]:
    """Return (verdict, wait seconds) from the answer page."""
    m = re.search(r"<article>(.*?)</article>", html, re.S)
    text = re.sub(r"<[^>]+>", "", m.group(1) if m else html)
    wait = parse_wait(text)

    if "That's the right answer" in text:
        return "correct", None
    if "That's not the right answer" in text:
        hint = re.search(r"your answer is too (high|low)", text)
        return (f"wrong (too {hint.group(1)})" if hint else "wrong"), wait or 60
    if "You gave an answer too recently" in text:
        return "too soon", wait
    if "You don't seem to be solving the right level" in text:
        return "already solved or locked", None
    return f"unrecognized response: {text.strip()[:200]}", None


def post_answer(year: int, day: int, level: int, answer: str) -> str:
    session = os.environ.get("AOC_SESSION")
    contact = os.environ.get("AOC_CONTACT")
    if not session or not contact:
        raise RuntimeError("Not configured. Run `aoc configure` first.")

    response = requests.post(
        AOC_URL.format(year=year, day=day),
        data={"level": str(level), "answer": answer},
        cookies={"session": session},
        headers={"User-Agent": user_agent(contact)},
        timeout=30,
    )
    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to submit ({response.status_code}). "
            "Your session cookie may have expired: run `aoc configure`."
        )
    return response.text


def submit(root: Path, year: int, day: int, level: int, answer, confirm: bool = True):
    answer = str(answer).strip()
    tried = load_answers(root, year, day).get(str(level), {})

    correct = [a for a, v in tried.items() if v == "correct"]
    if correct:
        print(f"⭐ Part {level} is already solved: the answer was {correct[0]}")
        return
    if answer in tried:
        print(f"🔁 Already tried {answer} for part {level}: {tried[answer]}. Not sending it again.")
        return

    wait = cooldown_remaining()
    if wait > 0:
        print(f"⏳ Advent of Code asked to wait: {wait:.0f}s left before you can submit again.")
        return

    if confirm and input(f"📮 Submit {answer} for {year} Day {day} part {level}? [y/N] ").strip().lower() != "y":
        print("Not submitted.")
        return

    verdict, wait = parse_response(post_answer(year, day, level, answer))
    if wait:
        set_cooldown(wait)
    if verdict == "correct" or verdict.startswith("wrong"):
        record_answer(root, year, day, level, answer, verdict)

    if verdict == "correct":
        print(f"⭐ {answer} is correct!")
    elif verdict.startswith("wrong"):
        print(f"❌ {answer} is {verdict}. Wait {wait:.0f}s before trying again.")
    elif verdict == "too soon":
        print(f"⏳ Submitted too soon: {wait:.0f}s left to wait." if wait else "⏳ Submitted too soon.")
    else:
        print(f"⚠️  {verdict}")
