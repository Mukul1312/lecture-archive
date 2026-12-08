# A whole-lecture view: MeetEval or our own page (2026-12-08)

**The question.** Using the evaluation app on 8 December, Mukul asked four things:

1. The app is built around stops. Should it also show a whole lecture with its transcript,
   showing where each stop lies, how long it is and what is wrong? Stops can carry errors that
   cannot be seen one stop at a time.
2. Stop #0083 of the Arrival address ("No Question of Disappointment and Pessimism in
   Mahaprabhu"): does "What was said" cover only the bold word the reviewer judged, or the whole
   sentence the lecturer spoke there?
3. The stop panel's "Its neighbours on the tape" list: it is not clear what to do with it.
4. Is MeetEval's viewer worth installing, with a C++ compiler if needed, or should we build our
   own view, taking what we need from MeetEval's code?

## The answer

1. **A stop measures only its bold words.** #0083 settles one word, "disheartened". The rest of
   the sentence is settled by seven neighbouring stops, each with its own answer. The stop panel
   does not say this, and it hides the context the reviewer saw.
2. **Yes, a whole-lecture view is needed, because some errors exist only between stops.** At
   4:41 in the same lecture, three overlapping stops count "you have" twice. ElevenLabs is
   charged 2 errors it did not make, and the published text 5 where a fair count is 2. Each of
   the three answers is right on its own.
3. **The neighbours list is not that view.** It breaks the sentence into one row per stop, shows
   only ElevenLabs's words, hides the answers, and does nothing when clicked.
4. **Build our own Lecture page, not MeetEval.** MeetEval's live examples were opened and used in
   Chrome and its source was read. It is built to judge a recogniser against a complete correct
   transcript: it matches words itself, shows one word per box down the page, and one system per
   page. We have settled pieces with gaps between them, and our measure is the reviewers'
   answers. Installing it would not change any of that.
5. **Take three ideas from MeetEval** (MIT licence): a whole-lecture error strip with a draggable
   selection, a page address that remembers the view, and lines joining matched words where the
   word order differs.

Mukul agreed with this reading on 8 December and asked for it to be written down before
anything is built. **Nothing here is built.** The decisions are in the last section.

## 1. What a stop measures: #0083

The review package (`v2.json` for this lecture) gives each stop its words to judge and six words
of context on each side, from each transcript. The review app shows the words to judge in bold.
For #0083 the reviewer saw:

| Transcript | Six words before | **Judged** | Six words after |
|---|---|---|---|
| Published | it; therefore you feel disappointed and | **pessimistic.** | But there is no question of |
| ElevenLabs | Therefore, you feel yourself disappointed and | **disheartened.** | But there is no question of |

