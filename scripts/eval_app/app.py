"""The evaluation's own pages, on this machine only: Overview, Lectures, Lecture, Stops and Errors.

    .venv-eval/Scripts/python.exe -m scripts.eval_app.app                 # the newest tables
    .venv-eval/Scripts/python.exe -m scripts.eval_app.app data/reference/review/eval/<export>
    .venv-eval/Scripts/python.exe -m scripts.eval_app.app --port 8060
    .venv-eval/Scripts/python.exe -m scripts.eval_app.app data/reference/review/eval-tables-0.3/2026-12-07T161906Z
                                                                          # tables 0.3, kept (plan 2s)

Tables 0.5 count strict first (plan 2s): every figure, the headline included, carries what
awaits review beside it (errors, distinct pairs, and the lowest the figure could go with every
pair accepted), and no page shows a figure without that line.

Runs in `.venv-eval`, which holds Dash. It reads one tables folder, the `estimate.json` beside it
and the stops' clips, and writes nothing. It listens on 127.0.0.1; every script and stylesheet
comes from this machine, and no response may be cached. What each page says comes from `views`,
which is tested; the layout here is checked by hand.

Before it serves anything it works out every settled stop's strict split from the texts the
tables store and refuses to start if one differs from the tables' own, because every mark, pair
and run on the pages comes from that alignment.

The look is a monitoring console's: a dark bar with the pages and the export, filters in one row
above what they scope, figures in tiles, one chart per question, and a stop opening in a panel
on the right so the list it came from stays in view. The panel closes on a click outside it,
on Escape or on its x (`assets/drawer.js`). Colours are the dataviz skill's checked
palette, one per language, always beside the language's name.

The Errors page opens with every lecture's errors, language by language (plan 2p): a row per
lecture, a column per language, each cell the strict alignment's wrong, missing and invented words
per word said on that language's own scale, with the figure's count as a tick. A cell opens its
lecture on the Lecture page where that language's errors are thickest.

The Lecture page is the tape grown into a reading view (plan 2j, decision 2): the tape is the
strip at the top, and under it the lecture runs as text, a stretch at a time, each stop's words
in an outline that opens the stop. Dragging across the strip (plotly's own select mode, across
only) chooses the stretch, up to `views.LONGEST`. The page's address holds the view
(`/lecture?lecture=<key>&marks=published&from=4:10&to=6:12`), so a link or a reload opens the
same place. Only another lecture adds a step to the browser's history; a move inside the
lecture replaces the step (`views.history_step`). While the stop panel is open the page keeps
clear of it, strip included.

Over the text a player plays the whole lecture (plan 2q): the reviewers' listening copy, served
from `/audio/<lecture>.mp3` once its SHA-256 is the one the package names, never the archive's
original, which browsers seek seconds off (`views.lecture_audio`). What it is saying is outlined
in the text and marked by a line on the strip, at the times the text carries and no others; the
text turns with it, and moving the stretch moves it to the stretch's start (`assets/listen.js`).
"""

import argparse
import importlib.util
import sys
from functools import lru_cache
from pathlib import Path
from urllib.parse import parse_qs

NEEDED = ("dash", "flask", "plotly")
PORT = 8060
HERE = Path(__file__).resolve().parent

# The dataviz skill's categorical slots 1 to 3 (checked: all pairs pass for colour blindness),
# one per language with a figure; every other language is grey.
COLOURS = {"english": "#257de0", "sanskrit": "#f47230", "bengali": "#00b894"}
OTHER = "#9c9c9c"
INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
# Where a language's words went, one fill per part of `views.COVERAGE` (a test holds them equal).
# Words nobody played are hatched: the review did not cover them, as no solid grey says. Words
# sent back to their reviewer are hatched the other way: answered, but to be answered again.
PARTS = {"in_the_figure": None, "no_stop_asks_about": "#c2c2c2",
         "in_stops_with_nothing_settled": "#e1e1e1", "timing_in_doubt": "#fbb315",
         "not_played": "repeating-linear-gradient(45deg, #c2c2c2 0 4px, #f4f4f4 4px 8px)",
         "sent_back": "repeating-linear-gradient(-45deg, #9c9c9c 0 4px, #f4f4f4 4px 8px)",
         "no_elevenlabs_version": "#7a7a7a", "left_out_as_the_owners_trial": "#4d4d4d"}
MARKS = (("correct", "written as said"), ("wrong", "written wrong"),
         ("extra", "written, nothing said"), ("missing", "said, not written"),
         ("uncounted", "not counted"))
PAGES = (("/", "Overview"), ("/lectures", "Lectures"), ("/lecture", "Lecture"), ("/stops", "Stops"),
         ("/errors", "Errors"))
# The stretch shown under the strip: the accent at a low strength, apart from the grey of the
# stretches nobody answered.
STRETCH_FILL = "rgba(37, 125, 224, 0.12)"


def colour(language: str) -> str:
    return COLOURS.get(language, OTHER)


