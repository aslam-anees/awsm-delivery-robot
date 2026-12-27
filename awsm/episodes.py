"""Chapters 9 and 10: demonstrations, honest splits, and traceable labels."""

from dataclasses import dataclass

REQUIRED = frozenset({"task", "operator", "robot", "start_ms", "end_ms",
                      "outcome", "calibration"})


# --8<-- [start:validate]
def validate_episode(episode: dict, max_duration_ms: int = 120_000) -> list[str]:
    problems = [f"missing:{name}" for name in sorted(REQUIRED - episode.keys())]
    start, end = episode.get("start_ms"), episode.get("end_ms")
    if start is not None and end is not None:
        if end <= start:
            problems.append("non_positive_duration")
        elif end - start > max_duration_ms:
            problems.append("suspiciously_long")
    if episode.get("outcome") not in (None, "placed", "failed", "aborted"):
        problems.append("unknown_outcome")
    return problems
# --8<-- [end:validate]


# --8<-- [start:split]
def group_split(episodes: list[dict], key: str,
                held_out: set[str]) -> tuple[list[str], list[str]]:
    """Split by the source of change (a day, a site, a corridor), never by frame."""
    train, test = [], []
    for ep in episodes:
        (test if ep[key] in held_out else train).append(ep["id"])
    leaked = {ep[key] for ep in episodes if ep["id"] in train} & held_out
    assert not leaked, f"group leaked into training: {leaked}"
    return train, test
# --8<-- [end:split]


# --8<-- [start:labels]
@dataclass(frozen=True)
class Label:
    episode: str
    version: int
    value: str
    reviewer: str
    supersedes: int | None = None


def current_label(history: list[Label], episode: str) -> Label:
    versions = [label for label in history if label.episode == episode]
    return max(versions, key=lambda label: label.version)
# --8<-- [end:labels]
