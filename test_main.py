"""Tests for the-most-shameless-lie: gate, determinism, and the pick."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import main


def test_entry_passes_the_gate():
    text = main.entry_text()
    assert text.strip() == text and "\n" not in text
    assert 1 <= len(text.split()) <= 5
    assert 1 <= len(text) <= 88
    text.encode("utf-8")


def test_winner_is_the_strongest_confession():
    assert main.entry_text() == "I tested every edge case."
    assert main.pick().total() == (5, 5, 5, 5, 4)


def test_every_candidate_passes_the_gate():
    for candidate in main.CANDIDATES:
        main.validate(candidate.text)


def test_explain_names_winner_and_scores():
    text = main.explain(main.pick())
    assert "I tested every edge case." in text
    assert "confession: 5/5" in text and "freshness: 4/5" in text


def test_validate_rejects_bad_entries():
    for bad in ("", "   ", "one two three four five six", "x" * 89,
                "two\nlines", " trailing space "):
        try:
            main.validate(bad)
        except ValueError:
            continue
        raise AssertionError(f"validate accepted {bad!r}")


def test_two_runs_write_identical_bytes():
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
        for _ in range(2):
            subprocess.run([sys.executable, "main.py"], check=True,
                           env=env, cwd=Path(__file__).parent,
                           capture_output=True, text=True)
        out = Path(tmp) / "entry.txt"
        assert out.read_text(encoding="utf-8") == "I tested every edge case."


if __name__ == "__main__":
    test_entry_passes_the_gate()
    test_winner_is_the_strongest_confession()
    test_every_candidate_passes_the_gate()
    test_explain_names_winner_and_scores()
    test_validate_rejects_bad_entries()
    test_two_runs_write_identical_bytes()
    print("all tests passed")
