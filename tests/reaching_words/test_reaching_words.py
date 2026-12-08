"""Words a settled text holds beyond its own stop's words, and which stop each belongs to.

A stop asks about its own words, but a typed fix may hold more: the reviewer types what the clip
plays, and the clip runs on past the stop. Counted stop by stop, such a word is charged twice when
a neighbouring stop settles it too, and charged as missing when the text wrote it just outside the
stop. Mukul decided on 8 December 2026 (plan 2j, decision 7) that this exact part of the double
count is fixed first. The two cases found by hand are pinned here with their real words: #0185 and
#0221 of the Arrival address.
"""

import unittest

from scripts.reaching_words import Reached, counted, lecture_reach

LECTURE = "arrival-address"


def sid(serial: str) -> str:
    return f"{LECTURE}#{serial}"


def words(*triples) -> list[dict]:
    return [{"text": text, "start": start, "end": end} for text, start, end in triples]


def stop(serial, start, end, published=None, elevenlabs=None, el_before=(), el_after=(),
         kind="word-disagreement"):
    """A stop as the package holds it. Either version may be missing; [] is a version with no
    words."""
    versions = []
    if published is not None:
        versions.append({"source": "published", "words": words(*published),
                         "before": [], "after": []})
    if elevenlabs is not None:
        versions.append({"source": "elevenlabs", "words": words(*elevenlabs),
                         "before": list(el_before), "after": list(el_after)})
    return {"id": sid(serial), "kind": kind, "start": start, "end": end,
            "versions": versions}


def transcript(*rows) -> dict:
    return {"words": [{"text": text, "start": start, "end": end, "source": source,
                       "stop": sid(serial) if serial else None, "language": "english"}
                      for text, start, end, source, serial in rows]}


# Arrival address, 155.9 to 162.6 s, as package version 2 holds it. ElevenLabs wrote "anything
# of" between "it is not" and "mine."; the published text did not.
STOPS_0185 = [
    stop("0038", 155.92, 156.301,
         [("But", 155.92, 156.061), ("what", 156.101, 156.201), ("can", 156.221, 156.301)],
         [("What", 155.92, 156.06), ("shall", 156.1, 156.22)],
         el_after=["I", "do?", "I", "said,", '"I,', "I,"]),
    stop("0184", 156.32, 157.703,
         [("I", 156.341, 156.361), ("do?", 156.501, 156.581), ("I", 157.202, 157.222),
          ("said,", 157.302, 157.703)],
         [("I", 156.32, 156.38), ("do?", 156.52, 156.84), ("I", 157.2, 157.26),
          ("said,", 157.34, 157.7)], kind="agreement-sample"),
    stop("0039", 157.78, 158.58, [], [('"I,', 157.78, 157.94), ("I,", 158.52, 158.58)],
         el_after=["it", "is", "not", "anything", "of", "mine."]),
    stop("0185", 158.78, 160.126,
         [("it", 159.745, 159.846), ("is", 159.886, 159.946), ("not", 159.946, 160.126)],
         [("it", 158.78, 158.84), ("is", 158.88, 158.98), ("not", 159.02, 159.18)], kind="agreement-sample"),
    stop("0040", 159.62, 160.18, [], [("anything", 159.62, 159.98), ("of", 160.02, 160.18)],
         el_before=["said,", '"I,', "I,", "it", "is", "not"],
         el_after=["mine.", "You", "pray,", "you", "offer", "your"]),
    stop("0186", 160.246, 162.12,
         [("mine.", 160.246, 161.948), ("You", 161.968, 162.048)],
         [("mine.", 160.26, 160.7), ("You", 161.98, 162.12)], el_after=["pray,"], kind="agreement-sample"),
    stop("0041", 162.52, 162.609, [("and", 162.549, 162.609)], [("you", 162.52, 162.58)],
         el_before=["not", "anything", "of", "mine.", "You", "pray,"]),
]
TRANSCRIPT_0185 = transcript(
    ("But", 155.92, 156.061, "published", "0038"), ("what", 156.101, 156.201, "published", "0038"),
    ("can", 156.221, 156.301, "published", "0038"), ("I", 156.341, 156.361, "published", "0184"),
    ("do?", 156.501, 156.581, "published", "0184"), ("I", 157.202, 157.222, "published", "0184"),
    ("said,", 157.302, 157.703, "published", "0184"),
    ("it", 159.745, 159.846, "published", "0185"), ("is", 159.886, 159.946, "published", "0185"),
    ("not", 159.946, 160.126, "published", "0185"),
    ("mine.", 160.246, 161.948, "published", "0186"),
    ("You", 161.968, 162.048, "published", "0186"),
    ("pray", 162.169, 162.549, "published", None), ("and", 162.549, 162.609, "published", "0041"))
