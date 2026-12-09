"""What the evaluation's pages show, as plain functions from the tables to page content.

It reads one tables folder made by `scripts.eval_tables`, the `estimate.json` that
`scripts.eval_estimate` wrote beside it, each lecture's `clips.json`, and, for a stop's context,
the review package the tables were made from, once its SHA-256 is the manifest's. It writes
nothing. It imports only the standard library, numpy and two of the repository's text modules,
so it runs in `.venv`, where its tests run, and in `.venv-eval`, where the app runs.

What it holds to (plan, section 3):

- **One figure per language.** The figure, its interval and what it leaves out are the
  estimator's, shown as `estimate.json` says them. Nothing here adds languages together or makes
  a rate of its own beyond a lecture's, which the tables already carry.
- **Refuse, never fall back.** A missing table, an estimate made from other tables, or an estimate
  whose lecture counts are not the tables' stops the load with the reason. No estimate at all is
  not an error: the Overview then says there is no figure and why, with the counts that exist.
- **One definition of an error.** A stop's error count is what the figure charges (`el_errors`):
  in tables 0.5, strict first, every difference (`el_errors_strict`) less what the word list
  and the windows forgive, each forgiven word listed on its stop with its kind and both
  spellings, and each charged one with its label and whether it awaits review; in tables 0.3 the
  import's count itself (`el_errors_import` in 0.5). The marks
  on a stop's words, the confused pairs and the runs come from the cheapest alignment
  (`scripts.word_errors`), which forgives nothing: that is the tables' strict split, `el_wrong`,
  `el_missing` and `el_extra`. `check_strict` holds the two equal on every stop, and the pages
  label the strict count as such.
- **Trial is said on every page**, and every stop says whether its answer is the owner's trial.
- **Reviewers by role.** The exported id is never shown.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import parse_qs, urlencode

# Not from eval_forgiven: that needs the import's tokens, and they need jsonschema, which
# .venv-eval does not have.
from scripts.eval_pieces import awaiting_pairs, describe as pieces
from scripts.reaching_words import Reached
from scripts.reaching_words import fold as fold_word
from scripts.transcript_accuracy import folded_with_marks, normalise, recognisable
from scripts.word_errors import align

REPO = Path(__file__).resolve().parents[2]
EVAL = REPO / "data/reference/review/eval"
CLIPS = REPO / "data/reference/review/clips"
PACKAGES = REPO / "data/reference/review/packages"
# The reviewers' listening copies, the files every clip was cut from (`scripts.eval_clips`; a test
# holds the two equal, as that module needs packages .venv-eval does not have).
LISTENING = REPO / "data/reference/read-along/audio"
TABLES_FORMAT = "eval-tables/0.5"
# Older tables these pages still open when given their folder, and what a reader must know of
# each. The 0.2 tables of 7 December are kept for the figures the evidence page measured on them,
# the 0.3 tables of 8 December for the figures measured on them before strict first. Tables 0.4
# were built and tested on 9 December and never written (plan 2s).
# Tables that record each word a typed fix reaches beyond its stop, which the running text needs.
REACHED_TABLES = ("eval-tables/0.3", "eval-tables/0.5")
OLDER_TABLES = {
    "eval-tables/0.3": "Tables 0.3, kept for the figures measured on them before 9 December 2026. "
                       "They charge the import's count. Every difference at a stop answered "
                       "\"both are right\" is charged there, but the bake-off scorer's allowance "
                       "takes a romanisation it accepts as no error. Tables 0.5 count strict "
                       "first: every difference left after normalisation is charged, only the "
                       "word list and a word written identically just outside a \"both fine\" "
                       "stop are forgiven, 56 stops go back to their reviewer, and every figure "
                       "says what awaits review.",
    "eval-tables/0.2": "Tables 0.2, kept for the figures measured on them. Here a typed fix's "
                       "words beyond its stop are counted twice where a neighbour settles them "
                       "too, and charged to a text that wrote them just outside the stop. "
                       "Tables 0.3 count each word once.",
}
ESTIMATE_FORMAT = "eval-estimate/0.1"
TABLES = ("stops.jsonl", "lectures.jsonl", "manifest.json")
ESTIMATE = "estimate.json"
# A stop whose state is one of these has its counting answer. As scripts.review_contract.DONE; a
# test holds the two equal (that module needs packages .venv-eval does not have).
DONE = ("answered", "checked", "settled")
# Each always gets its own figure on the Overview, with its reason when it has no rate.
FIGURE_LANGUAGES = ("english", "sanskrit", "bengali")
NAMES = {"english": "English", "sanskrit": "Sanskrit", "bengali": "Bengali", "odia": "Odia",
         "other": "Other", "mixed": "Mixed", "unknown": "Unknown"}
COUNTS_IN = {"lecturer": "the lecturer", "not-lecturer": "not the lecturer",
             "timing-in-doubt": "timing in doubt", "not-played": "nobody played it",
             "sent-back": "sent back to its reviewer", None: "nothing settled"}
# How a stop was heard, read across its reviewer's whole answer chain (tables 0.2).
HEARD = {"own-clip": "its own clip was played",
         "neighbouring-clip": "only inside stop {}'s clip, played past this stop's end by the "
                              "same reviewer: counted, and marked so",
         "not-played": "no answer shows its audio was played: kept out, and back to its "
                       "reviewer to listen",
         None: "no answer counts yet"}
# Stops heard as mixed hold several languages and unknown ones none; no rate is made of them.
NO_RATE = {"mixed": "a stop heard as mixed holds more than one language",
           "unknown": "no language was named for these stops"}
# How far a stop may reach past the end of its audio before it is called a timing problem.
TAPE_TOLERANCE = 0.05
# A stop's context in the panel: as many transcript words either side as a reviewer saw
# (`review_package.make_version` takes six).
CONTEXT_WORDS = 6
# A stop the transcript holds no word for (only ElevenLabs wrote words there) is placed where its
# published version's own neighbouring words line up, looked for within PLACE_WITHIN seconds; at
# least PLACE_MIN of them must, at one place only. Measured on the ten packages in use on
# 8 December 2026: 943 of 945 such stops line up 6 or more of their 12, each at one place; one
# lines up 4 and one, Cc. Ādi 4.231-233 #0462, lines up 1, because the published words after it
# are not where it is. Placing by time instead would have moved 256 of the 945.
PLACE_MIN = 3
PLACE_WITHIN = 30.0

# ---- What each label and code means -------------------------------------------------------------
# Shown when a label is hovered or reached with the keyboard. The codes follow
# contracts/review/README.md ("Kinds of stop", "Which answer counts"); the figure's terms follow
# scripts/eval_estimate.py. `load` refuses tables holding a code with no entry in CODE_HELP.
FIELD_HELP = {
    # The stop panel's facts.
    "Lecture": "The lecture this stop belongs to.",
    "Stop": "The stop's number. A lecture's questions were built in versions; a later version "
            "keeps every earlier stop under its number and adds new ones.",
    "Words at": "Where the stop's own words sit in the recording, to a tenth of a second.",
    "Clip plays": "What the player plays: the stop's words with up to 3 seconds either side, so "
                  "the words can be heard arriving.",
    "Kind": "Why this stop was asked. Hover the value for what this kind means.",
    "Language": "\"Counts as\" is the language the figure files this stop under. \"Labelled\" is "
                "the one its question was built with. They differ only when the reviewer heard "
                "the stop as mixed, or the label was unknown and the reviewer named the "
                "language. \"Heard as\" is the reviewer's own correction.",
    "State": "Where the stop is in the review. Hover the value for what it means.",
    "Answer": "The answer that counts at this stop, as the review app decided. Hover the value "
              "for what it means.",
    "Answered by": "The role of the person whose answer counts: reviewer, supervisor or owner. "
                   "Names and ids are never shown.",
    "Time on the stop": "How long that person actively spent on this stop in the review app.",
    "Heard": "Whether anyone heard this stop, read from every answer its reviewer gave: its own "
             "clip, or only a neighbouring stop's clip played past this stop's end. A stop nobody "
             "played stays out of the figure.",
    "Counts in": "Where this stop's words go. Only \"the lecturer\" is in the figure.",
    "ElevenLabs errors (charged)": "ElevenLabs's errors at this stop as the figure charges them, "
        "out of the words that were said. Strict first (Mukul, 9 December 2026): every "
        "difference left after the scorer's normalisation is charged (strict), less only what is "
        "forgiven. The import's count, which lets the bake-off scorer take a romanisation such "
        "as krishna for kṛṣṇa as no error, is given beside it.",
    "Forgiven": "Differences taken off the strict count here, each with its kind and both "
                "spellings, the settled one first: a pair on the word list, accepted by a person "
                "(listed), or a word one text wrote here and the other wrote identically just "
                "outside a stop answered \"both are right\" (window). Nothing else is forgiven.",
    "Charged, by label": "Every charged difference, the settled spelling first, with the "
                         "sorter's label: spelling, joined (words joined or split) and english "
                         "(an ordinary English word on one side) look alike; different is "
                         "another word, one-text a word in one text only. A label forgives "
                         "nothing. A pair marked awaiting review is one a person could accept "
                         "into the word list.",
    "Awaiting review": "The charged errors here that a person could still accept into the word "
                       "list, and in how many distinct pairs: pairs labelled spelling, joined or "
                       "english that the verse finder reads as the same word. Until someone "
                       "accepts them they stay charged.",
    "Strict, nothing forgiven": "The same comparison with nothing forgiven, split into words "
        "written wrong, said but missing, and written though nothing was said. The marks on the "
        "texts come from this count, so it can be higher than the import's.",
    "Published errors (the import's count)": "The same count for the archive's published "
        "transcript: how close the human transcript is to what was said.",
    "Timing in doubt": "Yes when this stop's words may not sit where its clip says. Its answer "
                       "then stays out of the figure.",
    "Folded letters wrong": "The letters ElevenLabs got wrong, counted with diacritics folded "
                            "away and spaces removed, out of the letters said.",
    # The stop panel's context and its three texts.
    "In the transcript": "The review package's transcript around this stop, up to six words "
                         "either side, as many as a reviewer saw. It is the published transcript "
                         "inside the stretches where that can be trusted, and ElevenLabs's words "
                         "outside them, in italics. The stop's own words are in bold. Under each "
                         "run of words is the stop that asks about it; click one to open it. A + "
                         "marks a stop the transcript has no word for, because only ElevenLabs "
                         "wrote words there.",
    "What was said (settled)":"The words the lecturer actually said here, as the answer that "
                               "counts settled them. The two lines below are marked against it.",
    "ElevenLabs": "What ElevenLabs wrote for this stretch, marked against what was said.",
    "Published": "What the archive's published transcript has for this stretch, marked against "
                 "what was said.",
    "Language chip": "The language this stop counts under.",
    # The marks.
    "written as said": "The word matches what was said.",
    "written wrong": "A word was written here, but not the word that was said.",
    "written, nothing said": "A word was written where nothing was said.",
    "said, not written": "A word was said but not written. The missing word is shown so you can "
                         "see what is absent.",
    "not counted": "A word the scoring rules drop, such as a filler like \"uh\".",
    # Overview tiles.
    "95% interval": "How far the rate would likely move had other lectures of the same kind been "
                    "reviewed. It is not a statement about the whole archive, since these "
                    "lectures were not drawn from it at random, and it knows nothing of "
                    "reviewer error.",
    "Share in the figure": "Of every word of this language in these lectures, the share the "
                           "figure counts. The bars beside the chart show where the rest went.",
    "Whole lectures only": "The figure again over only the lectures whose every stop is "
                           "answered, with how many there are. A large difference would mean the "
                           "unfinished lectures pull the figure.",
    "\"Both are right\" not errors": "A second figure, labelled, in which the errors still "
        "charged at stops answered \"both are right\" are taken off too, and how many that is.",
    "Awaiting review beside the figure": "Strict first charges every difference. Of the "
        "figure's errors, these are pairs a person could still accept into the word list "
        "(labelled spelling, joined or english, and read as the same word by the verse finder), "
        "in this many distinct pairs. \"Lowest\" is the figure with every one of them accepted: "
        "the lowest the word list could take it. Until someone accepts a pair it stays charged.",
    "Forgiven beside the figure": "Differences taken off the strict count in the figure, by "
        "kind: a pair on the word list, accepted by a person (listed), and a word written "
        "identically just outside a stop answered \"both are right\" (window). Nothing else is "
        "forgiven.",
    "Charged by label": "The figure's errors by the sorter's label. Spelling, joined and english "
                        "look alike; different and one-text do not. A label forgives nothing.",
    "On the owner's trial": "Words in the figure whose answer is one of the owner's trial "
                            "answers, and their share.",
    "Pass mark": "The rate ElevenLabs would have to beat. None has been set.",
    # Lectures.
    "Stops answered": "Stops with an answer that counts (answered, checked or settled), of all "
                      "the lecture's stops. \"whole\" means every stop is answered.",
    "Owner's trial": "The share of this lecture's answered stops that are the owner's trial "
                     "answers.",
    "Lecture rate": "This lecture's own rate in the language, the lecturer's words only, with no "
                    "interval. \"Awaiting\" is how many of its errors are pairs a person could "
                    "still accept into the word list, in how many distinct pairs, and \"lowest\" "
                    "the rate with all of them accepted. \"Raises\" or \"lowers the figure\" is "
                    "how many points the language's figure moves with this lecture in it.",
    # Errors tiles.
    "Stops behind the figure": "The lecturer's settled stops in this language that have an "
                               "ElevenLabs version, in every lecture, and how many of them rest "
                               "on the owner's trial answers.",
    "Errors charged": "ElevenLabs's errors as the figure charges them, strict first: every "
                      "difference left after the scorer's normalisation, less the word list and "
                      "a word written identically just outside a \"both fine\" stop.",
    "Wrong words": "Words written, but not the word that was said, by the strict count.",
    "Missing words": "Words said but not written, by the strict count.",
    "Invented words": "Words written where nothing was said, by the strict count.",
}

CODE_HELP = {
    # Kinds of stop.
    "word-disagreement": "ElevenLabs and the published transcript wrote different words here. "
                         "The reviewer saw both, unlabelled, and picked one, said both are "
                         "right, or typed the right words.",
    "agreement-sample": "ElevenLabs and the published transcript wrote exactly the same words. "
                        "The reviewer saw one text and confirmed it or typed a fix, since both "
                        "can be wrong in the same way.",
    "single-version": "Only ElevenLabs has words here: the published transcript has nothing "
                      "that lines up. The reviewer confirmed them or typed a fix.",
    "verse-check": "A printed verse was matched to this passage. The reviewer said whether it is "
                   "that verse and ticked the words actually recited.",
    # Answers.
    "confirmed": "The one text shown is right as heard.",
    "chose-version": "Of the two versions, the reviewer picked the one that matches what was "
                     "said.",
    "both-right": "Both versions are acceptable, usually a spelling difference. The import "
                  "settles the published words, so a different spelling is still charged to "
                  "ElevenLabs.",
    "typed-fix": "Neither text was right, so the reviewer typed what was said.",
    "not-lecturer": "Someone else's words, noise or singing. Not counted for or against "
                    "ElevenLabs.",
    "verse-confirmed": "It is the suggested verse, and the ticked words were recited.",
    "verse-different": "It is a different verse from the one suggested.",
    "not-a-verse": "The passage is not a verse quotation.",
    "cant-tell": "The reviewer could not make out what was said.",
    "dont-know-language": "The reviewer does not know the language spoken here.",
    "escalated": "The supervisor passed the stop to the owner to decide.",
    "unanswered": "Nobody has answered this stop yet.",
    # States.
    "open": "No answer yet.",
    "answered": "A reviewer's answer counts, and no supervisor has checked it.",
    "checked": "A supervisor spot-checked the reviewer's answer, agreeing or correcting it.",
    "needs-decision": "Waiting for the supervisor or the owner: the reviewer could not tell, did "
                      "not know the language or flagged it, or the supervisor passed it on.",
    "settled": "The supervisor or the owner decided the answer.",
    # Where a stop counts.
    "the lecturer": "The lecturer's words: in the figure.",
    "not the lecturer": "Someone else's words, noise or singing: outside the figure.",
    "timing in doubt": "Its words may not sit where its clip says: outside the figure.",
    "nothing settled": "No answer has settled what was said: outside the figure.",
    "sent back to its reviewer": "Answered \"both are right\" where the two texts differ by more "
                                 "than spelling: sent back to the same reviewer, and outside the "
                                 "figure until it is answered again.",
    "nobody played it": "No answer shows its audio was played, on its own screen or inside a "
                        "neighbouring stop's clip: outside the figure, and back to its reviewer.",
    # Who answered.
    "reviewer": "A reviewer on the team.",
    "supervisor": "The supervisor, who checks and settles reviewers' answers.",
    "owner": "The project's owner.",
    "nobody": "Nobody has answered this stop yet.",
    "team": "Answered by a member of the team.",
    "owner's trial": "One of the owner's trial answers in the review app's development project. "
                     "They count for measuring, and each figure says how many words rest on "
                     "them.",
}

# The Stops table's columns: field, heading, and what the column holds.
STOP_COLUMNS = (
    ("lecture", "Lecture", "The lecture, by its short name."),
    ("stop", "Stop", "The stop's number in its lecture."),
    ("tape", "Tape", "Where the stop's words start in the recording."),
    ("language", "Language", "The language this stop counts under."),
    ("answer", "Answer", "The answer that counts. Open a stop and hover its answer for what it "
                         "means."),
    ("answer_from", "From", "Whether the answer came from the team or is one of the owner's "
                            "trial answers."),
    ("counts_in", "Counts in", "Where the stop's words go. Only \"the lecturer\" is in the "
                               "figure."),
    ("errors", "Errors", "ElevenLabs's errors at this stop as the figure counts them."),
    ("words", "Words", "Words said at this stop, as settled."),
    ("said", "Said", "What was said, as settled."),
    ("elevenlabs", "ElevenLabs wrote", "What ElevenLabs wrote for this stretch."),
)


class Refused(Exception):
    """The tables cannot be shown as they are; the message says why."""


@dataclass
class Tables:
    folder: Path
    stops: list[dict]
    lectures: list[dict]
    manifest: dict
    estimate: dict | None
    no_estimate: str | None
    by_key: dict[str, dict] = field(default_factory=dict, repr=False)
    titles: dict[str, str] = field(default_factory=dict, repr=False)
    short: dict[str, str] = field(default_factory=dict, repr=False)
    # Each lecture's transcript with its stops placed, worked out once (`transcript_items`).
    transcripts: dict = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        self.by_key = {key(row): row for row in self.stops}
        self.titles = {row["lecture"]: row["title"] for row in self.lectures}
        names = {lecture: short_name(lecture) for lecture in self.titles}
        clash = {n for n in names.values() if list(names.values()).count(n) > 1}
        # Two lectures that would share a short name keep their titles instead.
        self.short = {lecture: self.titles[lecture] if n in clash else n
                      for lecture, n in names.items()}


BOOKS = {"adi": "Ādi", "madhya": "Madhya", "antya": "Antya"}


def short_name(lecture: str) -> str:
    """A lecture's name as the review speaks of it: `Cc. Ādi 3.19-21`, `BG 3.37`, `Arrival class`."""
    found = re.match(r"cc-(adi|madhya|antya)-lila-(\d+)-(\d+)(?:-(\d+))?(?=-|$)", lecture)
    if found:
        return (f"Cc. {BOOKS[found[1]]} {found[2]}.{found[3]}"
                + (f"-{found[4]}" if found[4] else ""))
    found = re.match(r"bg-(\d+)-(\d+)(?=-|$)", lecture)
    if found:
        return f"BG {found[1]}.{found[2]}"
    found = re.match(r"sb-(\d+)-(\d+)-(\d+)(?=-|$)", lecture)
    if found:
        return f"SB {found[1]}.{found[2]}.{found[3]}"
    return " ".join(lecture.split("-")[:2]).capitalize()


