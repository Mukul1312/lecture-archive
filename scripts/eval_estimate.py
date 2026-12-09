"""The estimator: ElevenLabs's word error rate per language, with an interval and what it leaves out.

    .venv/Scripts/python.exe -m scripts.eval_estimate --owner-trial count --claim these-lectures
    .venv/Scripts/python.exe -m scripts.eval_estimate <tables folder> --owner-trial ... --claim ...
    .venv/Scripts/python.exe -m scripts.eval_estimate --check-interval      # made-up lectures only

It reads the results tables (`scripts.eval_tables`) and writes `estimate.json` beside them, naming
the tables it read by their hash. It counts nothing from an export. `--owner-trial` and `--claim`
have no default, because both are Mukul's decisions and a figure made under a guess at them would
look like any other.

**The rate.** ElevenLabs's errors over the words that were said, added up over lectures: total
errors over total words, never an average of lecture rates. An error is what the tables charge
(`el_errors`, tables 0.5, strict first: Mukul, 9 December 2026, evening): every difference left
after the scorer's normalisation, less only the word list (spellings a person accepted) and a
word just outside a "both fine" stop that the other text wrote identically. No allowance of the
bake-off scorer and no rule forgives anything else. Each language gives the forgiven errors by
kind beside its figure and the charged ones by the sorter's label. English, Sanskrit and Bengali
each have their own figure and nothing adds them together.

**Awaiting review, beside every figure.** A charged pair that looks like a spelling, a joining or
an English word, and that the verse finder reads as the same word, is one a person could accept
into the word list. Every figure carries `awaiting_review`: how many of its errors are such
pairs, in how many distinct pairs, at how many stops, and the same figure with all of them
accepted, the lowest the list could take it. A figure never appears without it.

**What feeds it.** A stop whose `counts_in` is `lecturer` and which holds ElevenLabs's version.
Every stop that was asked had chance 1 of being heard, so no stop is weighted. That is true only
where a package asks every agreed piece; a lecture whose agreed pieces look sampled is refused,
because a sampled piece stands for pieces nobody was asked and the tables do not carry each
stop's chance.

**What stays outside, as counts.** Stops answered "not the lecturer"; stops whose timing is in
doubt; stops with no record that their audio was played (`counts_in` `not-played`, Mukul,
8 December 2026); "both fine" stops sent back to their reviewer (`sent-back`, plan section 2l,
rule 7); words no stop asks about; stops where nothing is settled. None is counted as right. A
`counts_in` this estimator does not know is refused, never taken as the lecturer's.

**A lecture answered in part** counts for the words a person heard in it and no more. It is not
scaled up to its full length: the answered stops are the first part of the tape, or the tape
with holes in it, and neither is a random sample of the lecture. So the figure is the rate over
what was heard, whole lectures and parts of lectures together, and the same figure from the
whole lectures alone stands beside it. Each lecture row says how many stops are unanswered and
how many of those lie after the last answered one, so an unheard end can be told from holes.

**The interval.** The lecture is the unit, not the word: words of one lecture share a tape, a
room and a day. The spread is measured by leaving each lecture out in turn, and the interval is
a t-interval with lectures minus one degrees of freedom, worked on the logarithm of the rate.
The logarithm is there because lecture rates are lopsided, a few lectures far worse than the
rest, and on made-up lectures the form without it holds the true rate less often than it claims.
`check_interval` is that test. Its table shows both forms and goes into every estimate.

**What the interval is not.** For the lectures in the tables the rate is a count, and lectures
that differ from one another do not make a count uncertain. The interval says how far the rate
would move had other lectures of the same kind been reviewed. It is not a statement about the
archive, because these lectures were not drawn from it at random. It knows nothing of reviewer
error, which nobody has measured.

**"Both are right": charged, and shown apart.** The import settles such a stop as the published
words, so ElevenLabs's own wording there is an error of the stop although its reviewer accepted
it. Strict first charges it unless the word list or an identical word outside the stop takes it
off. Each language says how many errors are still charged at these stops and gives the same
figure with them taken off too, labelled, so what the reviewers accepted can be read beside it.

**Each lecture's pull.** A lecture row gives the rate without that lecture, so a reader can see
which lectures move the figure and by how much.

**Null with a reason.** Under `review_import.MIN_WORDS` words there is no rate. Under
`MIN_LECTURES` lectures there is a rate and no interval. Stops heard as `mixed` hold more than
one language and stops left `unknown` have none, so both get counts and no rate.
"""

import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy import stats

from scripts.eval_forgiven import KINDS as FORGIVEN_KINDS, LABELS, awaiting_pairs
from scripts.eval_tables import DONE, EVAL, FORMAT as TABLES_FORMAT, code_sha256
from scripts.review_import import LANGUAGES, MIN_WORDS
from scripts.review_package import AGREEMENT_EVERY, MIN_AGREEMENT, REPO

FORMAT = "eval-estimate/0.1"
FILE = "estimate.json"
TABLES_READ = ("stops.jsonl", "lectures.jsonl", "manifest.json")
CODE_FILE = "scripts/eval_estimate.py"
LEVEL = 0.95
# With two lectures the spread rests on one difference. The floor is a choice, not a measured
# cliff: on made-up lectures the interval keeps its promise at three, and is very wide there.
MIN_LECTURES = 3
OWNER_TRIAL = ("count", "leave-out")
CLAIMS = ("these-lectures", "archive")
NO_RATE = {
    "mixed": "a stop heard as mixed holds more than one language, and no figure combines "
             "languages",
    "unknown": "these stops are labelled unknown and their reviewer named no language, or "
               "was not sure of it, or nobody has answered them; they belong to no language's "
               "figure",
}
NO_ARCHIVE = ("these lectures were not drawn at random from the archive, so they give no figure "
              "for the archive; that needs lectures chosen by a random draw")