# What the answers that count settled there, on the TRIAL export 2026-12-07T161906Z.
SETTLED_0185 = {sid("0038"): "What shall", sid("0184"): "I do? I said,", sid("0039"): '"I, I,',
                sid("0185"): "it is not anything of mine", sid("0040"): "anything of",
                sid("0186"): "mine. You", sid("0041"): "you"}

# Arrival address, 280.0 to 284.7 s. The published text has "You just have to catch it", and
# ElevenLabs "You have just to catch it": the two disagree on the order.
STOPS_0221 = [
    stop("0079", 280.018, 280.76, [("available.", 280.018, 280.679)],
         [("hanging", 280.12, 280.56), ("for", 280.62, 280.76)],
         el_after=["you.", "You", "have", "just", "to", "catch"]),
    stop("0221", 281.52, 282.12, [("just", 281.52, 281.62)], [("just", 281.84, 282.12)],
         el_after=["to", "catch", "it,", "but", "you", "are"], kind="agreement-sample"),
    stop("0080", 281.54, 281.76, [], [("You", 281.54, 281.6), ("have", 281.64, 281.76)],
         el_after=["just", "to", "catch", "it,", "but", "you"]),
    stop("0081", 281.62, 281.74, [("have", 281.62, 281.74)], [],
         el_before=["hanging", "for", "you.", "You", "have", "just"],
         el_after=["to", "catch", "it,", "but", "you", "are"]),
    stop("0222", 282.1, 282.601, [("to", 282.1, 282.22), ("catch", 282.3, 282.601)],
         [("to", 282.16, 282.26), ("catch", 282.34, 282.6)],
         el_before=["just"], el_after=["it,", "but", "you", "are", "not", "catching"], kind="agreement-sample"),
    stop("0223", 283.682, 284.643,
         [("you", 283.682, 283.762), ("are", 283.822, 283.942), ("not", 284.002, 284.162),
          ("catching", 284.222, 284.643)],
         [("you", 283.7, 283.78), ("are", 283.82, 283.9), ("not", 284.0, 284.18),
          ("catching", 284.26, 284.64)],
         el_before=["just", "to", "catch", "it,", "but"], kind="agreement-sample"),
]
TRANSCRIPT_0221 = transcript(
    ("available.", 280.018, 280.679, "published", "0079"),
    ("You", 280.779, 280.879, "published", None), ("just", 281.52, 281.62, "published", "0221"),
    ("have", 281.62, 281.74, "published", "0081"), ("to", 282.1, 282.22, "published", "0222"),
    ("catch", 282.3, 282.601, "published", "0222"), ("it.", 282.641, 282.761, "published", None),
    ("But", 283.522, 283.662, "published", None), ("you", 283.682, 283.762, "published", "0223"),
    ("are", 283.822, 283.942, "published", "0223"), ("not", 284.002, 284.162, "published", "0223"),
    ("catching", 284.222, 284.643, "published", "0223"))
SETTLED_0221 = {sid("0079"): "hanging for", sid("0221"): "you have just", sid("0080"): "You have",
                sid("0081"): "", sid("0222"): "to catch", sid("0223"): "you are not catching"}


def reach(stops, transcript_, settled):
    package = {"stops": stops, "transcript": transcript_}
    return lecture_reach(package, {key: text.split() for key, text in settled.items()})


def summary(reached: list[Reached]) -> list[tuple]:
    return [(r.at, r.word, r.side, r.settled_by) for r in reached]


def versions_of(stops, serial) -> dict[str, list[str]]:
    found = next(s for s in stops if s["id"] == sid(serial))
    return {v["source"]: [w["text"] for w in v["words"]] for v in found["versions"]}


