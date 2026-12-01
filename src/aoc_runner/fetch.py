"""Download puzzle input from adventofcode.com."""
import os

import requests

from .config import user_agent

AOC_URL = "https://adventofcode.com/{year}/day/{day}/input"


def fetch_input(year: int, day: int) -> str:
    session = os.environ.get("AOC_SESSION")
    contact = os.environ.get("AOC_CONTACT")
    if not session or not contact:
        raise RuntimeError("Not configured. Run `aoc configure` first.")

    url = AOC_URL.format(year=year, day=day)
    response = requests.get(
        url,
        cookies={"session": session},
        headers={"User-Agent": user_agent(contact)},
        timeout=30,
    )

    if response.status_code == 404:
        raise RuntimeError(f"Input for {year} Day {day} isn't available yet. Has the puzzle unlocked?")
    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to fetch input ({response.status_code}). "
            "Your session cookie may have expired: run `aoc configure`."
        )

    return response.text