NO_PASS_MARK = {
    "sanskrit": "no pass mark: the words are few and arrive in verses, so the figure rests on "
                "about as many things as there are quotations, not words",
    "bengali": "no pass mark: the words are few and arrive in verses, so the figure rests on "
               "about as many things as there are quotations, not words",
}
PASS_MARK_NOT_SET = "no pass mark has been set for this language"

# The made-up lectures the interval is tested on. Their true rate and how much lectures differ
# are set here; the sizes are near those of the reviewed lectures in each language.
MADE_UP = (
    {"made_up": "long lectures, 5 errors in 100 words, lectures differing by 2 points",
     "rate": 0.05, "spread": 0.02, "sizes": (700, 5200)},
    {"made_up": "long lectures, 5 in 100, differing by 3.5 points: a few far worse than the rest",
     "rate": 0.05, "spread": 0.035, "sizes": (700, 5200)},
    {"made_up": "a few hundred words a lecture, 30 in 100, differing by 10 points",
     "rate": 0.30, "spread": 0.10, "sizes": (130, 350)},
    {"made_up": "12 to 240 words a lecture, 22 in 100, differing by 12 points",
     "rate": 0.22, "spread": 0.12, "sizes": (12, 240)},
)
MADE_UP_LECTURES = (3, 6, 10)
STOP_WORDS = 4          # words in a made-up stop
BURST = 4.0             # how alike the stops of one made-up lecture are; lower is burstier


def plural(count: int, word: str) -> str:
    return f"{count:,} {word}" + ("" if count == 1 else "s")


def interval(units: list[tuple[int, int]], level: float = LEVEL) -> dict:
    """The rate over lectures given as (errors, words), and its interval with the lecture as unit.

    A lecture with no words of the language is not one of its lectures.
    """
    units = [(errors, words) for errors, words in units if words > 0]
    errors, words, n = sum(e for e, _ in units), sum(w for _, w in units), len(units)
    figure = {"rate": None, "rate_reason": None, "low": None, "high": None,
              "interval_reason": None, "level": level, "errors": errors, "words": words,
              "lectures": n}
    if words < MIN_WORDS:
        figure["rate_reason"] = figure["interval_reason"] = (
            f"too few words: {plural(words, 'word')}, and a rate needs {MIN_WORDS}")
        return figure
    rate = figure["rate"] = errors / words
    if n < MIN_LECTURES:
        figure["interval_reason"] = (f"too few lectures: {plural(n, 'lecture')}, and the spread "
                                     f"between lectures needs {MIN_LECTURES}")
        return figure
    if errors == 0:
        figure["interval_reason"] = ("no error was counted, so the spread between lectures "
                                     "cannot be measured")
        return figure
    # The spread of the rate, by leaving each lecture out in turn.
    without = [(errors - e) / (words - w) for e, w in units]
    centre = sum(without) / n
    spread = math.sqrt((n - 1) / n * sum((r - centre) ** 2 for r in without))
    reach = float(stats.t.ppf(0.5 + level / 2, n - 1)) * spread / rate
    figure["low"], figure["high"] = rate * math.exp(-reach), rate * math.exp(reach)
    return figure


def withheld(figure: dict, reason: str) -> dict:
    """The same counts with no rate and no interval, and why; its lowest is withheld too."""
    out = {**figure, "rate": None, "low": None, "high": None, "rate_reason": reason,
           "interval_reason": reason}
    if "awaiting_review" in figure:
        waiting = figure["awaiting_review"]
        out["awaiting_review"] = {**waiting,
                                  "if_all_accepted": withheld(waiting["if_all_accepted"], reason)}
    return out


def with_awaiting(units: list[tuple[int, int, int, set, int]], level: float = LEVEL) -> dict:
    """A figure over lectures given as (errors, words, errors awaiting review, the distinct pairs
    awaiting review, stops holding one), carrying what awaits review beside it: the errors, the
    distinct pairs and stops, and the same figure with every pair accepted."""
    units = [unit for unit in units if unit[1] > 0]
    figure = interval([(errors, words) for errors, words, *_ in units], level)
    lowest = interval([(errors - waiting, words) for errors, words, waiting, *_ in units], level)
    figure["awaiting_review"] = {
        "errors": sum(unit[2] for unit in units),
        "pairs": len(set().union(*(unit[3] for unit in units))),
        "stops": sum(unit[4] for unit in units),
        "if_all_accepted": lowest}
    return figure


