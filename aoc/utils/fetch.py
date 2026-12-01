from dotenv import load_dotenv
import os
import requests

load_dotenv()

AOC_URL = "https://adventofcode.com/{year}/day/{day}/input"

def fetch_input(year: int, day: int) -> str:
    session = os.environ.get("AOC_SESSION")
    if not session:
        raise RuntimeError("AOC_SESSION not set in environment variables")
    user_agent = os.environ.get("AOC_USER_AGENT")
    if not user_agent:
        raise RuntimeError("AOC_USER_AGENT not set. Run `uv run configure.py` first.")

    url = AOC_URL.format(year=year, day=day)
    response = requests.get(
        url,
        cookies={"session": session},
        headers={"User-Agent": user_agent}
    )

    if response.status_code != 200:
        raise RuntimeError(f"Failed to fetch input ({response.status_code})")

    return response.text.rstrip("\n")
