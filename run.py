import importlib
from pathlib import Path
from aoc.utils.input import load_input
from dotenv import load_dotenv
import os
import argparse
import time
import numpy as np

# Load environment variables
load_dotenv()
session = os.environ.get("AOC_SESSION")
if not session:
    raise RuntimeError("AOC_SESSION not set in environment variables")


def latest_year():
    years = [
        int(p.name[1:])
        for p in Path("aoc").iterdir()
        if p.is_dir() and p.name.startswith("y")
    ]
    return max(years)


def get_days(year: int):
    """Return all day numbers implemented for a given year."""
    day_files = Path(f"aoc/y{year}").glob("day*.py")
    days = sorted(int(f.stem[3:]) for f in day_files)
    return days


def format_time(t: float) -> str:
    """Format time to have at least 3 significant figures."""
    if t == 0:
        return "0 s"
    elif t < 0.001:
        return f"{t:.3e} s"
    elif t < 1:
        return f"{t:.3f} s"
    else:
        return f"{t:.3g} s"


def estimate_empirical_complexity(func, data, scales=[0.25, 0.5, 1.0]):
    """Estimate runtime growth by running the function on scaled subsets of data."""
    times = []
    for scale in scales:
        if isinstance(data, (list, tuple, str)):
            subset = data[:max(1, int(len(data) * scale))]
        else:
            subset = data
        start = time.perf_counter()
        try:
            func(subset)
        except Exception:
            return None 
        elapsed = time.perf_counter() - start
        times.append(elapsed)

    try:
        x = np.log(np.array(scales))
        y = np.log(np.array(times))
        slope, _ = np.polyfit(x, y, 1)
        return slope
    except Exception:
        return None


def get_big_o_label(exponent: float) -> str:
    """Return a rough Big-O label based on the empirical exponent."""
    if exponent is None:
        return "N/A"
    elif exponent < 0.1:
        return "O(1)"
    elif exponent < 0.5:
        return "O(log n)"
    elif exponent < 1.1:
        return "O(n)"
    elif exponent < 1.6:
        return "O(n log n)"
    elif exponent < 2.5:
        return "O(n²)"
    elif exponent < 3.5:
        return "O(n³)"
    elif exponent < 5:
        return f"O(n^{exponent:.2f})"
    elif exponent < 10:
        return "O(2^n)"
    else:
        return "O(n!) / super-exponential"


def run_day(year: int, day: int):
    module_name = f"aoc.y{year}.day{day:02}"

    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError:
        print(f"⚠️  Module {module_name} not found, skipping...")
        return

    data = load_input(year, day)

    for part_func_name in ["part1", "part2"]:
        if hasattr(module, part_func_name):
            func = getattr(module, part_func_name)
            start_time = time.perf_counter()
            result = func(data)
            elapsed = time.perf_counter() - start_time

            exponent = estimate_empirical_complexity(func, data)
            big_o_label = get_big_o_label(exponent)

            print(f"\n🎄 AoC {year} Day {day} {part_func_name} Result: {result}")
            print(f"⏱ Runtime: {format_time(elapsed)}")
            print(f"📊 Empirical Big-O Exponent: ~O(n^{exponent:.2f}) ({big_o_label})" if exponent else "📊 Empirical Big-O Exponent: N/A")


def run(year=None, day=None, all_days=False):
    year = year or latest_year()

    if all_days:
        for d in get_days(year):
            run_day(year, d)
    elif day:
        run_day(year, day)
    else:
        latest = max(get_days(year))
        run_day(year, latest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run AoC solutions")
    parser.add_argument("--year", type=int, help="Year of AoC")
    parser.add_argument("--day", type=int, help="Specific day to run")
    parser.add_argument("--all", action="store_true", help="Run all implemented days for the year")
    args = parser.parse_args()

    run(year=args.year, day=args.day, all_days=args.all)
