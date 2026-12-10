"""Source information for an affix introduced in its taught form."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Pratyaya:
    aupadeshika: str
    introduced_by: str
    vibhakti: bool | None = None
    taddhita: bool | None = None
    # Explicit धातु scope of the prescribing rule; adjacency alone is insufficient.
    dhatoh: bool | None = None
