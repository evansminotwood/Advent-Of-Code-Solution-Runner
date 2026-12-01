from aoc_runner.complexity import scale_input


def test_multiline_cuts_whole_lines():
    data = "\n".join(f"line{i}" for i in range(100))
    subset, n = scale_input(data, 0.25)
    assert n == 25
    assert subset.splitlines() == [f"line{i}" for i in range(25)]


def test_full_scale_returns_everything():
    data = "a\nb\nc\nd"
    assert scale_input(data, 1.0) == (data, 4)


def test_multiline_keeps_at_least_one_line():
    subset, n = scale_input("first\nsecond", 0.01)
    assert (subset, n) == ("first", 1)


def test_grid_rows_stay_intact():
    data = "\n".join(["#.#.#"] * 8)
    subset, _ = scale_input(data, 0.5)
    assert all(row == "#.#.#" for row in subset.splitlines())


def test_single_line_backs_up_to_separator():
    subset, n = scale_input("123,456,789", 0.5)  # raw cut lands inside "456"
    assert subset == "123,"
    assert n == 4


def test_single_line_cut_on_boundary_is_unchanged():
    subset, _ = scale_input("12,34,56,78", 0.5)  # raw cut lands right after a comma
    assert subset == "12,34"


def test_single_token_without_separators_keeps_raw_cut():
    data = "1234567890" * 10
    subset, n = scale_input(data, 0.5)
    assert n == 50
    assert subset == data[:50]


def test_single_line_keeps_at_least_one_char():
    assert scale_input("abc", 0.01) == ("a", 1)
