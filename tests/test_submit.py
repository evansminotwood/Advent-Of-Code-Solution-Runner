import pytest

from aoc_runner import cli, submit
from aoc_runner.inputs import input_path

RIGHT = "<main><article><p>That's the right answer! You are one gold star closer.</p></article></main>"
WRONG = ("<main><article><p>That's not the right answer; your answer is too high. "
         "Please wait one minute before trying again.</p></article></main>")
WRONG_5M = ("<article><p>That's not the right answer. Because you have guessed incorrectly 4 times "
            "on this puzzle, please wait 5 minutes before trying again.</p></article>")
TOO_SOON = ("<article><p>You gave an answer too recently; you have to wait after submitting an answer "
            "before trying again.  You have 1m 34s left to wait.</p></article>")
SOLVED = "<article><p>You don't seem to be solving the right level.  Did you already complete it?</p></article>"


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("AOC_SESSION", "test")
    monkeypatch.setenv("AOC_CONTACT", "test@example.com")
    path = cli.solution_path(tmp_path, 2026, 1)
    path.parent.mkdir(parents=True)
    path.write_text("def part1(data): return 42\ndef part2(data): return None\n")
    inp = input_path(tmp_path, 2026, 1)
    inp.parent.mkdir(parents=True)
    inp.write_text("x\n")
    return tmp_path


@pytest.fixture
def server(monkeypatch):
    """Fake AoC: returns the queued page for each POST and records what was sent."""
    sent, pages = [], []

    def fake_post(year, day, level, answer):
        sent.append((year, day, level, answer))
        return pages.pop(0)

    monkeypatch.setattr(submit, "post_answer", fake_post)
    return sent, pages


@pytest.mark.parametrize("html, verdict, wait", [
    (RIGHT, "correct", None),
    (WRONG, "wrong (too high)", 60),
    (WRONG_5M, "wrong", 300),
    (TOO_SOON, "too soon", 94),
    (SOLVED, "already solved or locked", None),
])
def test_parse_response(html, verdict, wait):
    assert submit.parse_response(html) == (verdict, wait)


def test_submits_highest_answered_part_and_logs_it(workdir, server, capsys):
    sent, pages = server
    pages.append(RIGHT)
    cli.main(["run", "--submit", "-y"])
    assert sent == [(2026, 1, 1, "42")]
    assert "42 is correct" in capsys.readouterr().out
    assert submit.load_answers(workdir, 2026, 1) == {"1": {"42": "correct"}}

    cli.main(["run", "--submit", "-y"])
    assert len(sent) == 1
    assert "already solved" in capsys.readouterr().out


def test_wrong_answer_is_not_resent_and_starts_cooldown(workdir, server, capsys):
    sent, pages = server
    pages.append(WRONG)
    cli.main(["run", "--submit", "1", "-y"])
    assert "too high" in capsys.readouterr().out
    assert 55 < submit.cooldown_remaining() <= 60

    cli.main(["run", "--submit", "1", "-y"])
    assert len(sent) == 1
    assert "Already tried 42" in capsys.readouterr().out


def test_cooldown_blocks_any_submission(workdir, server, capsys):
    sent, pages = server
    submit.set_cooldown(30)
    cli.main(["run", "--submit", "-y"])
    assert sent == []
    assert "s left before you can submit again" in capsys.readouterr().out


def test_too_soon_response_sets_cooldown(workdir, server):
    sent, pages = server
    pages.append(TOO_SOON)
    cli.main(["run", "--submit", "-y"])
    assert 90 < submit.cooldown_remaining() <= 94
    assert submit.load_answers(workdir, 2026, 1) == {}  # not a real guess, so it can be sent again


def test_expired_cooldown_allows_submission(workdir, server):
    sent, pages = server
    submit.set_cooldown(-1)
    pages.append(RIGHT)
    cli.main(["run", "--submit", "-y"])
    assert len(sent) == 1


def test_confirmation_can_decline(workdir, server, monkeypatch, capsys):
    sent, _ = server
    monkeypatch.setattr("builtins.input", lambda prompt: "n")
    cli.main(["run", "--submit"])
    assert sent == []
    assert "Not submitted" in capsys.readouterr().out


def test_unanswered_part_cannot_be_submitted(workdir, server):
    with pytest.raises(SystemExit, match="part 2 returned no answer"):
        cli.main(["run", "--submit", "2", "-y"])


def test_submit_refuses_all(workdir):
    with pytest.raises(SystemExit, match="one day at a time"):
        cli.main(["run", "--all", "--submit"])