def key(row: dict) -> str:
    return f"{row['lecture']}/{row['stop']}"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def newest(root: Path = EVAL) -> Path:
    """The newest tables folder: export names are times, so the last by name."""
    folders = sorted(path for path in root.glob("*") if (path / "manifest.json").is_file())
    if not folders:
        raise Refused(f"no tables under {root}: make them with "
                      ".venv/Scripts/python.exe -m scripts.eval_tables")
    return folders[-1]


def load(folder: Path) -> Tables:
    """The tables and their estimate, or Refused with the reason."""
    folder = Path(folder)
    missing = [name for name in TABLES if not (folder / name).is_file()]
    if missing:
        raise Refused(f"{folder} lacks {', '.join(missing)}: make the tables with "
                      ".venv/Scripts/python.exe -m scripts.eval_tables")
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema") != TABLES_FORMAT and manifest.get("schema") not in OLDER_TABLES:
        raise Refused(f"{folder / 'manifest.json'} is {manifest.get('schema')!r}, and these pages "
                      f"read {TABLES_FORMAT} (or, given their folder, "
                      f"{', '.join(OLDER_TABLES)})")
    stops = read_jsonl(folder / "stops.jsonl")
    lectures = read_jsonl(folder / "lectures.jsonl")
    rows = manifest["rows"]
    if (len(stops), len(lectures)) != (rows["stops"], rows["lectures"]):
        raise Refused(f"the manifest names {rows['stops']} stops and {rows['lectures']} lecture "
                      f"rows; the files hold {len(stops)} and {len(lectures)}")
    unexplained = sorted({row[field] for row in stops for field in ("kind", "state", "answer",
                                                                    "by_role")
                          if row[field] is not None and row[field] not in CODE_HELP})
    if unexplained:
        raise Refused(f"the tables hold {', '.join(unexplained)}, which the pages cannot explain: "
                      "add each to CODE_HELP in scripts/eval_app/views.py")
    places = sorted({row["counts_in"] for row in stops} - set(COUNTS_IN))
    if places:
        raise Refused(f"the tables count stops in {', '.join(places)}, which the pages do not "
                      "know: add each to COUNTS_IN in scripts/eval_app/views.py")

    estimate, no_estimate = None, None
    if (folder / ESTIMATE).is_file():
        estimate = json.loads((folder / ESTIMATE).read_text(encoding="utf-8"))
        check_estimate(folder, estimate, manifest, lectures)
    else:
        no_estimate = (f"the estimator has not been run on these tables: {ESTIMATE} is not in "
                       f"{folder.name}. Make it with .venv/Scripts/python.exe -m "
                       "scripts.eval_estimate; its --owner-trial and --claim are Mukul's to choose")
    return Tables(folder, stops, lectures, manifest, estimate, no_estimate)


def check_estimate(folder: Path, estimate: dict, manifest: dict, lectures: list[dict]) -> None:
    """Refuse an estimate that was not made from these very tables."""
    if estimate.get("schema") != ESTIMATE_FORMAT:
        raise Refused(f"{ESTIMATE} is {estimate.get('schema')!r}, and these pages read "
                      f"{ESTIMATE_FORMAT}")
    if estimate["export"] != manifest["export"]:
        raise Refused(f"{ESTIMATE} is for export {estimate['export']}, the tables for "
                      f"{manifest['export']}")
    if set(estimate["tables"]) != set(TABLES):
        raise Refused(f"{ESTIMATE} names the tables {sorted(estimate['tables'])}, not {list(TABLES)}")
    for name, digest in estimate["tables"].items():
        if sha256(folder / name) != digest:
            raise Refused(f"{ESTIMATE} was made from another {name}: the tables changed after it. "
                          "Run scripts.eval_estimate again with --replace")
    rows = {(row["lecture"], row["language"]): row for row in lectures}
    for language in estimate["languages"]:
        if "words" in language:
            coverage(language["words"], language["language"])
        for entry in language["lectures"]:
            row = rows.get((entry["lecture"], language["language"]))
            counts = (row["lecturer_el_errors"], row["lecturer_el_words"]) if row else None
            if counts != (entry["errors"], entry["words"]):
                raise Refused(f"{ESTIMATE} gives {entry['lecture']} in {language['language']} "
                              f"{entry['errors']} errors in {entry['words']} words; the lecture "
                              f"table gives {counts}")


# ---- words as they are counted -----------------------------------------------------------------

def tokens(text: str) -> list[str]:
    """The tokens a stop's text is counted in: `review_import.tokens` of its words, marks dropped.

    The tables store each text as its words joined by spaces, so splitting it again gives back the
    words the import counted. A test holds the two equal.
    """
    return folded_with_marks(normalise(text))[0]


def marked_tokens(text: str) -> tuple[list[str], list[bool]]:
    """Tokens and, for each, whether its written word carried diacritics (Sanskrit or a name)."""
    return folded_with_marks(normalise(text))


def written_words(text: str) -> list[tuple[str, list[str]]] | None:
    """Each written word with the tokens it is counted as.

    None when the written words do not map one to one onto the text's tokens: normalising works
    on the whole text, and a few of its rules (a speaker's label, a contraction split over two
    words) reach across words. The caller then shows the tokens, and says so.
    """
    pairs = [(word, tokens(word)) for word in text.split()]
    if [token for _, listed in pairs for token in listed] != tokens(text):
        return None
    return pairs


def strict_split(said: str, written: str) -> tuple[int, int, int]:
    """Wrong, missing and extra tokens by the cheapest alignment: the tables' strict split."""
    counts = Counter(kind for kind, _, _ in align(tokens(said), tokens(written)))
    return counts["wrong"], counts["missing"], counts["extra"]


def check_strict(tables: Tables) -> list[str]:
    """The stops whose strict split, worked from their texts here, is not the tables'.

    Every mark, pair and run on these pages comes from this alignment of these texts. If the texts
    the tables store do not give back the tables' own counts, the marks cannot be trusted.
    """
    return [key(row) for row in tables.stops
            if row["settled"] is not None and row["elevenlabs"] is not None
            and strict_split(row["settled"], row["elevenlabs"])
            != (row["el_wrong"], row["el_missing"], row["el_extra"])]


def marked(said: str, version: str) -> dict:
    """A version's written words, each marked against what was said, diacritics intact.

    Marks: `correct`, `wrong`, `extra` (written where nothing was said), `uncounted` (a word the
    text rules drop, such as a filler), and `missing` spans, inserted where said words were not
    written, holding the said words. A written word counted as several tokens that do not all
    agree is `wrong`, and its `detail` says how each token fared. `counted` is `written` when the
    written words could be shown, `folded` when the tokens are shown instead. The counts are of
    tokens and are the strict split.
    """
    reference, written = tokens(said), tokens(version)
    steps = align(reference, written)
    fate: list[str] = [""] * len(written)
    missing_before: dict[int, list[int]] = defaultdict(list)
    following = 0
    for kind, i, j in steps:
        if kind == "missing":
            missing_before[following].append(i)
        else:
            fate[j] = kind
            following = j + 1

    said_words = written_words(said)
    said_owner = ([word for word, listed in said_words for _ in listed] if said_words
                  else reference)

    def missing(indexes: list[int]) -> dict:
        return {"text": " ".join(dict.fromkeys(said_owner[i] for i in indexes)), "mark": "missing",
                "detail": "said, not written: " + " ".join(reference[i] for i in indexes)}

    spans: list[dict] = []
    words = written_words(version)
    if words is None:
        for j, token in enumerate(written):
            if missing_before[j]:
                spans.append(missing(missing_before[j]))
            spans.append({"text": token, "mark": fate[j], "detail": token})
    else:
        j = 0
        for word, listed in words:
            if not listed:
                spans.append({"text": word, "mark": "uncounted", "detail": "not counted"})
                continue
            if missing_before[j]:
                spans.append(missing(missing_before[j]))
            kinds = fate[j:j + len(listed)]
            mark = (kinds[0] if len(set(kinds)) == 1 else "wrong")
            spans.append({"text": word, "mark": mark,
                          "detail": ", ".join(f"{t}: {k}" for t, k in zip(listed, kinds))})
            inside = [i for p in range(j + 1, j + len(listed)) for i in missing_before[p]]
            if inside:
                spans.append(missing(inside))
            j += len(listed)
    if missing_before[len(written)]:
        spans.append(missing(missing_before[len(written)]))
    counts = Counter(kind for kind, _, _ in steps)
    return {"spans": spans, "counted": "folded" if words is None else "written",
            "wrong": counts["wrong"], "missing": counts["missing"], "extra": counts["extra"]}


# ---- formatting ------------------------------------------------------------------------------

def percent(value: float | None, places: int = 2) -> str | None:
    return None if value is None else f"{100 * value:.{places}f}%"


def heard_as(language: str) -> str:
    """A heard language as the stop panel says it: `not-sure` is the reviewer's own doubt."""
    return "not sure which (the reviewer's answer)" if language == "not-sure" else language


def clock(seconds: float | None, tenths: bool = False) -> str:
    """m:ss, or m:ss.t with `tenths`: a stop's words often last under a second."""
    if seconds is None:
        return ""
    if tenths:
        whole, tenth = divmod(round(seconds * 10), 10)
    else:
        whole, tenth = int(seconds), None
    hours, rest = divmod(whole, 3600)
    text = (f"{hours}:{rest // 60:02d}:{rest % 60:02d}" if hours
            else f"{rest // 60}:{rest % 60:02d}")
    return text if tenth is None else f"{text}.{tenth}"


def name(language: str) -> str:
    return NAMES.get(language, language)


def tables_version(tables: Tables) -> tuple[str, str | None]:
    """The tables' format for the top bar, and what to know of it when it is an older one."""
    schema = tables.manifest["schema"]
    return f"tables {schema.rsplit('/', 1)[1]}", OLDER_TABLES.get(schema)


def trial_note(tables: Tables) -> str | None:
    """The line every page carries while the export is a trial."""
    if not tables.manifest["trial"]:
        return None
    owner = sum(1 for row in tables.stops if row["trial_answer"])
    return (f"TRIAL export {tables.manifest['export']}: answers from the review app's development "
            "project. Nothing here is applied to any transcript. "
            f"{owner:,} of the {sum(r['answer'] is not None for r in tables.stops):,} counting "
            "answers are the owner's trial, and each stop says whether its answer is one.")


# ---- Overview --------------------------------------------------------------------------------

def _interval(figure: dict) -> str | None:
    return (f"{percent(figure['low'])} to {percent(figure['high'])}"
            if figure["low"] is not None else None)


def _awaiting(figure: dict) -> dict | None:
    """What awaits review beside a figure (tables 0.5): the errors, the distinct pairs and
    stops, and the lowest the figure could go with every pair accepted, or why it has no rate.
    None for an estimate of older tables, which counted none."""
    waiting = figure.get("awaiting_review")
    if waiting is None:
        return None
    lowest = waiting["if_all_accepted"]
    return {"errors": waiting["errors"], "pairs": waiting["pairs"], "stops": waiting["stops"],
            "lowest": percent(lowest["rate"]), "lowest_interval": _interval(lowest),
            "lowest_reason": lowest["rate_reason"]}


def _figure(figure: dict) -> dict:
    return {"rate": percent(figure["rate"]), "rate_reason": figure["rate_reason"],
            "interval": _interval(figure), "interval_reason": figure["interval_reason"],
            "level": f"{round(100 * figure['level'])}%", "errors": figure["errors"],
            "words": figure["words"], "lectures": figure["lectures"],
            "awaiting": _awaiting(figure)}


def _pairs_text(count: int, distinct: bool = False) -> str:
    return f"{count:,} {'distinct ' if distinct else ''}pair{'' if count == 1 else 's'}"


def _awaiting_line(figures: list[dict]) -> str:
    """The line under the Overview's headline: what awaits review behind each figure it names."""
    named = [figure for figure in figures if figure["rate"]]
    if any(figure["awaiting"] is None for figure in named):
        return ("Awaiting review is not counted in these tables: they are older than strict "
                "first (tables 0.5).")
    parts = [f"{figure['language']}: {figure['awaiting']['errors']:,} error"
             f"{'' if figure['awaiting']['errors'] == 1 else 's'} in "
             f"{_pairs_text(figure['awaiting']['pairs'], True)}, "
             + (f"{figure['awaiting']['lowest']} if every pair were accepted"
                if figure["awaiting"]["lowest"] else "no rate if every pair were accepted")
             for figure in named]
    return ("Strict first: every difference is charged. Awaiting review in "
            + "; in ".join(parts) + ".")


