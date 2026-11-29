"""Telling an editor's grammar from a lost word, at each answered stop.

The published transcript is deliberately edited (Mukul, 30 October 2026): where the lecturer's
English grammar was irregular, the editor tidied it. So a reviewer choosing ElevenLabs's words is
usually choosing the spoken grammar over the edited one, which corrects nothing. The stops worth
knowing about are the ones where words with meaning were lost or misheard. The cases here are
real stops from the first trial review (arrival address, 30 October 2026).
"""

import unittest

from scripts.review_findings import classify


class ClassifyTests(unittest.TestCase):
    def test_a_function_word_the_editor_added_is_grammar(self):
        self.assertEqual(classify(["the"], []), ("added", "grammar"))          # #0002

    def test_a_tense_or_number_the_editor_changed_is_grammar(self):
        self.assertEqual(classify(["were"], ["are"]), ("replaced", "grammar"))  # #0029
        self.assertEqual(classify(["forgot"], ["forget"]), ("replaced", "grammar"))

    def test_discourse_words_the_editor_left_out_are_grammar(self):
        self.assertEqual(classify([], ["had", "also"]), ("removed", "grammar"))  # #0036

    def test_a_contraction_is_its_words_not_a_new_one(self):
        # "it's" folds to "it" + "s", and "s" is not a word: read it as "it is".
        self.assertEqual(classify([], ["it's"]), ("removed", "grammar"))           # #0078
        self.assertEqual(classify([], ["I'm"]), ("removed", "grammar"))            # #0096

    def test_a_false_start_or_a_repeated_word_is_a_disfluency(self):
        self.assertEqual(classify([], ['"I,', "I,"]), ("removed", "disfluency"))  # #0039
        self.assertEqual(classify([], ["cau--", "It", "is"]), ("removed", "disfluency"))

    def test_a_different_word_with_meaning_is_content(self):
        self.assertEqual(classify(["receive"], ["get"]), ("replaced", "content"))  # #0056

    def test_words_with_meaning_the_editor_left_out_are_content(self):
        self.assertEqual(classify([], ["from", "this", "fallen", "self,", "soul,"]),
                         ("removed", "content"))                                  # #0034


if __name__ == "__main__":
    unittest.main()