def build(tables, checked: int):
    """The Dash app for these tables. `checked` is how many stops the start-up check compared."""
    import plotly.graph_objects as go
    from dash import ALL, Dash, Input, Output, State, ctx, dash_table, dcc, html, no_update
    from flask import Response, send_file

    from scripts.eval_app import views

    app = Dash(__name__, title="Evaluation", assets_folder=str(HERE / "assets"),
               serve_locally=True, suppress_callback_exceptions=True, update_title=None)
    server = app.server

    @server.after_request
    def private(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self'; "
            "connect-src 'self'; font-src 'self' data:; object-src 'none'; base-uri 'self'")
        return response

    @server.route("/clip/<lecture>/<stop>.flac")
    def clip(lecture, stop):
        try:
            path = views.clip(tables, lecture, stop)
        except views.Refused as refusal:
            return Response(str(refusal), status=404, mimetype="text/plain")
        return send_file(path, mimetype="audio/flac", conditional=True, max_age=0)

    # The whole lecture, for the Lecture page's player: the listening copy whose SHA-256 the
    # package names, never the original (`views.lecture_audio`). `conditional` answers the
    # range requests a jump makes.
    @server.route("/audio/<lecture>.mp3")
    def lecture_audio(lecture):
        try:
            found = views.lecture_audio(tables, lecture)
        except views.Refused as refusal:
            return Response(str(refusal), status=404, mimetype="text/plain")
        return send_file(found["path"], mimetype="audio/mpeg", conditional=True, max_age=0)

    # The tables do not change while the app runs, so each page's content is worked out once.
    overview = lru_cache(None)(lambda: views.overview(tables))
    pairs = lru_cache(None)(lambda language: views.confused_pairs(tables, language))
    found_runs = lru_cache(None)(lambda language: views.runs(tables, language))
    tape = lru_cache(None)(lambda lecture, marks: views.tape(tables, lecture, marks=marks))
    tape_length = lru_cache(None)(lambda lecture: views.tape_seconds(lecture, tables)[0])
    matrix = lru_cache(None)(lambda: views.lecture_matrix(tables))
    by_lecture = lru_cache(None)(lambda: views.lecture_errors(tables))

    order = list(views.NAMES)
    languages = sorted({row["counted_as"] for row in tables.stops},
                       key=lambda language: order.index(language) if language in order else 99)
    language_options = [{"label": views.name(language), "value": language}
                        for language in languages]
    lecture_options = [{"label": tables.short[lecture], "value": lecture}
                       for lecture in sorted(tables.titles, key=lambda l: tables.short[l])]
    answers = sorted({row["answer"] for row in tables.stops if row["answer"]})
    answer_options = ([{"label": answer.replace("-", " "), "value": answer} for answer in answers]
                      + [{"label": "unanswered", "value": "none"}])
    counts_in_options = [{"label": label, "value": value or "nothing"}
                         for value, label in views.COUNTS_IN.items()]

    # ---- pieces every page uses ----------------------------------------------------------------
    def table(rows, identifier, columns, page_size=15, wrap=False, **options):
        """A compact table; it exists even when empty, so a callback reading it still fires.
        `wrap` lets long text run onto more lines instead of being cut."""
        lines = ({"whiteSpace": "normal", "height": "auto", "maxWidth": "none"} if wrap else
                 {"whiteSpace": "nowrap", "overflow": "hidden", "textOverflow": "ellipsis",
                  "maxWidth": "320px"})
        return dash_table.DataTable(
            id=identifier, data=rows, page_size=page_size,
            columns=[{"name": label, "id": field} for field, label in columns],
            style_as_list_view=True, cell_selectable=True,
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "left", "padding": "6px 10px", "fontSize": "13px",
                        "fontFamily": "system-ui, -apple-system, 'Segoe UI', sans-serif",
                        "color": INK, "border": "none", "borderBottom": f"1px solid {GRID}",
                        **lines},
            style_header={"fontWeight": "600", "color": MUTED, "backgroundColor": "#ffffff",
                          "borderBottom": f"1px solid {AXIS}"},
            style_filter={"backgroundColor": "#fafafa"},
            css=[{"selector": ".dash-spreadsheet tr:hover td",
                  "rule": "background-color: #f3f7fd !important; cursor: pointer;"}],
            **options)

    def panel(title, *children, note=None, tools=None, wide=False):
        head = [html.H2(title)]
        if tools is not None:
            head.append(html.Div(tools, className="panel-tools"))
        return html.Section([html.Div(head, className="panel-head"),
                             html.P(note, className="note") if note else None, *children],
                            className="panel wide" if wide else "panel")

    def chip(text, kind="", explain=None):
        if not text:
            return None
        if explain:
            return html.Span(text, className=f"chip end {kind}".strip(), tabIndex=0,
                             **{"data-tip": explain})
        return html.Span(text, className=f"chip {kind}".strip())

    def tip(text, explain=None, side=""):
        """A label that explains itself on hover or keyboard focus; dotted underline marks it."""
        return html.Span(text, className=f"tip {side}".strip(), tabIndex=0,
                         **{"data-tip": explain or views.FIELD_HELP[text]})

    def swatch(language):
        return html.Span(className="swatch", style={"background": colour(language)})

    def graph_layout(height, **layout):
        base = dict(height=height, margin={"l": 90, "r": 24, "t": 8, "b": 40},
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font={"family": "system-ui, -apple-system, 'Segoe UI', sans-serif",
                          "size": 12, "color": MUTED},
                    hoverlabel={"bgcolor": "#ffffff", "bordercolor": AXIS,
                                "font": {"color": INK, "size": 12}},
                    showlegend=False)
        base.update(layout)
        return base

    def axis(**options):
        return {"gridcolor": GRID, "linecolor": AXIS, "zeroline": False, "ticks": "",
                **options}

    note = views.trial_note(tables)
    version, older = views.tables_version(tables)
    app.layout = html.Div([
        # Callbacks write the address without reloading the page: the Lecture page keeps its
        # view there (`views.address`).
        dcc.Location(id="url", refresh=False),
        html.Header([
            html.Div([html.Span("Evaluation", className="brand"),
                      html.Span("ElevenLabs against what was said", className="scope")],
                     className="brand-block"),
            html.Nav(id="nav", className="tabs"),
            html.Div([chip("TRIAL", "trial") if tables.manifest["trial"] else None,
                      chip(f"export {tables.manifest['export']}", "dark"),
                      chip(version, "trial" if older else "dark", explain=older)],
                     className="context"),
        ], className="topbar"),
        html.Div(note, className="trialbar") if note else None,
        html.Main(id="page", className="page"),
        html.Aside([
            html.Div([html.Div(id="drawer-title", className="drawer-title"),
                      html.Button("×", id="drawer-close", n_clicks=0, className="close",
                                  title="Close (Esc)", **{"aria-label": "Close"})],
                     className="drawer-head"),
            html.Div(id="drawer-body", className="drawer-body"),
        ], id="drawer", className="drawer"),
    ])

    # The Lecture page writes its view into the address as it moves; that is not a new page, so
    # an address that asks for the view already shown changes nothing here. Back and Forward,
    # a link and the Lecture tab ask for another view, and the page is made again from it.
    @app.callback(Output("page", "children"), Output("nav", "children"),
                  Input("url", "pathname"), Input("url", "search"),
                  State("lecture-window", "data", allow_optional=True))
    def route(path, search, shown):
        path = path or "/"
        if (path == "/lecture" and shown and set(ctx.triggered_prop_ids) == {"url.search"}
                and same_view(views.view_from_address(tables, search), shown)):
            return no_update, no_update
        query = {name: values[0] for name, values in parse_qs((search or "").lstrip("?")).items()}
        pages = {"/": overview_page, "/lectures": lectures_page,
                 "/lecture": lambda _query: lecture_page(search),
                 "/stops": stops_page, "/errors": errors_page}
        nav = [dcc.Link(label, href=href, className="tab active" if href == path else "tab")
               for href, label in PAGES]
        page = pages.get(path)
        return (page(query) if page else html.P(f"No page at {path}.", className="note")), nav

    # ---- Overview -------------------------------------------------------------------------------
    def overview_page(_query):
        page = overview()
        checks = page["checks"] + [
            f"The marks, pairs and runs on these pages come from the cheapest alignment of the "
            f"texts the tables store. Worked out again at start-up, it gives the tables' own "
            f"strict split on all {checked:,} stops that have a settled text and an ElevenLabs "
            "version."]
        if page["no_figure"]:
            return html.Div([
                html.Div([html.H1("No figure yet"), html.P(page["no_figure"], className="lede")],
                         className="page-head"),
                panel("The counts that exist", table(
                    page["counts"], "counts",
                    [("language", "Language"), ("errors", "Errors"), ("words", "Words"),
                     ("lectures", "Lectures")]),
                      note="The lecturer's stops only. Counts, not rates."),
                panel("Checks", html.Ul([html.Li(line) for line in checks])),
            ])
        figures = [f for f in page["figures"] if f["rate"]]
        finding = ("ElevenLabs's word error rate is " + ", ".join(
            f"{float(f['rate'][:-1]):.1f}% in {f['language']}" for f in figures[:-1])
            + (f" and {float(figures[-1]['rate'][:-1]):.1f}% in {figures[-1]['language']}"
               if len(figures) > 1 else
               f"{float(figures[-1]['rate'][:-1]):.1f}% in {figures[-1]['language']}")
            if figures else "No language has enough words for a rate")
        estimate = {entry["language"]: entry for entry in tables.estimate["languages"]}
        return html.Div([
            html.Div([html.H1(finding),
                      html.P(f"Against what the lecturer said, counted over the words a person "
                             f"heard. {page['claim']} Each language has its own figure; none is "
                             "combined.", className="lede"),
                      # Plain: the tiles below explain "awaiting review" where it is a label.
                      html.P(page["awaiting_line"], className="lede awaiting-line")],
                     className="page-head"),
            html.Div([figure_tile(figure) for figure in page["figures"]], className="tiles"),
            html.Div([
                panel("Each figure with its interval, and every lecture's own rate",
                      dcc.Graph(figure=forest_figure(), config={"displayModeBar": False}),
                      html.Div([
                          html.Span([html.Span(className="key dot grey"), "a lecture's own rate "
                                     "(100 words or more)"]),
                          html.Span([html.Span(className="key bar"), "95% interval"]),
                          html.Span([html.Span(className="key dot"), "the figure"]),
                          html.Span([html.Span(className="key lowest"), "lowest, every pair "
                                     "awaiting review accepted"]),
                      ], className="legend"),
                      note="One axis for all three. Hover a dot for its lecture."),
                panel("Where each language's words went",
                      *[coverage_row(language, estimate[language])
                        for language in views.FIGURE_LANGUAGES if language in estimate],
                      coverage_legend(),
                      note="Of every word of each language in these lectures, the share the "
                           "figure counts. The rest is outside the claim."),
            ], className="grid-2"),
            html.Div([
                panel("Languages with counts and no rate", table(
                    page["others"], "others",
                    [("language", "Language"), ("errors", "Errors"), ("words", "Words"),
                     ("lectures", "Lectures"), ("awaiting_review", "Awaiting review"),
                     ("why_no_rate", "Why no rate")], wrap=True),
                      wide=True),
            ], className="grid-1"),
            html.Div([
                details("What each figure leaves out, in the estimator's words", [
                    html.Div([html.H3([swatch(language_key(f)), f["language"]]),
                              html.Ul([html.Li(line) for line in f["leaves_out"]])])
                    for f in page["figures"]]),
                details("How to read the figure, and the rules it was made under", [
                    html.H3("Reading"), html.Ul([html.Li(line) for line in page["reading"]]),
                    html.P(page["interval_check"]) if page["interval_check"] else None,
                    html.H3("Rules"), html.Ul([html.Li(line) for line in page["rules"]]),
                ]),
                details("Checks", [html.Ul([html.Li(line) for line in checks])]),
            ], className="stack"),
        ])

    def language_key(figure):
        return next(k for k, v in views.NAMES.items() if v == figure["language"])

    def details(title, children):
        return html.Details([html.Summary(title), html.Div(children, className="details-body")],
                            className="panel details")

    def figure_tile(figure):
        language = language_key(figure)
        whole, both = figure["whole_lectures_only"], figure["both_are_right"]
        share = float(figure["share_in_figure"][:-1]) if figure["share_in_figure"] else 0
        owner = figure["owner_trial_words"] / figure["words"] if figure["words"] else 0
        value = ([html.Div(figure["rate"], className="tile-value"),
                  html.Div([tip(f"{figure['level']} interval", views.FIELD_HELP["95% interval"]),
                            f" {figure['interval']}"]
                           if figure["interval"] else f"no interval: "
                           f"{figure['interval_reason']}", className="tile-sub")]
                 if figure["rate"] else
                 [html.Div("No rate", className="tile-value none"),
                  html.Div(figure["rate_reason"], className="tile-sub")])
        return html.Section([
            html.Div([swatch(language), figure["language"]], className="tile-label"),
            *value,
            html.Div(f"{figure['errors']:,} errors in {figure['words']:,} words, "
                     f"{figure['lectures']} lectures", className="tile-count"),
            awaiting_block(figure["awaiting"]),
            *forgiven_lines(figure),
            html.Div([html.Div(className="meter-fill",
                               style={"width": f"{share}%", "background": colour(language)})],
                     className="meter", title=f"{figure['share_in_figure']} of the lectures' "
                                              f"words are in the figure"),
            html.Div(tip(f"{figure['share_in_figure']} of {figure['words_in_the_lectures']:,} "
                         "words in these lectures", views.FIELD_HELP["Share in the figure"]),
                     className="tile-small"),
            html.Dl([
                html.Dt(tip("Whole lectures only")),
                html.Dd([f"{whole['rate']} ({whole['lectures']})" if whole["rate"]
                         else "no rate", awaiting_fact(whole["awaiting"])]),
                html.Dt(tip("\"Both are right\" not errors")),
                html.Dd([f"{both['rate']}, {both['taken_off']:,} off" if both["rate"]
                         else "no rate", awaiting_fact(both["awaiting"])],
                        title="A labelled second figure: the errors still charged at \"both "
                              "are right\" stops taken off too."),
                html.Dt(tip("On the owner's trial")),
                html.Dd(f"{figure['owner_trial_words']:,} words ({100 * owner:.0f}%)"),
                html.Dt(tip("Pass mark")),
                html.Dd("none set" if figure["pass_mark"] is None else figure["pass_mark"],
                        title=figure["pass_mark_reason"]),
            ], className="tile-facts"),
        ], className="tile")

    def awaiting_block(awaiting):
        """Beside the figure, always: what awaits review and the lowest the figure could go.
        An estimate of older tables counted none, and says so."""
        help = views.FIELD_HELP["Awaiting review beside the figure"]
        if awaiting is None:
            return html.Div([tip("Awaiting review", help), " not counted in these tables"],
                            className="tile-awaiting")
        lowest = (f"{awaiting['lowest']}" + (f" ({awaiting['lowest_interval']})"
                                             if awaiting["lowest_interval"] else "")
                  if awaiting["lowest"] else f"no rate: {awaiting['lowest_reason']}")
        return html.Div([
            html.Div([tip("Awaiting review", help),
                      f" {awaiting['errors']:,} errors in {awaiting['pairs']:,} distinct "
                      f"pair{'' if awaiting['pairs'] == 1 else 's'}, at "
                      f"{awaiting['stops']:,} stop{'' if awaiting['stops'] == 1 else 's'}"]),
            html.Div(["Lowest, every pair accepted: ", html.Span(lowest, className="strong")]),
        ], className="tile-awaiting")

    def awaiting_fact(awaiting):
        """The short form under a second figure in the tile's facts."""
        if awaiting is None:
            return html.Div("awaiting review not counted", className="muted")
        return html.Div(f"awaiting {awaiting['errors']:,} in {awaiting['pairs']:,} pair"
                        f"{'' if awaiting['pairs'] == 1 else 's'}; lowest "
                        f"{awaiting['lowest'] or 'no rate'}", className="muted")

    def forgiven_lines(figure):
        """Strict first: the forgiven count by kind and the charged count by label stand beside
        the figure. Nothing for an estimate of older tables."""
        forgiven, charged = figure.get("forgiven"), figure.get("charged")
        if forgiven is None or charged is None:
            return []
        kinds = ", ".join(f"{kind} {forgiven[kind]:,}" for kind in ("listed", "window"))
        labels = ", ".join(f"{label} {charged[label]:,}" for label in
                           ("spelling", "joined", "english", "different", "one-text"))
        return [html.Div([
            html.Div([tip("Forgiven", views.FIELD_HELP["Forgiven beside the figure"]),
                      f" {forgiven['errors']:,}, not charged: {kinds}"],
                     className="tile-small"),
            html.Div([tip("Charged by label"), f" {labels}"],
                     className="tile-small")], className="tile-forgiven")]

    # How far below a language's row its "lowest" sits, in rows. On one axis for all three
    # languages English's lowest (4.31%) lay 7 px from its figure (5.26%), under the 14 px dot,
    # so a mark on the row itself hid. Below the row it shows however close the two are, and
    # its x stays the value's own.
    LOWEST_DROP = 0.3

    def forest_figure():
        rows = views.forest(tables)
        figure = go.Figure()
        names = [row["name"] for row in rows]
        # A numeric y axis, first language at the top, so a row's lowest can sit just below it.
        place = {name: len(names) - 1 - k for k, name in enumerate(names)}
        for row in rows:
            y = place[row["name"]]
            figure.add_trace(go.Scatter(
                x=[100 * lecture["rate"] for lecture in row["lectures"]],
                y=[y] * len(row["lectures"]), mode="markers",
                marker={"size": 8, "color": OTHER, "line": {"color": "#ffffff", "width": 2}},
                hovertext=[f"{lecture['name']}: {100 * lecture['rate']:.2f}% "
                           f"({lecture['errors']} errors in {lecture['words']:,} words)"
                           for lecture in row["lectures"]], hoverinfo="text"))
            if row["low"] is not None:
                figure.add_trace(go.Scatter(
                    x=[100 * row["low"], 100 * row["high"]], y=[y] * 2, mode="lines",
                    line={"color": colour(row["language"]), "width": 8},
                    opacity=0.35, hoverinfo="text",
                    hovertext=f"95% interval {100 * row['low']:.2f}% to "
                              f"{100 * row['high']:.2f}%"))
            waiting = ("" if row["lowest"] is None else
                       f"<br>awaiting review: {row['awaiting_errors']:,} errors in "
                       f"{row['awaiting_pairs']:,} distinct pairs; lowest "
                       f"{100 * row['lowest']:.2f}% if every pair were accepted")
            if row["lowest"] is not None:
                # How low the figure could go: a tick at the lowest, just below the row, and a
                # line from it to under the figure's dot and up into it (a dumbbell whose second
                # end drops below the row). Not a ring: hollow dots mean the owner's trial on
                # the Lecture page.
                said = (f"{row['name']}: lowest {100 * row['lowest']:.2f}%, every pair awaiting "
                        f"review accepted ({row['awaiting_errors']:,} errors in "
                        f"{row['awaiting_pairs']:,} distinct pairs)")
                low = y - LOWEST_DROP
                figure.add_trace(go.Scatter(
                    x=[100 * row["lowest"], 100 * row["rate"], 100 * row["rate"]],
                    y=[low, low, y], mode="lines", hoverinfo="text", hovertext=said,
                    line={"color": colour(row["language"]), "width": 2}, cliponaxis=False))
                figure.add_trace(go.Scatter(
                    x=[100 * row["lowest"]], y=[low], mode="markers+text",
                    marker={"symbol": "line-ns", "size": 12,
                            "line": {"color": colour(row["language"]), "width": 2.5}},
                    # Under the line from the tick on: to the tick's left, English's label
                    # (4.31%) ran across the 0% axis.
                    text=[f"lowest {100 * row['lowest']:.2f}%"], textposition="bottom right",
                    textfont={"color": MUTED, "size": 12}, hoverinfo="text", hovertext=said,
                    cliponaxis=False))
            figure.add_trace(go.Scatter(
                x=[100 * row["rate"]], y=[y], mode="markers+text",
                marker={"size": 14, "color": colour(row["language"]),
                        "line": {"color": "#ffffff", "width": 2}},
                text=[f"{100 * row['rate']:.2f}%"], textposition="top center",
                textfont={"color": INK, "size": 13}, hoverinfo="text", cliponaxis=False,
                hovertext=f"{row['name']}: {100 * row['rate']:.2f}%{waiting}"))
        top = max([100 * (row["high"] or row["rate"]) for row in rows]
                  + [100 * lecture["rate"] for row in rows for lecture in row["lectures"]] + [10])
        figure.update_layout(graph_layout(
            90 + 80 * len(rows), margin={"l": 90, "r": 24, "t": 30, "b": 40},
            xaxis=axis(range=[0, top * 1.08], ticksuffix="%", title="word error rate"),
            yaxis=axis(tickvals=list(place.values()), ticktext=list(place), showgrid=False,
                       range=[-0.75, len(names) - 0.5], tickfont={"color": INK, "size": 13})))
        return figure

    def coverage_row(language, entry):
        parts = views.coverage(entry["words"], language)
        outside = entry["outside_the_figure"]["not_the_lecturer"]
        blocks = []
        for part in parts:
            fill = PARTS[part["part"]] or colour(language)
            light = part["part"] in ("no_stop_asks_about", "in_stops_with_nothing_settled",
                                     "timing_in_doubt", "not_played", "sent_back")
            blocks.append(html.Div(
                f"{100 * part['share']:.0f}%" if part["share"] >= 0.09 else "",
                className="segment", title=f"{part['label']}: {part['words']:,} words "
                                           f"({100 * part['share']:.1f}%)",
                style={"flexGrow": part["words"], "background": fill,
                       "color": INK if light else "#ffffff"}))
        return html.Div([
            html.Div([swatch(language), views.name(language),
                      html.Span(f"{entry['words']['in_the_lectures']:,} words", className="muted")],
                     className="coverage-label"),
            html.Div(blocks, className="segments"),
            html.Div(f"Also outside: {outside['stops']:,} stop"
                     + ("s" if outside["stops"] != 1 else "")
                     + " answered \"not the lecturer\" "
                     f"({outside['elevenlabs_words']:,} ElevenLabs words).", className="tile-small")
            if outside["stops"] else None,
        ], className="coverage")

    def coverage_legend():
        languages = [COLOURS[language] for language in views.FIGURE_LANGUAGES]
        thirds = ", ".join(f"{hue} {100 * i / 3:.0f}% {100 * (i + 1) / 3:.0f}%"
                           for i, hue in enumerate(languages))
        return html.Div([html.Span([html.Span(className="key block", style={
                             "background": PARTS[part] or f"linear-gradient(90deg, {thirds})"}),
                             label + (", in its language's colour" if PARTS[part] is None else "")])
                         for part, label in views.COVERAGE],
                        className="legend")

    # ---- Lectures -------------------------------------------------------------------------------
    def lectures_page(_query):
        rows = matrix()
        tops = {language: max([cell["rate"] for row in rows
                               for cell in [row["cells"][language]]
                               if cell and cell["rate"] is not None] + [0.01])
                for language in views.FIGURE_LANGUAGES}
        head = html.Tr([html.Th("Lecture"), html.Th(tip("Stops answered")),
                        html.Th(tip("Owner's trial")),
                        *[html.Th([swatch(language),
                                   tip(views.name(language), views.FIELD_HELP["Lecture rate"],
                                       "end" if language == views.FIGURE_LANGUAGES[-1] else "")])
                          for language in views.FIGURE_LANGUAGES], html.Th("Open")])
        body = [html.Tr([
            html.Td([html.Div(row["short"], className="strong"),
                     html.Div(f"{row['title']}, {row['minutes']:.0f} min", className="muted")]),
            html.Td([html.Div([html.Div(className="meter-fill",
                                        style={"width": f"{100 * row['progress']:.1f}%"})],
                              className="meter"),
                     html.Div([f"{row['done']:,} of {row['total']:,}",
                               chip(row["answered"], "part" if row["answered"] == "part" else "")],
                              className="muted")]),
            html.Td(f"{100 * row['owner_share']:.0f}%" if row["owner_share"] is not None
                    else "", className="num"),
            *[lecture_cell(row["cells"][language], language, tops[language])
              for language in views.FIGURE_LANGUAGES],
            html.Td(html.Div([
                dcc.Link("Stops", href=f"/stops?lecture={row['lecture']}",
                         title="This lecture's stops, on the Stops page"),
                dcc.Link("Lecture", href=f"/lecture?lecture={row['lecture']}",
                         title="This lecture as running text under its tape, on the Lecture "
                               "page"),
            ], className="links")),
        ]) for row in rows]
        return html.Div([
            html.Div([html.H1("Lectures"),
                      html.P("Each lecture's progress and its own rate per language, the "
                             "lecturer's words only. \"Moves the figure\" is how many points the "
                             "language's figure changes with the lecture in it. A lecture's own "
                             "rate has no interval.", className="lede")], className="page-head"),
            html.Section(html.Div(html.Table([html.Thead(head), html.Tbody(body)],
                                             className="matrix"), className="scroll"),
                         className="panel"),
            details("Every lecture and language row, as the tables hold it", [
                dcc.Dropdown(id="lectures-language", options=language_options,
                             placeholder="Every language", className="picker"),
                html.Div(id="lectures-table")]),
        ])

    def lecture_cell(cell, language, top):
        if cell is None:
            return html.Td("", className="cell")
        pull = cell["pull"]
        moves = ("" if pull is None else
                 f"raises the figure {pull:.2f} pt" if pull > 0.005 else
                 f"lowers the figure {-pull:.2f} pt" if pull < -0.005 else "moves it under 0.01 pt")
        bar = (html.Div([html.Div(className="meter-fill",
                                  style={"width": f"{100 * cell['rate'] / top:.1f}%",
                                         "background": colour(language)})],
                        className="meter thin") if cell["rate"] is not None else None)
        return html.Td([
            html.Div(cell["rate_text"], className="strong" if cell["rate"] is not None
                     else "muted"),
            bar,
            html.Div(f"{cell['errors']:,} in {cell['words']:,} words", className="muted"),
            html.Div(cell["awaiting"] + (f", lowest {cell['lowest']}" if cell["lowest"] else ""),
                     className="muted nowrap"),
            html.Div(moves, className="muted") if moves else None,
        ], className="cell")

    @app.callback(Output("lectures-table", "children"), Input("lectures-language", "value"))
    def lectures_table(language):
        rows = views.lecture_table(tables, language)
        if not rows:
            return html.P("No answers yet.", className="note")
        return table(rows, "lectures", [(field, field.replace("_", " ")) for field in rows[0]],
                     page_size=60, sort_action="native")

    # ---- Stops ----------------------------------------------------------------------------------
    stop_columns = [(field, label) for field, label, _ in views.STOP_COLUMNS]

    def stops_page(query):
        return html.Div([
            html.Div([html.H1("Stops"),
                      html.P("Every place a reviewer was asked to listen. Click a row to open "
                             f"it on the right. {views.stops_errors(tables)}",
                             className="lede")], className="page-head"),
            html.Div([
                dcc.Dropdown(id="stops-language", options=language_options,
                             placeholder="Every language", className="picker"),
                dcc.Dropdown(id="stops-lecture", options=lecture_options,
                             value=query.get("lecture"), placeholder="Every lecture",
                             className="picker"),
                dcc.Dropdown(id="stops-counts-in", options=counts_in_options,
                             placeholder="Counts anywhere", className="picker"),
                dcc.Dropdown(id="stops-answer", options=answer_options,
                             placeholder="Any answer", className="picker"),
                dcc.Checklist(id="stops-errors", options=[{"label": " With errors only",
                                                           "value": "yes"}],
                              value=[], className="check"),
                html.Span(id="stops-count", className="count"),
            ], className="filters"),
            html.Section(table([], "stops-table", stop_columns, page_size=25,
                               filter_action="native", sort_action="native",
                               style_data_conditional=[
                                   {"if": {"filter_query": "{errors} > 0", "column_id": "errors"},
                                    "backgroundColor": "#fff1d6", "fontWeight": "600"},
                                   {"if": {"filter_query": "{answer_from} = \"owner's trial\"",
                                           "column_id": "answer_from"},
                                    "color": "#9a3412"}],
                               filter_options={"placeholder_text": "filter",
                                               "case": "insensitive"},
                               tooltip_header={field: explain
                                               for field, _, explain in views.STOP_COLUMNS},
                               tooltip_delay=150, tooltip_duration=None),
                         className="panel flush"),
        ])

    @app.callback(Output("stops-table", "data"), Output("stops-count", "children"),
                  Input("stops-language", "value"), Input("stops-lecture", "value"),
                  Input("stops-counts-in", "value"), Input("stops-answer", "value"),
                  Input("stops-errors", "value"))
    def stops_table(language, lecture, counts_in, answer, with_errors):
        rows = views.stop_rows(tables, language, lecture, counts_in, answer, bool(with_errors))
        return rows, f"{len(rows):,} stops"

    # ---- the stop panel ---------------------------------------------------------------------------
    def words(spans):
        """Each word in its mark, with a space between them: without one, a long line has
        nowhere to break and runs past the panel's edge."""
        out = []
        for span in spans:
            if out:
                out.append(" ")
            out.append(html.Span(span["text"], className=f"w w-{span['mark']}",
                                 title=span["detail"]))
        return out

    def context_block(context):
        """The stop among the transcript's words around it: each run of words over the stop it
        belongs to. A neighbour's run opens that stop; the bubble sits under the whole line, so
        it is never cut off at the panel's edge."""
        head = html.Div(tip("In the transcript", context["help"]), className="line-label")
        if context["refusal"]:
            return html.Div([head, html.Div(context["refusal"], className="note boxed")],
                            className="stop-context")
        runs = []
        for run in context["runs"]:
            label = ("this stop" if run["this"] else f"#{run['stop']}" if run["stop"]
                     else "never asked")
            kind = ("this" if run["this"] else "never" if run["stop"] is None else "other")
            classes = (f"ctx-run ctx-{kind}" + (" ctx-el" if run["elevenlabs"] else "")
                       + (" ctx-marker" if run["marker"] else ""))
            parts = [html.Span(run["text"] or "+", className="ctx-words"),
                     html.Span(label, className="ctx-label")]
            if run["key"]:
                runs.append(html.Button(parts, id={"type": "context-stop", "key": run["key"]},
                                        n_clicks=0, className=classes + " ctx-link",
                                        **{"data-tip": run["help"]}))
            else:
                runs.append(html.Span(parts, className=classes, tabIndex=0,
                                      **{"data-tip": run["help"]}))
        return html.Div([head, html.Div(runs, className="ctx-line"),
                         html.P(context["sentence"], className="ctx-sentence")],
                        className="stop-context")

    def stop_panel(stop_key):
        try:
            detail = views.stop_detail(tables, stop_key)
        except views.Refused as refusal:
            return (refusal.args[0], html.Div(str(refusal), className="refusal"))
        lines = []
        for line in detail["lines"]:
            lines.append(html.Div([
                html.Div(tip(line["source"], line["help"]), className="line-label"),
                html.Div(html.Span(line["empty"], className="muted")
                         if line.get("counted") == "absent" else words(line["spans"]),
                         className="words"),
                html.Div("Shown as counted, folded: its written words do not map one to one "
                         "onto the words counted.", className="muted")
                if line.get("counted") == "folded" else None,
            ], className="line"))
        title = html.Div([html.Div(detail["where"], className="drawer-name"),
                          html.Div(f"{detail['title']}, words at {detail['tape']}",
                                   className="muted"),
                          html.Div([chip(c["text"], explain=c["help"]) for c in detail["chips"]],
                                   className="chips")])
        body = html.Div([
            html.Audio(src=f"/clip/{detail['lecture']}/{detail['stop']}.flac", controls=True,
                       preload="none", className="player"),
            html.Div(detail["note"], className="note boxed") if detail["note"] else None,
            context_block(detail["context"]),
            html.Div(lines, className="texts"),
            html.Div([html.Span(label, className=f"w w-{mark}" + (" end" if i >= 3 else ""),
                                tabIndex=0, **{"data-tip": views.FIELD_HELP[label]})
                      for i, (mark, label) in enumerate(MARKS)], className="marks-key"),
            html.P("Marks come from the strict alignment, which forgives nothing; hover a word "
                   "for how each of its tokens was counted.", className="muted"),
            html.Dl([item for fact in detail["facts"]
                     for item in (html.Dt(tip(fact["label"], fact["help"])),
                                  html.Dd(html.Span(fact["value"], className="tip"),
                                          className="end", tabIndex=0,
                                          **{"data-tip": fact["value_help"]})
                                  if fact["value_help"] else html.Dd(fact["value"]))],
                    className="facts"),
        ])
        return title, body

    def open_drawer(stop_key):
        title, body = stop_panel(stop_key)
        return title, body, "drawer open"

    # A run of the context opens its stop in the same panel. A new panel's runs start with no
    # clicks, so only a real click (a count above zero) opens anything.
    @app.callback(Output("drawer-title", "children", allow_duplicate=True),
                  Output("drawer-body", "children", allow_duplicate=True),
                  Output("drawer", "className", allow_duplicate=True),
                  Input({"type": "context-stop", "key": ALL}, "n_clicks"),
                  prevent_initial_call=True)
    def context_opened(_clicks):
        clicked = ctx.triggered_id
        if not clicked or not ctx.triggered or not ctx.triggered[0]["value"]:
            return no_update, no_update, no_update
        return open_drawer(clicked["key"])

    @app.callback(Output("drawer-title", "children", allow_duplicate=True),
                  Output("drawer-body", "children", allow_duplicate=True),
                  Output("drawer", "className", allow_duplicate=True),
                  Input("stops-table", "active_cell"), prevent_initial_call=True)
    def stop_opened(cell):
        if not cell or not cell.get("row_id"):
            return no_update, no_update, no_update
        return open_drawer(cell["row_id"])

    # A click outside the panel, Escape and the x button close it in assets/drawer.js, which
    # also clears the list's selection. The x closes it here too, in case that script fails.
    @app.callback(Output("drawer", "className", allow_duplicate=True),
                  Input("drawer-close", "n_clicks"), Input("url", "pathname"),
                  prevent_initial_call=True)
    def drawer_closed(_clicks, _path):
        return "drawer"

    # ---- Errors ---------------------------------------------------------------------------------
    # First every lecture, language by language (`views.lecture_errors`, plan 2p); then, under the
    # language picker that scopes them, one language's tiles, confused words and runs.
    KIND_HELP = {"wrong": views.FIELD_HELP["Wrong words"],
                 "missing": views.FIELD_HELP["Missing words"],
                 "extra": views.FIELD_HELP["Invented words"]}
    def errors_page(_query):
        return html.Div([
            html.Div([html.H1("Errors"),
                      html.P(["Where ElevenLabs goes wrong in the lecturer's stops: first every "
                              "lecture, language by language, then one language's most-confused "
                              "words and its invented and missing runs. Wrong, missing and "
                              "invented words come from the strict alignment, which forgives "
                              f"nothing; the figure forgives {by_lecture()['forgives']}. Key "
                              "terms are step 10 and not on this page. A lecture's errors along "
                              "its tape are on the ", dcc.Link("Lecture", href="/lecture"),
                              " page: click a lecture below to go there."],
                             className="lede")], className="page-head"),
            errors_chart(),
            html.Div([
                html.Label("Language", htmlFor="errors-language", className="filter-label"),
                dcc.Dropdown(id="errors-language", options=language_options, value="english",
                             clearable=False, className="picker"),
                html.Span("The tiles and tables below: one language, the lecturer's settled stops "
                          "in every lecture", className="count"),
            ], className="filters"),
            html.Div(id="errors-tiles", className="tiles five"),
            html.Div(id="errors-content"),
        ])

    def errors_chart():
        found = by_lecture()
        legend = html.Div(
            [html.Span([html.Span(className=f"key block kind-{kind}"), tip(label, KIND_HELP[kind])])
             for kind, label in views.KINDS]
            + [html.Span([html.Span(className="key tick"),
                          tip("the figure's count", found["tick"], side="end")])],
            className="legend errs-legend")
        last = len(found["languages"]) - 1
        head = html.Tr([html.Th("Lecture")]
                       + [html.Th(scale_head(entry), className="errs-td")
                          for entry in found["languages"]])
        body = [html.Tr([
            html.Td([dcc.Link(row["short"], href=row["href"], className="strong",
                              title="Open this lecture on the Lecture page, at its start"),
                     html.Div(f"{row['title']}, {row['minutes']:.0f} min", className="muted")]),
            *[errors_cell(row["cells"][entry["language"]], entry, n == last)
              for n, entry in enumerate(found["languages"])],
        ]) for row in found["rows"]]
        return panel("Every lecture, language by language",
                     html.Div(html.Table([html.Thead(head), html.Tbody(body)],
                                         className="matrix errs"), className="scroll"),
                     note=found["says"], tools=legend, wide=True)

    def scale_head(entry):
        """The language's name over its own scale, laid out as the cells' bars are."""
        ticks = entry["ticks"]
        if not ticks:
            return [html.Div(entry["name"], className="errs-lang"),
                    html.Div("counts only: no lecture has enough words for a rate",
                             className="errs-scale-none")]
        labels = [html.Span(text, style={"left": f"{100 * n / (len(ticks) - 1):.4g}%"})
                  for n, text in enumerate(ticks)]
        return [html.Div(entry["name"], className="errs-lang"),
                html.Div([html.Div(labels, className="errs-scale"), html.Span()],
                         className="errs-bar")]

    def errors_cell(cell, entry, last):
        """One lecture in one language. The whole cell opens the lecture on the Lecture page,
        and its hover says both counts and where the click goes."""
        side = " end" if last else ""
        if cell["href"] is None:
            return html.Td(html.Span(cell["text"], className="muted errs-empty" + side,
                                     tabIndex=0, **{"data-tip": cell["help"]}),
                           className="errs-td")
        if cell["state"] == "no-words":
            inner = html.Div(html.Span(cell["text"], className="muted"),
                             className="errs-cell" + side, **{"data-tip": cell["help"]})
            return html.Td(dcc.Link(inner, href=cell["href"], className="errs-link"),
                           className="errs-td")
        figure = html.Span([html.Span(className="key tick"), cell["figure_value"]],
                           className="errs-figure")
        if cell["state"] == "rate":
            drawn = [segment for segment in cell["segments"] if segment["count"]]
            marks = [html.Div(className=f"errs-seg kind-{segment['kind']}"
                                        + (" data-end" if segment is drawn[-1] else ""),
                              style={"left": f"{segment['left']:.3f}%",
                                     "width": f"{segment['width']:.3f}%"})
                     for segment in drawn]
            track = html.Div([*marks, html.Div(className="errs-tick",
                                               style={"left": f"{cell['tick']:.3f}%"})],
                             className="errs-track",
                             style={"backgroundSize": f"{100 / (len(entry['ticks']) - 1):.4f}% "
                                                      "100%"})
            top = html.Div([track, html.Span(cell["value"], className="errs-value")],
                           className="errs-bar")
        else:
            top = html.Div([html.Span(cell["value"], className="strong"),
                            html.Span(" too few words for a rate", className="muted")],
                           className="errs-count")
        inner = html.Div([top, html.Div([html.Span(cell["split"]), figure],
                                        className="errs-bar errs-sub"),
                          html.Div(cell["awaiting"], className="errs-awaiting")],
                         className="errs-cell" + side, **{"data-tip": cell["help"]})
        return html.Td(dcc.Link(inner, href=cell["href"], className="errs-link"),
                       className="errs-td")

    @app.callback(Output("errors-tiles", "children"), Output("errors-content", "children"),
                  Input("errors-language", "value"))
    def errors_content(language):
        found, made = pairs(language), found_runs(language)
        strict = found["pairs"] + made["missing_words"] + made["invented_words"]

        def tile(label, value, sub, side="", kind=None):
            key = [html.Span(className=f"key block kind-{kind}")] if kind else []
            return html.Section([html.Div(key + [tip(label, side=side)], className="tile-label"),
                                 html.Div(f"{value:,}", className="tile-value small"),
                                 html.Div(sub, className="tile-sub")], className="tile")

        share = lambda n: f"{100 * n / strict:.0f}% of the strict count" if strict else ""
        tiles = [
            tile("Stops behind the figure", found["stops"],
                 f"{found['owner_trial']:,} answered in the owner's trial"),
            tile("Errors charged", found["el_errors"], found["charged"]),
            tile("Wrong words", found["pairs"], share(found["pairs"]), kind="wrong"),
            tile("Missing words", made["missing_words"], share(made["missing_words"]),
                 kind="missing"),
            tile("Invented words", made["invented_words"], share(made["invented_words"]),
                 side="end", kind="extra"),
        ]
        if not found["stops"]:
            return tiles, html.P(f"No settled stops of the lecturer in "
                                 f"{views.name(language)}.", className="note")
        # "Awaiting", not "Awaiting review": in a half-width panel the longer heading pushed
        # "First seen" out of its column. The note says what it means.
        awaiting = ([("awaiting", "Awaiting")]
                    if found["awaiting_errors"] is not None else [])
        content = html.Div([
            panel("Most-confused words", table(
                found["rows"], "pairs-table",
                [("said", "Said"), ("written", "Written"), ("times", "Times"),
                 ("stops", "Stops"), *awaiting, ("reader_accepts", "Reader accepts"),
                 ("first_seen", "First seen")], page_size=12, sort_action="native"),
                  note=found["note"]),
            panel("Invented and missing runs",
                  html.Div([run_shape("Invented", made["invented_shape"], "extra"),
                            run_shape("Missing", made["missing_shape"], "missing")],
                           className="shapes"),
                  html.H3("Invented: written where nothing was said"),
                  table(made["invented"], "invented-table",
                        [("words", "Words"), ("times", "Times"), ("first_seen", "First seen")],
                        page_size=6),
                  html.H3("Missing: said, not written"),
                  table(made["missing"], "missing-table",
                        [("words", "Words"), ("times", "Times"), ("first_seen", "First seen")],
                        page_size=6),
                  note="Longest runs first. Click a row to open its first stop."),
        ], className="grid-2")
        return tiles, content

    def run_shape(title, shape, mark):
        top = max([row["runs"] for row in shape] + [1])
        return html.Div([html.Div(title, className="strong")] + [
            html.Div([html.Span(f"{row['run_length']} word" + ("s" if row["run_length"] != "1"
                                                                 else ""), className="muted"),
                      html.Div(html.Div(className=f"meter-fill {mark}",
                                        style={"width": f"{100 * row['runs'] / top:.0f}%"}),
                               className="meter thin"),
                      html.Span(f"{row['runs']:,}", className="num")], className="shape-row")
            for row in shape], className="shape")

    # ---- Lecture: the tape as a strip, and under it the lecture as running text ------------------
    # Lanes below zero, top down, for stops whose errors are not counted; only the lanes a lecture
    # has are drawn.
    LANES = (("not-lecturer", "not the lecturer"), ("timing-in-doubt", "timing in doubt"),
             ("not-played", "nobody played it"), ("sent-back", "sent back"),
             ("nothing", "nothing settled"),
             ("no-version", "no version in this text"))
    marks_options = [{"label": label, "value": value} for value, label in views.SYSTEMS.items()]

    VIEW = ("lecture", "marks", "start", "end")

    def same_view(one, other):
        return all(one.get(part) == other.get(part) for part in VIEW)

    def lecture_page(search):
        """The page as its address asks (`views.view_from_address`); a part it cannot follow is
        named at the top, and its default is shown."""
        view = views.view_from_address(tables, search)
        return html.Div([
            html.Div([html.H1(id="lecture-title"),
                      html.P("What was said, each word from the stop that settled it, with one "
                             "text's errors marked. The strip shows the whole lecture; drag "
                             "across it to choose the stretch the text shows, up to "
                             f"{views.LONGEST / 60:.0f} minutes. Click a stop's words, or its "
                             "dot on the strip, to open it on the right. The player over the "
                             "text plays the whole lecture: what it is saying is outlined in the "
                             "text and marked on the strip, and the text turns with it. Moving "
                             "the stretch moves the player to its start. The page's address "
                             "keeps the lecture, the switch and the stretch, so a link or a "
                             "reload opens the same place.", className="lede")],
                     className="page-head"),
            html.Div(view["refusal"], className="refusal") if view["refusal"] else None,
            html.Div([
                html.Label("Lecture", htmlFor="lecture-pick", className="filter-label"),
                dcc.Dropdown(id="lecture-pick", options=lecture_options, value=view["lecture"],
                             clearable=False, className="picker"),
                html.Span("Errors marked", className="filter-label"),
                dcc.RadioItems(id="lecture-marks", options=marks_options, value=view["marks"],
                               inline=True, className="switch"),
                html.Span("Both set the strip and the text", className="count"),
            ], className="filters"),
            panel("Errors along the tape", html.Div(id="tape-summary"),
                  # The playhead is drawn over the strip by assets/listen.js, not by plotly:
                  # redrawing the figure several times a second would fight the drag.
                  html.Div([dcc.Graph(id="tape-graph", config={"displayModeBar": False}),
                            html.Div(id="strip-playhead", className="playhead")],
                           className="strip-wrap"),
                  html.Div(id="tape-key", className="legend"),
                  note="Each stop at its place in the lecture: the lecturer's stops by the "
                       "errors there of the text chosen above, in their language's colour. Lanes "
                       "below zero hold stops whose errors are not counted. Grey bands were not "
                       "answered: a gap, not agreement. Hollow dots are the owner's trial "
                       "answers. Drag across the strip to show that stretch below; click a dot "
                       "to open its stop and move the text to it.",
                  wide=True),
            panel("What was said", audio_bar(), html.Div(id="lecture-cut"),
                  html.Div(id="lecture-text", className="lecture-text"),
                  html.Div(id="lecture-notes"), text_key(), wide=True,
                  tools=[html.Button("‹ Earlier", id="lecture-earlier", n_clicks=0,
                                     className="step"),
                         html.Span(id="lecture-where", className="where"),
                         html.Button("Later ›", id="lecture-later", n_clicks=0,
                                     className="step")]),
            dcc.Store(id="lecture-window", data={part: view[part] for part in (*VIEW, "note")}),
            # Empty on purpose, and said so: when Back makes this page again, a store given no
            # data takes back the value it held, and the last history step would be written
            # again over the one Back went to.
            dcc.Store(id="lecture-address", data=None),
            # Where the player is when it leaves the stretch (assets/listen.js writes it); empty
            # for the same reason as the address.
            dcc.Store(id="lecture-playhead", data=None),
            dcc.Store(id="lecture-listen", data=None),
        ], className="lecture-page")

    def audio_bar():
        """The whole lecture's player, held at the top of the text while it scrolls. What it is
        saying is lit in the text and on the strip by assets/listen.js, which reads only the
        times `views.text_runs` gives each word."""
        return html.Div([
            html.Audio(id="lecture-audio", controls=True, preload="metadata",
                       className="lecture-player"),
            html.Span(id="lecture-now", className="now"),
            html.Button("Follow the voice", id="lecture-follow", hidden=True, className="step",
                        title="Scrolling stopped the text following the voice; this brings it "
                              "back"),
            html.Span(id="lecture-audio-note", className="audio-note"),
        ], id="lecture-audio-bar", className="audio-bar")

    def text_key():
        def item(sample, label):
            return html.Span([sample, label])
        return html.Div([
            item(html.Span("words", className="lt-run lt-stop lt-said key-sample"),
                 "one stop's words: click to open it"),
            item(html.Span("wrong", className="w-wrong"), "written wrong"),
            item(html.Span("said", className="w-missing"), "said, not written"),
            item(html.Span("extra", className="w-extra"), "written, nothing said"),
            item(html.Span("grey", className="w-never"), "never asked"),
            item(html.Span(" ", className="lt-run lt-stop lt-nothing-said key-sample"),
                 "a stop where nothing was said"),
            item(html.Span("word", className="lt-run lt-two-stops key-sample"),
                 "one word two stops settle, shown once"),
            item(html.Span("words", className="lt-run lt-stop lt-flag key-sample"),
                 "two readings of one moment, for a person to look at"),
            item(html.Span("words", className="lt-run lt-stop lt-outside key-sample"),
                 "not counted, named where it starts"),
            item(html.Span("words", className="lt-run lt-stop lt-unsettled key-sample"),
                 "not settled: the transcript's words, unchecked"),
            item(html.Span("words", className="lt-run lt-stop lt-said lt-now key-sample"),
                 "the stop the player is in"),
            item(html.Span("word", className="w-never lt-now key-sample"),
                 "a word timed on its own, being played"),
        ], className="legend text-key")

    @app.callback(Output("lecture-title", "children"), Input("lecture-window", "data"))
    def lecture_title(view):
        return tables.titles.get(view["lecture"], view["lecture"])

    # The view, held in `lecture-window`. Earlier and Later step by the stretch's own length; a
    # drag across the strip (its range, in the strip's `selectedData`) chooses the stretch; a dot
    # outside the stretch moves it there, its length kept; another lecture starts at its
    # beginning; the player, once it leaves the stretch, turns it to where it is (`views.follow`).
    # `by` says the player moved it, so the player is not sent back to the stretch's start, as it
    # is after any other move that leaves it outside. Every output is on this page, so Dash keeps
    # it from running when the page appears (an output elsewhere would make it run, and its "no
    # change" would then hold back the strip and the text, which wait on the view).
    @app.callback(Output("lecture-window", "data"),
                  Input("lecture-earlier", "n_clicks"), Input("lecture-later", "n_clicks"),
                  Input("tape-graph", "clickData"), Input("tape-graph", "selectedData"),
                  Input("lecture-pick", "value"), Input("lecture-marks", "value"),
                  Input("lecture-playhead", "data"),
                  State("lecture-window", "data"), prevent_initial_call=True)
    def lecture_moved(_earlier, _later, click, selected, lecture, marks, playhead, view):
        view = dict(view)
        seconds = tape_length(view["lecture"])
        trigger, note, by = ctx.triggered_id, None, None
        if trigger == "lecture-playhead":
            if not playhead or playhead.get("lecture") != view["lecture"]:
                return no_update
            moved = views.follow(view["start"], view["end"], playhead["at"], seconds)
            if moved == (view["start"], view["end"]):
                return no_update
            view["start"], view["end"] = moved
            by = "player"
        elif trigger == "lecture-pick":
            if lecture == view["lecture"]:
                return no_update
            seconds = tape_length(lecture)
            view["lecture"] = lecture
            view["start"], view["end"] = views.stretch(0.0, seconds)
        elif trigger == "lecture-marks":
            if marks == view["marks"]:
                return no_update
            view["marks"] = marks
            note = view.get("note")
        elif trigger in ("lecture-earlier", "lecture-later"):
            view["start"], view["end"] = views.step(
                view["start"], view["end"], seconds, 1 if trigger == "lecture-later" else -1)
        elif "tape-graph.selectedData" in ctx.triggered_prop_ids:
            # Only a range chooses. Plotly also reports a selection with no range: one with no
            # stops each time the strip is redrawn after a drag.
            if not selected or "x" not in (selected.get("range") or {}):
                return no_update
            low, high = sorted(60 * x for x in selected["range"]["x"])
            chosen = views.dragged(low, high, seconds)
            if not chosen:
                return no_update
            view["start"], view["end"], note = chosen["start"], chosen["end"], chosen["note"]
        else:
            if not click or not click.get("points"):
                return no_update
            at = click["points"][0]["x"] * 60
            if view["start"] <= at < view["end"]:
                return no_update
            view["start"], view["end"] = views.stretch_at(at, seconds,
                                                          view["end"] - view["start"])
        view["note"], view["by"] = note, by
        return view

    # The player's file follows the lecture; a lecture whose listening copy is refused gets no
    # player, and the reason in its place. The file is set only when the lecture changes, so a
    # move inside the lecture never reloads it.
    @app.callback(Output("lecture-audio", "src"), Output("lecture-audio", "hidden"),
                  Output("lecture-audio-note", "children"),
                  Input("lecture-window", "data"), State("lecture-audio", "src"))
    def player_file(view, src):
        try:
            found = views.lecture_audio(tables, view["lecture"])
        except views.Refused as refusal:
            return None, True, html.Span(f"No audio: {refusal}.", className="refusal inline")
        wanted = f"/audio/{view['lecture']}.mp3"
        return (no_update if src == wanted else wanted), False, tip("Which audio", found["help"],
                                                                    "end")

    # assets/listen.js keeps the player and the text together; it is told of every view here.
    app.clientside_callback(
        """function (view) {
            if (window.lectureListen) {
                window.lectureListen.view(view);
            }
            return window.dash_clientside.no_update;
        }""",
        Output("lecture-listen", "data"), Input("lecture-window", "data"))

    # The address follows the view (`views.history_step`). Only another lecture adds a step to
    # the browser's history; a drag, Earlier and Later, a dot and the switch replace it, so Back
    # goes to the lecture before (Mukul, 9 December). An address that already asks for the view
    # shown is left as it is: a bare `/lecture`, or one with a part the page refused, until the
    # view moves.
    @app.callback(Output("lecture-address", "data"), Input("lecture-window", "data"),
                  State("url", "search"), prevent_initial_call=True)
    def address_follows(view, search):
        return views.history_step(tables, search, view) or no_update

    # dcc.Location only ever adds a step when a callback writes it, so the history is written
    # here, in the browser. The same query then goes to `url`: it already matches the browser's
    # address, so dcc.Location adds nothing, and `route` sees the view it shows.
    app.clientside_callback(
        """function (step) {
            if (!step) {
                return window.dash_clientside.no_update;
            }
            var url = window.location.pathname + step.search + window.location.hash;
            if (step.add) {
                window.history.pushState({}, "", url);
            } else {
                window.history.replaceState(window.history.state, "", url);
            }
            return step.search;
        }""",
        Output("url", "search"), Input("lecture-address", "data"), prevent_initial_call=True)

    @app.callback(Output("tape-graph", "figure"), Output("tape-summary", "children"),
                  Output("tape-key", "children"), Input("lecture-window", "data"))
    def strip_view(view):
        try:
            found = tape(view["lecture"], view["marks"])
        except views.Refused as refusal:
            return go.Figure(), html.Div(str(refusal), className="refusal"), None
        low, high = view["start"], view["end"]
        summary = html.Div([
            html.Span(f"{found['minutes']:.1f} minutes"),
            html.Span(f"{found['settled_stops']:,} of {found['stops']:,} stops settled"),
            html.Span(f"stops cover {found['asked_share']} of the tape, settled ones "
                      f"{found['settled_share']}"),
            html.Span(f"{len(found['gaps'])} unanswered stretch"
                      + ("es" if len(found["gaps"]) != 1 else "")),
        ], className="summary")
        # Beside the lecture's counts, what awaits review in each language (ElevenLabs only).
        awaiting = (html.Div([tip("Awaiting review", views.FIELD_HELP["Awaiting review"]),
                              *[html.Span(line) for line in found["awaiting"]]],
                             className="summary awaiting") if found["awaiting"] else None)
        summary = html.Div([summary, awaiting])
        problems = (html.Div("Timing problems: " + "; ".join(found["problems"]),
                             className="refusal") if found["problems"] else None)
        present = {p["language"] for p in found["points"] if p["lane"] is None}
        key = ([html.Span([html.Span(className="key dot", style={"background": colour(language)}),
                           views.name(language)])
                for language in views.FIGURE_LANGUAGES if language in present]
               + ([html.Span([html.Span(className="key dot grey"), "other languages"])]
                  if present - set(views.FIGURE_LANGUAGES) else [])
               + [html.Span([html.Span(className="key band"), "not answered"]),
                  html.Span([html.Span(className="key band stretch"), "the stretch shown below"])])
        return strip_figure(found, low, high), html.Div([summary, problems]), key

    def strip_figure(found, low, high):
        figure = go.Figure()
        lanes = [lane for lane, _ in LANES if any(p["lane"] == lane for p in found["points"])]
        top = max([p["errors"] or 0 for p in found["points"] if p["lane"] is None] + [3])
        # A lane is a sixth of the error scale deep, so its label has room however high it runs.
        unit = max(1.0, top / 6)
        depth = {lane: -(n + 1) * unit for n, lane in enumerate(lanes)}
        groups = {}
        for point in found["points"]:
            group = (point["lane"] if point["lane"] else
                     point["language"] if point["language"] in COLOURS else "other")
            groups.setdefault(group, []).append(point)
        order = [*lanes, "other", *[language for language in views.FIGURE_LANGUAGES]]
        for group in order:
            points = groups.get(group, [])
            if not points:
                continue
            counted = group not in depth
            figure.add_trace(go.Scatter(
                x=[p["minute"] for p in points],
                y=[p["errors"] if counted else depth[group] for p in points],
                customdata=[p["key"] for p in points],
                hovertext=[p["hover"] + (" (owner's trial)" if p["owner_trial"] else "")
                           for p in points],
                hoverinfo="text", mode="markers",
                marker={"size": 8 if counted else 7,
                        "color": colour(group) if counted else "#c2c2c2",
                        "line": {"color": "#ffffff", "width": 1.5},
                        "symbol": ["circle-open" if p["owner_trial"] else "circle"
                                   for p in points]},
                # A drag chooses a stretch of time, not stops: no dot dims while it is drawn.
                unselected={"marker": {"opacity": 1}}))
        for gap in found["gaps"]:
            figure.add_vrect(x0=gap["from_minute"],
                             x1=max(gap["to_minute"], gap["from_minute"] + 0.05),
                             fillcolor="#eeeeee", opacity=1, line_width=0, layer="below")
        figure.add_vrect(x0=low / 60, x1=high / 60, fillcolor=STRETCH_FILL, opacity=1,
                         line_width=0, layer="below")
        step = max(1, top // 5)
        ticks = list(range(0, top + 1, step))
        names = dict(LANES)
        # A drag across the strip chooses the stretch: plotly's select mode, across only, so its
        # box runs the strip's full height, in the stretch's blue. A click on a dot still opens
        # its stop (plotly's default click mode, "event"). Both axes are fixed: nothing zooms.
        figure.update_layout(graph_layout(
            300, margin={"l": 150, "r": 24, "t": 8, "b": 40},
            dragmode="select", selectdirection="h",
            newselection={"line": {"color": COLOURS["english"], "width": 1, "dash": "solid"}},
            activeselection={"fillcolor": COLOURS["english"], "opacity": 0.12},
            xaxis=axis(range=[0, found["minutes"]], title="minutes into the lecture",
                       fixedrange=True),
            yaxis=axis(tickvals=[depth[lane] for lane in lanes] + ticks,
                       ticktext=[names[lane] for lane in lanes] + [str(t) for t in ticks],
                       range=[-(len(lanes) + 0.6) * unit, top + 0.8],
                       title="errors at the stop", fixedrange=True)))
        return figure

    # A drag longer than `views.LONGEST` is cut, and says so above the text, where the eye goes
    # after the drag: under ten minutes of text it would not be seen.
    @app.callback(Output("lecture-text", "children"), Output("lecture-where", "children"),
                  Output("lecture-notes", "children"), Output("lecture-earlier", "disabled"),
                  Output("lecture-later", "disabled"), Output("lecture-cut", "children"),
                  Input("lecture-window", "data"))
    def text_view(view):
        lecture, low, high = view["lecture"], view["start"], view["end"]
        seconds = tape_length(lecture)
        where = f"{views.clock(low)} to {views.clock(high)} of {views.clock(seconds)}"
        found = views.lecture_text(tables, lecture, marks=view["marks"], start=low, end=high)
        cut = html.P(view["note"], className="note boxed") if view.get("note") else None
        if found["refusal"]:
            return (html.Div(found["refusal"], className="refusal"), where, None, True, True, cut)
        notes = [
            html.P(f"#{entry['stop']} lies near {views.clock(entry['start'])} and could not "
                   "be placed in the text; its own panel says why.", className="note")
            for entry in found["unplaced"]]
        if found["elevenlabs_words"]:
            notes.append(html.P("ElevenLabs's word beside a never-asked word cannot be shown: "
                                f"{found['elevenlabs_words']}.", className="note boxed"))
        runs = views.text_runs(found)
        body = text_children(runs) if runs else html.P("Nothing in this stretch.",
                                                       className="note")
        return body, where, notes or None, low <= 0, high >= seconds, cut

    def times(start, end):
        """The times assets/listen.js lights an element over, as attributes; none when it has
        no time (it is then never lit)."""
        if start is None:
            return {}
        return {"data-start": f"{start:.3f}",
                "data-end": f"{(end if end is not None else start):.3f}"}

    def text_children(runs):
        """Each run as an inline span, so a stop's words wrap with the sentence; a stop's run
        is a button for the mouse and the keyboard (Enter, in assets/drawer.js).

        The player lights a stop's run over its stop's times, and a word over its own times
        where it has them (never-asked words, and an unsettled stop's transcript words). A
        settled stop's words share their stop's times, so the run alone carries them."""
        out, seen = [], set()
        for n, run in enumerate(runs):
            words = []
            for i, word in enumerate(run["words"]):
                if i:
                    words.append(" ")
                own = (run["kind"] == "never-asked"
                       or (word["start"], word["end"]) != (run["start"], run["end"]))
                classes = " ".join(part for part in (f"w-{word['mark']}" if word["mark"] else "",
                                                     "lt-word" if own and word["start"] is not None
                                                     else "") if part)
                words.append(html.Span(word["text"], title=word["title"],
                                       className=classes or None,
                                       **(times(word["start"], word["end"]) if own else {})))
            if run["kind"] == "nothing-said":
                words = [" "]
            head = []
            if run["opens"]:
                head.append(html.Span(run["opens"], className="lt-opens"))
            if run["flagged"] and not seen.issuperset(run["flags"]):
                head.append(html.Span("two readings", className="lt-flag-chip"))
                seen.update(run["flags"])
            classes = (f"lt-run lt-{run['kind']} lt-{run['state']}"
                       + (" lt-flag" if run["flagged"] else ""))
            if run["key"]:
                out.append(html.Span(head + [html.Span(words, className=classes + " lt-stop",
                                                       title=run["title"], tabIndex=0,
                                                       role="button",
                                                       id={"type": "text-stop", "key": run["key"],
                                                           "n": n}, n_clicks=0,
                                                       **times(run["start"], run["end"]))]))
            else:
                out.append(html.Span(head + [html.Span(words, className=classes)]))
            out.append(" ")
        return out

    # A stop's words in the text, and its dot on the strip, open it in the panel. A new stretch's
    # runs start with no clicks, so only a real click (a count above zero) opens anything.
    @app.callback(Output("drawer-title", "children", allow_duplicate=True),
                  Output("drawer-body", "children", allow_duplicate=True),
                  Output("drawer", "className", allow_duplicate=True),
                  Input({"type": "text-stop", "key": ALL, "n": ALL}, "n_clicks"),
                  prevent_initial_call=True)
    def text_opened(_clicks):
        clicked = ctx.triggered_id
        if not clicked or not ctx.triggered or not ctx.triggered[0]["value"]:
            return no_update, no_update, no_update
        return open_drawer(clicked["key"])

    @app.callback(Output("drawer-title", "children", allow_duplicate=True),
                  Output("drawer-body", "children", allow_duplicate=True),
                  Output("drawer", "className", allow_duplicate=True),
                  Input("tape-graph", "clickData"), prevent_initial_call=True)
    def tape_opened(click):
        if not click or not click.get("points"):
            return no_update, no_update, no_update
        return open_drawer(click["points"][0]["customdata"])

    # The three tables are made together, so one callback serves them.
    @app.callback(Output("drawer-title", "children", allow_duplicate=True),
                  Output("drawer-body", "children", allow_duplicate=True),
                  Output("drawer", "className", allow_duplicate=True),
                  Input("pairs-table", "active_cell"), Input("invented-table", "active_cell"),
                  Input("missing-table", "active_cell"),
                  State("pairs-table", "derived_viewport_data"),
                  State("invented-table", "derived_viewport_data"),
                  State("missing-table", "derived_viewport_data"),
                  prevent_initial_call=True)
    def errors_opened(pair_cell, invented_cell, missing_cell, pair_rows, invented_rows,
                      missing_rows):
        cell, rows = {"pairs-table": (pair_cell, pair_rows),
                      "invented-table": (invented_cell, invented_rows),
                      "missing-table": (missing_cell, missing_rows)}.get(ctx.triggered_id,
                                                                         (None, None))
        if not cell or not rows or cell["row"] >= len(rows):
            return no_update, no_update, no_update
        return open_drawer(rows[cell["row"]]["example"])

    return app


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("tables", nargs="?", help="a tables folder; default is the newest under "
                        "data/reference/review/eval/")
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args(argv)

    missing = [name for name in NEEDED if importlib.util.find_spec(name) is None]
    if missing:
        print(f"refused - this Python lacks {', '.join(missing)}; run it with "
              ".venv-eval/Scripts/python.exe", file=sys.stderr)
        return 2
    from scripts.eval_app import views
    try:
        tables = views.load(Path(args.tables) if args.tables else views.newest())
    except views.Refused as refusal:
        print(f"refused - {refusal}", file=sys.stderr)
        return 2
    checked = sum(1 for row in tables.stops
                  if row["settled"] is not None and row["elevenlabs"] is not None)
    disagree = views.check_strict(tables)
    if disagree:
        print(f"refused - at {len(disagree)} stops the texts the tables store do not give back "
              f"the tables' strict split (first: {disagree[0]}), so the marks would not be the "
              "tables' count", file=sys.stderr)
        return 2
    print(f"tables {tables.folder.name}: {len(tables.stops):,} stops; the strict split agrees on "
          f"all {checked:,} settled stops with an ElevenLabs version.")
    if tables.no_estimate:
        print(f"no figure: {tables.no_estimate}")
    print(f"Open http://127.0.0.1:{args.port}/ . Ctrl+C stops it.", flush=True)
    build(tables, checked).run(host="127.0.0.1", port=args.port, debug=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