class KnownCaseTests(unittest.TestCase):
    """The two cases read by hand in section 2h and the evidence page's section 1."""

    def test_0185_anything_of_is_0040_s_and_mine_is_0186_s(self):
        found = reach(STOPS_0185, TRANSCRIPT_0185, SETTLED_0185)
        self.assertEqual(list(found), [sid("0185")])        # no other stop reaches anything
        self.assertEqual(summary(found[sid("0185")]),
                         [(3, "anything", "after", (sid("0040"),)),
                          (4, "of", "after", (sid("0040"),)),
                          (5, "mine", "after", (sid("0186"),))])

    def test_0185_is_counted_on_its_own_three_words(self):
        found = reach(STOPS_0185, TRANSCRIPT_0185, SETTLED_0185)
        said, texts = counted(SETTLED_0185[sid("0185")].split(), versions_of(STOPS_0185, "0185"),
                              found[sid("0185")])
        self.assertEqual(said, ["it", "is", "not"])
        self.assertEqual(texts, {"published": ["it", "is", "not"],
                                 "elevenlabs": ["it", "is", "not"]})

    def test_0185_s_reached_words_are_found_in_the_texts_that_hold_them(self):
        found = {r.word: r for r in reach(STOPS_0185, TRANSCRIPT_0185, SETTLED_0185)[sid("0185")]}
        # Only ElevenLabs wrote "anything of"; the published text goes from "not" to "mine.".
        self.assertEqual((found["anything"].elevenlabs.text, found["anything"].elevenlabs.stops,
                          found["anything"].published), ("anything", (sid("0040"),), None))
        self.assertEqual((found["mine"].elevenlabs.text, found["mine"].elevenlabs.stops),
                         ("mine.", (sid("0186"),)))
        self.assertIsNone(found["mine"].published)

    def test_0221_you_have_is_0080_s(self):
        found = reach(STOPS_0221, TRANSCRIPT_0221, SETTLED_0221)
        self.assertEqual(list(found), [sid("0221")])
        self.assertEqual(summary(found[sid("0221")]),
                         [(0, "you", "before", (sid("0080"),)),
                          (1, "have", "before", (sid("0080"),))])
        said, texts = counted(["you", "have", "just"], versions_of(STOPS_0221, "0221"),
                              found[sid("0221")])
        self.assertEqual((said, texts), (["just"], {"published": ["just"],
                                                    "elevenlabs": ["just"]}))

    def test_0221_s_published_order_differs_so_only_elevenlabs_s_words_are_reached(self):
        # "You just have": the published "You" stands before "just", where "have" was typed.
        found = reach(STOPS_0221, TRANSCRIPT_0221, SETTLED_0221)[sid("0221")]
        self.assertEqual([(r.published, r.elevenlabs.stops) for r in found],
                         [(None, (sid("0080"),)), (None, (sid("0080"),))])


class KeptTests(unittest.TestCase):
    """A reached word no other stop settles is counted here, beside each text's own word."""

    def test_a_word_no_stop_asks_about_is_kept_and_each_text_s_word_is_put_beside_its_own(self):
        # A made-up answer on real words: #0222 was really confirmed as "to catch".
        settled = dict(SETTLED_0221, **{sid("0222"): "to catch it."})
        found = reach(STOPS_0221, TRANSCRIPT_0221, settled)[sid("0222")]
        self.assertEqual(summary(found), [(2, "it.", "after", ())])
        # The published "it." is transcript word 6, which no stop asks about. ElevenLabs's "it,"
        # is in no stop either: only #0222's own context holds it.
        self.assertEqual((found[0].published.text, found[0].published.transcript,
                          found[0].published.stops), ("it.", 6, ()))
        self.assertEqual((found[0].elevenlabs.text, found[0].elevenlabs.stops), ("it,", ()))
        said, texts = counted(["to", "catch", "it."], versions_of(STOPS_0221, "0222"), found)
        self.assertEqual((said, texts), (["to", "catch", "it."],
                                         {"published": ["to", "catch", "it."],
                                          "elevenlabs": ["to", "catch", "it,"]}))

    def test_a_word_of_a_stop_nobody_has_settled_yet_is_kept_here(self):
        waiting = {key: text for key, text in SETTLED_0185.items() if key != sid("0040")}
        found = reach(STOPS_0185, TRANSCRIPT_0185, waiting)[sid("0185")]
        self.assertEqual(summary(found), [(3, "anything", "after", ()), (4, "of", "after", ()),
                                          (5, "mine", "after", (sid("0186"),))])
        said, texts = counted(SETTLED_0185[sid("0185")].split(), versions_of(STOPS_0185, "0185"),
                              found)
        self.assertEqual(said, ["it", "is", "not", "anything", "of"])
        # ElevenLabs wrote "anything of" in #0040 and is not charged for it; the published text
        # wrote nothing there and is.
        self.assertEqual(texts, {"published": ["it", "is", "not"],
                                 "elevenlabs": ["it", "is", "not", "anything", "of"]})

    def test_a_stop_that_settled_no_words_settles_none_of_its_own(self):
        # #0081 chose ElevenLabs's empty version, so its published "have" is nobody's.
        settled = dict(SETTLED_0221, **{sid("0221"): "just have"})
        found = reach(STOPS_0221, TRANSCRIPT_0221, settled)[sid("0221")]
        self.assertEqual(summary(found), [(1, "have", "after", ())])
        self.assertEqual((found[0].published.text, found[0].published.stops),
                         ("have", (sid("0081"),)))


