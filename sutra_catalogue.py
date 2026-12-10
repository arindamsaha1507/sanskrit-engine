"""Offline Aṣṭādhyāyī catalogue, separate from the installed engine rules."""

import json
from dataclasses import dataclass
from functools import cache
from pathlib import Path


@dataclass(frozen=True, slots=True)
class SutraEntry:
    chapter: int
    quarter: int
    number: int
    text: str

    @property
    def sutra_id(self) -> str:
        return f"{self.chapter}.{self.quarter}.{self.number}"


@cache
def load_sutras() -> tuple[SutraEntry, ...]:
    path = Path(__file__).parent / "data" / "sutras.json"
    records = json.loads(path.read_text(encoding="utf-8"))
    return tuple(SutraEntry(**record) for record in records)


def filter_sutras(
    entries: tuple[SutraEntry, ...],
    query: str = "",
    chapter: int | None = None,
    quarter: int | None = None,
) -> tuple[SutraEntry, ...]:
    # Accept both Latin and Devanagari digits in references.
    query = query.strip().translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    parts = query.split(".")
    exact_reference = len(parts) == 3 and all(part.isdigit() for part in parts)
    return tuple(
        entry
        for entry in entries
        if (chapter is None or entry.chapter == chapter)
        and (quarter is None or entry.quarter == quarter)
        and (
            entry.sutra_id == query
            if exact_reference
            else not query or entry.sutra_id.startswith(query) or query in entry.text
        )
    )
