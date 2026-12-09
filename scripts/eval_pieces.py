"""The forgiven and charged pieces of a stop row, read for a person (tables 0.5, strict first).

Kept apart from `scripts.eval_forgiven`, which makes the pieces, because the evaluation's pages
(`scripts.eval_app`) read them in `.venv-eval`, which has no `jsonschema`, and `eval_forgiven`
needs the import's tokens (`scripts.review_import`), which need it. Nothing here imports more
than the standard library.
"""


def describe(listed: list[dict] | None, field: str) -> str:
    """Forgiven or charged pieces of a stop as one line, for a person: `label: settled /
    elevenlabs (errors)`, "nothing" for a text with no word there, the English word that gave
    the label, and whether the pair awaits review: `english: then / than (1, then is English,
    awaiting review)`."""
    def one(piece: dict) -> str:
        notes = [str(piece["errors"])]
        if piece.get("english"):
            notes.append(f"{piece['english']} is English")
        if piece.get("awaiting"):
            notes.append("awaiting review")
        return (f"{piece[field]}: {piece['settled'] or 'nothing'} / "
                f"{piece['elevenlabs'] or 'nothing'} ({', '.join(notes)})")
    return "; ".join(one(piece) for piece in listed or [])


def awaiting_pairs(rows) -> set[tuple[str, str]]:
    """The distinct pairs awaiting review among stop rows' charged pieces."""
    return {(piece["settled"], piece["elevenlabs"]) for row in rows
            for piece in row.get("charged") or [] if piece["awaiting"]}