The clip plays from 4:46.2 to 4:52.9, three seconds either side of the judged word, so the
reviewer hears the whole sentence. The answer was `chose-version`: the reviewer (Mukul, an
owner's trial answer) picked ElevenLabs's bold word. The stop table records `words_asked = 1`:
ElevenLabs has 0 errors here and the published text 1.

**The rest of the sentence is settled by its neighbours.** In tape order:

| Stop | What was said (settled) | Kind | Answer | Published wrote |
|---|---|---|---|---|
| 0224 | you feel | agreement-sample | confirmed | the same |
| 0082 | yourself | word-disagreement | chose ElevenLabs | nothing |
| 0225 | disappointed and | agreement-sample | confirmed | the same |
| **0083** | **disheartened.** | word-disagreement | chose ElevenLabs | "pessimistic." |
| 0226 | But there is no question of | agreement-sample | confirmed | the same |
| 0227 | disappointment | agreement-sample | confirmed | the same |
| 0084 | and | word-disagreement | chose ElevenLabs | "or" |
| 0228 | pessimism in | agreement-sample | confirmed | the same |

So the whole sentence was heard and counted, in eight pieces. Over the whole lecture, the lecture
table counts 879 English words: 728 heard and 151 never asked about.

**What the stop panel gets wrong.** Its heading "What was said (settled)" shows "disheartened."
alone. It does not say that this is only the judged part, and it drops the context the reviewer
saw while answering. Anyone reading the panel can reasonably think the stop covers one word of a
sentence nobody checked, when the sentence was checked piece by piece.

## 2. Errors that exist only between stops: 4:41

He says "You have just to catch it". ElevenLabs wrote exactly that. The published text has "You
just have to catch it", two words swapped. The stops cut this into three overlapping pieces:

| Stop | Answered by | Judged (bold) | Answer | Settled | Charged to ElevenLabs | Charged to published |
|---|---|---|---|---|---:|---:|
| 0080 | Mukul | ElevenLabs "You have", published nothing | chose ElevenLabs | You have | 0 | 2 |
| 0081 | Mukul | published "have", ElevenLabs nothing | chose ElevenLabs (no word here) | (nothing) | 0 | 1 |
| 0221 | reviewer-04 | "just" in both (an agreement sample) | typed a fix | you have just | 2 | 2 |

The reviewer at 0221 was asked about "just" and typed the words heard around it, "you have just",
which 0080 already settles. Each answer is right on its own terms. Added up:

- **ElevenLabs is charged 2 missing words at 0221.** A fair count is 0: it wrote them, as 0080
  shows.
- **The published text is charged 5.** A fair count is 2, for the two swapped words.

This is a second case of the double count measured in the plan's section 2h, where stop 0185
of the same lecture counts three missing words that its neighbours 0040 and 0186 also settle.
Section 2h put the English words counted twice this way between at least 19 and at most 150, out
of 1,340 English errors. Whether the import should stop counting them twice is Mukul's decision.
That fix belongs in the tables, not in the app. A whole-lecture view would show these cases; it
would not fix them.

**Other things only a whole-lecture view shows:**

- where the words nobody was asked about lie (151 in this lecture), and so where errors can still
  hide;
- stretches heard only inside a neighbouring stop's clip, or played by nobody;
- gaps the review never covered.

## 3. The neighbours list, and why it does not work

`views.tape_window` takes the three stops on each side of the open one, in tape order, and marks
each one's ElevenLabs words against what was said. `app.py` shows the result as "Its neighbours
on the tape", and only when a stop is opened from the tape (`tape_opened`). It fails four ways:

1. **It reads as fragments.** One row per stop, each with its own heading, so "you feel /
   yourself / disappointed and / disheartened." never reads as a sentence.
2. **It shows only ElevenLabs's words.** The published text's errors in the same sentence
   ("yourself" left out, "or" for "and") do not appear, so every row looks clean.
3. **It hides the answers.** Nothing says which rows were confirmed, chosen or typed.
4. **Its rows do nothing.** A row does not open its stop, so there is nothing to do with the
   list but read it.

## 4. MeetEval, looked at

**How.** On 8 December its live examples were opened in Chrome:

- the examples overview;
- one example in full: a 46-minute meeting (2,754 s, four speakers), where a segment was clicked
  and the audio button opened;
- the side-by-side comparison page.

The source was read too: its viewer (`visualize.py`, and `visualize.js` in part), its build file
(`setup.py`) and its package index page. The plan's section 7 had MeetEval as "second viewer B".
Section 2e recorded that `pip install` stopped after 34 seconds for want of a C++ compiler. Until
now its viewer had never been seen working.

### What it shows

- **At the top, two strips covering the whole recording.** One shows errors over time; the other
  shows who spoke when. Dragging a box on a strip chooses the stretch shown below.
- **Below, the chosen stretch.** Each speaker gets two columns, the reference (correct) text and
  the system's text, with one word per box and time running down the page. Thin lines join the
  words it matched.
- **Colours:** grey for correct, orange for a wrong word, blue for an added word, pink for a
  missed word.
- **Clicking a segment** fills a bar at the top with every field of that segment: its words,
  speaker, start, end, a small player for its `audio_path`, and its word count.
- **Whole-recording audio** needs a separate audio server: the audio button asks for one at
  `http://localhost:7777`.
- **Comparing two systems** puts two whole pages side by side, each at half width, kept in step.

### What its code establishes

| Fact | Evidence |
|---|---|
| It always matches the words itself | `get_visualization_data` calls `get_alignment`. The choices are `cp`, `tcp`, `tcorc`, `orc` and their greedy forms. A caller can pass a precomputed error rate, but the word matching still runs. No way to give it our own per-word labels was found |
| A system word with no reference beside it is counted as an added word, an error | `get_alignment` marks it `insertion` when the reference side is empty |
| One system per page | `AlignmentVisualization` takes one hypothesis. Its README shows two `-h` options, but the command line accepts one. The comparison page is `side_by_side_sync.html`, two pages kept in step by messages |
| Extra fields on a segment are shown | Seen in Chrome in the "Selected segment" bar |
| Viewing needs no internet | `d3` is fetched once from `cdn.jsdelivr.net` when a page is generated, cached, and written into the page |
| It needs a C++20 compiler on Windows | `setup.py` builds six Cython extensions under `meeteval/wer/matching/`, with `/std:c++20` on Windows. Version 0.4.3 (8 September 2025) is on the package index as source only, with no Windows wheel |

### Against what Mukul asked for

| What is needed | MeetEval | Our own Lecture page |
|---|---|---|
| Read the lecture like a transcript | One word per box, stacked down the page. Built for meetings with several speakers, so a single lecturer leaves most of the width empty | Running sentences |
| Errors from the reviewers' answers | It matches the words itself and counts its own errors, so it would give a third set of numbers that differs from our tables. The answers could only appear as text in the details bar | Each stop's own answer and its own errors, the same numbers as the tables |
| The words nobody was asked about (151 in this lecture) | Shown as added words, i.e. errors, unless they are cut out, and then they disappear | Shown in grey as "not checked" |
| Published and ElevenLabs together | One system per page; the comparison is two half-width pages | Both, with a switch for whose errors are marked |
| Open a stop and its answer | Not possible | Opens the side panel the app already has |
| Audio | A player per segment; the whole recording through a separate local server | The app already serves clips; the whole lecture's audio would need a route |
| Install | Microsoft's C++ Build Tools (several gigabytes), then the package | Nothing new |

The second row decides it. MeetEval's view only works against a complete correct transcript.
We have settled pieces with gaps, and the measure is what reviewers settled, stop by stop.

**What this does not settle.** MeetEval was not run on our data. What it would do with a lecture
comes from its source and its own examples. If Mukul still wants to see it with our data, there
are two ways:

- **Its in-browser notebook**, which needs nothing installed. The plan's rule is that it may be
  used only once it is shown to send nothing out, and that has not been checked.
- **The Build Tools and the package**, tried once or twice on one lecture.

Either is expected to confirm the table rather than change the decision.

## 5. Three ideas to take from MeetEval

1. **A whole-lecture error strip with a draggable selection.** The app's tape already plots
   errors over the lecture. MeetEval adds the selection: drag over the stretch where errors
   bunch, and the text below jumps there. For a 90-minute lecture this matters.
2. **The page address remembers the view.** MeetEval writes the selection into the address
   (`?selection=235-243`), so a link reopens exactly that place. A link to "Arrival address at
   4:41" could then be sent to a reviewer.
3. **Lines joining matched words, only where the order differs.** A swap like "You just have"
   against "You have just" is clear with two lines crossing and hard to see with marks alone. To
   be tried, not assumed.

## 6. The Lecture page, as proposed

**Where it lives.** The Tape page grows into it. The existing tape becomes the strip at the top,
and the running text appears below it, which is MeetEval's own arrangement. The Lectures page
keeps its two buttons. The stop panel loses the neighbours list and gains a link, "Read it in the
lecture", that opens the page at that stop.

**The strip.** The tape as now: errors per stop over the lecture, with the lanes for stops
outside the figure. Added: a draggable selection that sets the stretch shown below.

**The text.**

- **What was said**, as running sentences, for the selected stretch. Settled text where a stop
  settled it.
- **Each stop's words in a light outline**, so where a stop starts and ends can be seen.
  Hovering shows its number, time, length, answer and who answered.
- **A switch for whose errors are marked: Published or ElevenLabs.** The marks are the stop
  panel's own: written wrong, written but nothing said, said but not written.
- **Words nobody was asked about, in grey**, labelled "not checked". Their text comes from the
  package's transcript, which gives every published word its time and its stop. 149 of this
  lecture's 730 transcript words belong to no stop.
- **Overlapping stops in a red outline** that names them, so the 4:41 case shows itself.
- **Stretches outside the figure shaded and named:** not the lecturer, nobody played it, timing
  in doubt.

**Listening.** One player for the whole lecture. The stop being played is highlighted as it
plays, and clicking a word plays from there. The app serves clips now, not whole lectures, so
this needs a route for the lecture's own audio (the package names its listening copy). That is
to be checked.

**Clicking.** Any word opens its stop in the same side panel.

**The address** holds the lecture and the stretch, so a link reopens the same place.

**The stop panel's own fix (question 2).** Show the judged words in bold inside their context,
as the review app does, with one line under them: "This stop settles the bold words only. The
words before are settled by #0225, the words after by #0226."

**Tests**, in `views.py` as for the other pages: the running text puts every answered stop's
settled words in tape order; a stop's outline covers exactly its words; overlaps are found (0080,
0081 and 0221 at 4:41; 0185, 0040 and 0186); never-asked words come out grey; and the marks for
each system agree with the stop table's counts.