def made_up_lectures(rng: np.random.Generator, *, lectures: int, rate: float, spread: float,
                     sizes: tuple[int, int]) -> list[tuple[int, int]]:
    """Lectures as (errors, words) whose true rate is `rate`.

    Each lecture has its own rate, drawn around `rate` with standard deviation `spread` and
    lopsided the way rates are (a beta distribution). Its length is drawn between `sizes`,
    evenly on a log scale. Inside a lecture errors come in bursts: each stop of four words has
    its own rate around the lecture's.
    """
    alike = rate * (1 - rate) / spread ** 2 - 1
    own = np.clip(rng.beta(rate * alike, (1 - rate) * alike, size=lectures), 1e-9, 1 - 1e-9)
    low, high = sizes
    stops = np.maximum(1, np.exp(rng.uniform(math.log(low), math.log(high), size=lectures))
                       .astype(int) // STOP_WORDS)
    width = int(stops.max())
    stop_rates = rng.beta(own[:, None] * BURST, (1 - own[:, None]) * BURST,
                          size=(lectures, width))
    wrong = rng.binomial(STOP_WORDS, stop_rates)
    wrong[np.arange(width)[None, :] >= stops[:, None]] = 0
    return [(int(e), int(k) * STOP_WORDS) for e, k in zip(wrong.sum(axis=1), stops)]


def check_interval(trials: int = 2000, seed: int = 20261208, level: float = LEVEL) -> list[dict]:
    """How often the interval holds a true rate set here, on made-up lectures.

    One row per kind of made-up lecture and number of lectures. `held_with_words_as_the_unit` is
    the same test of the usual interval that treats every word as a separate trial: it has to
    fail, or the made-up lectures are too alike to test anything. `held_without_the_logarithm`
    is the same spread and t value put either side of the rate itself.
    """
    z = float(stats.norm.ppf(0.5 + level / 2))
    rows = []
    for kind in MADE_UP:
        for lectures in MADE_UP_LECTURES:
            rng = np.random.default_rng([seed, lectures, int(kind["rate"] * 1000),
                                         int(kind["spread"] * 1000)])
            held = above = below = by_word = plain = given = 0
            widths = []

            for _ in range(trials):
                units = made_up_lectures(rng, lectures=lectures, rate=kind["rate"],
                                         spread=kind["spread"], sizes=kind["sizes"])
                figure = interval(units, level)
                if figure["low"] is not None:
                    given += 1
                    held += figure["low"] <= kind["rate"] <= figure["high"]
                    above += figure["high"] < kind["rate"]
                    below += figure["low"] > kind["rate"]
                    widths.append(figure["high"] - figure["low"])
                    # log(high / rate) is t times the spread over the rate.
                    reach = figure["rate"] * math.log(figure["high"] / figure["rate"])
                    plain += abs(figure["rate"] - kind["rate"]) <= reach
                errors, words = sum(e for e, _ in units), sum(w for _, w in units)
                rate = errors / words
                by_word += abs(rate - kind["rate"]) <= z * math.sqrt(rate * (1 - rate) / words)
            rows.append({
                "made_up": kind["made_up"], "true_rate": kind["rate"],
                "lectures_differ_by": kind["spread"], "words_a_lecture": list(kind["sizes"]),
                "lectures": lectures, "trials": trials, "intervals_given": given,
                "claimed": level, "held": round(held / given, 3) if given else None,
                "true_rate_above_the_interval": round(above / given, 3) if given else None,
                "true_rate_below_the_interval": round(below / given, 3) if given else None,
                "usual_width": round(float(np.median(widths)), 4) if widths else None,
                "held_without_the_logarithm": round(plain / given, 3) if given else None,
                "held_with_words_as_the_unit": round(by_word / trials, 3)})
    return rows



def read_tables(folder: Path) -> dict:
    """The tables of one export, with the hash of each file read. Refuses a folder that is not whole."""
    missing = [name for name in TABLES_READ if not (folder / name).exists()]
    if missing:
        raise ValueError(f"refused - {folder} is not a folder of results tables: it has no "
                         f"{', '.join(missing)}; make them with scripts.eval_tables")
    data = {name: (folder / name).read_bytes() for name in TABLES_READ}
    rows = lambda name: [json.loads(line) for line in data[name].decode("utf-8").splitlines()
                         if line.strip()]
    tables = {"stops": rows("stops.jsonl"), "lectures": rows("lectures.jsonl"),
              "manifest": json.loads(data["manifest.json"].decode("utf-8")),
              "hashes": {name: hashlib.sha256(content).hexdigest()
                         for name, content in data.items()}}
    stated = tables["manifest"].get("rows", {})
    for name, key in (("stops.jsonl", "stops"), ("lectures.jsonl", "lectures")):
        if stated.get(key) != len(tables[key]):
            raise ValueError(f"refused - {name} holds {len(tables[key])} rows and its manifest "
                             f"says {stated.get(key)}; the tables are not the ones it describes")
    return tables


def check_asked_whole(lecture: str, stops: list[dict]) -> None:
    """Refuse a lecture whose agreed pieces look sampled.

    A package that samples holds at most `MIN_AGREEMENT` agreed pieces, or one for every
    `AGREEMENT_EVERY` disagreements (`scripts.review_package.build`). One that asks every agreed
    piece holds far more. Only then does every stop have chance 1, which is what lets this
    module add stops up without weights.
    """
    agreed = sum(1 for row in stops if row["kind"] == "agreement-sample")
    differing = sum(1 for row in stops if row["kind"] == "word-disagreement")
    if agreed <= max(MIN_AGREEMENT, -(-differing // AGREEMENT_EVERY)):
        raise ValueError(
            f"refused - {lecture}: it asks {plural(agreed, 'agreed piece')} beside "
            f"{plural(differing, 'disagreement')}, which is what a package that samples its "
            "agreed pieces holds. A sampled piece stands for pieces nobody was asked, and the "
            "tables do not carry each stop's chance of being asked, so its words cannot be "
            "added up here")


# Per lecture and language: what the stop rows must add up to in `lectures.jsonl`.
ADDS_UP = ("stops_total", "words_heard", "lecturer_el_words", "lecturer_el_errors",
           "lecturer_el_errors_import", "lecturer_el_errors_strict", "lecturer_el_forgiven",
           "lecturer_awaiting_errors", "not_lecturer_stops",
           "timing_in_doubt_stops", "timing_in_doubt_words", "sent_back_stops",
           "sent_back_words")


def check_adds_up(stops: list[dict], lectures: list[dict]) -> None:
    """Refuse tables whose stop rows do not add up to their lecture rows."""
    mine: dict[tuple[str, str], dict] = {}
    for row in stops:
        tally = mine.setdefault((row["lecture"], row["counted_as"]),
                                dict.fromkeys((*ADDS_UP, "words_asked"), 0))
        settled = row["settled"] is not None
        tally["stops_total"] += 1
        tally["words_asked"] += row["words_asked"]
        tally["words_heard"] += row["words_settled"] or 0
        tally["timing_in_doubt_stops"] += bool(row["timing_in_doubt"])
        tally["timing_in_doubt_words"] += (row["words_settled"] or 0) if row["timing_in_doubt"] else 0
        tally["not_lecturer_stops"] += settled and row["counts_in"] == "not-lecturer"
        if settled and row["counts_in"] == "sent-back":
            tally["sent_back_stops"] += 1
            tally["sent_back_words"] += row["words_settled"]
        if settled and row["el_errors"] is not None:
            where = f"refused - {row['lecture']} stop {row['stop']}: "
            forgiven = sum(piece["errors"] for piece in row["forgiven"])
            if (row["el_errors_strict"] - row["el_errors_forgiven"] != row["el_errors"]
                    or forgiven != row["el_errors_forgiven"]):
                raise ValueError(f"{where}the strict count of {row['el_errors_strict']} less the "
                                 f"{row['el_errors_forgiven']} forgiven (pieces: {forgiven}) is "
                                 f"not the {row['el_errors']} charged")
            charged = sum(piece["errors"] for piece in row["charged"])
            if charged != row["el_errors"] or any(piece["label"] not in LABELS
                                                  for piece in row["charged"]):
                raise ValueError(f"{where}its charged pieces under their labels hold {charged} "
                                 f"errors, not the {row['el_errors']} charged")
            waiting = sum(piece["errors"] for piece in row["charged"] if piece["awaiting"])
            if waiting != row["el_errors_awaiting"]:
                raise ValueError(f"{where}its pieces awaiting review hold {waiting} errors, not "
                                 f"the {row['el_errors_awaiting']} it says")
        if settled and row["counts_in"] == "lecturer" and row["el_errors"] is not None:
            tally["lecturer_el_words"] += row["words_settled"]
            tally["lecturer_el_errors"] += row["el_errors"]
            tally["lecturer_el_errors_import"] += row["el_errors_import"]
            tally["lecturer_el_errors_strict"] += row["el_errors_strict"]
            tally["lecturer_el_forgiven"] += row["el_errors_forgiven"]
            tally["lecturer_awaiting_errors"] += row["el_errors_awaiting"]
    theirs = {(row["lecture"], row["language"]): row for row in lectures}
    for key in sorted(set(mine) - set(theirs)):
        raise ValueError(f"refused - {key[0]}: the stop table has {key[1]} stops and the "
                         "lecture table has no row for them")
    for (lecture, language), row in theirs.items():
        tally = mine.get((lecture, language), dict.fromkeys((*ADDS_UP, "words_asked"), 0))
        wrong = [f"{field} (stops {tally[field]}, lecture row {row[field]})"
                 for field in ADDS_UP if tally[field] != row[field]]
        if tally["words_asked"] != row["words_total"] - row["words_unasked"]:
            wrong.append(f"words asked (stops {tally['words_asked']}, lecture row "
                         f"{row['words_total'] - row['words_unasked']})")
        if wrong:
            raise ValueError(f"refused - {lecture}, {language}: the stop rows do not add up to "
                             f"the lecture row for {'; '.join(wrong)}")


def tape(stops: list[dict], answered) -> dict:
    """Where on the tape the answers of one lecture stop: every stop of it, whatever its language."""
    ordered = sorted(stops, key=lambda row: (row["start"], row["stop"]))
    last = max((k for k, row in enumerate(ordered) if answered(row)), default=None)
    unanswered = [k for k, row in enumerate(ordered) if not answered(row)]
    minute = lambda row: round(row["start"] / 60, 1)
    return {"stops": len(ordered), "unanswered": len(unanswered),
            "unanswered_after_the_last_answered": sum(1 for k in unanswered
                                                      if last is None or k > last),
            "last_answered_minute": None if last is None else minute(ordered[last]),
            "last_stop_minute": minute(ordered[-1])}


def leaves_out(name: str, words: dict, outside: dict, part: list[dict], owner_trial: str) -> list[str]:
    """What a language's figure leaves out, in sentences that carry their counts."""
    total = words["in_the_lectures"]
    share = lambda count: f"{count / total:.0%}" if total else "none"
    said = []
    if words["no_stop_asks_about"]:
        said.append(
            f"{plural(words['no_stop_asks_about'], 'word')} of the published text "
            f"({share(words['no_stop_asks_about'])} of the {name.title()} words in these lectures) are "
            "in no stop. Nobody was asked about them, so nobody heard them. They are not "
            "counted as right. The tables do not say why each was left unasked.")
    nothing = outside["nothing_settled"]
    if nothing["stops"]:
        said.append(
            f"{plural(words['in_stops_with_nothing_settled'], 'word')} are in "
            f"{plural(nothing['stops'], 'stop')} where nothing is settled: "
            f"{nothing['unanswered']:,} nobody has answered, and {nothing['answered_without_text']:,} "
            "answered in a way that settles no text."
            + (f" {plural(len(part), 'lecture')} with {name.title()} words "
               f"{'is' if len(part) == 1 else 'are'} answered only in part, "
               "and their unheard part is not estimated from the part heard." if part else ""))
    if owner_trial == "leave-out" and words["left_out_as_the_owners_trial"]:
        said.append(f"{plural(words['left_out_as_the_owners_trial'], 'word')} were answered only "
                    "in the owner's trial runs of the app and are left out.")
    elsewhere = outside["not_the_lecturer"]
    if elsewhere["stops"]:
        said.append(
            f"{plural(elsewhere['stops'], 'stop')} {'was' if elsewhere['stops'] == 1 else 'were'} "
            "answered \"not the lecturer\" (another "
            f"person, noise or singing). The {plural(elsewhere['elevenlabs_words'], 'word')} "
            "ElevenLabs wrote there are neither charged to it nor counted as right.")
    doubt = outside["timing_in_doubt"]
    if doubt["stops"]:
        said.append(
            f"{plural(doubt['stops'], 'stop')} ({plural(doubt['words'], 'word')} heard) may have "
            "played other words than they asked about, so their answers are left out.")
    unheard = outside["not_played"]
    if unheard["stops"]:
        said.append(
            f"{plural(unheard['stops'], 'stop')} ({plural(unheard['words'], 'word')} settled) "
            "have no record that their audio was played: nothing played on their own screen in "
            "any answer, and they lie in no clip of the stop answered just before that played "
            "far enough to reach them. They are left out, to go back to the same reviewer.")
    back = outside["sent_back"]
    if back["stops"]:
        said.append(
            f"{plural(back['stops'], 'stop')} ({plural(back['words'], 'word')} settled) "
            f"{'was' if back['stops'] == 1 else 'were'} answered \"both are right\" where the two "
            "texts differ by more than spelling. They are sent back to the same reviewer and "
            "left out until answered again.")
    if words["no_elevenlabs_version"]:
        said.append(f"{plural(words['no_elevenlabs_version'], 'word')} were heard in stops that "
                    "show no ElevenLabs version, so ElevenLabs is not compared there.")
    said.append("Speech that neither text wrote down was never put to anyone. An ElevenLabs "
                "error there is in no count.")
    said.append("Each stop was answered by one person. How often a reviewer is wrong has not "
                "been measured, and the interval does not include it.")
    return said


def estimate(tables: dict, *, owner_trial: str, claim: str, check: list[dict] | None = None,
             now: str | None = None) -> dict:
    """The figures per language from one set of tables. Nothing is written.

    `owner_trial` says whether the owner's trial answers `count` or are to `leave-out`; `claim`
    is `these-lectures` or `archive`. `check` is the table from `check_interval`.
    """
    if owner_trial not in OWNER_TRIAL:
        raise ValueError(f"refused - the owner's trial answers must be one of {OWNER_TRIAL}, "
                         f"not {owner_trial!r}; it is Mukul's decision and has no default")
    if claim not in CLAIMS:
        raise ValueError(f"refused - the claim must be one of {CLAIMS}, not {claim!r}; it is "
                         "Mukul's decision and has no default")
    manifest = tables["manifest"]
    if manifest.get("schema") != TABLES_FORMAT:
        raise ValueError(f"refused - these tables are {manifest.get('schema')} and this "
                         f"estimator reads {TABLES_FORMAT}")
    stops, lecture_rows = tables["stops"], tables["lectures"]
    check_adds_up(stops, lecture_rows)
    by_lecture: dict[str, list[dict]] = {}
    for row in stops:
        by_lecture.setdefault(row["lecture"], []).append(row)
    for lecture, rows in by_lecture.items():
        check_asked_whole(lecture, rows)

    left_out = lambda row: owner_trial == "leave-out" and bool(row["trial_answer"])
    answered = lambda row: row["state"] in DONE and not left_out(row)
    counts = lambda row: row["settled"] is not None and not left_out(row)
    tapes = {lecture: tape(rows, answered) for lecture, rows in by_lecture.items()}

    entries = []
    for name in LANGUAGES:
        rows = [row for row in lecture_rows if row["language"] == name]
        if not rows:
            continue
        lectures, units, whole_units, accepted_units, part = [], [], [], [], []
        both = {"stops": 0, "stops_charging_an_error": 0, "errors": 0}
        charged = dict.fromkeys(LABELS, 0)
        words = dict.fromkeys(("in_the_lectures", "in_the_figure", "in_the_figure_from_the_owners_trial",
                               "no_elevenlabs_version", "timing_in_doubt", "not_played",
                               "sent_back",
                               "in_stops_with_nothing_settled", "left_out_as_the_owners_trial",
                               "no_stop_asks_about"), 0)
        elsewhere = {"stops": 0, "elevenlabs_words": 0}
        doubt = {"stops": 0, "answered": 0, "words": 0, "elevenlabs_errors": 0}
        unheard = {"stops": 0, "words": 0, "elevenlabs_errors": 0}
        back = {"stops": 0, "words": 0, "elevenlabs_errors": 0}
        forgiven = dict.fromkeys(("stops", "errors", *FORGIVEN_KINDS), 0)
        nothing = {"stops": 0, "unanswered": 0, "answered_without_text": 0}
        for row in rows:
            mine = [stop for stop in by_lecture.get(row["lecture"], [])
                    if stop["counted_as"] == name]
            errors = heard = accepted = 0
            # Stops in the figure: all of them, and those not answered "both are right".
            inside, off_both = [], []
            for stop in mine:
                asked, settled = stop["words_asked"], stop["words_settled"] or 0
                if stop["timing_in_doubt"]:
                    doubt["stops"] += 1
                if left_out(stop):
                    words["left_out_as_the_owners_trial"] += asked
                elif not counts(stop):
                    words["in_stops_with_nothing_settled"] += asked
                    nothing["stops"] += 1
                    nothing["answered_without_text" if answered(stop) else "unanswered"] += 1
                elif stop["counts_in"] == "timing-in-doubt":
                    words["timing_in_doubt"] += settled
                    doubt["answered"] += 1
                    doubt["words"] += settled
                    doubt["elevenlabs_errors"] += stop["el_errors"] or 0
                elif stop["counts_in"] == "not-played":
                    words["not_played"] += settled
                    unheard["stops"] += 1
                    unheard["words"] += settled
                    unheard["elevenlabs_errors"] += stop["el_errors"] or 0
                elif stop["counts_in"] == "not-lecturer":
                    elsewhere["stops"] += 1
                    elsewhere["elevenlabs_words"] += stop["el_errors"] or 0
                elif stop["counts_in"] == "sent-back":
                    words["sent_back"] += settled
                    back["stops"] += 1
                    back["words"] += settled
                    back["elevenlabs_errors"] += stop["el_errors"] or 0
                elif stop["counts_in"] != "lecturer":
                    raise ValueError(f"refused - {stop['lecture']} stop {stop['stop']} counts in "
                                     f"{stop['counts_in']!r}, which this estimator does not know; "
                                     "it is never taken as the lecturer's")
                elif stop["el_errors"] is None:
                    words["no_elevenlabs_version"] += settled
                else:
                    errors += stop["el_errors"]
                    heard += settled
                    inside.append(stop)
                    forgiven["stops"] += stop["el_errors_forgiven"] > 0
                    forgiven["errors"] += stop["el_errors_forgiven"]
                    for piece in stop["forgiven"]:
                        forgiven[piece["kind"]] += piece["errors"]
                    for piece in stop["charged"]:
                        charged[piece["label"]] += piece["errors"]
                    if stop["answer"] == "both-right":
                        accepted += stop["el_errors"]
                        both["stops"] += 1
                        both["stops_charging_an_error"] += stop["el_errors"] > 0
                    else:
                        off_both.append(stop)
                    words["in_the_figure_from_the_owners_trial"] += (
                        settled if stop["trial_answer"] else 0)
            words["in_the_lectures"] += row["words_total"]
            words["in_the_figure"] += heard
            words["no_stop_asks_about"] += row["words_unasked"]
            where = tapes.get(row["lecture"])
            whole = where is not None and where["unanswered"] == 0
            waiting = lambda chosen: (sum(stop["el_errors_awaiting"] for stop in chosen),
                                      awaiting_pairs(chosen),
                                      sum(1 for stop in chosen if stop["el_errors_awaiting"]))
            unit = (errors, heard, *waiting(inside))
            units.append(unit)
            accepted_units.append((errors - accepted, heard, *waiting(off_both)))
            both["errors"] += accepted
            if whole:
                whole_units.append(unit)
            elif heard:
                part.append(row)
            lectures.append({
                "lecture": row["lecture"], "title": row["title"],
                "answered": "whole" if whole else "part", "tape": where,
                "errors": errors, "words": heard,
                "rate": round(errors / heard, 4) if heard >= MIN_WORDS else None,
                "rate_reason": None if heard >= MIN_WORDS else
                f"too few words: {plural(heard, 'word')}, and a rate needs {MIN_WORDS}",
                "awaiting_errors": unit[2], "awaiting_pairs": len(unit[3]),
                "rate_if_all_accepted": round((errors - unit[2]) / heard, 4)
                if heard >= MIN_WORDS else None,
                "words_in_the_lecture": row["words_total"],
                "share_in_the_figure": round(heard / row["words_total"], 3)
                if row["words_total"] else 0.0})
        placed = sum(count for key, count in words.items()
                     if key not in ("in_the_lectures", "in_the_figure_from_the_owners_trial"))
        if placed != words["in_the_lectures"]:
            raise ValueError(f"refused - {name}: the words of the lectures ({words['in_the_lectures']}) "
                             f"are not the sum of the places they were put ({placed})")
        words["share_in_the_figure"] = (round(words["in_the_figure"] / words["in_the_lectures"], 3)
                                        if words["in_the_lectures"] else 0.0)
        figure, whole_only = with_awaiting(units), with_awaiting(whole_units)
        if_accepted = with_awaiting(accepted_units)
        reason = NO_RATE.get(name) or (NO_ARCHIVE if claim == "archive" else None)
        if reason:
            figure, whole_only = withheld(figure, reason), withheld(whole_only, reason)
            if_accepted = withheld(if_accepted, reason)
        for row in lectures:
            rest = figure["words"] - row["words"]
            row["rate_without_it"] = (round((figure["errors"] - row["errors"]) / rest, 4)
                                      if figure["rate"] is not None and rest >= MIN_WORDS else None)
        outside = {"not_the_lecturer": elsewhere, "timing_in_doubt": doubt,
                   "not_played": unheard, "sent_back": back, "nothing_settled": nothing}
        entries.append({
            "language": name, "figure": figure, "whole_lectures_only": whole_only,
            "forgiven": forgiven, "charged": charged,
            "answered_both_are_right": {**both, "figure_if_not_errors": if_accepted},
            "pass_mark": None, "pass_mark_reason": NO_PASS_MARK.get(name, PASS_MARK_NOT_SET),
            "words": words, "outside_the_figure": outside,
            "leaves_out": leaves_out(name, words, outside, part, owner_trial),
            "lectures": lectures})

    rules = manifest.get("rules", {})
    word_list = manifest.get("inputs", {}).get("word_list")
    return {
        "schema": FORMAT, "export": manifest.get("export"), "trial": manifest.get("trial"),
        "made_at": now,
        "tables": {name: tables["hashes"][name] for name in TABLES_READ},
        "code": {CODE_FILE: code_sha256(REPO / CODE_FILE)},
        "rules": {
            "claim": claim, "owner_trial_answers": owner_trial,
            "unknown_stops_counted_as_heard": rules.get("unknown_stops_counted_as_heard"),
            "trial_ids": rules.get("trial_ids"),
            "trial_ids_confirmed": rules.get("trial_ids_confirmed"),
            "error": "what the tables charge (el_errors, tables 0.5, strict first): every "
                     "difference left after the scorer's normalisation, less the word list at "
                     "every stop and a word just outside a 'both fine' stop that the other text "
                     "wrote identically; no scorer allowance and no other rule forgives",
            "word_list": word_list,
            "rate": "total errors over total words said, added up over lectures; each stop "
                    "counts once and no lecture is scaled up",
            "interval": "the lecture is the unit; spread by leaving each lecture out in turn; "
                        "t with lectures minus one degrees of freedom, on the log of the rate",
            "level": LEVEL, "minimum_words_for_a_rate": MIN_WORDS,
            "minimum_lectures_for_an_interval": MIN_LECTURES},
        "reading": {
            "rate": "ElevenLabs's errors over the lecturer's words a person heard, in the "
                    "lectures of these tables. A count, not a sample.",
            "interval": "How far the rate would move had other lectures of the same kind been "
                        "reviewed. Not a statement about the archive, and it knows nothing of "
                        "reviewer error.",
            "part_answered_lectures": "A lecture answered in part counts for the words heard in "
                                      "it and is not scaled up. whole_lectures_only is the same "
                                      "figure without those lectures.",
            "forgiven": "Differences taken off the strict count, by kind: listed (the word "
                        "list, spellings a person accepted) and window (a word the other text "
                        "wrote identically just outside a 'both fine' stop). Not charged.",
            "charged": "The charged errors by the sorter's label: spelling, joined and english "
                       "(an ordinary English word on one side) look alike; different and "
                       "one-text do not. A label forgives nothing.",
            "awaiting_review": "On every figure: the charged errors a person could accept into "
                               "the word list (labelled spelling, joined or english, and read as "
                               "the same word by the verse finder), their distinct pairs and "
                               "stops, and if_all_accepted, the same figure with every one of "
                               "them accepted: the lowest the word list could take it.",
            "answered_both_are_right": "At a stop answered \"both are right\" the import settles "
                                       "the published words, so ElevenLabs's own wording there "
                                       "is counted as an error although the reviewer accepted "
                                       "it. errors is what is still charged there. "
                                       "figure_if_not_errors is the same figure with those "
                                       "taken off too and nothing else changed."},
        "interval_check": check,
        "languages": entries}


def serialise(result: dict) -> bytes:
    return (json.dumps(result, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def made_from(result: dict) -> dict:
    """What decides an estimate: the tables, the decisions and rules, and the code."""
    return {"tables": result.get("tables"), "rules": result.get("rules"),
            "code": result.get("code")}


def write(result: dict, folder: Path, replace: bool = False) -> Path:
    """Write the estimate beside its tables, refusing to put it over one made differently."""
    target = folder / FILE
    if target.exists() and not replace:
        try:
            before = made_from(json.loads(target.read_text(encoding="utf-8")))
        except ValueError:
            raise ValueError(f"refused - {target} is not a readable estimate; give --replace to "
                             "write over it") from None
        after = made_from(result)
        changed = [key for key in after if before[key] != after[key]]
        if changed:
            raise ValueError(f"refused - {target} holds an estimate made differently (what "
                             f"differs: {', '.join(changed)}); give --replace to write over it")
    target.write_bytes(serialise(result))
    return target


def percent(value: float | None) -> str:
    return "    -" if value is None else f"{100 * value:5.1f}"


def print_check(rows: list[dict]) -> None:
    print(f"the interval on made-up lectures whose true rate is set ({rows[0]['trials']} sets "
          "of lectures a row):")
    print(f"  {'lectures':>8} {'claims':>6} {'held':>6} {'true rate above':>15} "
          f"{'below':>6} {'usual width':>11} {'no logarithm':>12} {'words as the unit':>18}"
          "   made-up lectures")
    for row in rows:
        print(f"  {row['lectures']:8} {percent(row['claimed'])}% {percent(row['held'])}% "
              f"{percent(row['true_rate_above_the_interval']):>14}% "
              f"{percent(row['true_rate_below_the_interval'])}% "
              f"{percent(row['usual_width']):>8} pt "
              f"{percent(row['held_without_the_logarithm']):>11}% "
              f"{percent(row['held_with_words_as_the_unit']):>17}%"
              f"   {row['made_up']}")


def rate_text(figure: dict) -> str:
    """A figure's rate and interval, or why there is none."""
    if figure["rate"] is None:
        return f"no rate: {figure['rate_reason']}"
    if figure["low"] is None:
        return f"{100 * figure['rate']:.2f}%; no interval: {figure['interval_reason']}"
    return (f"{100 * figure['rate']:.2f}%, interval {100 * figure['low']:.2f}% to "
            f"{100 * figure['high']:.2f}%")


def awaiting_text(figure: dict) -> str:
    """The line that goes beside every figure: what awaits review, and how low it could go."""
    waiting = figure["awaiting_review"]
    lowest = waiting["if_all_accepted"]
    return (f"awaiting review: {waiting['errors']:,} errors in "
            f"{plural(waiting['pairs'], 'distinct pair')} at {plural(waiting['stops'], 'stop')}; "
            f"if every pair were accepted: {rate_text(lowest)} ({lowest['errors']:,} errors)")


def print_figures(result: dict) -> None:
    rules = result["rules"]
    print(f"export {result['export']}{' (TRIAL)' if result['trial'] else ''}; claim: "
          f"{rules['claim']}; the owner's trial answers: {rules['owner_trial_answers']}; unknown "
          f"stops counted as heard: {rules['unknown_stops_counted_as_heard']}")
    for entry in result["languages"]:
        print()
        both = entry["answered_both_are_right"]
        for title, figure in (("", entry["figure"]),
                              ("  whole lectures only: ", entry["whole_lectures_only"]),
                              (f"  if the {both['errors']:,} errors at \"both are right\" stops "
                               "are not errors: ", both["figure_if_not_errors"])):
            line = (f"{figure['errors']:,} errors in {figure['words']:,} words, "
                    f"{plural(figure['lectures'], 'lecture')}")
            print(f"{title or entry['language'].upper() + ': '}{rate_text(figure)} ({line})")
            print(f"    {awaiting_text(figure)}")
        words = entry["words"]
        print(f"  in the figure: {words['in_the_figure']:,} of {words['in_the_lectures']:,} words "
              f"in these lectures ({words['share_in_the_figure']:.1%})")
        for row in entry["lectures"]:
            where = row["tape"]
            note = "" if row["answered"] == "whole" else (
                f"  PART: {where['unanswered']} of {where['stops']} stops unanswered, "
                f"{where['unanswered_after_the_last_answered']} after the last answered one "
                f"(minute {where['last_answered_minute']} of {where['last_stop_minute']})")
            rate = "    -  " if row["rate"] is None else f"{100 * row['rate']:6.2f}%"
            rest = ("" if row["rate_without_it"] is None
                    else f"without it {100 * row['rate_without_it']:5.2f}%")
            lowest = ("" if row["rate_if_all_accepted"] is None
                      else f", lowest {100 * row['rate_if_all_accepted']:.2f}%")
            print(f"    {rate} {row['errors']:5} / {row['words']:5}  {row['lecture'][:40]:40} "
                  f"{rest:18} awaiting review {row['awaiting_errors']} in "
                  f"{plural(row['awaiting_pairs'], 'pair')}{lowest}{note}")
        for sentence in entry["leaves_out"]:
            print(f"  - {sentence}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("tables", nargs="?", help="a folder of results tables; default is the "
                        "newest under data/reference/review/eval/")
    parser.add_argument("--owner-trial", choices=OWNER_TRIAL,
                        help="whether the owner's trial answers count for measuring")
    parser.add_argument("--claim", choices=CLAIMS, help="what the figure is a claim about")
    parser.add_argument("--check-interval", action="store_true",
                        help="only test the interval on made-up lectures and print the table")
    parser.add_argument("--trials", type=int, default=2000,
                        help="sets of made-up lectures per row of the interval's test")
    parser.add_argument("--replace", action="store_true",
                        help="write over an estimate made from other tables, rules or code")
    args = parser.parse_args(argv)
    if args.check_interval:
        print_check(check_interval(args.trials))
        return 0
    if not args.owner_trial or not args.claim:
        print("refused - give --owner-trial and --claim; both are Mukul's decisions and neither "
              "has a default", file=sys.stderr)
        return 2
    folders = sorted(path for path in EVAL.glob("*") if path.is_dir())
    folder = Path(args.tables) if args.tables else (folders[-1] if folders else None)
    if folder is None or not folder.is_dir():
        print("no folder of results tables found; make one with scripts.eval_tables",
              file=sys.stderr)
        return 2
    try:
        tables = read_tables(folder)
        check = check_interval(args.trials)
        result = estimate(tables, owner_trial=args.owner_trial, claim=args.claim, check=check,
                          now=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        target = write(result, folder, replace=args.replace)
    except ValueError as refusal:
        print(refusal, file=sys.stderr)
        return 2
    print_check(check)
    print()
    print_figures(result)
    print(f"\nwritten to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
