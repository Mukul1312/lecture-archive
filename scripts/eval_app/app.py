"""The evaluation's own pages, on this machine only: Overview, Lectures, Stops and Errors.

    .venv-eval/Scripts/python.exe -m scripts.eval_app.app                 # the newest tables
    .venv-eval/Scripts/python.exe -m scripts.eval_app.app data/reference/review/eval/<export>
    .venv-eval/Scripts/python.exe -m scripts.eval_app.app --port 8060

Runs in `.venv-eval`, which holds Dash. It reads one tables folder, the `estimate.json` beside it
and the stops' clips, and writes nothing. It listens on 127.0.0.1; every script and stylesheet
comes from this machine, and no response may be cached. What each page says comes from `views`,
which is tested; the layout here is checked by hand.

Before it serves anything it works out every settled stop's strict split from the texts the
tables store and refuses to start if one differs from the tables' own, because every mark, pair
and run on the pages comes from that alignment.
"""

import argparse
import importlib.util
import sys
from functools import lru_cache
from pathlib import Path

NEEDED = ("dash", "flask", "plotly")
PORT = 8060
HERE = Path(__file__).resolve().parent

MARKS = (("correct", "written as said"), ("wrong", "written wrong"),
         ("extra", "written, nothing said"), ("missing", "said, not written"),
         ("uncounted", "not counted (a filler or a mark)"))


