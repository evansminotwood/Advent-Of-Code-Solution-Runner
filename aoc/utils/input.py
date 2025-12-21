from pathlib import Path
from .fetch import fetch_input


def load_input(year: int, day: int) -> str:
    path = Path("inputs") / str(year) / f"day{day:02}.txt"

    if not path.exists():
        print(f"⬇️  Fetching input for {year} Day {day}")
        path.parent.mkdir(parents=True, exist_ok=True)
        data = fetch_input(year, day)
        path.write_text(data)

    return path.read_text().strip()
