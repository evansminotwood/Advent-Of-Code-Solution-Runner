# Advent of Code Solution Runner

[![Tests](https://github.com/evansminotwood/Advent-Of-Code-Solution-Runner/actions/workflows/tests.yml/badge.svg)](https://github.com/evansminotwood/Advent-Of-Code-Solution-Runner/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

🎄 `aoc` is a command-line tool for Advent of Code: it scaffolds solution files, downloads and caches your puzzle input, times each part, and **estimates the Big-O complexity** of your solution from real runtimes.

See it in use: [Advent-Of-Code](https://github.com/evansminotwood/Advent-Of-Code).

---

## **Features**

- **Scaffold days**: `aoc new 5` creates a solution file from a template
- **Automatic input fetching**: downloads each input once and caches it
- **Run one day, the latest day, or all days** for any year
- **Answer submission**: `--submit` sends your answer, never resends a guess you already tried, and waits out Advent of Code's timer after a wrong answer
- **Runtime reporting**: execution time for each part, to at least 3 significant figures
- **Empirical complexity analysis**: estimates Big-O by timing your solution on growing slices of the input and fitting growth models
- **Polite to the AoC servers**: sends a User-Agent identifying the tool and your contact, never re-downloads an input, and never resends an answer

---

## **Setup**

This tool uses [uv](https://docs.astral.sh/uv/) (`brew install uv` or `curl -LsSf https://astral.sh/uv/install.sh | sh`).

### **Add it to your solutions repo**

```bash
mkdir advent-of-code && cd advent-of-code
uv init --bare
uv add --dev git+https://github.com/evansminotwood/Advent-Of-Code-Solution-Runner
```

Adding it as a dependency of your solutions repo (rather than a global tool) means any libraries you `uv add` for your solutions, like `networkx`, are available when `aoc` runs them.

### **Configure your session cookie**

```bash
uv run aoc configure
```

It asks for your session cookie and a contact email, and saves them to `~/.config/aoc-runner/.env` (readable only by you), outside any repo. The email goes into the User-Agent, which Advent of Code asks automated tools to send:

```
github.com/evansminotwood/Advent-Of-Code-Solution-Runner by you@example.com
```

To get your session cookie:
1. Log in to [Advent of Code](https://adventofcode.com/)
2. Open browser DevTools (F12)
3. Go to Application/Storage → Cookies
4. Copy the value of the `session` cookie

Environment variables (`AOC_SESSION`, `AOC_CONTACT`) or a `.env` in the current folder override the saved settings.

---

## **Usage**

```bash
uv run aoc new 1                  # create 2026/solutions/day01.py (current year by default)
uv run aoc new 1 --year 2025      # a specific year
uv run aoc run                    # latest year, latest day
uv run aoc run --day 3            # a specific day
uv run aoc run --year 2025 --all  # every day of a year
uv run aoc run --day 3 --submit   # run, then submit the highest part that returned an answer
uv run aoc run --day 3 --submit 1 # submit a specific part
```

`aoc` works on the folder you run it from:

```
2026/
  solutions/day01.py   # your code
  inputs/day01.txt     # downloaded automatically; add inputs/ to .gitignore
  inputs/day01.answers.json  # answers you've submitted, written by --submit
```

Each solution file defines `part1` and `part2`. Both get the puzzle input as one string (trailing newlines removed). Returning `None` marks a part as not solved yet:

```python
def part1(data: str):
    return sum(int(line) for line in data.splitlines())

def part2(data: str):
    return None
```

### **Submitting answers**

`--submit` runs the day, shows the answer, and asks before sending it (`-y` skips the question). It is polite to the servers in two ways:

- **No repeat guesses**: every answer you send is logged in `inputs/dayNN.answers.json` with its result. Sending the same wrong answer again, or answering a part that is already solved, shows what you got last time instead of contacting the site.
- **Respects wait timers**: after a wrong answer, or a "you gave an answer too recently" reply, Advent of Code makes you wait. `aoc` saves when the wait ends in `~/.config/aoc-runner/submit_cooldown` and won't submit anything, for any day, until it has passed. It tells you how many seconds are left.

A part that returns `None` is never submitted, so running `--submit` on an unfinished day is safe.

```
📮 Submit 12345 for 2026 Day 3 part 1? [y/N] y
❌ 12345 is wrong (too high). Wait 60s before trying again.
```

---

## **Output Example**

```
🎄 AoC 2026 Day 3 part1 Result: 12345
⏱ Runtime: 0.123 s
📊 Empirical Big-O: O(n) (fitted exponent n^1.02)

🎄 AoC 2026 Day 3 part2 Result: 67890
⏱ Runtime: 0.234 s
📊 Empirical Big-O: O(n²) (fitted exponent n^2.15)
```

### **Understanding Complexity Analysis**

The runner times your solution on 12.5%, 25%, 50% and 100% of the input:

- **Whole lines only**: multi-line input is cut by lines (n = line count); single-line input is cut by characters, backing up so a number or word isn't split.
- **Stable timings**: fast solutions are re-run for ~0.2 s at each size and the fastest run is kept. Slow solutions run once per size.
- **Model fit**: each candidate model (O(1), O(log n), O(n), O(n log n), O(n²), O(n³)) is fitted as `time = c · f(n)`, and the closest fit wins. Growth steeper than about n^3.5 is reported as the fitted exponent ("or worse").

*Notes: This is an empirical estimate, not a proof. Solutions that cache results between calls (e.g. a module-level `@cache`) will look faster than they are. If a solution fails on partial input, those sizes are skipped, and with fewer than three sizes the result is N/A.*

---

## **Project Structure**

```
src/aoc_runner/
  cli.py          # `aoc` command: run, new, configure
  complexity.py   # input scaling, timing, Big-O model fitting
  config.py       # settings file and User-Agent
  fetch.py        # downloads puzzle input
  inputs.py       # caches input under <year>/inputs/
  submit.py       # submits answers, logs guesses, honors wait timers
tests/            # tests for the CLI, submission, input scaling and Big-O fitting
```

---

## **Development**

```bash
git clone https://github.com/evansminotwood/Advent-Of-Code-Solution-Runner
cd Advent-Of-Code-Solution-Runner
uv sync
uv run pytest
```

The Big-O fitting tests use a fake timer that returns exact costs for each model, so they're deterministic; one end-to-end test uses real timings with wide margins. Submission tests replace the network call with canned Advent of Code responses, so they never contact the site. GitHub Actions runs the suite on Python 3.10 and 3.13 for every push to `main` and every pull request.

---

## **License**

[MIT](LICENSE)
