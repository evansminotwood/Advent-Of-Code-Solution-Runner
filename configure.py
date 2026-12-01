"""Interactive setup: writes AOC_SESSION and AOC_USER_AGENT to .env.

Advent of Code asks automated tools to identify themselves with a User-Agent
that links to the code and gives a way to contact its author.
"""
import subprocess
from getpass import getpass
from pathlib import Path

from dotenv import dotenv_values, set_key

ENV_PATH = Path(".env")


def default_repo() -> str:
    """Best guess at the repo URL, from the git `origin` remote."""
    try:
        url = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""
    if url.startswith("git@"):
        url = url[len("git@"):].replace(":", "/", 1)
    return url.removeprefix("https://").removeprefix("http://").removesuffix(".git")


def ask(prompt: str, default: str = "") -> str:
    while True:
        suffix = f" [{default}]" if default else ""
        value = input(f"{prompt}{suffix}: ").strip() or default
        if value:
            return value
        print("  A value is required.")


def main():
    ENV_PATH.touch()
    current = dotenv_values(ENV_PATH)

    session = getpass("AoC session cookie (hidden; Enter keeps current): ").strip()
    session = session or current.get("AOC_SESSION") or ""
    if not session:
        raise SystemExit("A session cookie is required. See README for how to find it.")

    repo = ask("Repo URL for the User-Agent", default_repo())
    contact = ask("Contact email")
    user_agent = f"{repo} by {contact}"

    set_key(ENV_PATH, "AOC_SESSION", session)
    set_key(ENV_PATH, "AOC_USER_AGENT", user_agent)
    print(f"✅ Wrote {ENV_PATH}\n   User-Agent: {user_agent}")


if __name__ == "__main__":
    main()