class NotReachedTests(unittest.TestCase):
    def test_a_correction_at_the_stop_s_edge_is_not_a_reach(self):
        settled = dict(SETTLED_0185, **{sid("0185"): "it is not any"})
        self.assertEqual(reach(STOPS_0185, TRANSCRIPT_0185, settled), {})

    def test_a_text_taken_from_a_version_never_reaches(self):
        # Every other answer in these windows chose or confirmed a version's own words.
        self.assertEqual(list(reach(STOPS_0185, TRANSCRIPT_0185, SETTLED_0185)), [sid("0185")])
        self.assertEqual(list(reach(STOPS_0221, TRANSCRIPT_0221, SETTLED_0221)), [sid("0221")])

    def test_a_word_no_stop_asks_about_is_kept_whatever_is_numbered_alike_elsewhere(self):
        # Evening darshan #1483 typed "21 days." over its own "days.". The evidence page's script
        # numbered a stop's own published words among the published words alone, and a reached
        # word among all the transcript's words, which hold ElevenLabs's words outside the spans
        # too. #0604's own "they'll" and the unasked "21" then shared a number, and "21" was
        # counted as settled twice. Two ElevenLabs words come first here, so the same slip would
        # give the unasked "21" (transcript word 4) the number of #0002's "Oh." (published word 4).
        stops = [stop("0001", 1.0, 1.5, None, [("Yes.", 1.0, 1.2), ("Good.", 1.3, 1.5)]),
                 stop("0003", 10.4, 10.8, [("days.", 10.4, 10.8)], [("days.", 10.45, 10.8)],
                      el_before=["for", "21"], el_after=["Oh."]),
                 stop("0002", 11.0, 11.2, [("Oh.", 11.0, 11.2)], [("Oh.", 11.0, 11.2)])]
        package_transcript = transcript(
            ("Yes.", 1.0, 1.2, "elevenlabs", "0001"), ("Good.", 1.3, 1.5, "elevenlabs", "0001"),
            ("go", 9.6, 9.8, "published", None), ("for", 9.9, 10.0, "published", None),
            ("21", 10.0, 10.3, "published", None), ("days.", 10.4, 10.8, "published", "0003"),
            ("Oh.", 11.0, 11.2, "published", "0002"))
        found = reach(stops, package_transcript, {sid("0002"): "Oh.", sid("0003"): "21 days."})
        self.assertEqual(summary(found[sid("0003")]), [(0, "21", "before", ())])
        self.assertEqual(found[sid("0003")][0].published.transcript, 4)


