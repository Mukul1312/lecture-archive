"""Wrong, missing and extra words by the cheapest alignment, and the same over letters.

`scripts.transcript_accuracy.score` aligns two texts with `difflib.SequenceMatcher`. That finds
the longest matching run and repeats on each side of it, which is not guaranteed to be the
alignment with the fewest changes (research check 1, 29 November 2026: 13 to 96 errors more per
system on one lecture). Word error rate, as every toolkit defines it, is the fewest wrong, missing
and extra words that turn one text into the other. This module counts exactly that, so the split
of an error count three ways rests on a definition anyone can check.

It knows nothing about transcripts. It takes two lists of tokens and compares them for equality;
what counts as the same word (folding, the text rules) is the caller's business. Nothing here
forgives a romanisation: this is the strict count.

**Ties.** Several alignments often cost the same. The one returned is fixed: walking back from the
end of both texts, a matching pair is taken first, then a wrong word, then a missing word, then an
extra word. So where an extra or missing word could sit at either end of a mismatched stretch, it
sits at the front. The total never depends on this; which word is called wrong can.
"""

from collections.abc import Sequence

import numpy as np

# The table holds one number per pair of positions. Past this many it would take gigabytes, so
# the call is refused: two whole lectures are aligned some other way, not by accident here.
MAX_CELLS = 150_000_000


def _table(reference: Sequence, hypothesis: Sequence) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The edit-distance table, unit costs, filled a row at a time."""
    n, m = len(reference), len(hypothesis)
    if (n + 1) * (m + 1) > MAX_CELLS:
        raise ValueError(f"refused - aligning {n} against {m} tokens needs a table of "
                         f"{(n + 1) * (m + 1):,} numbers, over the limit of {MAX_CELLS:,}")
    number = {token: k for k, token in enumerate(dict.fromkeys([*reference, *hypothesis]))}
    r = np.array([number[token] for token in reference], dtype=np.int64)
    h = np.array([number[token] for token in hypothesis], dtype=np.int64)
    table = np.zeros((n + 1, m + 1), dtype=np.int32)
    table[0] = np.arange(m + 1)
    columns = np.arange(m + 1, dtype=np.int32)
    for i in range(1, n + 1):
        above = table[i - 1]
        # The cheapest way in from the row above: a pair (right or wrong), or a missing word.
        best = np.empty(m + 1, dtype=np.int32)
        best[0] = i
        best[1:] = np.minimum(above[:-1] + (h != r[i - 1]), above[1:] + 1)
        # Then extra words along the row: each costs one more than the cell to its left.
        table[i] = columns + np.minimum.accumulate(best - columns)
    return table, r, h


def align(reference: Sequence, hypothesis: Sequence) -> list[tuple[str, int | None, int | None]]:
    """The cheapest alignment, as steps `(kind, reference index, hypothesis index)` in order.

    `kind` is `correct`, `wrong`, `missing` (a reference token with nothing written for it; its
    hypothesis index is None) or `extra` (a written token nothing was said for; its reference
    index is None). Every token of both lists appears in exactly one step.
    """
    table, r, h = _table(reference, hypothesis)
    i, j, steps = len(reference), len(hypothesis), []
    while i > 0 or j > 0:
        here = int(table[i, j])
        if i > 0 and j > 0 and r[i - 1] == h[j - 1] and here == int(table[i - 1, j - 1]):
            steps.append(("correct", i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i > 0 and j > 0 and here == int(table[i - 1, j - 1]) + 1:
            steps.append(("wrong", i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i > 0 and here == int(table[i - 1, j]) + 1:
            steps.append(("missing", i - 1, None))
            i -= 1
        else:
            steps.append(("extra", None, j - 1))
            j -= 1
    steps.reverse()
    return steps


def split(reference: Sequence, hypothesis: Sequence) -> dict[str, int]:
    """How many tokens of that alignment are correct, wrong, missing and extra.

    wrong + missing + extra is the edit distance; correct + wrong + missing is the length of the
    reference.
    """
    counts = {"correct": 0, "wrong": 0, "missing": 0, "extra": 0}
    for kind, _, _ in align(reference, hypothesis):
        counts[kind] += 1
    return counts


def letter_errors(reference: Sequence[str], hypothesis: Sequence[str]) -> tuple[int, int]:
    """(letters in the reference, letters wrong, missing or extra), with word spaces removed.

    For Sanskrit and Bengali, where one sandhi boundary placed differently costs two or three
    word errors with every letter right: `mahan prakarah` against `mahanprakarah` is two word
    errors and no letter errors. The caller passes folded tokens, and folding drops diacritics,
    so this is a count of folded letters: `ā` written as `a` is not an error here. Say so
    wherever the figure is shown.
    """
    said, written = list("".join(reference)), list("".join(hypothesis))
    counts = split(said, written)
    return len(said), counts["wrong"] + counts["missing"] + counts["extra"]


def rate(errors: int, words: int) -> float | None:
    """Errors per reference word, or None when there are no reference words to divide by.

    It can pass 1: extra words are errors and are not reference words.
    """
    return errors / words if words else None
