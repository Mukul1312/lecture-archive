"""Counting wrong, missing and extra words by the cheapest alignment.

The scorer aligns with `difflib.SequenceMatcher`, which is not guaranteed to find the fewest
changes (research check 1 of 29 November 2026). This counter is the textbook one, so a figure from
it can be put beside a figure from any other toolkit. The tests pin that it really is the textbook
distance, that its three kinds of error add up, and that the same alignment always comes back.
"""

import random
import unittest
from functools import lru_cache

from scripts.word_errors import align, letter_errors, rate, split


def textbook_distance(reference: list[str], hypothesis: list[str]) -> int:
    """Edit distance straight from its definition, written apart from the code under test."""
    @lru_cache(maxsize=None)
    def distance(i: int, j: int) -> int:
        if i == 0 or j == 0:
            return i + j
        return min(distance(i - 1, j - 1) + (reference[i - 1] != hypothesis[j - 1]),
                   distance(i - 1, j) + 1, distance(i, j - 1) + 1)
    return distance(len(reference), len(hypothesis))


def random_pairs(count: int, seed: int = 20261208):
    """Short token lists over five words, so repeats and ties are common."""
    rng = random.Random(seed)
    for _ in range(count):
        yield ([rng.choice("abcde") for _ in range(rng.randint(0, 12))],
               [rng.choice("abcde") for _ in range(rng.randint(0, 12))])


class AlignTests(unittest.TestCase):
    def test_the_errors_are_the_textbook_edit_distance(self):
        for reference, hypothesis in random_pairs(400):
            counts = split(reference, hypothesis)
            self.assertEqual(counts["wrong"] + counts["missing"] + counts["extra"],
                             textbook_distance(reference, hypothesis), (reference, hypothesis))

    def test_right_wrong_and_missing_words_are_the_whole_reference(self):
        for reference, hypothesis in random_pairs(400):
            counts = split(reference, hypothesis)
            self.assertEqual(counts["correct"] + counts["wrong"] + counts["missing"],
                             len(reference))
            self.assertEqual(counts["correct"] + counts["wrong"] + counts["extra"],
                             len(hypothesis))

    def test_the_alignment_walks_both_texts_in_order_and_names_each_step_truthfully(self):
        for reference, hypothesis in random_pairs(200):
            steps = align(reference, hypothesis)
            self.assertEqual([i for _, i, _ in steps if i is not None],
                             list(range(len(reference))))
            self.assertEqual([j for _, _, j in steps if j is not None],
                             list(range(len(hypothesis))))
            for kind, i, j in steps:
                if kind == "correct":
                    self.assertEqual(reference[i], hypothesis[j])
                elif kind == "wrong":
                    self.assertNotEqual(reference[i], hypothesis[j])
                elif kind == "missing":
                    self.assertIsNone(j)
                else:
                    self.assertEqual((kind, i), ("extra", None))

    def test_ties_are_broken_the_same_way_every_time(self):
        # Two alignments cost 2 here: `a` wrong then `b` extra, or `b` extra then `a` wrong.
        # Walking back from the end, a matching pair is taken first, then a wrong word, then a
        # missing word, then an extra word; so the extra word lands at the front.
        self.assertEqual(align(["a"], ["b", "c"]),
                         [("extra", None, 0), ("wrong", 0, 1)])
        self.assertEqual(align(["a", "b"], ["c"]),
                         [("missing", 0, None), ("wrong", 1, 0)])

    def test_a_word_said_once_and_written_twice_is_one_extra_word(self):
        self.assertEqual(split(["hare", "krishna"], ["hare", "hare", "krishna"]),
                         {"correct": 2, "wrong": 0, "missing": 0, "extra": 1})


class EmptyTextTests(unittest.TestCase):
    def test_against_nothing_said_every_written_word_is_an_extra_word(self):
        # "Not the lecturer": the settled text is empty.
        self.assertEqual(split([], ["any", "question"]),
                         {"correct": 0, "wrong": 0, "missing": 0, "extra": 2})

    def test_nothing_written_makes_every_said_word_missing(self):
        self.assertEqual(split(["any", "question"], []),
                         {"correct": 0, "wrong": 0, "missing": 2, "extra": 0})

    def test_a_rate_over_no_words_is_null_never_a_division_by_zero(self):
        self.assertIsNone(rate(2, 0))
        self.assertEqual(rate(0, 0), None)
        self.assertEqual(rate(1, 4), 0.25)


class LetterTests(unittest.TestCase):
    def test_one_word_written_as_two_is_two_word_errors_and_no_letter_errors(self):
        said, written = ["mahan", "prakarah"], ["mahanprakarah"]
        counts = split(said, written)
        self.assertEqual(counts["wrong"] + counts["missing"] + counts["extra"], 2)
        self.assertEqual(letter_errors(said, written), (13, 0))

    def test_a_letter_wrong_is_counted_once(self):
        self.assertEqual(letter_errors(["krsna"], ["krishna"]), (5, 2))

    def test_letters_of_nothing_said_are_all_extra(self):
        self.assertEqual(letter_errors([], ["hari", "bol"]), (0, 7))


if __name__ == "__main__":
    unittest.main()
