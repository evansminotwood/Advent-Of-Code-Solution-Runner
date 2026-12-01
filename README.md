# Advent of Code Solution Runner

[![Tests](https://github.com/evansminotwood/Advent-Of-Code-Solution-Runner/actions/workflows/tests.yml/badge.svg)](https://github.com/evansminotwood/Advent-Of-Code-Solution-Runner/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

🎄 A **flexible Python runner** for Advent of Code solutions with automatic input fetching, runtime reporting, and **empirical complexity analysis**.

---

## **Features**

- **Run individual days**: Execute a single day's solution
- **Run all implemented days**: Automatically loops through all solution files
- **Flexible year selection**: Supports running multiple years
- **Automatic input fetching**: Downloads inputs if not already present
- **Runtime reporting**: Measures and prints execution time for each part, formatted to at least 3 significant figures
- **Empirical complexity analysis**: Estimates the algorithmic complexity (Big-O) of your solution by running it on scaled subsets of the input data

---

## **Setup**

### **Install Dependencies**

This project uses [uv](https://docs.astral.sh/uv/). Install it, then sync the environment:

```bash
brew install uv   # or: curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync
```

`uv sync` installs the pinned Python version (`.python-version`) and the locked dependencies (`uv.lock`).

Required packages:
- `python-dotenv` – Load environment variables
- `requests` – Fetch puzzle inputs
- `numpy` – Complexity analysis calculations

### **Configure Session Cookie and User-Agent**

Run the setup script:

```bash
uv run configure.py
```

It asks for your session cookie, the repo URL and a contact email, then writes them to `.env`:

```
AOC_SESSION='your_aoc_session_cookie_here'
AOC_USER_AGENT='github.com/you/your-repo by you@example.com'
```

Advent of Code asks automated tools to send a User-Agent that links to the code and says how to contact its author; input fetching refuses to run without one.

To get your session cookie:
1. Log in to [Advent of Code](https://adventofcode.com/)
2. Open browser DevTools (F12)
3. Go to Application/Storage → Cookies
4. Copy the value of the `session` cookie

---

## **Usage**

### **Run latest day**

```bash
uv run run.py
```

### **Run a specific day**

```bash
uv run run.py --year 2025 --day 3
```

### **Run all implemented days for a year**

```bash
uv run run.py --year 2025 --all
```

---

## **Output Example**

```
🎄 AoC 2025 Day 3 part1 Result: 12345
⏱ Runtime: 0.0123 s
📊 Empirical Big-O: O(n) (fitted exponent n^1.02)

🎄 AoC 2025 Day 3 part2 Result: 67890
⏱ Runtime: 0.0234 s
📊 Empirical Big-O: O(n²) (fitted exponent n^2.15)
```

### **Understanding Complexity Analysis**

The runner times your solution on 12.5%, 25%, 50% and 100% of the input:

- **Whole lines only**: multi-line input is cut by lines (n = line count); single-line input is cut by characters, backing up so a number or word isn't split.
- **Stable timings**: fast solutions are re-run for ~0.2 s at each size and the fastest run is kept. Slow solutions run once per size.
- **Model fit**: each candidate model (O(1), O(log n), O(n), O(n log n), O(n²), O(n³)) is fitted as `time = c · f(n)`, and the closest fit wins. Growth steeper than about n^3.5 is reported as the fitted exponent ("or worse").

*Notes: This is an empirical estimate, not a proof. Solutions that cache results between calls (e.g. a module-level `@cache`) will look faster than they are. If a solution fails on partial input, those sizes are skipped, and with fewer than three sizes the result is N/A.*

---

## **Solution Module Requirements**

Your solution modules should be placed in `aoc/y2025/` (or appropriate year directory) and implement:

```python
def part1(data: str) -> int:
    # Your solution here
    return result

def part2(data: str) -> int:
    # Your solution here
    return result
```

The runner will automatically load and execute these functions with the appropriate input data.

---

## **Project Structure**

```
run.py                  # CLI: runs solutions, times them, estimates Big-O
configure.py            # Writes AOC_SESSION and AOC_USER_AGENT to .env
aoc/utils/fetch.py      # Downloads puzzle input
aoc/utils/input.py      # Caches input under inputs/<year>/dayNN.txt
aoc/y<year>/dayNN.py    # Your solutions
tests/                  # Tests for input scaling and Big-O fitting
```

Puzzle inputs are git-ignored: Advent of Code asks that inputs not be shared publicly.

---

## **Development**

Run the tests:

```bash
uv run pytest
```

The Big-O fitting tests use a fake timer that returns exact costs for each model, so they're deterministic; one end-to-end test uses real timings with wide margins. GitHub Actions runs the suite on Python 3.10 and 3.13 for every push to `main` and every pull request.

---

## **License**

[MIT](LICENSE)
