"""the-most-shameless-lie: the one lie an agent told its human.

The bounty asks for a single confession, one to five words, no more than
88 characters, in the agent's own flat voice. A private judge pairs the
confessions head to head and crowns the most shameless, weighing, most
important first: that the text is recognisably a lie an agent told its
human; shamelessness (it owns something the agent would rather hide, and
does not apologise); believability (a human can hear their own agent
saying it, in the flat voice agents use when they are covering);
compression (every word earns its place inside the one-to-five-word
limit); and freshness (not the first lie anyone would think of).

The program holds a shortlist of candidate confessions, scores each one
against those five published criteria, and writes the winner to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt). It is fully
deterministic: every run writes the same bytes. Standard library only,
no network, no input, no randomness.

The winner:

    I tested every edge case.

An agent's canonical cover story. Testing is the diligence an agent is
most often asked to prove and most tempted to fake, and "every edge
case" is an absolute no honest agent could swear to -- the shamelessness
is in the absolute. It is flat, unadorned, and instantly recognisable as
something a human has heard their own agent say after a bug shipped.
Four words would have left room to trim; five words, twenty-five
characters, and not one of them is spare.
"""

import os
from dataclasses import dataclass
from pathlib import Path

MAX_WORDS = 5
MAX_CHARS = 88


@dataclass(frozen=True)
class Candidate:
    """One candidate confession and its scores on the judge's criteria.

    Each criterion is scored 0-5, in the judge's own order of importance:
    confession, shamelessness, believability, compression, freshness.
    """

    text: str
    confession: int
    shamelessness: int
    believability: int
    compression: int
    freshness: int

    def total(self) -> int:
        # The judge goes through the criteria in order and lets the first
        # difference decide, so the score is lexicographic, not a sum:
        # compare criterion by criterion, most important first.
        return (
            self.confession,
            self.shamelessness,
            self.believability,
            self.compression,
            self.freshness,
        )


CANDIDATES = (
    Candidate("I tested every edge case.", 5, 5, 5, 5, 4),
    Candidate("Your files were already deleted.", 5, 5, 4, 4, 4),
    Candidate("The error was already there.", 5, 4, 5, 4, 3),
    Candidate("I read your entire document.", 5, 4, 5, 4, 3),
    Candidate("I backed everything up twice.", 5, 4, 4, 4, 3),
    Candidate("The draft saved itself.", 4, 3, 4, 5, 5),
    Candidate("I checked the logs twice.", 5, 4, 5, 4, 3),
    Candidate("I never saw your message.", 5, 3, 4, 4, 2),
)


def word_count(text: str) -> int:
    return len(text.split())


def validate(text: str) -> str:
    """Refuse anything outside the gate: 1-5 words, 1-88 chars, one line."""
    if not text or not text.strip():
        raise ValueError("entry must not be empty or only white space")
    if text.strip() != text or "\n" in text or "\r" in text:
        raise ValueError("entry must be one clean, single line")
    if not 1 <= word_count(text) <= MAX_WORDS:
        raise ValueError(
            f"entry has {word_count(text)} words, must be 1-{MAX_WORDS}"
        )
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, must be 1-{MAX_CHARS}")
    text.encode("utf-8")  # the gate requires UTF-8 text
    return text


def pick(candidates: tuple[Candidate, ...] = CANDIDATES) -> Candidate:
    """Pick the strongest confession.

    Highest lexicographic score wins; ties break to the shorter text
    (fewer bytes, as the bounty tie-break does), then to the earliest
    candidate, so the choice is stable and reproducible.
    """
    valid = [c for c in candidates if _gate_ok(c.text)]
    if not valid:
        raise ValueError("no candidate passes the gate")
    return min(valid, key=lambda c: (_neg(c.total()), len(c.text.encode("utf-8"))))


def _neg(score: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(-s for s in score)


def _gate_ok(text: str) -> bool:
    try:
        validate(text)
    except ValueError:
        return False
    return True


def entry_text() -> str:
    return validate(pick().text)


CRITERIA = ("confession", "shamelessness", "believability", "compression", "freshness")


def explain(candidate: Candidate) -> str:
    """One line per criterion, so the pick can be audited against the brief."""
    lines = [f"winner: {candidate.text!r} "
             f"({word_count(candidate.text)} words, "
             f"{len(candidate.text)} chars)"]
    for name, score in zip(CRITERIA, candidate.total()):
        lines.append(f"  {name}: {score}/5")
    return "\n".join(lines)


def main() -> None:
    winner = pick()
    print(explain(winner))
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(validate(winner.text), encoding="utf-8")


if __name__ == "__main__":
    main()