def build(tables, checked: int):
    """The Dash app for these tables. `checked` is how many stops the start-up check compared."""
    import plotly.graph_objects as go
    from dash import Dash, Input, Output, State, ctx, dash_table, dcc, html, no_update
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

    # The tables do not change while the app runs, so each page's content is worked out once.
    overview = lru_cache(None)(lambda: views.overview(tables))
    pairs = lru_cache(None)(lambda language: views.confused_pairs(tables, language))
    found_runs = lru_cache(None)(lambda language: views.runs(tables, language))
    tape = lru_cache(None)(lambda lecture: views.tape(tables, lecture))

    languages = sorted({row["counted_as"] for row in tables.stops},
                       key=lambda language: list(views.NAMES).index(language)
                       if language in views.NAMES else 99)
    language_options = [{"label": views.name(language), "value": language}
                        for language in languages]
    lecture_options = [{"label": title, "value": lecture}
                       for lecture, title in sorted(tables.titles.items(), key=lambda kv: kv[1])]

    def table(rows, identifier, columns=None, page_size=15, **options):
        """A table. Given its columns it exists even when empty, so a callback reading it fires."""
        if not rows and columns is None:
            return html.P("Nothing to list.", className="muted")
        fields = columns or [field for field in rows[0] if field != "id"]
        if not rows:
            return html.Div([html.P("Nothing to list.", className="muted"),
                             dash_table.DataTable(id=identifier, data=[], columns=[
                                 {"name": f.replace("_", " "), "id": f} for f in fields])])
        return dash_table.DataTable(
            id=identifier, data=rows, page_size=page_size,
            columns=[{"name": field.replace("_", " "), "id": field} for field in fields],
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "left", "padding": "6px 8px", "fontSize": "13px",
                        "fontFamily": "system-ui, sans-serif", "whiteSpace": "normal",
                        "height": "auto", "maxWidth": "420px"},
            style_header={"fontWeight": "600", "backgroundColor": "#eef2f7"}, **options)

    # ---- the frame every page shares -----------------------------------------------------------
    note = views.trial_note(tables)
    app.layout = html.Div([
        dcc.Location(id="url"),
        html.Header([
            html.Div([html.Span("Evaluation", className="brand"),
                      html.Span(f"ElevenLabs against what was said · tables "
                                f"{tables.manifest['export']}", className="subtitle")]),
            html.Nav([dcc.Link("Overview", href="/"), dcc.Link("Lectures", href="/lectures"),
                      dcc.Link("Stops", href="/stops"), dcc.Link("Errors", href="/errors")]),
        ]),
        html.Div(note, className="trial") if note else None,
        html.Main(id="page"),
    ])

    @app.callback(Output("page", "children"), Input("url", "pathname"))
    def route(path):
        pages = {"/": overview_page, "/lectures": lectures_page, "/stops": stops_page,
                 "/errors": errors_page}
        return pages.get(path or "/", lambda: html.P(f"No page at {path}."))()

    # ---- Overview -------------------------------------------------------------------------------
    def overview_page():
        page = overview()
        checks = page["checks"] + [
            f"The marks, pairs and runs on these pages come from the cheapest alignment of the "
            f"texts the tables store. Worked out again at start-up, it gives the tables' own "
            f"strict split on all {checked:,} stops that have a settled text and an ElevenLabs "
            "version."]
        if page["no_figure"]:
            return html.Div([
                html.H1("Overview"),
                html.Div(page["no_figure"], className="refusal"),
                html.H2("The counts that exist"),
                html.P("Lecturer's stops only. Counts, not rates.", className="muted"),
                table(page["counts"], "counts"),
                html.H2("Checks"), html.Ul([html.Li(line) for line in checks]),
            ])
        cards = [figure_card(figure) for figure in page["figures"]]
        return html.Div([
            html.H1("Overview"),
            html.P(page["claim"], className="claim"),
            html.P("Each language has its own figure. Nothing on these pages adds English, "
                   "Sanskrit and Bengali together.", className="muted"),
            html.Div(cards, className="cards"),
            html.H2("Languages with counts and no rate"),
            table(page["others"], "others"),
            html.H2("How to read the figure"),
            html.Ul([html.Li(line) for line in page["reading"]]),
            html.P(page["interval_check"]) if page["interval_check"] else None,
            html.H2("The rules it was made under"),
            html.Ul([html.Li(line) for line in page["rules"]]),
            html.H2("Checks"),
            html.Ul([html.Li(line) for line in checks]),
        ])

    def figure_card(figure):
        if figure["rate"] is None:
            headline = [html.Div("No rate", className="rate none"),
                        html.Div(figure["rate_reason"], className="reason")]
        else:
            headline = [html.Div(figure["rate"], className="rate"),
                        html.Div(f"{figure['level']} interval {figure['interval']}"
                                 if figure["interval"] else
                                 f"No interval: {figure['interval_reason']}",
                                 className="interval")]
        whole, both = figure["whole_lectures_only"], figure["both_are_right"]
        return html.Section([
            html.H2(figure["language"]),
            *headline,
            html.P(f"{figure['errors']:,} errors in {figure['words']:,} words heard, from "
                   f"{figure['lectures']} lectures. ElevenLabs's word error rate against what was "
                   "said."),
            html.Dl([
                html.Dt("Share of the lectures' words in the figure"),
                html.Dd(f"{figure['share_in_figure']} of {figure['words_in_the_lectures']:,}"),
                html.Dt("Words resting on the owner's trial answers"),
                html.Dd(f"{figure['owner_trial_words']:,} of {figure['words']:,}"),
                html.Dt("Whole lectures only"),
                html.Dd(f"{whole['rate']}, interval {whole['interval']} ({whole['lectures']} "
                        "lectures)" if whole["rate"] and whole["interval"] else
                        (whole["rate"] or whole["rate_reason"])),
                html.Dt("If \"both are right\" answers are not errors"),
                html.Dd(f"{both['rate']}, interval {both['interval']}: {both['taken_off']:,} "
                        f"errors at {both['stops']:,} stops taken off, {both['errors']:,} left. "
                        "A labelled second figure; which is the rate is not decided."
                        if both["rate"] and both["interval"] else
                        (both["rate"] or both["rate_reason"])),
                html.Dt("Pass mark"),
                html.Dd(figure["pass_mark"] if figure["pass_mark"] is not None
                        else figure["pass_mark_reason"]),
            ]),
            html.H3("Outside the figure"),
            html.Ul([html.Li(line) for line in figure["outside"]]),
            html.H3("What the claim leaves out"),
            html.Ul([html.Li(line) for line in figure["leaves_out"]]),
        ], className="card")

    # ---- Lectures -------------------------------------------------------------------------------
    def lectures_page():
        return html.Div([
            html.H1("Lectures"),
            html.P("One row per lecture and language. A lecture's rate is its errors over the "
                   "lecturer's words heard there, with no interval. \"Rate without it\" is the "
                   "language's figure with this lecture left out, so it shows which lectures move "
                   "the figure. \"Answered\" is whole or part.", className="muted"),
            dcc.Dropdown(id="lectures-language", options=language_options, value=None,
                         placeholder="Every language", className="picker"),
            html.Div(id="lectures-table"),
        ])

    @app.callback(Output("lectures-table", "children"), Input("lectures-language", "value"))
    def lectures_table(language):
        rows = views.lecture_table(tables, language)
        if not rows:
            return html.P("No answers yet.", className="muted")
        return table(rows, "lectures", page_size=60, sort_action="native",
                     filter_action="native")

    # ---- Stops ----------------------------------------------------------------------------------
    def stops_page():
        return html.Div([
            html.H1("Stops"),
            html.P("Every stop. Pick from the lists, or type in the row under a column's name to "
                   "filter it (a number, or text such as caitanya); click a column's name to "
                   "sort. Click a row to open the stop. \"errors\" is the import's count, the one "
                   "the figure uses; the strict columns forgive nothing.", className="muted"),
            html.Div([
                dcc.Dropdown(id="stops-language", options=language_options,
                             placeholder="Every language", className="picker"),
                dcc.Dropdown(id="stops-lecture", options=lecture_options,
                             placeholder="Every lecture", className="picker wide"),
                dcc.Dropdown(id="stops-counts-in", placeholder="Wherever it counts",
                             className="picker",
                             options=[{"label": label, "value": value or "nothing"}
                                      for value, label in views.COUNTS_IN.items()]),
            ], className="pickers"),
            html.Div(id="stops-count", className="muted"),
            # Filled by stops_table. Rows carry their stop's key as `id`, so a click names it.
            table([{field: "" for field in stop_columns}], "stops-table", columns=stop_columns,
                  page_size=20, filter_action="native", sort_action="native"),
            html.Div(id="stop-detail"),
        ])

    stop_columns = ["lecture", "stop", "tape", "language", "kind", "state", "answer", "by_role",
                    "answer_from", "counts_in", "errors", "words", "strict_wrong",
                    "strict_missing", "strict_extra", "difference", "timing_in_doubt",
                    "confidence_min", "said", "elevenlabs"]

    @app.callback(Output("stops-table", "data"), Output("stops-count", "children"),
                  Input("stops-language", "value"), Input("stops-lecture", "value"),
                  Input("stops-counts-in", "value"))
    def stops_table(language, lecture, counts_in):
        rows = views.stop_rows(tables, language, lecture, counts_in)
        return rows, f"{len(rows):,} stops."

    @app.callback(Output("stop-detail", "children"), Input("stops-table", "active_cell"),
                  prevent_initial_call=True)
    def stop_opened(cell):
        if not cell or not cell.get("row_id"):
            return no_update
        return stop_panel(cell["row_id"])

    def spans(line):
        if line.get("counted") == "absent":
            return html.Span(line["empty"], className="muted")
        return [html.Span(span["text"], className=f"w w-{span['mark']}", title=span["detail"])
                for span in line["spans"]]

    def stop_panel(stop_key, window=None):
        try:
            detail = views.stop_detail(tables, stop_key)
        except views.Refused as refusal:
            return html.Div(str(refusal), className="refusal")
        lines = []
        for line in detail["lines"]:
            lines.append(html.Div([html.Div(line["source"], className="source"),
                                   html.Div(spans(line), className="words")], className="line"))
            if line.get("counted") == "folded":
                lines.append(html.Div("Shown as counted, folded: its written words do not map "
                                      "one to one onto the words counted (a bracketed "
                                      "reference or a joined contraction).", className="muted"))
        return html.Div([
            html.H2(f"Stop {detail['stop']}"),
            html.Div(detail["note"], className="note") if detail["note"] else None,
            html.Div(lines, className="texts"),
            legend(),
            html.Audio(src=f"/clip/{detail['lecture']}/{detail['stop']}.flac", controls=True,
                       preload="none", className="player"),
            html.Dl([item for label, value in detail["facts"]
                     for item in (html.Dt(label), html.Dd(value))], className="facts"),
            window,
        ], className="detail")

    def legend():
        return html.Div([html.Span("Marks: ", className="muted")] +
                        [html.Span(label, className=f"w w-{mark}") for mark, label in MARKS] +
                        [html.Span(" by the strict alignment; hover a word for its tokens.",
                                   className="muted")], className="legend")

    # ---- Errors ---------------------------------------------------------------------------------
    def errors_page():
        return html.Div([
            html.H1("Errors"),
            html.P("The lecturer's stops behind a language's figure. Pairs and runs come from the "
                   "strict alignment over folded words, which forgives nothing; the figure "
                   "forgives a romanisation a reader accepts. Key terms are step 10 and are not "
                   "on this page.", className="muted"),
            dcc.Dropdown(id="errors-language", options=language_options, value="english",
                         clearable=False, className="picker"),
            html.Div(id="errors-content"),
            html.H2("Errors along one lecture"),
            html.P("Each stop at its place on the tape. Lanes below zero hold the stops outside "
                   "the figure. A shaded stretch was not answered: a gap, not agreement. Open "
                   "circles are the owner's trial answers. Click a stop to open it with its "
                   "neighbours.", className="muted"),
            dcc.Dropdown(id="tape-lecture", options=lecture_options,
                         value=lecture_options[0]["value"], clearable=False,
                         className="picker wide"),
            html.Div(id="tape-summary"),
            dcc.Graph(id="tape-graph", config={"displaylogo": False}),
            html.Div(id="tape-detail"),
        ])

    @app.callback(Output("errors-content", "children"), Input("errors-language", "value"))
    def errors_content(language):
        found = pairs(language)
        made = found_runs(language)
        if not found["stops"]:
            return html.P(f"No settled stops of the lecturer in {views.name(language)}.",
                          className="muted")
        return html.Div([
            html.P(f"{found['stops']:,} stops ({found['owner_trial']:,} answered in the owner's "
                   f"trial). The import counts {found['el_errors']:,} errors there. The strict "
                   f"alignment finds {found['pairs']:,} wrong words ({found['distinct']:,} "
                   f"different pairs), {made['missing_words']:,} missing and "
                   f"{made['invented_words']:,} invented, which are the tables' strict columns "
                   f"({found['el_wrong']:,}, {made['el_missing']:,}, {made['el_extra']:,})."),
            html.H2("Most-confused words"),
            html.P("\"reader accepts\": the said word carried diacritics and the written one is a "
                   "romanisation a reader would recognise (the scorer's rule), so the figure "
                   "usually forgives it. Click a row to open its first stop.", className="muted"),
            table(found["rows"], "pairs-table", page_size=15, sort_action="native",
                  columns=["said", "written", "times", "stops", "reader_accepts", "example"]),
            html.Div([
                html.Div([html.H2("Invented runs"),
                          html.P("Written where nothing was said. Click a row to open its "
                                 "first stop.", className="muted"),
                          table(made["invented_shape"], "invented-shape"),
                          table(made["invented"], "invented-table", page_size=10,
                                columns=["words", "length", "times", "example"])],
                         className="half"),
                html.Div([html.H2("Missing runs"),
                          html.P("Said and not written.", className="muted"),
                          table(made["missing_shape"], "missing-shape"),
                          table(made["missing"], "missing-table", page_size=10,
                                columns=["words", "length", "times", "example"])],
                         className="half"),
            ], className="halves"),
            html.Div(id="errors-detail"),
        ])

    @app.callback(Output("tape-graph", "figure"), Output("tape-summary", "children"),
                  Input("tape-lecture", "value"))
    def tape_view(lecture):
        try:
            found = tape(lecture)
        except views.Refused as refusal:
            return go.Figure(), html.Div(str(refusal), className="refusal")
        return tape_figure(found), html.Div([
            html.P(f"{found['title']}: {found['minutes']:.1f} minutes, from "
                   f"{found['length_from']}. {found['stops']:,} stops, {found['settled_stops']:,} "
                   f"with a settled text. The stops cover {found['asked_share']} of the tape and "
                   f"the settled ones {found['settled_share']}; the rest is silence, words nobody "
                   "was asked about, or unanswered."),
            html.Ul([html.Li(gap["text"]) for gap in found["gaps"]]) if found["gaps"] else None,
            html.Div("Timing problems: " + "; ".join(found["problems"]), className="refusal")
            if found["problems"] else None,
        ])

    lanes = {"not-lecturer": -1, "timing-in-doubt": -2, "nothing": -3}
    lane_names = {"not-lecturer": "not the lecturer", "timing-in-doubt": "timing in doubt",
                  "nothing": "nothing settled"}
    colours = {"english": "#2563eb", "sanskrit": "#b45309", "bengali": "#059669",
               "odia": "#7c3aed", "mixed": "#db2777", "unknown": "#6b7280", "other": "#0f766e"}

    def tape_figure(found):
        figure = go.Figure()
        groups = {}
        for point in found["points"]:
            if point["counts_in"] == "lecturer":
                group = ("lecturer", point["language"])
            else:
                group = (point["counts_in"], None)
            groups.setdefault(group, []).append(point)
        for (where, language), points in sorted(groups.items(), key=lambda g: str(g[0])):
            lecturer = where == "lecturer"
            figure.add_trace(go.Scatter(
                x=[p["minute"] for p in points],
                y=[p["errors"] if lecturer else lanes[where] for p in points],
                customdata=[p["key"] for p in points],
                hovertext=[p["hover"] + (" (owner's trial)" if p["owner_trial"] else "")
                           for p in points],
                hoverinfo="text", mode="markers",
                name=(f"{views.name(language)}, the lecturer" if lecturer else lane_names[where]),
                marker={"size": 7, "color": colours.get(language, "#9ca3af") if lecturer
                        else "#9ca3af",
                        "symbol": ["circle-open" if p["owner_trial"] else "circle"
                                   for p in points]}))
        for gap in found["gaps"]:
            figure.add_vrect(x0=gap["from_minute"], x1=max(gap["to_minute"],
                                                           gap["from_minute"] + 0.05),
                             fillcolor="#e5e7eb", opacity=0.6, line_width=0, layer="below")
        top = max([p["errors"] or 0 for p in found["points"]] + [3])
        figure.update_layout(
            height=420, margin={"l": 120, "r": 20, "t": 20, "b": 50},
            xaxis={"title": "minutes on the tape", "range": [0, found["minutes"]]},
            yaxis={"title": "ElevenLabs errors (the import's count)",
                   "tickvals": [-3, -2, -1] + list(range(0, top + 1, max(1, top // 6))),
                   "ticktext": [lane_names["nothing"], lane_names["timing-in-doubt"],
                                lane_names["not-lecturer"]]
                   + [str(v) for v in range(0, top + 1, max(1, top // 6))],
                   "range": [-3.6, top + 0.8]},
            legend={"orientation": "h", "y": -0.2}, plot_bgcolor="white")
        return figure

    @app.callback(Output("tape-detail", "children"), Input("tape-graph", "clickData"),
                  prevent_initial_call=True)
    def tape_opened(click):
        if not click or not click.get("points"):
            return no_update
        stop_key = click["points"][0]["customdata"]
        return stop_panel(stop_key, window=tape_window(stop_key))

    # The three tables always exist together (see `table`), so one callback serves them.
    @app.callback(Output("errors-detail", "children"),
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
            return no_update
        return stop_panel(rows[cell["row"]]["example"])

    def tape_window(stop_key):
        try:
            window = views.tape_window(tables, stop_key)
        except views.Refused as refusal:
            return html.Div(str(refusal), className="refusal")
        return html.Div([
            html.H3("Its neighbours on the tape: ElevenLabs's words, marked against what was said"),
            html.Div([html.Div([
                html.Div(f"{item['tape']} · {item['stop']} · {item['language']} · "
                         f"{item['counts_in']}", className="source"),
                html.Div([html.Span(span["text"], className=f"w w-{span['mark']}",
                                    title=span["detail"]) for span in item["spans"]]
                         or html.Span("no ElevenLabs words", className="muted"),
                         className="words"),
            ], className="line this" if item["this"] else "line") for item in window],
                className="texts"),
        ])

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
