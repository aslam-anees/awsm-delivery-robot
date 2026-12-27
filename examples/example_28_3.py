from dataclasses import dataclass

MAX_AGE_NS = 100_000_000


@dataclass(frozen=True)
class FrameStamp:
    label: str
    captured_ns: int


def refusal(frame: FrameStamp, now_ns: int) -> str:
    age_ns = now_ns - frame.captured_ns
    if frame.captured_ns <= 0:
        return "refuse:missing_stamp"
    if age_ns < 0:
        return "refuse:future_stamp"
    if age_ns > MAX_AGE_NS:
        return f"refuse:stale:{age_ns // 1_000_000}ms"
    return f"accept:{age_ns // 1_000_000}ms"


now_ns = 12_500_000_000
frames = [
    FrameStamp("fresh", 12_450_000_000),
    FrameStamp("boundary", 12_400_000_000),
    FrameStamp("stale", 12_350_000_000),
    FrameStamp("future", 12_510_000_000),
    FrameStamp("missing", 0),
]
for frame in frames:
    print(f"{frame.label:8s} -> {refusal(frame, now_ns)}")
