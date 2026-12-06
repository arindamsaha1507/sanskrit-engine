"""Executable sūtras and source-backed entries in a derivation trace."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar

from step import DerivationState, ElementRef, Step


class Sutra(ABC):
    chapter: ClassVar[int]
    quarter: ClassVar[int]
    number: ClassVar[int]
    text: ClassVar[str]

    @property
    def sutra_id(self) -> str:
        return f"{self.chapter}.{self.quarter}.{self.number}"

    def apply(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> Step | None:
        """Try this rule at the given targets and explain the resulting step."""
        after = self.transform(state, targets)
        if after is None:
            return None
        return self.record(state, after, targets)

    @abstractmethod
    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        """Return the resulting state, or None if the rule is inapplicable."""

    @abstractmethod
    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        """Explain this particular application."""

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return Step(
            sutra=self.sutra_id,
            before=before,
            after=after,
            targets=targets,
            reason=self.explain(before, after, targets),
        )


@dataclass(frozen=True, slots=True)
class SourceSutra(Sutra):
    """Record an input or explanation supplied by a source outside the sūtras."""

    chapter = quarter = number = 0
    text = ""

    explanation: str
    source: str

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        # Source-backed facts enter through an explicit record, not rule application.
        return None

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return f"{self.explanation} Source: {self.source}."
