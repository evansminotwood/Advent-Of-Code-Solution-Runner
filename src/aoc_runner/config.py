"""Settings: session cookie and contact email for the Advent of Code User-Agent.

Settings live in a per-user file (~/.config/aoc-runner/.env) so they never end up
inside a solutions repo. Environment variables and a local ./.env take precedence.
"""
import os
from getpass import getpass
from pathlib import Path

from dotenv import dotenv_values, load_dotenv, set_key

REPO_URL = "github.com/evansminotwood/Advent-Of-Code-Solution-Runner"


def config_path() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "aoc-runner" / ".env"


def load_config():
    """Load settings; values already set win (environment, then ./.env, then the user config)."""
    load_dotenv(Path.cwd() / ".env")
    load_dotenv(config_path())


def user_agent(contact: str) -> str:
    """Advent of Code asks automated tools to link to their code and give a contact."""
    return f"{REPO_URL} by {contact}"


def ask(prompt: str, default: str = "") -> str:
    while True:
        suffix = f" [{default}]" if default else ""
        value = input(f"{prompt}{suffix}: ").strip() or default
        if value:
            return value
        print("  A value is required.")


def configure():
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(mode=0o600)
    current = dotenv_values(path)

    session = getpass("AoC session cookie (hidden; Enter keeps current): ").strip()
    session = session or current.get("AOC_SESSION") or ""
    if not session:
        raise SystemExit("A session cookie is required. See the README for how to find it.")
    contact = ask("Contact email for the User-Agent", current.get("AOC_CONTACT") or "")

    set_key(path, "AOC_SESSION", session)
    set_key(path, "AOC_CONTACT", contact)
    path.chmod(0o600)
    print(f"✅ Wrote {path}\n   User-Agent: {user_agent(contact)}")