def _outside(entry: dict) -> list[str]:
    out = entry["outside_the_figure"]
    lines = []
    if out["not_the_lecturer"]["stops"]:
        lines.append(f"{out['not_the_lecturer']['stops']:,} stops answered \"not the lecturer\" "
                     f"({out['not_the_lecturer']['elevenlabs_words']:,} ElevenLabs words)")
    if out["timing_in_doubt"]["stops"]:
        doubt = out["timing_in_doubt"]
        lines.append(f"{doubt['stops']:,} stops whose timing is in doubt ({doubt['answered']} "
                     f"answered, {doubt['words']:,} words, {doubt['elevenlabs_errors']} errors)")
    back = out.get("sent_back", {"stops": 0})
    if back["stops"]:
        lines.append(f"{back['stops']:,} stops answered \"both are right\" sent back to their "
                     f"reviewer ({back['words']:,} words, {back['elevenlabs_errors']} errors)")
    if out["nothing_settled"]["stops"]:
        none = out["nothing_settled"]
        lines.append(f"{none['stops']:,} stops where nothing is settled ({none['unanswered']} "
                     f"unanswered, {none['answered_without_text']} answered without a text)")
    return lines


def overview(tables: Tables) -> dict:
    """The Overview: each language's figure with its interval, and what is outside the claim."""
    manifest = tables.manifest
    page = {"export": manifest["export"], "trial": trial_note(tables),
            "lectures": len(tables.titles), "figures": [], "others": [], "no_figure": None,
            "counts": [], "reading": [], "rules": [], "interval_check": None,
            "checks": [f"The scorer's alignment and the cheapest one disagree at "
                       f"{manifest['counters_disagree']} stops (the tables' manifest)."]}
    estimate = tables.estimate
    if estimate is None:
        page["no_figure"] = "No figure yet: " + tables.no_estimate
        totals: dict[str, Counter] = defaultdict(Counter)
        for row in tables.lectures:
            totals[row["language"]].update(errors=row["lecturer_el_errors"],
                                           words=row["lecturer_el_words"],
                                           lectures=1 if row["lecturer_el_words"] else 0)
        page["counts"] = [{"language": name(language), **counts}
                          for language, counts in totals.items()]
        return page

    rules = estimate["rules"]
    claim = rules["claim"]
    page["claim"] = (f"The figure is about these {len(tables.titles)} lectures, not the archive: "
                     "they were not drawn from it at random." if claim == "these-lectures"
                     else f"Claim: {claim}.")
    page["rules"] = [
        f"An error: {rules['error']}.",
        f"The rate: {rules['rate']}.",
        f"The interval: {rules['interval']}; {round(100 * rules['level'])}% level.",
        "The owner's trial answers are " + ("counted." if rules["owner_trial_answers"] == "count"
                                            else "left out."),
        ("A stop labelled unknown counts under the language its reviewer heard."
         if rules["unknown_stops_counted_as_heard"]
         else "A stop labelled unknown counts under unknown."),
        "The list of trial accounts is " + ("confirmed in the tables." if rules["trial_ids_confirmed"]
                                            else "not yet marked confirmed in the tables."),
        f"No rate under {rules['minimum_words_for_a_rate']} words; no interval under "
        f"{rules['minimum_lectures_for_an_interval']} lectures.",
    ]
    page["reading"] = list(estimate["reading"].values())
    held = [row["held"] for row in estimate["interval_check"]]
    if held:
        page["interval_check"] = (
            f"On made-up lectures whose true rate is set, the interval that claims "
            f"{round(100 * rules['level'])}% held the true rate {percent(min(held), 1)} to "
            f"{percent(max(held), 1)} of the time ({len(held)} settings, "
            f"{estimate['interval_check'][0]['trials']:,} draws each).")

    for entry in estimate["languages"]:
        language = entry["language"]
        figure = _figure(entry["figure"])
        if language in FIGURE_LANGUAGES or entry["figure"]["rate"] is not None:
            words = entry["words"]
            both = entry["answered_both_are_right"]
            page["figures"].append({
                "language": name(language), **figure,
                "share_in_figure": percent(words["share_in_the_figure"], 1),
                "words_in_the_lectures": words["in_the_lectures"],
                "owner_trial_words": words["in_the_figure_from_the_owners_trial"],
                "whole_lectures_only": _figure(entry["whole_lectures_only"]),
                # The figure's own `errors` are what is left; `taken_off` is what was removed.
                "both_are_right": {**_figure(both["figure_if_not_errors"]),
                                   "stops": both["stops"], "taken_off": both["errors"]},
                # What strict first forgives, by kind, and charges, by label (tables 0.5); an
                # estimate of older tables has neither.
                "forgiven": entry.get("forgiven"), "charged": entry.get("charged"),
                "pass_mark": entry["pass_mark"], "pass_mark_reason": entry["pass_mark_reason"],
                "outside": _outside(entry), "leaves_out": entry["leaves_out"],
            })
        else:
            page["others"].append({"language": name(language), "errors": figure["errors"],
                                   "words": figure["words"], "lectures": figure["lectures"],
                                   "awaiting_review": (
                                       "not counted" if figure["awaiting"] is None else
                                       f"{figure['awaiting']['errors']:,} in "
                                       f"{_pairs_text(figure['awaiting']['pairs'])}"),
                                   "why_no_rate": figure["rate_reason"]})
    page["awaiting_line"] = _awaiting_line(page["figures"])
    return page


COVERAGE = (("in_the_figure", "in the figure"),
            ("no_stop_asks_about", "no stop asks about them"),
            ("in_stops_with_nothing_settled", "in stops nobody has settled"),
            ("timing_in_doubt", "timing in doubt"),
            ("not_played", "nobody played them"),
            ("sent_back", "sent back to their reviewer"),
            ("no_elevenlabs_version", "no ElevenLabs version"),
            ("left_out_as_the_owners_trial", "left out as the owner's trial"))


def coverage(words: dict, language: str = "") -> list[dict]:
    """Where a language's words went, as parts of the lectures' whole; Refused if they do not add up."""
    total = words["in_the_lectures"]
    parts = [{"part": part, "label": label, "words": words.get(part, 0),
              "share": words.get(part, 0) / total if total else 0.0}
             for part, label in COVERAGE]
    if sum(part["words"] for part in parts) != total:
        raise Refused(f"{ESTIMATE}: the {language} words in the figure, unasked, unsettled, in "
                      f"doubt and left out add up to {sum(p['words'] for p in parts)}, and the "
                      f"lectures hold {total}")
    return [part for part in parts if part["words"]]


def forest(tables: Tables) -> list[dict]:
    """Each language with a rate: the figure, its interval, and each lecture's own rate."""
    if tables.estimate is None:
        return []
    rows = []
    for entry in tables.estimate["languages"]:
        figure = entry["figure"]
        if figure["rate"] is None:
            continue
        waiting = figure.get("awaiting_review")
        rows.append({"language": entry["language"], "name": name(entry["language"]),
                     "rate": figure["rate"], "low": figure["low"], "high": figure["high"],
                     # How low the figure could go with every pair awaiting review accepted.
                     "lowest": waiting["if_all_accepted"]["rate"] if waiting else None,
                     "awaiting_errors": waiting["errors"] if waiting else None,
                     "awaiting_pairs": waiting["pairs"] if waiting else None,
                     "lectures": [{"name": tables.short.get(lecture["lecture"],
                                                            lecture["lecture"]),
                                   "rate": lecture["rate"], "words": lecture["words"],
                                   "errors": lecture["errors"]}
                                  for lecture in entry["lectures"] if lecture["rate"] is not None]})
    return rows


def lecture_matrix(tables: Tables) -> list[dict]:
    """One row per lecture: progress over all its stops, and its own rate in each language.

    `pull` is how many points the language's figure moves with this lecture in it, against the
    figure without it: positive means the lecture raises the error rate.
    """
    figures = {entry["language"]: entry for entry in (tables.estimate or {}).get("languages", [])}
    by_lecture: dict[str, dict[str, dict]] = defaultdict(dict)
    for row in tables.lectures:
        by_lecture[row["lecture"]][row["language"]] = row
    minimum = tables.manifest["rules"]["minimum_words_for_a_rate"]
    matrix = []
    for lecture, rows in sorted(by_lecture.items(), key=lambda item: tables.short[item[0]]):
        done = sum(row["stops_done"] for row in rows.values())
        total = sum(row["stops_total"] for row in rows.values())
        owner = sum(row["stops_done_owner_trial"] for row in rows.values())
        entries = {language: next((e for e in figure["lectures"] if e["lecture"] == lecture), None)
                   for language, figure in figures.items()}
        cells = {}
        for language in FIGURE_LANGUAGES:
            row, entry = rows.get(language), entries.get(language)
            if row is None:
                cells[language] = None
                continue
            rate = row["lecturer_el_error_rate"]
            figure_rate = figures.get(language, {}).get("figure", {}).get("rate")
            pull = (None if entry is None or entry["rate_without_it"] is None
                    or figure_rate is None else 100 * (figure_rate - entry["rate_without_it"]))
            cells[language] = {
                "rate": rate, "rate_text": percent(rate) if rate is not None else
                ("no answers yet" if row["stops_done"] == 0
                 else f"under {minimum} words"),
                "errors": row["lecturer_el_errors"], "words": row["lecturer_el_words"],
                "awaiting": _lecture_awaiting(row, "awaiting {errors} in {pairs}"),
                "lowest": _lecture_lowest(row, rate),
                "pull": pull}
        answered = next((e["answered"] for e in entries.values() if e), "")
        matrix.append({"lecture": lecture, "short": tables.short[lecture],
                       "title": tables.titles[lecture],
                       "minutes": max(row["minutes"] for row in rows.values()),
                       "done": done, "total": total, "progress": done / total if total else 0.0,
                       "owner_share": owner / done if done else None, "answered": answered,
                       "cells": cells})
    return matrix


def _lecture_lowest(row: dict, rate: float | None) -> str | None:
    """The lowest a lecture's figure could go with every pair awaiting review accepted: a rate
    with enough words, else the count it could fall to when something awaits review. None in
    older tables."""
    if "lecturer_awaiting_errors" not in row:
        return None
    floor = row["lecturer_el_errors"] - row["lecturer_awaiting_errors"]
    if rate is not None:
        return percent(floor / row["lecturer_el_words"])
    return f"{floor:,}" if row["lecturer_awaiting_errors"] else None


def _lecture_awaiting(row: dict, form: str) -> str:
    """A lecture row's errors awaiting review in `form`, or that its tables counted none."""
    if "lecturer_awaiting_errors" not in row:
        return "awaiting review not counted (older tables)"
    return form.format(errors=f"{row['lecturer_awaiting_errors']:,}",
                       pairs=_pairs_text(row["lecturer_awaiting_pairs"]))


# ---- Lectures --------------------------------------------------------------------------------

def lecture_table(tables: Tables, language: str | None = None) -> list[dict]:
    """One row per lecture and language: progress, words heard, and the lecture's own rate."""
    pull = {}
    if tables.estimate:
        pull = {(entry["lecture"], language_entry["language"]): entry
                for language_entry in tables.estimate["languages"]
                for entry in language_entry["lectures"]}
    minimum = tables.manifest["rules"]["minimum_words_for_a_rate"]
    order = {language: k for k, language in enumerate(NAMES)}
    rows = []
    for row in sorted(tables.lectures, key=lambda r: (r["title"], order.get(r["language"], 99))):
        if language and row["language"] != language:
            continue
        estimate = pull.get((row["lecture"], row["language"]))
        if row["stops_done"] == 0:
            rate = "No answers yet"
        elif row["language"] in NO_RATE:
            rate = "no rate: " + NO_RATE[row["language"]]
        elif row["lecturer_el_error_rate"] is None:
            rate = f"no rate: {row['lecturer_el_words']} words, a rate needs {minimum}"
        else:
            rate = percent(row["lecturer_el_error_rate"])
        rows.append({
            "lecture": row["title"], "language": name(row["language"]),
            "minutes": row["minutes"],
            "stops": f"{row['stops_done']} of {row['stops_total']}",
            "complete": "yes" if row["complete"] else "no",
            "answered": estimate["answered"] if estimate else "",
            "words_heard": row["words_heard"], "words_total": row["words_total"],
            "share_heard": percent(row["share_heard"], 1),
            "lecturer_words": row["lecturer_el_words"], "errors": row["lecturer_el_errors"],
            "rate": rate,
            "awaiting_review": _lecture_awaiting(row, "{errors} in {pairs}"),
            "rate_without_it": (percent(estimate["rate_without_it"])
                                if estimate and estimate["rate_without_it"] is not None else ""),
            "not_lecturer_stops": row["not_lecturer_stops"],
            "timing_in_doubt_stops": row["timing_in_doubt_stops"],
            "owner_trial_stops": row["stops_done_owner_trial"],
            "trial": "TRIAL" if row["trial"] else "",
        })
    return rows


# ---- Stops -----------------------------------------------------------------------------------

def stop_rows(tables: Tables, language: str | None = None, lecture: str | None = None,
              counts_in: str | None = None, answer: str | None = None,
              with_errors: bool = False) -> list[dict]:
    """The stop table as the Stops page lists it. `counts_in` "nothing" picks unsettled stops;
    `answer` "none" picks unanswered ones; `with_errors` keeps stops where ElevenLabs erred."""
    rows = []
    for row in tables.stops:
        if language and row["counted_as"] != language:
            continue
        if lecture and row["lecture"] != lecture:
            continue
        if counts_in and (row["counts_in"] or "nothing") != counts_in:
            continue
        if answer and (row["answer"] or "none") != answer:
            continue
        if with_errors and not row["el_errors"]:
            continue
        rows.append({
            "id": key(row), "lecture": tables.short.get(row["lecture"], row["lecture"]),
            "stop": row["stop"], "tape": clock(row["start"]), "seconds": row["start"],
            "language": row["counted_as"], "labelled": row["language"], "kind": row["kind"],
            "state": row["state"], "answer": row["answer"] or "", "by_role": row["by_role"] or "",
            "answer_from": ("owner's trial" if row["trial_answer"]
                            else "team" if row["trial_answer"] is False else ""),
            "counts_in": COUNTS_IN[row["counts_in"]],
            "errors": row["el_errors"], "words": row["words_settled"],
            "strict_wrong": row["el_wrong"], "strict_missing": row["el_missing"],
            "strict_extra": row["el_extra"], "difference": row["difference"] or "",
            "timing_in_doubt": "yes" if row["timing_in_doubt"] else "",
            "confidence_min": row["confidence_min"],
            "said": row["settled"] if row["settled"] is not None else "",
            "elevenlabs": row["elevenlabs"] or "",
        })
    return rows


def clip(tables: Tables, lecture: str, stop: str, clips: Path = CLIPS) -> Path:
    """The stop's clip, once its window is checked against the stop's; Refused otherwise."""
    row = tables.by_key.get(f"{lecture}/{stop}")
    if row is None:
        raise Refused(f"no stop {stop} in {lecture} in these tables")
    listing = clips / lecture / "clips.json"
    if not listing.is_file():
        raise Refused(f"{lecture} has no clips.json: its clips are not cut, or not finished")
    entries = {entry["stop"]: entry
               for entry in json.loads(listing.read_text(encoding="utf-8"))["clips"]}
    entry = entries.get(stop)
    if entry is None:
        raise Refused(f"clips.json for {lecture} has no clip for stop {stop}")
    if abs(entry["start"] - row["clip_start"]) > 0.001 or abs(entry["end"] - row["clip_end"]) > 0.001:
        raise Refused(f"the clip of {lecture} stop {stop} runs {entry['start']} to {entry['end']} s, "
                      f"and the stop's window is {row['clip_start']} to {row['clip_end']} s")
    path = clips / lecture / entry["file"]
    if not path.is_file():
        raise Refused(f"{path} is listed in clips.json and is not on disk")
    return path