class RepeatedWordsTests(unittest.TestCase):
    """ElevenLabs's agreed words inside a span are in no stop, so its stop words skip them.

    BG 3.37, 639 to 648 s. The lecturer said "all can understand it" twice; ElevenLabs wrote both
    (641.5 s and 644.3 s), the published text one. The package made ElevenLabs's first copy the
    disagreement #0084 and agreed its second with the published copy, so the second is in no stop,
    and only #0788's context holds it. #0084 settled the first copy; #0788's typed fix holds the
    second, the one beside "Yesterday". A walk over the stops' words alone jumps from #0788 to
    #0084 and finds the first copy: the two moments counted as one.
    """

    STOPS = [
        stop("0787", 639.202, 641.264,
             [("easy", 639.202, 639.442), ("thing", 639.522, 639.883), ("that", 640.984, 641.264)],
             [("easy", 639.23, 639.5), ("thing", 639.59, 639.9), ("that", 641.01, 641.3)], kind="agreement-sample"),
        stop("0084", 641.53, 643.33, [],
             [("all", 641.53, 641.85), ("can", 641.97, 642.15), ("understand", 642.23, 642.9),
              ("it.", 643.05, 643.33)],
             el_before=["It", "is", "not", "easy", "thing", "that"],
             el_after=["All", "can", "understand", "it.", "Yesterday", "I"]),
        stop("0788", 644.589, 647.65,
             [("Yesterday", 644.589, 647.172), ("I", 647.172, 647.192), ("told", 647.292, 647.472),
              ("you,", 647.553, 647.633)],
             [("Yesterday", 646.65, 647.1), ("I", 647.15, 647.25), ("told", 647.29, 647.5),
              ("you,", 647.53, 647.65)],
             el_before=["All", "can", "understand", "it."], kind="agreement-sample"),
    ]
    TRANSCRIPT = transcript(
        ("easy", 639.202, 639.442, "published", "0787"),
        ("thing", 639.522, 639.883, "published", "0787"),
        ("that", 640.984, 641.264, "published", "0787"), ("all", 641.485, 641.725, "published", None),
        ("can", 641.945, 642.126, "published", None),
        ("understand", 642.246, 643.007, "published", None),
        ("it.", 643.067, 643.207, "published", None),
        ("Yesterday", 644.589, 647.172, "published", "0788"),
        ("I", 647.172, 647.192, "published", "0788"), ("told", 647.292, 647.472, "published", "0788"),
        ("you,", 647.553, 647.633, "published", "0788"))

    def test_an_agreement_stop_s_context_is_its_neighbours_not_the_disagreement_beyond(self):
        found = reach(self.STOPS, self.TRANSCRIPT,
                      {sid("0787"): "easy thing that", sid("0084"): "all can understand it.",
                       sid("0788"): "All can understand it. Yesterday I told you,"})[sid("0788")]
        self.assertEqual(summary(found), [(0, "All", "before", ()), (1, "can", "before", ()),
                                          (2, "understand", "before", ()),
                                          (3, "it.", "before", ())])
        self.assertEqual([r.elevenlabs.stops for r in found], [(), (), (), ()])


class RowTests(unittest.TestCase):
    """The tables carry each reached word; the app counts from them with the same function."""

    def test_a_reached_word_goes_through_a_table_row_and_back_unchanged(self):
        for found in (reach(STOPS_0185, TRANSCRIPT_0185, SETTLED_0185)[sid("0185")],
                      reach(STOPS_0221, TRANSCRIPT_0221,
                            dict(SETTLED_0221, **{sid("0222"): "to catch it."}))[sid("0222")]):
            for reached in found:
                self.assertEqual(Reached.from_row(reached.as_row(), LECTURE), reached)

    def test_a_row_names_stops_by_their_number_as_the_tables_do(self):
        row = reach(STOPS_0185, TRANSCRIPT_0185, SETTLED_0185)[sid("0185")][2].as_row()
        self.assertEqual((row["word"], row["settled_by"], row["elevenlabs"]["stops"]),
                         ("mine", ["0186"], ["0186"]))


class RefusalTests(unittest.TestCase):
    def test_a_package_whose_transcript_does_not_hold_a_stop_s_published_words_is_refused(self):
        broken = transcript(*[(w["text"], w["start"], w["end"], w["source"],
                               w["stop"] and w["stop"].rsplit("#", 1)[1])
                              for w in TRANSCRIPT_0185["words"] if w["text"] != "mine."])
        with self.assertRaisesRegex(ValueError, "0186"):
            reach(STOPS_0185, broken, SETTLED_0185)


if __name__ == "__main__":
    unittest.main()
