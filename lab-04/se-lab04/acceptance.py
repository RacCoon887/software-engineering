"""Executable acceptance scenarios for Lab 04 Variant 1 (Laboratory visits)."""
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    id: str
    member: bool
    start: int
    end: int
    seats: int


def _overlaps(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    return max(a_start, b_start) < min(a_end, b_end)


def decide(
    proposal: Request,
    book: dict[str, Request],
    capacity: int = 6,
    closures: tuple[tuple[int, int], ...] = (),
) -> str:
    if capacity <= 0:
        raise ValueError("Capacity must be positive")
    if not isinstance(proposal.id, str) or not proposal.id.strip():
        return "invalid-id"
    if not proposal.member:
        return "denied"
    if not (
        type(proposal.start) is int
        and type(proposal.end) is int
        and 0 <= proposal.start < proposal.end <= 480
    ):
        return "invalid-time"
    if type(proposal.seats) is not int or not (1 <= proposal.seats <= capacity):
        return "invalid-seats"
    if proposal.id in book:
        return "duplicate-retry" if book[proposal.id] == proposal else "id-conflict"
    for c_start, c_end in closures:
        if _overlaps(proposal.start, proposal.end, c_start, c_end):
            return "closed"

    changes = defaultdict(int)
    for r in [*book.values(), proposal]:
        changes[r.start] += r.seats
        changes[r.end] -= r.seats

    occupied = 0
    for t in sorted(changes):
        occupied += changes[t]
        if occupied > capacity:
            return "full"
    return "accepted"


def accept(
    proposal: Request,
    book: dict[str, Request],
    capacity: int = 6,
    closures: tuple[tuple[int, int], ...] = (),
) -> str:
    status = decide(proposal, book, capacity=capacity, closures=closures)
    if status == "accepted":
        book[proposal.id] = proposal
    return status


def run_baseline_scenarios() -> list[tuple[str, str, object, object]]:
    book: dict[str, Request] = {}
    base = Request("BASE", True, 60, 120, 4)
    results = []

    results.append(("T01", "R1", accept(Request("X", False, 10, 20, 1), book), "denied"))
    results.append(("T02", "R2,R8", accept(Request("T", True, 60, 60, 1), book), "invalid-time"))
    results.append(("T03", "R3", accept(Request("S", True, 10, 20, 7), book), "invalid-seats"))
    results.append(("T04", "R3", accept(base, book), "accepted"))
    results.append(("T05", "R2,R3", accept(Request("Q3", True, 90, 100, 3), book), "full"))
    results.append(("T06", "R3", accept(Request("Q2", True, 90, 100, 2), book), "accepted"))
    results.append(("T07", "R4", accept(base, book), "duplicate-retry"))
    results.append(("T08", "R4", accept(Request("BASE", True, 60, 120, 2), book), "id-conflict"))
    results.append(("T09", "R5", len(book), 2))
    results.append(("T10", "R2", accept(Request("Z", True, 450, 480, 1), book), "accepted"))
    return results


def run_closure_experiment() -> list[tuple[str, str, object, object]]:
    book: dict[str, Request] = {}
    closures = ((80, 90),)
    accept(Request("BASE", True, 60, 120, 4), book, closures=closures)
    return [
        ("T11", "R6", accept(Request("E1", True, 85, 95, 1), book, closures=closures), "closed"),
        ("T12", "R6", accept(Request("E2", True, 120, 150, 2), book, closures=closures), "accepted"),
    ]


def trace(requirements: set[str], cases: list[tuple[str, str, object, object]]) -> dict[str, list[str]]:
    edges = defaultdict(set)
    for test_id, targets, *_ in cases:
        for req in targets.split(","):
            if req not in requirements:
                raise ValueError(f"{test_id}: unknown requirement {req}")
            edges[req].add(test_id)
    return {r: sorted(edges[r]) for r in sorted(requirements)}


if __name__ == "__main__":
    all_cases = run_baseline_scenarios() + run_closure_experiment()
    for test_id, req, got, expected in all_cases:
        print(f"{test_id} | {req} | got={got} | expected={expected}")
        assert got == expected, f"Failed {test_id}: got {got}, expected {expected}"

    cov = trace({"R1", "R2", "R3", "R4", "R5", "R6", "R8"}, all_cases)
    assert all(cov.values()), f"Uncovered requirements: {cov}"
    print("Trace coverage:", cov)