def lecture_audio(tables: Tables, lecture: str, packages: Path = PACKAGES,
                  listening: Path = LISTENING) -> dict:
    """The whole lecture's audio for the Lecture page: the reviewers' listening copy, once its
    SHA-256 is the one the package names; Refused otherwise, with the reason.

    Never the original. The archive's MP3s are variable bit rate, and browsers seek in them
    seconds short while reporting the time asked for: measured in Edge on a 61-minute lecture,
    4.4 to 8.6 s (the read-along page, 12 October 2026). Every highlight after a jump would then
    run ahead of the voice. The listening copies are constant bit rate, and landed within
    0.04 s. Returns the `path`, its `seconds` as the package states them, and a `help` that says
    which file plays and why."""
    if lecture not in tables.titles:
        raise Refused(f"no lecture {lecture} in these tables")
    named = package(tables, lecture, packages)["audio"]
    copy = named.get("listening_copy")
    if copy is None:
        why = named.get("listening_copy_missing") or "no reason given"
        raise Refused(f"the package names no listening copy ({why}), and the original is not "
                      "played instead: it is variable bit rate, which browsers seek seconds off")
    path = listening / f"{lecture}.mp3"
    if not path.is_file():
        raise Refused(f"no file at {path}: the listening copy the package names "
                      f"({copy['object']}) is not on this machine")
    stat = path.stat()
    cache = ("audio", lecture, path, stat.st_size, stat.st_mtime_ns)
    if cache not in tables.transcripts:
        tables.transcripts[cache] = sha256(path)
    if tables.transcripts[cache] != copy["sha256"]:
        raise Refused(f"{path} is not the listening copy the package names: its SHA-256 is not "
                      "the package's")
    return {"path": path, "seconds": copy["seconds"],
            "help": ("The reviewers' listening copy, the file every clip was cut from, checked "
                     "against the SHA-256 its package names. It is constant bit rate, so a jump "
                     "lands where the player says; in the archive's original files browsers "
                     "land seconds short. Words light up at the times the text carries: a "
                     "settled stop's words have no times of their own and light together over "
                     "the stop's, never-asked words at the transcript's.")}


# ---- a stop's context: the package transcript around it ----------------------------------------

def package(tables: Tables, lecture: str, packages: Path = PACKAGES) -> dict:
    """The review package these tables were made from for one lecture, or Refused.

    The manifest records every package's SHA-256, so a package changed or replaced since is
    refused rather than shown beside tables it did not make.
    """
    versions = {row["package_version"] for row in tables.stops if row["lecture"] == lecture}
    if len(versions) != 1:
        raise Refused(f"the tables give {lecture} the package versions {sorted(versions)}, "
                      "not one")
    name = f"{lecture}/v{versions.pop()}.json"
    recorded = tables.manifest.get("inputs", {}).get("packages", {}).get(name)
    if recorded is None:
        raise Refused(f"the tables do not record the package {name} they were made from")
    path = packages / name
    if not path.is_file():
        raise Refused(f"the package {path} is not on disk")
    if sha256(path) != recorded:
        raise Refused(f"{name} is not the package the tables were made from: its SHA-256 is "
                      "not the one the manifest records")
    return json.loads(path.read_text(encoding="utf-8"))


def _place(texts: list[str], gap_times: list[float | None], start: float,
           before: list[str], after: list[str]) -> tuple[int | None, str]:
    """Where a stop with no transcript word sits: the gap where most of its published version's
    neighbouring words line up, read outward from the gap, within PLACE_WITHIN seconds of it.
    Returns the gap (word i sits after it) or None, with the reason."""
    def lined_up(gap: int) -> int:
        back = 0
        while (back < len(before) and gap - 1 - back >= 0
               and texts[gap - 1 - back] == before[-1 - back]):
            back += 1
        ahead = 0
        while (ahead < len(after) and gap + ahead < len(texts)
               and texts[gap + ahead] == after[ahead]):
            ahead += 1
        return back + ahead

    near = [gap for gap, at in enumerate(gap_times)
            if at is not None and abs(at - start) <= PLACE_WITHIN]
    scores = {gap: lined_up(gap) for gap in near}
    best = max(scores.values(), default=0)
    places = [gap for gap, score in scores.items() if score == best]
    if best < PLACE_MIN:
        return None, (f"only {best} of its {len(before) + len(after)} published neighbouring "
                      f"words line{'s' if best == 1 else ''} up anywhere within "
                      f"{PLACE_WITHIN:.0f} s of it")
    if len(places) > 1:
        return None, (f"its published neighbouring words line up equally well ({best} words) at "
                      f"{len(places)} places")
    return places[0], (f"{best} of its {len(before) + len(after)} published neighbouring words "
                       "line up")


def transcript_items(tables: Tables, lecture: str, packages: Path = PACKAGES) -> dict:
    """One lecture's transcript in order, with a marker where each stop that holds no transcript
    word sits, and the stops that could not be placed, each with the reason. Worked out once.

    Every stop holds transcript words except a word disagreement whose published version is
    empty: only ElevenLabs wrote words there. Its published version's own neighbouring words say
    where in the published text it falls (`_place`).
    """
    cached = tables.transcripts.get((lecture, packages))
    if cached is not None:
        return cached
    found = package(tables, lecture, packages)
    words = found["transcript"]["words"]
    texts = [word["text"] for word in words]
    held = {word["stop"] for word in words if word["stop"]}
    # A gap's time: the start of the next timed word, else the last one's.
    gap_times: list[float | None] = []
    following = None
    for word in reversed(words):
        gap_times.append(following)
        following = word["start"] if word["start"] is not None else following
    gap_times.append(following)
    gap_times.reverse()
    last = None
    for gap, word in enumerate([None] + words):
        if word is not None and word["start"] is not None:
            last = word["start"]
        if gap_times[gap] is None:
            gap_times[gap] = last

    markers: dict[int, list[dict]] = defaultdict(list)
    unplaced: dict[str, dict] = {}
    for stop in found["stops"]:
        if stop["id"] in held:
            continue
        serial = stop["id"].rsplit("#", 1)[1]
        row = tables.by_key.get(f"{lecture}/{serial}")
        start = row["start"] if row else None
        published = next((v for v in stop["versions"] if v["source"] == "published"), None)
        if published is None or start is None:
            reason = ("it has no published version to place it by" if published is None
                      else "it is not in these tables")
            unplaced[serial] = {"start": start, "reason": reason}
            continue
        gap, reason = _place(texts, gap_times, start, published["before"], published["after"])
        if gap is None:
            unplaced[serial] = {"start": start, "reason": reason}
        else:
            markers[gap].append({"stop": serial, "start": start})

    items: list[dict] = []
    for gap in range(len(words) + 1):
        for marker in sorted(markers[gap], key=lambda m: (m["start"], m["stop"])):
            items.append({"text": "", "stop": marker["stop"], "marker": True,
                          "source": "elevenlabs", "start": marker["start"], "end": None,
                          "at": None})
        if gap < len(words):
            word = words[gap]
            items.append({"text": word["text"],
                          "stop": word["stop"].rsplit("#", 1)[1] if word["stop"] else None,
                          "marker": False, "source": word["source"], "start": word["start"],
                          "end": word["end"], "at": gap})
    result = {"items": items, "unplaced": unplaced, "package": found}
    tables.transcripts[(lecture, packages)] = result
    return result


def _settled_as(row: dict) -> str:
    """How a neighbouring stop was answered, in words."""
    if row["settled"] is None:
        return f"nothing is settled yet ({row['state']})"
    if row["counts_in"] == "not-lecturer":
        return "answered not the lecturer"
    if row["settled"] == "":
        return f"{row['answer']}: no words were said"
    return f"{row['answer']}: what was said is \"{row['settled']}\""


def _named(serials: list[str]) -> str:
    names = [f"#{serial}" for serial in serials]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def stop_context(tables: Tables, stop_key: str, packages: Path = PACKAGES) -> dict:
    """A stop among the package transcript's words around it, each run of words named by the
    stop it belongs to, and a sentence saying what this stop settles and what its neighbours do.

    Never the stop's own `before` and `after`: in the packages in use, 2,912 of 5,110 English
    agreement stops have none on at least one side (plan 2j, decision 5).
    """
    row = tables.by_key.get(stop_key)
    if row is None:
        raise Refused(f"no stop {stop_key} in these tables")
    lecture, serial = row["lecture"], row["stop"]
    try:
        found = transcript_items(tables, lecture, packages)
    except Refused as refusal:
        return {"runs": [], "sentence": "", "refusal": f"No context: {refusal}."}
    if serial in found["unplaced"]:
        return {"runs": [], "sentence": "",
                "refusal": "Its place in the transcript is not known: "
                           f"{found['unplaced'][serial]['reason']}. Only ElevenLabs wrote words "
                           "here, so the transcript holds none of them."}
    items = found["items"]
    mine = [i for i, item in enumerate(items) if item["stop"] == serial]
    if not mine:
        return {"runs": [], "sentence": "",
                "refusal": f"No context: the package has no stop {serial}."}
    low, taken = mine[0], 0
    while low > 0 and taken < CONTEXT_WORDS:
        low -= 1
        taken += not items[low]["marker"]
    high, taken = mine[-1], 0
    while high < len(items) - 1 and taken < CONTEXT_WORDS:
        high += 1
        taken += not items[high]["marker"]

    runs: list[dict] = []
    for item in items[low:high + 1]:
        owner = (item["stop"], item["marker"], item["source"])
        if runs and runs[-1]["owner"] == owner and not item["marker"]:
            runs[-1]["words"].append(item)
            continue
        runs.append({"owner": owner, "words": [item]})

    shown = []
    for run in runs:
        stop, marker, source = run["owner"]
        words = run["words"]
        other = tables.by_key.get(f"{lecture}/{stop}") if stop else None
        if stop == serial:
            help = ("This stop. The transcript has no word for it: only ElevenLabs wrote words "
                    f"here (\"{row['elevenlabs'] or ''}\"), so it is placed by the published "
                    "text's own words either side." if marker else
                    "This stop's own words, as the transcript has them. What was said here, as "
                    "settled, is the first line below.")
        elif stop is None:
            help = "Never asked: no stop asks about these words, so nobody checked them."
            if any(word["start"] is None for word in words):
                help += " They have no time, so they are counted nowhere."
        elif other is None:
            help = f"#{stop}, which is not in these tables."
        else:
            help = (f"#{stop}, {other['kind']}: " + (
                f"only ElevenLabs wrote words here (\"{other['elevenlabs'] or ''}\"), so the "
                "transcript has none. " if marker else "") + f"{_settled_as(other)}. "
                    "Click to open it.")
        if source == "elevenlabs" and not marker:
            help += (" These are ElevenLabs's words: the published transcript is not trusted "
                     "here.")
        shown.append({"text": " ".join(word["text"] for word in words), "stop": stop,
                      "key": f"{lecture}/{stop}" if other is not None and stop != serial else None,
                      "this": stop == serial, "marker": marker,
                      "elevenlabs": source == "elevenlabs" and not marker, "help": help})

    this_at = [i for i, run in enumerate(shown) if run["this"]]
    before = list(dict.fromkeys(run["stop"] for run in shown[:this_at[0]] if run["stop"]))
    after = list(dict.fromkeys(run["stop"] for run in shown[this_at[0] + 1:]
                               if run["stop"] and not run["this"]))
    sentence = [f"This stop {'settles' if row['settled'] is not None else 'asks about'} the "
                "words in bold only."]
    if any(run["marker"] for run in shown if run["this"]):
        sentence.append("The published transcript has no words for it: only ElevenLabs wrote "
                        "words here.")
    if before and after:
        sentence.append(f"The words before them belong to {_named(before)}, the words after "
                        f"them to {_named(after)}.")
    elif before or after:
        sentence.append(f"The words {'before' if before else 'after'} them belong to "
                        f"{_named(before or after)}.")
    never = sum(len(run["text"].split()) for run in shown if run["stop"] is None)
    if never:
        sentence.append(f"{never} word{'s' if never != 1 else ''} here "
                        f"{'were' if never != 1 else 'was'} never asked.")
    times = [item["start"] for item in items[low:high + 1] if item["start"] is not None]
    lost = sorted(stop for stop, entry in found["unplaced"].items()
                  if times and entry["start"] is not None and min(times) <= entry["start"]
                  <= max(times))
    if lost:
        sentence.append(f"{_named(lost)} lie{'s' if len(lost) == 1 else ''} near here and could "
                        "not be placed in the transcript.")
    return {"runs": shown, "sentence": " ".join(sentence), "refusal": None}


def stop_detail(tables: Tables, stop_key: str, packages: Path = PACKAGES) -> dict:
    """One stop: where it sits in the transcript, what it asked, how it was answered, and the
    three texts with differences marked."""
    row = tables.by_key.get(stop_key)
    if row is None:
        raise Refused(f"no stop {stop_key} in these tables")
    said = row["settled"]
    lines = []
    if said is None:
        note = (f"Nothing is settled at this stop (state: {row['state']}), so nothing is marked "
                "and it counts toward no figure.")
    elif row["counts_in"] == "not-lecturer":
        note = ("Answered \"not the lecturer\": these are another person's words, noise or "
                "singing. ElevenLabs is neither charged nor credited here.")
    elif said == "":
        note = ("The reviewer settled no words here: the lecturer said none of what is written, "
                "so every ElevenLabs word is extra.")
    else:
        note = None
    if said:
        lines.append({"source": "What was said (settled)",
                      "spans": [{"text": w, "mark": "said", "detail": ""} for w in said.split()],
                      "counted": "written"})
    for source, label in (("elevenlabs", "ElevenLabs"), ("published", "Published")):
        text = row[source]
        if text is None:
            lines.append({"source": label, "spans": [], "counted": "absent",
                          "empty": f"No {label} words at this stop."})
        elif said is None or row["counts_in"] == "not-lecturer":
            lines.append({"source": label, "counted": "written",
                          "spans": [{"text": w, "mark": "plain", "detail": ""}
                                    for w in text.split()]})
        else:
            lines.append({"source": label, **marked(said, text)})
    answer, role, counts = row["answer"] or "unanswered", row["by_role"] or "nobody", \
        COUNTS_IN[row["counts_in"]]
    trial = ("owner's trial" if row["trial_answer"] else
             "team" if row["trial_answer"] is False else "")
    # Each fact: its label, its value, and what the value means where it is a code.
    facts = [
        ("Lecture", tables.titles.get(row["lecture"], row["lecture"]), None),
        ("Stop", f"{row['stop']} (package version {row['package_version']})", None),
        ("Words at", f"{clock(row['start'], True)} to {clock(row['end'], True)}", None),
        ("Clip plays", f"{clock(row['clip_start'], True)} to {clock(row['clip_end'], True)}",
         None),
        ("Kind", row["kind"], CODE_HELP[row["kind"]]),
        ("Language", f"counts as {row['counted_as']}; labelled {row['language']}"
                     + (f"; heard as {heard_as(row['heard_language'])}"
                        if row["heard_language"] else ""),
         None),
        ("State", row["state"], CODE_HELP[row["state"]]),
        ("Answer", answer, CODE_HELP[answer]),
        ("Answered by", role + (" (the owner's trial)" if row["trial_answer"] else ""),
         CODE_HELP[role] + (" " + CODE_HELP["owner's trial"] if row["trial_answer"] else "")),
        ("Time on the stop", f"{row['active_seconds']} s" if row["active_seconds"] is not None
                             else "", None),
        ("Heard", HEARD[row["listening"]].format(row["heard_in_clip_of"]), None),
        ("Counts in", counts, CODE_HELP[counts]),
        ("ElevenLabs errors (charged)",
         "" if row["el_errors"] is None else f"{row['el_errors']} in {row['words_settled']} words"
         + (f"; strict {row['el_errors_strict']}, {row['el_errors_forgiven']} forgiven; the "
            f"import's count is {row['el_errors_import']}"
            if row.get("el_errors_awaiting") is not None else ""),
         None),
        ("Forgiven", pieces(row.get("forgiven"), "kind"), None),
        ("Charged, by label", pieces(row.get("charged"), "label"), None),
        ("Awaiting review", "" if row.get("el_errors_awaiting") is None else
         "none" if not row["el_errors_awaiting"] else
         f"{row['el_errors_awaiting']} error{'' if row['el_errors_awaiting'] == 1 else 's'} in "
         + _pairs_text(len({(piece["settled"], piece["elevenlabs"]) for piece in row["charged"]
                            if piece["awaiting"]})), None),
        ("Strict, nothing forgiven", "" if row["el_wrong"] is None else
         f"{row['el_wrong']} wrong, {row['el_missing']} missing, {row['el_extra']} extra", None),
        ("Published errors (the import's count)",
         "" if row["pub_errors"] is None else str(row["pub_errors"]), None),
        ("Timing in doubt", "yes: its answer stays out of the figure" if row["timing_in_doubt"]
                            else "no", None),
    ]
    if row["el_letter_errors"] is not None:
        facts.append(("Folded letters wrong", f"{row['el_letter_errors']} of "
                      f"{row['letters_settled']} (diacritics folded away, spaces removed)", None))
    return {"key": stop_key, "lecture": row["lecture"], "stop": row["stop"], "note": note,
            "context": {**stop_context(tables, stop_key, packages),
                        "help": FIELD_HELP["In the transcript"]},
            "where": where(tables, stop_key), "title": tables.titles.get(row["lecture"], ""),
            "tape": f"{clock(row['start'], True)} to {clock(row['end'], True)}",
            "chips": [{"text": text, "help": help}
                      for text, help in ((name(row["counted_as"]), FIELD_HELP["Language chip"]),
                                         (counts, CODE_HELP[counts]), (answer, CODE_HELP[answer]),
                                         (trial, CODE_HELP.get(trial, ""))) if text],
            "lines": [{**line, "help": FIELD_HELP[line["source"]]} for line in lines],
            "facts": [{"label": label, "value": value, "help": FIELD_HELP[label],
                       "value_help": value_help}
                      for label, value, value_help in facts if value != ""]}


