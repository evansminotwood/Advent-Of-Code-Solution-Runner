# Advent of Code Solution Runner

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

```bash
pip install -r requirements.txt
```

Required packages:
- `python-dotenv` – Load environment variables
- `requests` – Fetch puzzle inputs
- `numpy` – Complexity analysis calculations

### **Configure Session Cookie**

Create a `.env` file in the project root:

```
AOC_SESSION=your_aoc_session_cookie_here
```

To get your session cookie:
1. Log in to [Advent of Code](https://adventofcode.com/)
2. Open browser DevTools (F12)
3. Go to Application/Storage → Cookies
4. Copy the value of the `session` cookie

---

## **Usage**

### **Run latest day**

```bash
python run.py
```

### **Run a specific day**

```bash
python run.py --year 2025 --day 3
```

### **Run all implemented days for a year**

```bash
python run.py --year 2025 --all
```

---

## **Output Example**

```
🎄 AoC 2025 Day 3 part1 Result: 12345
⏱ Runtime: 0.0123 s
📊 Empirical Big-O Exponent: ~O(n^1.02) (O(n))

🎄 AoC 2025 Day 3 part2 Result: 67890
⏱ Runtime: 0.0234 s
📊 Empirical Big-O Exponent: ~O(n^2.15) (O(n²))
```

### **Understanding Complexity Analysis**

The runner estimates algorithmic complexity by running your solution on scaled subsets of the input (25%, 50%, 100%) and analyzing how runtime scales. The complexity categories are:

- **O(1)** – Constant time
- **O(log n)** – Logarithmic
- **O(n)** – Linear
- **O(n log n)** – Linearithmic
- **O(n²)** – Quadratic
- **O(n³)** – Cubic
- **O(2^n)** – Exponential
- **O(n!)** – Factorial

*Note: This is an empirical estimate based on runtime behavior, not a formal proof of complexity.*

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