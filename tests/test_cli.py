import pytest

from aoc_runner import cli
from aoc_runner.inputs import input_path


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))  # never read the real user config
    return tmp_path


def write_day(root, year, day, source, puzzle_input):
    path = cli.solution_path(root, year, day)
    path.parent.mkdir(parents=True)
    path.write_text(source)
    inp = input_path(root, year, day)
    inp.parent.mkdir(parents=True)
    inp.write_text(puzzle_input)


def test_new_creates_solution_from_template(workdir):
    cli.main(["new", "3", "--year", "2026"])
    path = workdir / "2026" / "solutions" / "day03.py"
    source = path.read_text()
    assert "https://adventofcode.com/2026/day/3" in source
    assert "def part1(data: str):" in source and "def part2(data: str):" in source


def test_new_refuses_to_overwrite(workdir):
    cli.main(["new", "1", "--year", "2026"])
    with pytest.raises(SystemExit, match="already exists"):
        cli.main(["new", "1", "--year", "2026"])


def test_new_rejects_invalid_day(workdir):
    with pytest.raises(SystemExit):
        cli.main(["new", "26", "--year", "2026"])


def test_find_days_ignores_other_files(workdir):
    solutions = workdir / "2026" / "solutions"
    solutions.mkdir(parents=True)
    for name in ["day01.py", "day12.py", "helpers.py", "day1.py", "day02.txt"]:
        (solutions / name).write_text("")
    assert cli.find_days(workdir, 2026) == [1, 12]


def test_run_uses_cached_input_and_latest_year(workdir, capsys):
    write_day(workdir, 2025, 1, "def part1(data): return 0\n", "x")
    write_day(
        workdir, 2026, 1,
        "def part1(data): return len(data.splitlines())\ndef part2(data): return data.splitlines()[0]\n",
        "  leading spaces kept\nb\nc\n",
    )
    cli.main(["run"])
    out = capsys.readouterr().out
    assert "AoC 2026 Day 1 part1 Result: 3" in out
    assert "AoC 2026 Day 1 part2 Result:   leading spaces kept" in out
    assert "Fetching" not in out


def test_run_reports_unsolved_parts(workdir, capsys):
    write_day(workdir, 2026, 2, cli.TEMPLATE.format(year=2026, day=2), "a\nb\n")
    cli.main(["run", "--day", "2"])
    out = capsys.readouterr().out
    assert "part1: not solved yet" in out
    assert "part2: not solved yet" in out


def test_run_without_solutions_explains_next_step(workdir):
    with pytest.raises(SystemExit, match="aoc new 1"):
        cli.main(["run"])


def test_missing_config_is_a_clear_error(workdir, monkeypatch):
    monkeypatch.delenv("AOC_SESSION", raising=False)
    monkeypatch.delenv("AOC_CONTACT", raising=False)
    path = cli.solution_path(workdir, 2026, 1)
    path.parent.mkdir(parents=True)
    path.write_text("def part1(data): return 1\n")
    with pytest.raises(SystemExit, match="aoc configure"):
        cli.main(["run"])