## 7. Decisions that are Mukul's

1. **Our own Lecture page rather than MeetEval.** Agreed in reading on 8 December; to confirm
   before building.
2. **The Tape page grows into the Lecture page**, or the Lecture page is a separate page with
   its own button.
3. **The running text is what was said**, with a switch for whose errors are marked.
4. **Words never asked about are shown, in grey.**
5. **The stop panel shows the judged words in their context**, and the neighbours list goes.
6. **Whether to still see MeetEval with our data**, and by which way.
7. **The double count itself**, a change to the tables, already open from section 2h.

## What this does not establish

- **MeetEval was not run on our data.** Its behaviour on a lecture is read from its source and
  its own examples.
- **`visualize.js` was read in part.** About 40,000 of its 122,788 characters were read
  directly. The per-segment player and the details bar were confirmed in Chrome; other details
  of the script were not.
- **Whether the in-browser notebook sends anything out** was not checked.
- **Only one lecture was examined stop by stop.** The size of the double count across lectures
  is section 2h's measurement, not a new one.
- **Whether the whole lecture's audio can be served** at a usable speed was not checked.

## Sources

**This repository** (main checkout, branch `import-counts-only-what-was-heard` at `9d786f8`):

| What | Where |
|---|---|
| Stop and lecture tables | `data/reference/review/eval/2026-12-07T161906Z/stops.jsonl`, `lectures.jsonl` |
| The review package for the Arrival address | `data/reference/review/packages/arrival-address-from-usa-no-question-of-disappointment-and-pessimism-in-mahaprabhu-s-line-bhubaneswar/v2.json`: stops `#0080`, `#0083` and `#0221`; `transcript.words` |
| The neighbours list | `scripts/eval_app/views.py`, `tape_window`; `scripts/eval_app/app.py`, `tape_window` and `tape_opened` |
| The double count, measured | `docs/plan-evaluation-dashboard-2026-11-29.md`, section 2h |
| MeetEval's earlier reading and install attempt | the same plan, sections 7 and 2e; [What to build the dashboard on](dashboard-options-2026-11-29.md) |

