from dataclasses import dataclass


@dataclass
class Score:
    hits: int
    total_notes: int
    max_combo: int
    accuracy: float
    grade: str
