"""`aoc` command line: run solutions, scaffold new days, configure credentials."""
import argparse
import datetime
import importlib.util
import time
from pathlib import Path

from .complexity import estimate_empirical_complexity
from .config import configure, load_config
from .inputs import load_input
from .submit import submit

TEMPLATE = '''"""Advent of Code {year} Day {day}: https://adventofcode.com/{year}/day/{day}"""


def parse(data: str):
    return data.splitlines()


def part1(data: str):
    parsed = parse(data)
    return None


def part2(data: str):
    parsed = parse(data)
    return None
'''


def solution_path(root: Path, year: int, day: int) -> Path:
    return root / str(year) / "solutions" / f"day{day:02}.py"


def find_years(root: Path):
    return sorted(int(p.name) for p in root.iterdir() if p.is_dir() and p.name.isdigit())


def find_days(root: Path, year: int):
    """Return all day numbers implemented for a given year."""
    day_files = (root / str(year) / "solutions").glob("day[0-9][0-9].py")
    return sorted(int(f.stem[3:]) for f in day_files)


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


def load_solution(path: Path, year: int, day: int):
    spec = importlib.util.spec_from_file_location(f"aoc_solution_{year}_day{day:02}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_day(root: Path, year: int, day: int):
    path = solution_path(root, year, day)
    if not path.exists():
        print(f"⚠️  {path} not found, skipping...")
        return {}

    module = load_solution(path, year, day)
    data = load_input(root, year, day)
    results = {}

    for part_func_name in ["part1", "part2"]:
        if hasattr(module, part_func_name):
            func = getattr(module, part_func_name)
            start_time = time.perf_counter()
            result = func(data)
            elapsed = time.perf_counter() - start_time

            if result is None:
                print(f"\n⏳ AoC {year} Day {day} {part_func_name}: not solved yet")
                continue

            results[int(part_func_name[-1])] = result
            exponent, big_o_label = estimate_empirical_complexity(func, data, elapsed)

            print(f"\n🎄 AoC {year} Day {day} {part_func_name} Result: {result}")
            print(f"⏱ Runtime: {format_time(elapsed)}")
            print(f"📊 Empirical Big-O: {big_o_label} (fitted exponent n^{exponent:.2f})" if exponent is not None else "📊 Empirical Big-O: N/A")

    return results


def cmd_run(args):
    root = Path.cwd()
    years = find_years(root)
    year = args.year or (years[-1] if years else None)
    if year is None:
        raise SystemExit("No <year>/solutions folders here. Start one with `aoc new 1`.")

    days = find_days(root, year)
    if args.all and args.submit is not None:
        raise SystemExit("--submit works on one day at a time; drop --all.")
    if args.all:
        for d in days:
            run_day(root, year, d)
        return
    elif args.day:
        day = args.day
    elif days:
        day = days[-1]
    else:
        raise SystemExit(f"No solutions in {year}/solutions/. Start one with `aoc new 1 --year {year}`.")

    results = run_day(root, year, day)
    if args.submit is None:
        return
    level = args.submit or max(results, default=None)
    if level not in results:
        raise SystemExit(f"Nothing to submit: part {level or 1} returned no answer.")
    print()
    submit(root, year, day, level, results[level], confirm=not args.yes)


def cmd_new(args):
    path = solution_path(Path.cwd(), args.year, args.day)
    if path.exists():
        raise SystemExit(f"{path} already exists.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(TEMPLATE.format(year=args.year, day=args.day))
    print(f"📝 Created {path}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="aoc", description="Run Advent of Code solutions")
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="Run solutions (default: latest year, latest day)")
    run_p.add_argument("--year", type=int, help="Year of AoC")
    run_p.add_argument("--day", type=int, help="Specific day to run")
    run_p.add_argument("--all", action="store_true", help="Run all implemented days for the year")
    run_p.add_argument("--submit", type=int, nargs="?", const=0, choices=[1, 2], metavar="PART",
                       help="Submit an answer (default: the highest part that returned one)")
    run_p.add_argument("-y", "--yes", action="store_true", help="Submit without asking for confirmation")
    run_p.set_defaults(func=cmd_run)

    new_p = sub.add_parser("new", help="Create a solution file from the template")
    new_p.add_argument("day", type=int, choices=range(1, 26), metavar="DAY", help="Day number (1-25)")
    new_p.add_argument("--year", type=int, default=datetime.date.today().year, help="Year of AoC (default: this year)")
    new_p.set_defaults(func=cmd_new)

    conf_p = sub.add_parser("configure", help="Save your session cookie and contact email")
    conf_p.set_defaults(func=lambda args: configure())

    args = parser.parse_args(argv)
    load_config()
    try:
        args.func(args)
    except RuntimeError as e:
        raise SystemExit(f"❌ {e}")


if __name__ == "__main__":
    main()