**MeetEval**, read on 8 December 2026:

| ID | Source | How it was read |
|---|---|---|
| S-L1 | Examples overview <https://fgnt.github.io/meeteval_viz/> | Opened in Chrome |
| S-L2 | DiPCo session S28, tcpWER <https://groups.uni-paderborn.de/nt/meeteval/icassp2024-demo/dipco_paderborn/S28_System_tcp.html?selection=235-243> | Opened in Chrome; a segment clicked, the audio button opened |
| S-L3 | Side-by-side comparison <https://groups.uni-paderborn.de/nt/meeteval/icassp2024-demo/side_by_side_sync.html?dipco_ntt/S28_System_tcp&dipco_paderborn/S28_System_tcp> | Opened in Chrome |
| S-L4 | `meeteval/viz/visualize.py` <https://raw.githubusercontent.com/fgnt/meeteval/main/meeteval/viz/visualize.py> | Read |
| S-L5 | `meeteval/viz/visualize.js` <https://raw.githubusercontent.com/fgnt/meeteval/main/meeteval/viz/visualize.js> | First 39,912 of 122,788 characters read |
| S-L6 | `setup.py` <https://raw.githubusercontent.com/fgnt/meeteval/main/setup.py> | Read in full |
| S-L7 | Repository README <https://github.com/fgnt/meeteval> | Read |
| S-L8 | Package index <https://pypi.org/project/meeteval/#files> | Read: 0.4.3, source only |
| S-L9 | A README for the viewer <https://github.com/fgnt/meeteval/blob/main/meeteval/viz/README.md> | Asked for; GitHub answered "File not found". There is no such file |

No web search was run. **Every link the fetching tools returned or were asked for** is in
[the link list](link-audit-lecture-view-2026-12-08.md), built by `link_audit.py` from this
session's records. It does not hold S-L1 to S-L3: those were opened in Chrome inside batched
browser steps, which the script does not read. Nothing else was opened in Chrome for this page.
