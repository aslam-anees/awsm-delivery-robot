"""Chapter 5: parse the bay label with code; call a model only for the leftovers."""

import re
from dataclasses import dataclass

# --8<-- [start:labels]
LABEL = re.compile(r"^BAY-(N[1-4])-TOTE-(\d{4})$")


@dataclass(frozen=True)
class LabelContext:
    approved_bays: frozenset[str]
    task_tote: str | None = None


def parse_label(text: str, ctx: LabelContext) -> dict:
    match = LABEL.fullmatch(text.strip().upper())
    if match is None:
        return {"status": "unknown", "reason": "format_mismatch"}
    bay, tote = match.groups()
    if bay not in ctx.approved_bays:
        return {"status": "reject", "reason": "bay_not_permitted"}
    if ctx.task_tote is not None and tote != ctx.task_tote:
        return {"status": "reject", "reason": "wrong_tote"}
    return {"status": "accept", "bay": bay, "tote": tote, "source": "parser"}


def route_label(text: str, ctx: LabelContext, reader) -> dict:
    parsed = parse_label(text, ctx)
    if parsed["status"] != "unknown":
        return parsed                  # the parser decided; no model call
    guess = reader(text)               # e.g. an OCR or vision-language model
    if guess is None:
        return {"status": "unknown", "reason": "reader_abstained"}
    checked = parse_label(guess, ctx)  # the model's answer must pass the same rules
    if checked["status"] == "accept":
        return {**checked, "source": "reader"}
    return checked
# --8<-- [end:labels]
