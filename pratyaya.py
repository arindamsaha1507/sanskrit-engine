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

    # A vārttika can prescribe an affix within the scope of its parent sūtra.
    under_sutra: str | None = None

    @property
    def scope_sutra(self) -> str:
        return self.under_sutra or self.introduced_by
