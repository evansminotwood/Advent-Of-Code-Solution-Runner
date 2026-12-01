"""Puzzle input, cached on disk so each input is downloaded only once."""
from pathlib import Path

from .fetch import fetch_input


def input_path(root: Path, year: int, day: int) -> Path:
    return root / str(year) / "inputs" / f"day{day:02}.txt"


def load_input(root: Path, year: int, day: int) -> str:
    path = input_path(root, year, day)

    if not path.exists():
        print(f"⬇️  Fetching input for {year} Day {day}")
        data = fetch_input(year, day)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data)

    # Only trailing newlines are removed: leading spaces can be part of the puzzle (e.g. column layouts).
    return path.read_text().rstrip("\n")
