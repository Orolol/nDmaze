"""Recall events use corridor moves for path cost and all actions for timeout."""

from dataclasses import asdict, dataclass
from math import ceil


def spl(success: bool, shortest: int, travelled: int) -> float:
    if not success:
        return 0.0
    # A target already underfoot needs no navigation, but still requires OPEN.
    if shortest == 0:
        return 1.0 if travelled == 0 else 0.0
    return shortest / max(shortest, travelled)


@dataclass
class RecallEvent:
    chest: int
    acquired_step: int
    shortest: int
    observed_oracle_shortest: int
    action_budget: int
    travelled: int = 0
    actions: int = 0
    success: bool = False
    end_reason: str | None = None

    @classmethod
    def create(cls, chest: int, step: int, shortest: int, observed_shortest: int,
               beta: float) -> "RecallEvent":
        # beta*l actions for navigation/search/errors, plus one action to open.
        return cls(chest, step, shortest, observed_shortest, ceil(beta * shortest) + 1)

    @property
    def active(self) -> bool:
        return self.end_reason is None

    @property
    def score(self) -> float:
        return spl(self.success, self.shortest, self.travelled)

    def report(self) -> dict:
        return {**asdict(self), "spl": self.score}


def recall_report(events: list[RecallEvent]) -> dict:
    count = len(events)
    denominator = sum(event.travelled for event in events)
    return {
        "eligible_events": count,
        "active_events": sum(event.active for event in events),
        "recall_success": sum(event.success for event in events) / count if count else None,
        "recall_spl": sum(event.score for event in events) / count if count else None,
        # Literal sum(l_i)/sum(p_i), including failures stopped at their deadline.
        # Can exceed one if a newly discovered edge beats the frozen known-graph path.
        "micro_path_ratio": (sum(event.shortest for event in events) / denominator
                             if denominator else None),
        "events": [event.report() for event in events],
    }