# ---- the lecture as running text (plan 2j, Step 3) ---------------------------------------------
# What was said, each word taken from the stop that settled it, laid along the package transcript.
# The page counts nothing itself: every mark comes from the alignment the tables count with, so a
# stop's marks add up to its strict split. The rules are Mukul's of 8 December 2026 (decisions 3
# and 4), on the cases the evidence page read (`research/docs/evaluation/lecture-view-evidence-
# 2026-12-08.md`, section 1):
#
# 1. A word a typed fix reaches into a neighbouring stop is shown once, in the stop that owns it,
#    as the tables' `reached` rows say (`scripts.reaching_words`). A word it keeps that no stop
#    asks about is shown in it, and not again in grey.
# 2. The same word at a span edge, ElevenLabs's copy in a single-version stop just outside a
#    trustworthy span and the published copy in a stop just inside it, both answers keeping it:
#    shown once, as settled by two stops. It keeps the single-version stop's place, because that
#    stop holds ElevenLabs's own words in the order they were said (Bg. 3.37 #0510 against #0507).
#    If the inside stop settled a different word there, both readings are shown and flagged.
# 3. Each text's copy of a word in a different stop, both answers keeping it, and a word-order
#    difference split over two stops, both keeping the word: both readings shown and flagged, for
#    a person. The evidence page read 7 of 28 such English pairs as not one word said twice.

# Two stops whose times lie within PAIR_GAP seconds may hold one spoken word twice, and two copies
# of a word within PAIR_SECONDS of each other are taken for one moment. The evidence page's
# searches used these (e1d, e1e), and every case they found was read.
PAIR_GAP = 0.5
PAIR_SECONDS = 1.0
SYSTEMS = {"elevenlabs": "ElevenLabs", "published": "The published transcript"}
# A never-asked word's hover names at most this many of ElevenLabs's words around it.
GAP_WORDS = 12


def _said_words(said: str) -> list[tuple[str, list[str]]]:
    """Each said word with its tokens; each token alone where they do not map (`written_words`)."""
    pairs = written_words(said)
    return pairs if pairs is not None else [(token, [token]) for token in tokens(said)]


def said_marked(said: str, version: str | None) -> list[dict]:
    """What was said, word by word, each marked by how `version` wrote it, and the words `version`
    wrote where nothing was said, each in its place.

    The mirror of `marked`, from the side of what was said, by the same alignment. Marks:
    `correct`, `wrong` (`written` says what was written instead), `missing` (said, not written),
    `uncounted` (a word the text rules drop) and `extra`. `errors` is an entry's wrong, missing and
    extra tokens, so a stop's entries add up to its strict split. `said_index` is the word's place
    among the said words. With no version (the text has no words at this stop), nothing is marked.
    """
    words = _said_words(said)
    if version is None:
        return [{"text": word, "said_index": n, "mark": None, "written": None,
                 "errors": [0, 0, 0]} for n, (word, _) in enumerate(words)]
    written = tokens(version)
    version_words = written_words(version) or [(token, [token]) for token in written]
    owner = [k for k, (_, listed) in enumerate(version_words) for _ in listed]
    fate: list[str] = []
    to: list[int | None] = []
    extra_after: dict[int, list[int]] = defaultdict(list)
    last = -1
    for kind, i, j in align(tokens(said), written):
        if kind == "extra":
            extra_after[last].append(j)
        else:
            fate.append(kind)
            to.append(j)
            last = i

    def extras(after: int) -> list[dict]:
        out, last_word = [], None
        for j in extra_after.get(after, []):
            if owner[j] == last_word:
                out[-1]["errors"][2] += 1
                continue
            last_word = owner[j]
            word = version_words[owner[j]][0]
            out.append({"text": word, "said_index": None, "mark": "extra", "written": word,
                        "errors": [0, 0, 1]})
        return out

    entries = extras(-1)
    at = 0
    for n, (word, listed) in enumerate(words):
        if not listed:
            entries.append({"text": word, "said_index": n, "mark": "uncounted", "written": None,
                            "errors": [0, 0, 0]})
            continue
        kinds = fate[at:at + len(listed)]
        hit = [j for j in to[at:at + len(listed)] if j is not None]
        entries.append({"text": word, "said_index": n,
                        "mark": kinds[0] if len(set(kinds)) == 1 else "wrong",
                        "written": " ".join(dict.fromkeys(version_words[owner[j]][0]
                                                          for j in hit)) or None,
                        "errors": [kinds.count("wrong"), kinds.count("missing"), 0]})
        for t in range(at, at + len(listed)):
            entries += extras(t)
        at += len(listed)
    return entries


def _fates(said: str, words: list[dict]) -> dict[int, tuple[str, int | None]]:
    """Each of a version's words, by its index, against what was said: `correct`, `wrong` or
    `extra` (written where nothing was said), with the said word it lines up with. Empty when the
    version's words do not map onto their tokens."""
    pairs = written_words(" ".join(word["text"] for word in words))
    if pairs is None or len(pairs) != len(words):
        return {}
    said_owner = [n for n, (_, listed) in enumerate(_said_words(said)) for _ in listed]
    owner = [k for k, (_, listed) in enumerate(pairs) for _ in listed]
    steps: dict[int, list[tuple[str, int | None]]] = defaultdict(list)
    for kind, i, j in align(tokens(said), [t for _, listed in pairs for t in listed]):
        if j is not None:
            steps[owner[j]].append((kind, None if i is None else said_owner[i]))
    out = {}
    for k, found in steps.items():
        kinds = {kind for kind, _ in found}
        said_at = next((n for _, n in found if n is not None), None)
        out[k] = ("correct" if kinds == {"correct"} else "extra" if kinds == {"extra"}
                  else "wrong", said_at)
    return out


def _version_words(stop: dict, source: str) -> list[dict] | None:
    version = next((v for v in stop["versions"] if v["source"] == source), None)
    return None if version is None else version["words"]


def _copies(row: dict, stop: dict) -> list[tuple[str, str, float]]:
    """Each settled word with the text whose copy of it the stop holds and that copy's time:
    ElevenLabs's words first, then the published ones, as the evidence page's e1e matched them."""
    words = row["settled"].split()
    folded = [fold_word(word) for word in words]
    found: dict[int, tuple[str, float]] = {}
    for source in ("elevenlabs", "published"):
        left = [n for n in range(len(words)) if folded[n] and n not in found]
        theirs = [w for w in _version_words(stop, source) or [] if fold_word(w["text"])]
        matcher = SequenceMatcher(None, [folded[n] for n in left],
                                  [fold_word(w["text"]) for w in theirs], autojunk=False)
        for block in matcher.get_matching_blocks():
            for k in range(block.size):
                if theirs[block.b + k]["start"] is not None:
                    found[left[block.a + k]] = (source, theirs[block.b + k]["start"])
    return [(folded[n], source, start) for n, (source, start) in sorted(found.items())]


def _one_sided(row: dict, stop: dict) -> tuple[str, Counter] | None:
    """A word disagreement where only one text wrote words: that text, and its tokens."""
    if row["kind"] != "word-disagreement":
        return None
    sides = {source: _version_words(stop, source) for source in ("elevenlabs", "published")}
    if any(words is None for words in sides.values()):
        return None
    wrote = [source for source, words in sides.items() if words]
    if len(wrote) != 1:
        return None
    return wrote[0], Counter(tokens(" ".join(w["text"] for w in sides[wrote[0]])))


def _quoted(words: list[str]) -> str:
    return '"' + " ".join(words) + '"'


def _pairs(rows: dict[str, dict], stops: dict[str, dict]) -> tuple[list[tuple], list[dict]]:
    """Span-edge words both answers keep (to show once), and the pairs of stops a person must look
    at (rules 2 and 3 above). Stops are paired when their times lie within PAIR_GAP seconds."""
    ordered = sorted((row for row in rows.values() if row["stop"] in stops),
                     key=lambda row: (row["start"], row["end"], row["stop"]))
    copies: dict[str, list] = {}

    def copies_of(row: dict) -> list:
        if row["stop"] not in copies:
            copies[row["stop"]] = _copies(row, stops[row["stop"]])
        return copies[row["stop"]]

    merges, flags = [], []
    for i, a in enumerate(ordered):
        for b in ordered[i + 1:]:
            if b["start"] >= a["end"] + PAIR_GAP:
                break
            if a["settled"] is None or b["settled"] is None:
                continue
            single = [row["kind"] == "single-version" for row in (a, b)]
            if sum(single) == 1:
                outside, inside = (a, b) if single[0] else (b, a)
                merges += [(outside["stop"], at_out, inside["stop"], at_in, word)
                           for at_out, at_in, word in _span_edge(outside, inside, stops)]
                continue
            if sum(single) == 2 or not a["settled"] or not b["settled"]:
                continue
            sides = [_one_sided(row, stops[row["stop"]]) for row in (a, b)]
            if sides[0] and sides[1] and sides[0][0] != sides[1][0]:
                shared = sides[0][1] & sides[1][1]
                kept = [Counter(tokens(row["settled"])) & shared for row in (a, b)]
                if kept[0] and kept[1]:
                    words = sorted((kept[0] & kept[1]).elements()) or sorted(shared.elements())
                    flags.append({"route": "word-order", "stops": [a["stop"], b["stop"]],
                                  "words": words, "help": (
                        f"A word-order difference split over two stops: only one text wrote "
                        f"words at each, and both answers keep {_quoted(words)}. Both readings "
                        "are shown, for a person to look at.")})
                    continue
            used, shared_words = set(), []
            for word_a, source_a, start_a in copies_of(a):
                for k, (word_b, source_b, start_b) in enumerate(copies_of(b)):
                    if (k not in used and word_b == word_a and source_b != source_a
                            and abs(start_a - start_b) <= PAIR_SECONDS):
                        used.add(k)
                        shared_words.append(word_a)
                        break
            if shared_words:
                flags.append({"route": "copy", "stops": [a["stop"], b["stop"]],
                              "words": shared_words, "help": (
                    f"Each text's copy of {_quoted(shared_words)} is in a different stop, and "
                    "both answers keep it: one word said once and settled twice, or two "
                    "moments. Both readings are shown, for a person to look at.")})
    for n, flag in enumerate(flags):
        flag["id"] = n
    return merges, flags


def _span_edge(outside: dict, inside: dict, stops: dict[str, dict]) -> list[tuple]:
    """Words ElevenLabs wrote in the single-version stop `outside` that the published text wrote
    in `inside` within PAIR_SECONDS, and that both answers keep: each as the said word's place in
    `outside` and in `inside`, and the word.

    Only both keeping it counts. Where one answer keeps the word and the other has another word
    there, the cheapest alignment cannot tell a word replaced from a word dropped beside a word
    added, and the six such pairs on the export of 7 December all read as one reading (plan 2m).
    """
    el_words = _version_words(stops[outside["stop"]], "elevenlabs") or []
    pub_words = _version_words(stops[inside["stop"]], "published") or []
    fates_out = _fates(outside["settled"], el_words)
    fates_in = _fates(inside["settled"], pub_words)
    found, used = [], set()
    for p, el in enumerate(el_words):
        for q, pub in enumerate(pub_words):
            if (q not in used and fold_word(el["text"])
                    and fold_word(el["text"]) == fold_word(pub["text"])
                    and el["start"] is not None and pub["start"] is not None
                    and abs(el["start"] - pub["start"]) <= PAIR_SECONDS):
                used.add(q)
                fate_out, fate_in = fates_out.get(p), fates_in.get(q)
                if fate_out and fate_in and fate_out[0] == fate_in[0] == "correct":
                    found.append((fate_out[1], fate_in[1], el["text"]))
                break
    return found


def _elevenlabs_beside(found: dict, repo: Path) -> tuple[dict[int, str], dict[int, str], str | None]:
    """ElevenLabs's word for each published word no stop asks about, by transcript index, with
    the words ElevenLabs wrote between the stops either side of it; or the reason none is shown.

    Only the hosted ElevenLabs file the package names holds these words, and it is read only once
    its SHA-256 is the one the package records. Its words are the package's ElevenLabs words
    (`review_package.lecture_words`), so each stop's words are found in it exactly. A never-asked
    run lies between two stops; ElevenLabs's words between those stops' words, held by no stop,
    are lined up with the run on the scorer's folded form. The package's builder left these words
    unasked because the two texts agree on them after folding.
    """
    package_found = found["package"]
    entry = next((i for i in package_found.get("producer", {}).get("inputs", [])
                  if i.get("role") == "elevenlabs"), None)
    if entry is None:
        return {}, {}, "the package does not name the ElevenLabs file it was made from"
    path = repo / entry["path"]
    if not path.is_file():
        return {}, {}, f"{entry['path']} is not on disk"
    if sha256(path) != entry["sha256"]:
        return {}, {}, (f"{entry['path']} is not the one the package was made from: its SHA-256 "
                        "is not the one the package records")
    hosted = json.loads(path.read_text(encoding="utf-8"))
    ordered = sorted((w for w in hosted["words"] if w.get("s") is not None), key=lambda w: w["s"])
    keys = [(w["w"], round(w["s"], 3), round(w["e"], 3)) for w in ordered]
    where: dict[tuple, list[int]] = defaultdict(list)
    for p, k in enumerate(keys):
        where[k].append(p)
    held: set[int] = set()
    stop_at: dict[str, list[int]] = defaultdict(list)
    for stop in package_found["stops"]:
        for word in _version_words(stop, "elevenlabs") or []:
            for p in where.get((word["text"], word["start"], word["end"]), []):
                held.add(p)
                stop_at[stop["id"].rsplit("#", 1)[1]].append(p)
    items = found["items"]

    def anchors(item: dict) -> list[int]:
        if item["stop"] is not None:
            return stop_at.get(item["stop"], [])
        if item["source"] == "elevenlabs":
            return where.get((item["text"], item["start"], item["end"]), [])
        return []

    def unasked(item: dict) -> bool:
        return item["stop"] is None and item["source"] == "published"

    beside: dict[int, str] = {}
    gaps: dict[int, str] = {}
    n = 0
    while n < len(items):
        if not unasked(items[n]):
            n += 1
            continue
        m = n
        while m < len(items) and unasked(items[m]):
            m += 1
        left = next((max(a) for a in (anchors(items[k]) for k in range(n - 1, -1, -1)) if a), -1)
        right = next((min(a) for a in (anchors(items[k]) for k in range(m, len(items))) if a),
                     len(keys))
        gap = [p for p in range(left + 1, right) if p not in held]
        # Token by token, as the scorer counts: "is" is the second token of "There's".
        mine = [(item["at"], token) for item in items[n:m] for token in tokens(item["text"])]
        theirs = [(p, token) for p in gap for token in tokens(keys[p][0])]
        matcher = SequenceMatcher(None, [token for _, token in mine],
                                  [token for _, token in theirs], autojunk=False)
        lined: dict[int, list[str]] = defaultdict(list)
        for block in matcher.get_matching_blocks():
            for k in range(block.size):
                word = keys[theirs[block.b + k][0]][0]
                if word not in lined[mine[block.a + k][0]]:
                    lined[mine[block.a + k][0]].append(word)
        beside.update({at: " ".join(words) for at, words in lined.items()})
        text = " ".join(keys[p][0] for p in gap[:GAP_WORDS]) + (" …" if len(gap) > GAP_WORDS
                                                                else "")
        for item in items[n:m]:
            gaps[item["at"]] = text
        n = m
    return beside, gaps, None


