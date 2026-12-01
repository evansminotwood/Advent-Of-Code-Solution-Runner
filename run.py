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


SCALES = [0.125, 0.25, 0.5, 1.0]
TIME_BUDGET = 0.2  # seconds spent re-running a fast function to get a stable timing

# Candidate growth models, compared by how well t = c * f(n) fits the measurements.
MODELS = {
    "O(1)": lambda n: np.ones_like(n),
    "O(log n)": lambda n: np.log(n + 1),
    "O(n)": lambda n: n,
    "O(n log n)": lambda n: n * np.log(n + 1),
    "O(n²)": lambda n: n ** 2,
    "O(n³)": lambda n: n ** 3,
}


def scale_input(data: str, scale: float):
    """Return about `scale` of the input and its size n, without cutting a line or token in half.

    Multi-line input is cut by lines (n = line count); single-line input by characters
    (n = character count), backing up to the nearest separator if there is one.
    """
    lines = data.splitlines()
    if len(lines) > 1:
        count = max(1, round(len(lines) * scale))
        return "\n".join(lines[:count]), count
    cut = max(1, int(len(data) * scale))
    if cut < len(data) and data[cut - 1].isalnum() and data[cut].isalnum():
        # Mid-token: back up to just after the last separator, or keep the cut if there is none.
        cut = next((i + 1 for i in range(cut - 1, -1, -1) if not data[i].isalnum()), cut)
    return data[:cut], cut


def time_call(func, arg) -> float:
    """Best-of-N runtime: repeat until TIME_BUDGET is spent, keep the fastest run."""
    best, total, runs = float("inf"), 0.0, 0
    while runs == 0 or (total < TIME_BUDGET and runs < 1000):
        start = time.perf_counter()
        func(arg)
        elapsed = time.perf_counter() - start
        best, total, runs = min(best, elapsed), total + elapsed, runs + 1
    return best


def estimate_empirical_complexity(func, data, full_time: float):
    """Estimate growth by timing the function on scaled subsets of the input.

    Returns (log-log exponent, best-fitting Big-O label), or (None, "N/A").
    """
    ns, times = [], []
    for scale in SCALES:
        subset, n = scale_input(data, scale)
        if ns and n == ns[-1]:
            continue  # input too small to produce a distinct size
        try:
            if scale == 1.0 and full_time >= TIME_BUDGET:
                elapsed = full_time  # slow solution: reuse the main run instead of repeating it
            else:
                elapsed = time_call(func, subset)
        except Exception:
            continue  # solution can't handle this partial input
        ns.append(n)
        times.append(max(elapsed, 1e-9))

    if len(ns) < 3:
        return None, "N/A"

    n = np.array(ns, dtype=float)
    log_t = np.log(np.array(times))
    exponent = np.polyfit(np.log(n), log_t, 1)[0]
    if exponent > 3.5:
        return exponent, f"O(n^{exponent:.1f}) or worse"

    # Each model has one free constant, so the variance of log(t / f(n)) is a fair fit score.
    best = min(MODELS, key=lambda name: np.var(log_t - np.log(MODELS[name](n))))
    return exponent, best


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

            exponent, big_o_label = estimate_empirical_complexity(func, data, elapsed)

            print(f"\n🎄 AoC {year} Day {day} {part_func_name} Result: {result}")
            print(f"⏱ Runtime: {format_time(elapsed)}")
            print(f"📊 Empirical Big-O: {big_o_label} (fitted exponent n^{exponent:.2f})" if exponent is not None else "📊 Empirical Big-O: N/A")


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

    if not os.environ.get("AOC_SESSION"):
        raise RuntimeError("AOC_SESSION not set. Run `uv run configure.py` first.")

    run(year=args.year, day=args.day, all_days=args.all)
