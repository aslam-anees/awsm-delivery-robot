"""Teaching assignment and crossing models; no distributed guarantees."""
from collections.abc import Sequence
from dataclasses import dataclass

# --8<-- [start:assignment]
def hungarian(cost: Sequence[Sequence[int]]) -> tuple[list[int], int]:
    n = len(cost)
    if n == 0 or any(len(row) != n for row in cost):
        raise ValueError("cost matrix must be nonempty and square")
    u = [0] * (n + 1)
    v = [0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [float("inf")] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = float("inf")
            j1 = 0
            for j in range(1, n + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    assignment = [0] * n
    for j in range(1, n + 1):
        assignment[p[j] - 1] = j - 1
    return assignment, -v[0]

# --8<-- [end:assignment]

# --8<-- [start:crossing]
def find_cycle(waiting_for: dict[str, str]) -> list[str]:
    for start in waiting_for:
        path = []
        node = start
        while node in waiting_for:
            if node in path:
                return path[path.index(node):] + [node]
            path.append(node)
            node = waiting_for[node]
    return []

def clock(ms: int) -> str:
    total = 2 * 3600 + 40 * 60 + ms // 1000
    hour, rest = divmod(total, 3600)
    minute, second = divmod(rest, 60)
    return f"{hour:02d}:{minute:02d}:{second:02d}"

@dataclass
class Reservation:
    owner: str
    expires_at_ms: int

class Crossing:
    def __init__(self) -> None:
        self.reservation: Reservation | None = None
        self.occupant: str | None = None

    def request(self, robot: str, now_ms: int, clear: bool) -> str:
        lease = self.reservation
        if lease and now_ms >= lease.expires_at_ms:
            if self.occupant is not None or not clear:
                return "wait: expired lease, crossing not confirmed clear"
            self.reservation = None
        if not clear or self.occupant is not None:
            return "wait: crossing not clear"
        if self.reservation is None:
            self.reservation = Reservation(robot, now_ms + 30_000)
        if self.reservation.owner == robot:
            return f"granted until {clock(self.reservation.expires_at_ms)}"
        return f"wait: reserved for {self.reservation.owner}"

    def enter(self, robot: str, now_ms: int) -> None:
        lease = self.reservation
        if lease is None or lease.owner != robot or now_ms >= lease.expires_at_ms:
            raise RuntimeError("no current reservation")
        self.occupant = robot

    def release(self, robot: str) -> None:
        if self.occupant != robot:
            raise RuntimeError("robot does not occupy crossing")
        self.occupant = None
        self.reservation = None

# --8<-- [end:crossing]