def _never_asked(item: dict, beside: dict, gaps: dict, reason: str | None) -> dict:
    if item["source"] == "elevenlabs":
        help = ("Never asked: ElevenLabs's word, outside the trustworthy spans, where the "
                "published transcript is not trusted. No stop asks about it, so it is counted "
                "nowhere.")
        word = item["text"]
    elif not tokens(item["text"]):
        word = None
        help = "Never asked, and never counted: a mark the scoring rules drop."
    else:
        word = beside.get(item["at"])
        help = "Never asked: no stop asks about this word, so nobody checked it."
        if reason:
            help += f" ElevenLabs's word cannot be shown: {reason}."
        elif word:
            help += f" ElevenLabs wrote \"{word}\" here."
        elif gaps.get(item["at"]):
            help += (" ElevenLabs wrote no word that lines up with it; between the stops either "
                     f"side it wrote \"{gaps[item['at']]}\".")
        else:
            help += (" ElevenLabs wrote no word of its own between the stops either side: any "
                     "word it wrote here belongs to one of them.")
        if item["start"] is None:
            help += (" It has no time, so it is counted nowhere and cannot be placed on the "
                     "strip.")
    return {"text": item["text"], "state": "never-asked", "stops": [], "marks": [], "mark": None,
            "start": item["start"], "end": item["end"], "flags": [], "said_index": None,
            "elevenlabs": word, "help": help}


def _block(row: dict, system: str, words: list[dict]) -> list[dict]:
    """One stop's words in the running text: what was said, marked against `system`, or, while
    nothing counts, the transcript's words for it (ElevenLabs's, for a stop the transcript holds
    none of)."""
    serial = row["stop"]

    def item(text, state, start, end, entry=None) -> dict:
        marks = ([] if entry is None or entry["mark"] is None else
                 [{"stop": serial, "mark": entry["mark"], "written": entry["written"],
                   "errors": entry["errors"]}])
        return {"text": text, "state": state, "stops": [serial], "marks": marks,
                "mark": None if entry is None else entry["mark"], "start": start, "end": end,
                "flags": [], "said_index": None if entry is None else entry["said_index"],
                "elevenlabs": None}

    if row["settled"] is None or row["counts_in"] == "not-lecturer":
        state = "unsettled" if row["settled"] is None else "outside"
        if words:
            return [item(w["text"], state, w["start"], w["end"]) for w in words]
        return [item(text, state, row["start"], row["end"])
                for text in (row["elevenlabs"] or "").split()]
    state = "said" if row["counts_in"] == "lecturer" else "outside"
    out = [item(entry["text"], "extra" if entry["mark"] == "extra" else state, row["start"],
                row["end"], entry)
           for entry in said_marked(row["settled"], row[system])]
    return out or [item("", "nothing-said", row["start"], row["end"])]


def _item_help(item: dict, system: str) -> str:
    label = SYSTEMS[system]

    def fared(mark: dict) -> str:
        return {"correct": f"{label} wrote it.",
                "wrong": f"{label} wrote \"{mark['written']}\" here.",
                "missing": f"{label} did not write it.",
                "uncounted": "A word the scoring rules drop, such as a filler.",
                "extra": f"{label} wrote this where nothing was said."}[mark["mark"]]

    stops = item["stops"]
    if item["state"] == "never-asked":
        return item["help"]
    if len(stops) > 1:
        text = (f"The same spoken word, settled by two stops at the edge of a trustworthy span: "
                f"ElevenLabs's copy is in #{stops[0]}, just outside it, and the published copy in "
                f"#{stops[1]}, just inside. It is shown once; the tables count it in both. "
                + " ".join(f"#{mark['stop']}: {fared(mark)}" for mark in item["marks"]))
        if len(item["marks"]) < len(stops):
            text += f" {label} has no words at the other stop."
        return text
    serial = stops[0]
    if item["state"] == "unsettled":
        return f"#{serial} is not settled yet: these are the transcript's words, unchecked."
    if item["state"] == "nothing-said":
        return f"#{serial} settled that nothing was said here, and {label} wrote nothing here."
    if item["state"] == "extra":
        return f"#{serial}: {fared(item['marks'][0])}"
    lead = (f"Said, as #{serial} settled it." if item["state"] == "said" else
            f"#{serial} is outside the figure.")
    if item["mark"] is None:
        return (f"{lead} {label} has no words at this stop." if item["state"] == "said"
                else lead)
    return f"{lead} {fared(item['marks'][0])}"


def _stop_info(row: dict, lecture: str, system: str) -> dict:
    serial = row["stop"]
    by = (row["by_role"] or "nobody") + (" (the owner's trial)" if row["trial_answer"] else "")
    errors = row["el_errors"] if system == "elevenlabs" else row["pub_errors"]
    help = (f"#{serial}, {row['kind']}, {clock(row['start'], True)} to "
            f"{clock(row['end'], True)} ({row['end'] - row['start']:.1f} s). "
            + (f"Answer: {row['answer']}, by {by}. " if row["answer"] else
               f"Not answered yet ({row['state']}). ")
            + f"Counts in: {COUNTS_IN[row['counts_in']]}.")
    if errors is not None and row["counts_in"] == "lecturer":
        words = row["words_settled"]
        help += (f" {SYSTEMS[system]}'s errors here, as the figure charges them: {errors} in "
                 f"{words} word{'' if words == 1 else 's'}.")
    return {"stop": serial, "key": f"{lecture}/{serial}", "kind": row["kind"],
            "answer": row["answer"], "by": by, "start": row["start"], "end": row["end"],
            "counts_in": COUNTS_IN[row["counts_in"]], "errors": errors, "help": help,
            "notes": [], "flags": []}


def _reach_notes(rows: dict[str, dict], lecture: str) -> tuple[dict[str, list[str]], set[int]]:
    """Rule 1: what each stop's reached words mean for the text, and the never-asked transcript
    words a stop keeps (shown in it, so not again in grey). The tables' `settled` is already the
    counted text: a word another stop settles is left out of it, a kept word stays."""
    notes: dict[str, list[str]] = defaultdict(list)
    shown_in_a_stop: set[int] = set()
    serial = lambda full: full.rsplit("#", 1)[1]
    for row in sorted(rows.values(), key=lambda row: (row["start"], row["stop"])):
        listed = [Reached.from_row(found, lecture) for found in row.get("reached") or []]
        if not listed:
            continue
        dropped = sorted((r for r in listed if not r.kept), key=lambda r: r.at)
        if dropped:
            typed = (row["settled"] or "").split()
            for r in dropped:
                typed.insert(r.at, r.word)
            groups: dict[tuple, list[str]] = {}
            for r in dropped:
                groups.setdefault(tuple(serial(s) for s in r.settled_by), []).append(r.word)
            parts = [f"{_quoted(words)} belong{'s' if len(words) == 1 else ''} to "
                     f"{_named(list(owners))}" for owners, words in groups.items()]
            notes[row["stop"]].append(
                f"Its answer typed {_quoted(typed)}. " + "; ".join(parts) + ", which settle"
                f"{'s' if sum(len(o) for o in groups) == 1 else ''} them too, so they are shown "
                "and counted there only.")
            for owners, words in groups.items():
                for owner in owners:
                    notes[owner].append(f"#{row['stop']}'s typed fix also holds {_quoted(words)}: "
                                        "shown and counted here only.")
        for r in (r for r in listed if r.kept):
            wrote = [name for name, found in (("ElevenLabs", r.elevenlabs),
                                               ("the published text", r.published)) if found]
            notes[row["stop"]].append(
                f"Its answer also holds {_quoted([r.word])}, just {r.side} its own words, which "
                + (" and ".join(wrote) + " wrote there" if wrote else "neither text wrote")
                + " and no other stop settles: shown and counted here.")
            for found in (r.published, r.elevenlabs):
                if found is not None and found.transcript is not None and not found.stops:
                    shown_in_a_stop.add(found.transcript)
    return notes, shown_in_a_stop


def lecture_text(tables: Tables, lecture: str, marks: str = "elevenlabs",
                 start: float | None = None, end: float | None = None,
                 packages: Path = PACKAGES, repo: Path = REPO) -> dict:
    """The lecture as running text: what was said, each word from the stop that settled it, with
    one system's errors marked (`marks`), never-asked words, and the stops a person must look at.

    `start` and `end` (seconds) choose the stretch: a stop is shown when its time overlaps it, a
    never-asked word when its time falls in it, and a word with no time with the word before it.
    Each item: `text`; `state` (said, outside the figure, unsettled, never-asked, extra, or
    nothing-said); `stops`, the stops that settle it (two for a span-edge word shown once); each
    stop's `marks` against `marks`'s text, with its tokens' `errors`; `mark` (`two-stops` for a
    word two stops settle); `flags`, the ids of the `flags` it belongs to; times; `help`.
    """
    if marks not in SYSTEMS:
        raise ValueError(f"marks are elevenlabs or published, not {marks!r}")
    whole = _whole_text(tables, lecture, marks, packages, repo)
    if whole["refusal"] or (start is None and end is None):
        return whole
    low = float("-inf") if start is None else start
    high = float("inf") if end is None else end
    items, keep = [], False
    for item in whole["items"]:
        if item["start"] is not None:
            keep = item["start"] < high and (item["end"] or item["start"]) > low
        if keep:
            items.append(item)
    shown = {stop for item in items for stop in item["stops"]}
    return {**whole, "items": items,
            "stops": {serial: info for serial, info in whole["stops"].items() if serial in shown},
            "flags": [flag for flag in whole["flags"] if shown & set(flag["stops"])],
            "unplaced": [entry for entry in whole["unplaced"]
                         if entry["start"] is not None and low <= entry["start"] < high],
            "window": {"start": start, "end": end}}


def _whole_text(tables: Tables, lecture: str, system: str, packages: Path, repo: Path) -> dict:
    cache = ("text", lecture, system, packages, repo)
    if cache in tables.transcripts:
        return tables.transcripts[cache]
    out = {"lecture": lecture, "title": tables.titles.get(lecture, lecture), "marks": system,
           "marks_label": SYSTEMS[system], "items": [], "stops": {}, "flags": [], "unplaced": [],
           "elevenlabs_words": None, "window": {"start": None, "end": None}, "refusal": None}
    schema = tables.manifest["schema"]
    if schema not in REACHED_TABLES:
        out["refusal"] = (f"These tables are {schema}. The running text shows a word a typed fix "
                          "reaches into a neighbouring stop once, in the stop that owns it, and "
                          f"only {' and '.join(REACHED_TABLES)} record those words.")
        return out
    try:
        found = transcript_items(tables, lecture, packages)
    except Refused as refusal:
        out["refusal"] = f"No running text: {refusal}."
        return out
    stops = {stop["id"].rsplit("#", 1)[1]: stop for stop in found["package"]["stops"]}
    rows = {row["stop"]: row for row in tables.stops if row["lecture"] == lecture}
    words_of: dict[str, list[dict]] = defaultdict(list)
    places: dict[str, list[int]] = defaultdict(list)
    for n, item in enumerate(found["items"]):
        if item["stop"] is not None:
            places[item["stop"]].append(n)
            if not item["marker"]:
                words_of[item["stop"]].append(item)

    notes, shown_in_a_stop = _reach_notes(rows, lecture)
    blocks = {serial: _block(row, system, words_of.get(serial, []))
              for serial, row in rows.items()}
    merges, flags = _pairs(rows, stops)
    info = {serial: _stop_info(row, lecture, system) for serial, row in rows.items()}
    for outside, at_out, inside, at_in, word in merges:
        kept = next((i for i in blocks[outside] if i["said_index"] == at_out
                     and i["state"] != "extra"), None)
        gone = next((i for i in blocks[inside] if i["said_index"] == at_in
                     and i["state"] != "extra"), None)
        if kept is None or gone is None or len(kept["stops"]) > 1:
            continue
        kept["stops"].append(inside)
        kept["marks"] += gone["marks"]
        kept["mark"] = "two-stops"
        blocks[inside].remove(gone)
        notes[outside].append(f"Its {_quoted([word])} is the same spoken word as #{inside}'s, at "
                              "the edge of a trustworthy span: shown once, here.")
        notes[inside].append(f"Its {_quoted([word])} is the same spoken word as #{outside}'s, at "
                             f"the edge of a trustworthy span: shown once, in #{outside}.")
    for flag in flags:
        for serial in flag["stops"]:
            info[serial]["flags"].append(flag["id"])
            for item in blocks[serial]:
                item["flags"].append(flag["id"])
    for serial, at in places.items():
        if serial in info and at != list(range(at[0], at[0] + len(at))):
            notes[serial].append("Its words are split in the transcript by another stop's, at a "
                                 "span edge; they are shown together, where its first one is.")

    beside, gaps, reason = _elevenlabs_beside(found, repo)
    items: list[dict] = []
    placed: set[str] = set()
    for item in found["items"]:
        serial = item["stop"]
        if serial is None:
            if item["at"] not in shown_in_a_stop:
                items.append(_never_asked(item, beside, gaps, reason))
        elif serial not in placed and serial in blocks:
            placed.add(serial)
            items += blocks[serial]
    flag_help = {flag["id"]: flag["help"] for flag in flags}
    for item in items:
        item["help"] = " ".join([_item_help(item, system)]
                                + [flag_help[n] for n in item["flags"]])
    for serial, listed in notes.items():
        if serial in info:
            info[serial]["notes"] = listed
    out.update({"items": items, "stops": info, "flags": flags, "elevenlabs_words": reason,
                "unplaced": [{"stop": serial, "start": entry["start"], "reason": entry["reason"]}
                             for serial, entry in sorted(found["unplaced"].items())]})
    tables.transcripts[cache] = out
    return out


# The page draws the running text as runs: one stop's words together in a light outline, which a
# click opens, and the words between stops that no stop asks about together in grey.
STRETCH = 120.0   # seconds of the lecture the text shows to begin with
# The longest stretch the text shows at once (decision 2: never the whole lecture). Measured on
# the three longest lectures: ten minutes is at most 436 KB of runs and 424 runs, made in 12 ms.
LONGEST = 600.0
ERRORS = ("wrong", "missing", "extra")


def stretch(start: float, seconds: float, length: float = STRETCH) -> tuple[float, float]:
    """The stretch the text shows: `length` seconds from `start`, kept inside a tape of `seconds`.

    It starts on a whole second, and ends on one or with the tape, so the page address holds it
    exactly (`address`). The last stretch ends with the tape."""
    length = min(float(math.ceil(length)), seconds)
    last = max(0.0, float(math.ceil(seconds - length)))
    start = min(float(math.floor(max(start, 0.0))), last)
    return start, min(start + length, seconds)


def stretch_at(at: float, seconds: float, length: float = STRETCH) -> tuple[float, float]:
    """A stretch with the moment `at` a quarter of the way in, so what leads up to it shows too."""
    return stretch(at - length / 4, seconds, length)


def step(start: float, end: float, seconds: float, direction: int) -> tuple[float, float]:
    """Earlier (-1) or Later (1): the next stretch of the same length, the whole second above it
    when the last one ended with the tape."""
    length = math.ceil(end - start)
    return stretch(start + direction * length, seconds, length)


def follow(start: float, end: float, at: float, seconds: float) -> tuple[float, float]:
    """The stretch that holds the playhead `at` while the lecture plays (slice 5): the same
    stretch when it holds it, else the one of the same length that Earlier or Later would reach
    it by, so the text turns a page at a time. A time at or past the tape's end is in the last."""
    if start <= at < end:
        return start, end
    length = math.ceil(end - start)
    pages = math.floor((min(at, seconds) - start) / length)
    return stretch(start + pages * length, seconds, length)


def dragged(low: float, high: float, seconds: float) -> dict | None:
    """The stretch dragged on the strip, from `low` to `high` seconds, out to whole seconds and
    cut to `LONGEST` from its start, with a `note` saying so. None when it has no width."""
    low, high = max(0.0, low), min(high, seconds)
    if high <= low:
        return None
    return _cut(float(math.floor(low)), min(float(math.ceil(high)), seconds))


def _cut(start: float, end: float) -> dict:
    if end - start <= LONGEST:
        return {"start": start, "end": end, "note": None}
    return {"start": start, "end": start + LONGEST,
            "note": f"{clock(start)} to {clock(end)} was chosen. The text shows "
                    f"{LONGEST / 60:.0f} minutes at most at once, so it runs "
                    f"{clock(start)} to {clock(start + LONGEST)}."}


# ---- the page address ------------------------------------------------------------------------
# The Lecture page's address holds its view: the lecture, whose errors are marked, and the
# stretch, as `?lecture=<key>&marks=published&from=4:10&to=6:12`. A link or a reload then opens
# the same place, and a reader can write one by hand ("from=4:41").

def address(view: dict) -> str:
    """The address's query for a view. `to` is the end's whole second above, so a stretch that
    ends with the tape between two seconds comes back ending with the tape."""
    return "?" + urlencode({"lecture": view["lecture"], "marks": view["marks"],
                            "from": clock(view["start"]), "to": clock(math.ceil(view["end"]))},
                           safe=":")


def seconds_in(text: str) -> float | None:
    """`4:41`, `1:02:03` or `281` as seconds; None for anything else."""
    found = re.fullmatch(r"(\d+)(?::(\d{2}))?(?::(\d{2}))?", text.strip())
    if not found:
        return None
    parts = [int(part) for part in found.groups() if part is not None]
    if any(part >= 60 for part in parts[1:]):
        return None
    total = 0
    for part in parts:
        total = total * 60 + part
    return float(total)


def view_from_address(tables: Tables, search: str, clips: Path = CLIPS) -> dict:
    """The view an address asks for: `lecture`, `marks`, `start`, `end`, a `note` when the stretch
    was cut to `LONGEST`, and a `refusal` naming each part the page cannot follow.

    A part that is missing takes its default: the first lecture by short name, ElevenLabs's
    errors, and two minutes from `from`, from the start, or before `to`. A part that cannot be
    followed is refused by name, and the page then opens with the default for that part (a
    lecture it does not hold, with the first lecture at its start)."""
    asked = {name: values[0] for name, values in parse_qs((search or "").lstrip("?")).items()}
    refused = []
    lecture = asked.get("lecture")
    if lecture is not None and lecture not in tables.titles:
        refused.append(f'The address names a lecture these tables do not hold, "{lecture}".')
        lecture = None
        asked.pop("from", None), asked.pop("to", None)
    if lecture is None:
        lecture = sorted(tables.titles, key=lambda one: tables.short[one])[0]
    marks = asked.get("marks", "elevenlabs")
    if marks not in SYSTEMS:
        refused.append(f'The address asks for the errors of "{marks}"; the page marks those of '
                       f'{" or ".join(SYSTEMS)}.')
        marks = "elevenlabs"
    seconds = tape_seconds(lecture, tables, clips)[0]
    start, end = stretch(0.0, seconds)
    note = None
    times = {part: asked[part] for part in ("from", "to") if part in asked}
    found = {part: seconds_in(text) for part, text in times.items()}
    bad = [f'"{times[part]}"' for part, value in found.items() if value is None]
    if bad:
        refused.append(f"{' and '.join(bad)} {'is' if len(bad) == 1 else 'are'} not a time: write "
                       "minutes and seconds, as 4:41.")
    elif found:
        low = found.get("from", found.get("to", 0.0) - STRETCH)
        high = min(found.get("to", low + STRETCH), seconds)
        if low >= seconds:
            refused.append(f"The address starts at {clock(low)}, past the end of this lecture at "
                           f"{clock(seconds)}.")
        elif high <= low:
            refused.append(f"The address's stretch ends before it starts: {clock(low)} to "
                           f"{clock(high)}.")
        else:
            cut = _cut(math.floor(max(low, 0.0)), high)
            start, end, note = float(cut["start"]), cut["end"], cut["note"]
    if refused:
        refused.append(f"Shown instead: {clock(start)} to {clock(end)}.")
    return {"lecture": lecture, "marks": marks, "start": start, "end": end, "note": note,
            "refusal": " ".join(refused) or None}


def history_step(tables: Tables, search: str, view: dict, clips: Path = CLIPS) -> dict | None:
    """How the address follows the view the page has moved to: None when the address `search`
    already asks for it, else the new query and whether it `add`s a step to the browser's history.

    Only another lecture adds one (Mukul, 9 December 2026). A drag, Earlier and Later, a dot and
    the switch replace the step, so Back goes to the lecture before instead of through every
    move. The lecture an address shows is the one compared, so a bare address, or one naming a
    lecture the tables lack, is replaced by the first move in the lecture it showed."""
    shown = view_from_address(tables, search, clips)
    if all(shown[part] == view[part] for part in ("lecture", "marks", "start", "end")):
        return None
    return {"search": address(view), "add": shown["lecture"] != view["lecture"]}


def text_runs(found: dict) -> list[dict]:
    """`lecture_text`'s items as the page draws them: consecutive words of the same stop or
    stops, or of no stop, in one run.

    Each run: `kind` (`stop`, `two-stops` for a span-edge word two stops settle, `nothing-said`,
    `never-asked`); `stops`; `key`, the stop a click opens (None for never-asked words); `state`
    of its stop (`said`, `outside` the figure, `unsettled`, or `never-asked`); `flagged` and the
    `flags` it belongs to; `opens`, the name of a stretch outside the figure that starts at this
    run (none while the stretch goes on, whatever never-asked words lie between); `title`, its
    stop's hover and notes; `words`, each with `text`, `mark` (a word mark, `never`, or None),
    `title`, which says how the word fared and which stop settled it, and `start` and `end`, the
    times the audio's highlight lights it over (slice 5).

    Those times are the text's own, never made up. A settled stop's words have none of their own
    (a reviewer's text is not timed), so each carries its stop's; a word two stops settle carries
    both stops' together; never-asked and unsettled words carry the transcript's, and a word with
    no time there has none. A run's `start` and `end` are its stops' (or its words'), so a stop
    where nothing was said still lights."""
    stops, flag_help = found["stops"], {flag["id"]: flag["help"] for flag in found["flags"]}
    runs: list[dict] = []
    stretch_name = COUNTS_IN["lecturer"]
    for item in found["items"]:
        serials = item["stops"]
        kind = ("never-asked" if item["state"] == "never-asked" else
                "two-stops" if len(serials) > 1 else
                "nothing-said" if item["state"] == "nothing-said" else "stop")
        if not runs or runs[-1]["stops"] != serials or runs[-1]["kind"] != kind:
            info = [stops[serial] for serial in serials]
            counts_in = info[0]["counts_in"] if info else None
            opens = None
            if info:
                if counts_in != stretch_name and counts_in != COUNTS_IN["lecturer"]:
                    opens = counts_in
                stretch_name = counts_in
            runs.append({
                "kind": kind, "stops": list(serials), "key": info[0]["key"] if info else None,
                "start": min((one["start"] for one in info), default=None),
                "end": max((one["end"] for one in info), default=None),
                "state": ("never-asked" if not info else
                          "said" if counts_in == COUNTS_IN["lecturer"] else
                          "unsettled" if counts_in == COUNTS_IN[None] else "outside"),
                "flagged": False, "flags": [], "opens": opens,
                "title": "\n".join(part for one in info for part in [one["help"], *one["notes"]])
                         or None,
                "words": [], "lines": [one["help"] for one in info]})
        run = runs[-1]
        for flag in item["flags"]:
            if flag not in run["flags"]:
                run["flags"].append(flag)
                run["title"] = f"{run['title']}\n{flag_help[flag]}"
        run["flagged"] = bool(run["flags"])
        if kind == "nothing-said":
            run["title"] = f"{run['title']}\n{item['help']}"
            continue
        start, end = item["start"], item["end"]
        if kind == "never-asked":
            mark = "never"
            if start is not None:
                run["start"] = start if run["start"] is None else min(run["start"], start)
                run["end"] = max(run["end"] or start, end if end is not None else start)
        elif kind == "two-stops":
            fared = [entry["mark"] for entry in item["marks"]]
            mark = next((m for m in fared if m in ERRORS), fared[0] if fared else None)
            start, end = run["start"], run["end"]
        else:
            mark = item["mark"]
        run["words"].append({"text": item["text"], "mark": mark, "start": start, "end": end,
                             "title": "\n\n".join([item["help"], *run["lines"]])})
    for run in runs:
        del run["lines"]
    return runs


# ---- Errors ----------------------------------------------------------------------------------

def where(tables: Tables, stop_key: str) -> str:
    """A stop named for a reader: `BG 3.37 #0348`."""
    lecture, stop = stop_key.rsplit("/", 1)
    return f"{tables.short.get(lecture, lecture)} #{stop}"


def behind_the_figure(row: dict, language: str) -> bool:
    """A stop behind the language's figure with a text to align: the lecturer's, settled, with an
    ElevenLabs version."""
    return (row["counted_as"] == language and row["counts_in"] == "lecturer"
            and row["settled"] is not None and row["elevenlabs"] is not None)


def figure_stops(tables: Tables, language: str):
    """The stops behind a language's figure that have a text to align (`behind_the_figure`).
    Yields each with its alignment."""
    for row in tables.stops:
        if behind_the_figure(row, language):
            reference, marks = marked_tokens(row["settled"])
            written = tokens(row["elevenlabs"])
            yield row, reference, marks, written, align(reference, written)


CONFUSED_NOTE = {
    True: ("Folded words. \"Awaiting\": the pair awaits a person's review for the word list, "
           "and the figure charges it until it is accepted. \"Reader accepts\": the said "
           "word carried diacritics and the written one is a romanisation a reader recognises; "
           "strict first, the figure charges that too. Click a row to open its first stop."),
    False: ("Folded words. \"Reader accepts\": the said word carried diacritics and the written "
            "one is a romanisation a reader recognises, so the figure usually forgives it. Click "
            "a row to open its first stop."),
}


def confused_pairs(tables: Tables, language: str, limit: int = 50) -> dict:
    """Said and written words ElevenLabs swapped most often, by the strict alignment.

    Strict first (tables 0.5), each row says whether the pair awaits review at one of its stops
    (`awaiting`, None in older tables), and `charged` is the line under the Errors page's
    "Errors charged" tile: what awaits review and the lowest that count could go."""
    strict_first = _strict_first(tables)
    pairs: Counter = Counter()
    stops: dict[tuple, set] = defaultdict(set)
    accepted: dict[tuple, bool] = {}
    waiting: set[tuple] = set()
    example: dict[tuple, str] = {}
    totals = Counter()
    behind = []
    for row, reference, marks, written, steps in figure_stops(tables, language):
        behind.append(row)
        totals["stops"] += 1
        totals["el_wrong"] += row["el_wrong"]
        totals["el_errors"] += row["el_errors"]
        totals["owner_trial"] += bool(row["trial_answer"])
        here = awaiting_pairs([row])
        for kind, i, j in steps:
            if kind != "wrong":
                continue
            pair = (reference[i], written[j])
            pairs[pair] += 1
            stops[pair].add(key(row))
            example.setdefault(pair, key(row))
            accepted[pair] = accepted.get(pair, False) or (marks[i]
                                                           and recognisable(*pair))
            if pair in here:
                waiting.add(pair)
    rows = [{"said": said, "written": written, "times": count, "stops": len(stops[(said, written)]),
             "reader_accepts": "yes" if accepted[(said, written)] else "",
             "awaiting": ("yes" if (said, written) in waiting else "") if strict_first else None,
             "first_seen": where(tables, example[(said, written)]),
             "example": example[(said, written)]}
            for (said, written), count in pairs.most_common(limit)]
    found = {"rows": rows, "pairs": sum(pairs.values()), "distinct": len(pairs), **totals,
             "awaiting_errors": None, "awaiting_pairs": None, "note": CONFUSED_NOTE[strict_first]}
    if not strict_first:
        found["charged"] = "what the figure counts; awaiting review not counted (older tables)"
        return found
    found["awaiting_errors"] = sum(row.get("el_errors_awaiting") or 0 for row in behind)
    found["awaiting_pairs"] = len(awaiting_pairs(behind))
    found["charged"] = (
        f"the figure's count; awaiting review {found['awaiting_errors']:,} in "
        f"{_pairs_text(found['awaiting_pairs'])}, lowest "
        f"{totals['el_errors'] - found['awaiting_errors']:,}"
        if found["awaiting_errors"] else "the figure's count; none awaiting review")
    return found


def runs(tables: Tables, language: str, limit: int = 40) -> dict:
    """Invented runs (written where nothing was said) and missing runs, by the strict alignment."""
    found = {"extra": Counter(), "missing": Counter()}
    example: dict[tuple, str] = {}
    lengths = {"extra": Counter(), "missing": Counter()}
    totals = Counter()

    def close(kind: str | None, words: list[str], row: dict) -> None:
        if kind and words:
            text = " ".join(words)
            found[kind][text] += 1
            example.setdefault((kind, text), key(row))
            lengths[kind][min(len(words), 4)] += 1

    for row, reference, _, written, steps in figure_stops(tables, language):
        totals["stops"] += 1
        totals["el_extra"] += row["el_extra"]
        totals["el_missing"] += row["el_missing"]
        current, words = None, []
        for kind, i, j in steps:
            if kind in ("extra", "missing"):
                if kind != current:
                    close(current, words, row)
                    current, words = kind, []
                words.append(written[j] if kind == "extra" else reference[i])
            else:
                close(current, words, row)
                current, words = None, []
        close(current, words, row)

    def listing(kind: str) -> list[dict]:
        ordered = sorted(found[kind].items(), key=lambda item: (-len(item[0].split()), -item[1],
                                                               item[0]))
        return [{"words": text, "length": len(text.split()), "times": count,
                 "first_seen": where(tables, example[(kind, text)]),
                 "example": example[(kind, text)]} for text, count in ordered[:limit]]

    def shape(kind: str) -> list[dict]:
        return [{"run_length": "4 or more" if n == 4 else str(n), "runs": lengths[kind][n],
                 "words": sum(len(t.split()) * c for t, c in found[kind].items()
                              if min(len(t.split()), 4) == n)}
                for n in (1, 2, 3, 4)]

    return {"invented": listing("extra"), "missing": listing("missing"),
            "invented_shape": shape("extra"), "missing_shape": shape("missing"),
            "invented_words": sum(len(t.split()) * c for t, c in found["extra"].items()),
            "missing_words": sum(len(t.split()) * c for t, c in found["missing"].items()),
            **totals}


# ---- Errors: every lecture, language by language (plan 2p) ------------------------------------
# The question: in each language, which lectures does ElevenLabs get most wrong, and is it words
# written wrong, missed or invented? One row per lecture, one column per language, each cell its
# lecture's own. Nothing adds languages together, and no rate is made over several lectures: that
# is the estimator's, on the Overview.

# The kinds the strict alignment splits errors into, in the bar's order, by the tables' column
# (`el_wrong`, `el_missing`, `el_extra`) and the Errors page's word for each.
KINDS = (("wrong", "wrong"), ("missing", "missing"), ("extra", "invented"))
# A language's scale runs in the smallest of these steps, in points, that reaches its highest
# rate in four steps or fewer: at five, "80%" and "100%" stood against each other in Chrome.
SCALE_STEPS = (1, 2, 5, 10, 20, 25, 50, 100, 200, 500)
SCALE_MOST = 4


def scale(highest: float) -> dict:
    """A round scale for rates up to `highest`: its `top` as a share, and its tick labels."""
    points = round(100 * highest, 6)
    for size in SCALE_STEPS:
        steps = max(1, math.ceil(points / size))
        if steps <= SCALE_MOST:
            break
    return {"top": steps * size / 100,
            "ticks": ["0"] + [f"{k * size}%" for k in range(1, steps + 1)]}


def _plural(count: int, word: str) -> str:
    return f"{count:,} {word}{'' if count == 1 else 's'}"


def _strict(row: dict) -> int:
    return row["el_wrong"] + row["el_missing"] + row["el_extra"]


def _thickest(rows: list[dict], seconds: float) -> tuple[int, float, float]:
    """The stretch of the Lecture page's first length (`stretch`) that holds the most of these
    stops' strict errors, by where each stop starts: (errors, start, end).

    A stretch holding the most can always be slid to start at an erring stop, so those starts are
    tried, and the earliest wins a tie. The errors it holds are then centred in it when that loses
    none, so the text shows what leads up to them. (0, 0, 0) when there are no errors."""
    rows = sorted(rows, key=lambda row: row["start"])
    starts = [row["start"] for row in rows]
    running = [0]
    for row in rows:
        running.append(running[-1] + _strict(row))

    def held(start: float, end: float) -> int:
        return running[bisect_left(starts, end)] - running[bisect_left(starts, start)]

    best = (0, 0.0, 0.0)
    for row in rows:
        if _strict(row):
            start, end = stretch(row["start"], seconds)
            if held(start, end) > best[0]:
                best = (held(start, end), start, end)
    count, start, end = best
    if not count:
        return best
    inside = [row["start"] for row in rows if _strict(row) and start <= row["start"] < end]
    centred = stretch((inside[0] + inside[-1] - (end - start)) / 2, seconds, end - start)
    return (count, *centred) if held(*centred) == count else best


def _strict_first(tables: Tables) -> bool:
    """Whether the tables count strict first (0.5): every difference charged but a listed pair
    and a window, and what awaits review counted beside every figure."""
    return tables.manifest["schema"] == TABLES_FORMAT


def _figure_forgives(tables: Tables) -> str:
    """What the figure's count forgives that the strict alignment does not, in these tables."""
    if _strict_first(tables):
        return ("only a pair a person accepted onto the word list and the same word said just "
                "outside the stop")
    return "a romanisation a reader accepts and what the \"both are right\" rules forgive"


def stops_errors(tables: Tables) -> str:
    """What the Stops page's "Errors" column is, in these tables' format."""
    if _strict_first(tables):
        return ("\"Errors\" is what the figure charges, strict first: every difference but what "
                f"it forgives, which is {_figure_forgives(tables)}.")
    return ("\"Errors\" is what the figure charges: the import's count, less what the \"both "
            "are right\" rules forgive.")


def _cell_awaiting(cell: dict, rows: list[dict], strict_first: bool) -> str:
    """The line under a cell's figure: what awaits review and the lowest the figure could go,
    a rate with enough words and a count without. Fills the cell's awaiting fields."""
    if not strict_first:
        return "awaiting review not counted (older tables)"
    waiting = sum(row.get("el_errors_awaiting") or 0 for row in rows)
    cell.update(awaiting_errors=waiting, awaiting_pairs=len(awaiting_pairs(rows)))
    if not waiting:
        return "none awaiting review"
    floor = cell["figure"] - waiting
    if cell["state"] == "rate":
        cell["lowest"] = percent(floor / cell["words"], 1)
    lowest = cell["lowest"] or f"{floor:,}"
    return f"awaiting {waiting:,} in {_pairs_text(cell['awaiting_pairs'])}, lowest {lowest}"


def _lecture_cell(tables: Tables, lecture: str, language: str, rows: list[dict] | None,
                  minimum: int, clips: Path) -> dict:
    language_name, short = name(language), tables.short[lecture]
    counts = {"stops": 0, "words": 0, "wrong": 0, "missing": 0, "invented": 0, "strict": 0,
              "figure": 0, "owner_trial": 0}
    cell = {"state": None, "text": None, **counts, "strict_rate": None, "figure_rate": None,
            "value": None, "figure_value": None, "split": None, "segments": [], "tick": None,
            "awaiting": None, "awaiting_errors": None, "awaiting_pairs": None, "lowest": None,
            "help": None, "href": None}
    if rows is None:
        return dict(cell, state="no-stops", text=f"no {language_name} stops",
                    help=f"{short}: no stop of this lecture counts as {language_name}.")
    seconds = tape_seconds(lecture, tables, clips)[0]
    start = {"lecture": lecture, "marks": "elevenlabs"}
    first, last = stretch(0.0, seconds)
    beginning = "/lecture" + address(dict(start, start=first, end=last))
    if not rows:
        return dict(cell, state="no-words", text="no words in the figure yet", href=beginning,
                    help=f"{short}, {language_name}: none of the lecturer's stops in "
                         f"{language_name} is settled with an ElevenLabs version yet.")
    cell.update(stops=len(rows), words=sum(row["words_settled"] for row in rows),
                wrong=sum(row["el_wrong"] for row in rows),
                missing=sum(row["el_missing"] for row in rows),
                invented=sum(row["el_extra"] for row in rows),
                figure=sum(row["el_errors"] for row in rows),
                owner_trial=sum(bool(row["trial_answer"]) for row in rows))
    cell["strict"] = cell["wrong"] + cell["missing"] + cell["invented"]
    words, strict, figure = cell["words"], cell["strict"], cell["figure"]
    cell["split"] = ", ".join(f"{cell[part]:,} {label}"
                              for part, label in zip(("wrong", "missing", "invented"),
                                                     (label for _, label in KINDS)))
    if words >= minimum:
        cell.update(state="rate", strict_rate=strict / words, figure_rate=figure / words,
                    value=percent(strict / words, 1), figure_value=percent(figure / words, 1))
        strict_said = f"{_plural(strict, 'error')} in {_plural(words, 'word')} ({cell['value']})"
        figure_said = f"{figure:,} ({cell['figure_value']})"
        too_few = ""
    else:
        cell.update(state="count", value=f"{strict:,} in {_plural(words, 'word')}",
                    figure_value=f"{figure:,}")
        strict_said = f"{_plural(strict, 'error')} in {_plural(words, 'word')}"
        figure_said = f"{figure:,}"
        too_few = (f" It has too few words for a rate: {_plural(words, 'word')}, and a rate needs "
                   f"{minimum}.")
    strict_first = _strict_first(tables)
    cell["awaiting"] = _cell_awaiting(cell, rows, strict_first)
    if not strict_first:
        waiting = " Awaiting review is not counted in these tables."
    elif not cell["awaiting_errors"]:
        waiting = " Nothing here awaits review."
    else:
        floor = cell["figure"] - cell["awaiting_errors"]
        waiting = (f" Awaiting review: {_plural(cell['awaiting_errors'], 'error')} in "
                   f"{_pairs_text(cell['awaiting_pairs'], True)}; the lowest the figure could go, "
                   f"every pair accepted: {floor:,}"
                   + (f" ({cell['lowest']})." if cell["lowest"] else "."))
    owner = cell["owner_trial"]
    trial = (f" {owner:,} of {_plural(len(rows), 'stop')} {'rests' if owner == 1 else 'rest'} on "
             "the owner's trial." if owner else "")
    held, low, high = _thickest(rows, seconds)
    if held:
        cell["href"] = "/lecture" + address(dict(start, start=low, end=high))
        click = (f" Click to open it on the Lecture page at {clock(low)} to {clock(high)}, the "
                 f"stretch with the most {language_name} errors ({held:,}).")
    else:
        cell["href"] = beginning
        click = " Click to open it on the Lecture page at its start."
    cell["help"] = (f"{short}, {language_name}. By the strict alignment, nothing forgiven: "
                    f"{strict_said}: {cell['split']}. The figure's count, which forgives "
                    f"{_figure_forgives(tables)}: {figure_said}.{waiting}{too_few}{trial}{click}")
    return cell


def lecture_errors(tables: Tables, clips: Path = CLIPS) -> dict:
    """Every lecture's errors in each language, for the Errors page's chart.

    Each cell is one lecture in one language: the strict alignment's errors split into wrong,
    missing and invented words, the figure's count beside them, and where a click goes. A
    lecture with fewer words than the Overview's minimum has counts and no rate. Each language
    has its own `scale`, from its highest lecture rate, so its split can be read; the columns
    are not to be compared by length, and `says` tells the reader so."""
    minimum = tables.manifest["rules"]["minimum_words_for_a_rate"]
    present = {(row["lecture"], row["counted_as"]) for row in tables.stops}
    found: dict[tuple, list[dict]] = defaultdict(list)
    for row in tables.stops:
        if row["counted_as"] in FIGURE_LANGUAGES and behind_the_figure(row, row["counted_as"]):
            found[(row["lecture"], row["counted_as"])].append(row)
    minutes: dict[str, float] = defaultdict(float)
    for row in tables.lectures:
        minutes[row["lecture"]] = max(minutes[row["lecture"]], row["minutes"])
    rows = []
    for lecture in sorted(tables.titles, key=lambda one: tables.short[one]):
        cells = {language: _lecture_cell(tables, lecture, language,
                                         found.get((lecture, language), [])
                                         if (lecture, language) in present else None,
                                         minimum, clips)
                 for language in FIGURE_LANGUAGES}
        rows.append({"lecture": lecture, "short": tables.short[lecture],
                     "title": tables.titles[lecture], "minutes": minutes[lecture],
                     "href": "/lecture?" + urlencode({"lecture": lecture}), "cells": cells})
    languages = []
    for language in FIGURE_LANGUAGES:
        rated = [row["cells"][language] for row in rows
                 if row["cells"][language]["state"] == "rate"]
        drawn = scale(max(cell["strict_rate"] for cell in rated)) if rated else {"top": None,
                                                                                 "ticks": []}
        for cell in rated:
            left = 0.0
            for (column, label), part in zip(KINDS, ("wrong", "missing", "invented")):
                width = 100 * cell[part] / cell["words"] / drawn["top"]
                cell["segments"].append({"kind": column, "label": label, "count": cell[part],
                                         "left": left, "width": width})
                left += width
            cell["tick"] = 100 * cell["figure_rate"] / drawn["top"]
        languages.append({"language": language, "name": name(language), **drawn,
                          "rated": len(rated)})
    forgives = _figure_forgives(tables)
    beside = (" Under each figure, what awaits review and the lowest it could go if every pair "
              "were accepted." if _strict_first(tables) else "")
    says = ("Bars: errors per word said by the strict alignment, which forgives nothing. Each "
            "language has its own scale: compare lectures down a column, not across. The tick is "
            f"the figure's count, which forgives {forgives}.{beside} Under "
            f"{minimum} words, counts and no rate, as on the Overview.")
    # Not "never above the strict count": at a few stops (5 of the 7 December export by the
    # import's count, 3 strict first) the figure's own alignment counts more than the bar's.
    if _strict_first(tables):
        tick = ("The figure's count: the errors the Overview's rate counts. Strict first, it "
                f"forgives {forgives}, so it sits at or just below the strict count; a pair "
                "awaiting review is still charged. At a few stops it is higher, where the figure "
                "lines the words up differently.")
    else:
        tick = ("The figure's count: the errors the Overview's rate counts. It forgives a "
                "romanisation a reader accepts, such as krishna for kṛṣṇa, so in Sanskrit it is "
                "far below the strict count, and what the \"both are right\" rules forgive. At a "
                "few stops it is higher, where the scorer lines the words up differently.")
    return {"languages": languages, "rows": rows, "minimum": minimum, "says": says,
            "forgives": forgives, "tick": tick}


def tape_seconds(lecture: str, tables: Tables, clips: Path = CLIPS) -> tuple[float, str]:
    """The lecture's length in seconds, and where that came from."""
    listing = clips / lecture / "clips.json"
    if listing.is_file():
        return (json.loads(listing.read_text(encoding="utf-8"))["source"]["seconds"],
                "the audio the reviewers heard (clips.json)")
    minutes = next(row["minutes"] for row in tables.lectures if row["lecture"] == lecture)
    return minutes * 60, "the tables' minutes, rounded to a tenth"


def _union(spans: list[tuple[float, float]]) -> float:
    total, reach = 0.0, None
    for start, end in sorted(spans):
        if reach is None or start > reach:
            total += end - start
            reach = end
        elif end > reach:
            total += end - reach
            reach = end
    return total


def tape(tables: Tables, lecture: str, clips: Path = CLIPS, marks: str = "elevenlabs") -> dict:
    """One lecture's stops along the tape: `marks`'s errors where answered, gaps where not.

    Each point's `lane` is None for a stop counted in the figure, else where it goes below zero:
    the stop's `counts_in` (`nothing` when nothing is settled), or `no-version` for a stop of the
    lecturer's that `marks`'s text has no version of (the published text outside its spans)."""
    if marks not in SYSTEMS:
        raise ValueError(f"marks are elevenlabs or published, not {marks!r}")
    rows = sorted((row for row in tables.stops if row["lecture"] == lecture),
                  key=lambda row: (row["start"], row["stop"]))
    if not rows:
        raise Refused(f"no stops for {lecture} in these tables")
    seconds, length_from = tape_seconds(lecture, tables, clips)
    problems = [f"stop {row['stop']} runs {clock(row['start'])} to {clock(row['end'])}, "
                f"past the end of the tape at {clock(seconds)}" if row["end"] > seconds + TAPE_TOLERANCE
                else f"stop {row['stop']} ends before it starts"
                for row in rows
                if row["end"] > seconds + TAPE_TOLERANCE or row["end"] < row["start"]]
    field = "el_errors" if marks == "elevenlabs" else "pub_errors"

    def lane(row: dict) -> str | None:
        if row["counts_in"] != "lecturer":
            return row["counts_in"] or "nothing"
        return "no-version" if row[field] is None else None

    def hover(row: dict) -> str:
        where = f"{clock(row['start'])} stop {row['stop']} ({row['counted_as']}). "
        if row["counts_in"] != "lecturer":
            return where + COUNTS_IN[row["counts_in"]].capitalize() + "."
        if row[field] is None:
            return where + f"{SYSTEMS[marks]} has no version of this stop."
        errors, words = row[field], row["words_settled"]
        waiting = row.get("el_errors_awaiting") if marks == "elevenlabs" else None
        return where + (f"{SYSTEMS[marks]}: {errors} error{'' if errors == 1 else 's'} in "
                        f"{words} word{'' if words == 1 else 's'}"
                        + (f", {waiting} awaiting review" if waiting else "") + ".")

    # Beside the lecture's counts, what awaits review in each (ElevenLabs's errors only: the
    # published text's are the import's count, and nothing of it awaits review).
    awaiting = []
    if marks == "elevenlabs":
        for row in sorted((r for r in tables.lectures
                           if r["lecture"] == lecture and r["lecturer_el_words"]),
                          key=lambda r: list(NAMES).index(r["language"])
                          if r["language"] in NAMES else 99):
            waiting = row.get("lecturer_awaiting_errors")
            awaiting.append(
                f"{name(row['language'])}: {row['lecturer_el_errors']:,} errors in "
                f"{row['lecturer_el_words']:,} words, "
                + ("awaiting review not counted (older tables)" if waiting is None else
                   "none awaiting review" if waiting == 0 else
                   f"{waiting:,} awaiting review in "
                   f"{_pairs_text(row['lecturer_awaiting_pairs'], True)}"))

    points = [{"key": key(row), "stop": row["stop"], "minute": row["start"] / 60,
               "end_minute": row["end"] / 60, "errors": row[field],
               "counts_in": row["counts_in"] or "nothing", "lane": lane(row),
               "language": row["counted_as"], "owner_trial": bool(row["trial_answer"]),
               "hover": hover(row)}
              for row in rows]
    gaps, current = [], []
    for row in rows + [None]:
        if row is not None and row["settled"] is None:
            current.append(row)
            continue
        if current:
            gaps.append({"from_minute": current[0]["start"] / 60,
                         "to_minute": current[-1]["end"] / 60, "stops": len(current),
                         "text": f"{clock(current[0]['start'])} to {clock(current[-1]['end'])}: "
                                 f"{len(current)} stops unanswered"})
            current = []
    asked = _union([(row["start"], row["end"]) for row in rows])
    settled = _union([(row["start"], row["end"]) for row in rows if row["settled"] is not None])
    return {"lecture": lecture, "title": tables.titles.get(lecture, lecture),
            "minutes": seconds / 60, "length_from": length_from, "points": points, "gaps": gaps,
            "asked_share": percent(asked / seconds, 1),
            "settled_share": percent(settled / seconds, 1),
            "stops": len(rows), "settled_stops": sum(row["settled"] is not None for row in rows),
            "awaiting": awaiting, "problems": problems}

