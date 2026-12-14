"""Executable sūtras and source-backed entries in a derivation trace."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, replace
from typing import ClassVar

from step import DerivationState, ElementRef, RuleExplanation, Step


class Sutra(ABC):
    chapter: ClassVar[int]
    quarter: ClassVar[int]
    number: ClassVar[int]
    text: ClassVar[str]
    anitya: ClassVar[bool | None] = None
    source_url: ClassVar[str | None] = None
    introduces_pratyaya: ClassVar[bool] = False
    # A documented आश्रयसिद्ध rule can read the specific त्रिपादी effect it requires.
    depends_on_tripadi: ClassVar[bool] = False

    def detail(self, reason: str) -> RuleExplanation:
        return RuleExplanation(self.sutra_id, reason)

    @property
    def sutra_id(self) -> str:
        return f"{self.chapter}.{self.quarter}.{self.number}"

    def apply(self, state: DerivationState) -> tuple[Step, ...]:
        """Propose each application independently against the supplied state."""
        steps = []
        for targets in self.find_targets(state):
            after = self.transform(state, targets)
            if after is not None:
                if after != state and (self.chapter, self.quarter, self.number) >= (
                    8,
                    2,
                    1,
                ):
                    previous = {v.ref: v for v in state.varnas}
                    after = replace(
                        after,
                        tripadi_started=True,
                        varnas=tuple(
                            replace(
                                v,
                                sound_history=v.sound_history
                                + ((self.sutra_id, previous[v.ref].sound),),
                            )
                            if v.ref in previous and v.sound != previous[v.ref].sound
                            else v
                            for v in after.varnas
                        ),
                    )
                steps.append(self.record(state, after, targets))
        return tuple(steps)

    def propose(self, state: DerivationState) -> tuple[Step, ...]:
        """Expose prāpti to the resolver, including candidates a blocker may reject."""
        return self.apply(state)

    @abstractmethod
    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        """Discover the target groupings for candidate applications."""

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


class SupportingSutra(Sutra):
    """Supply a definition or principle used inside another rule's application."""

    description: ClassVar[str]

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        return None

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return self.description


@dataclass(frozen=True, slots=True)
class SourceSutra(Sutra):
    """Record an input or explanation supplied by a source outside the sūtras."""

    chapter = quarter = number = 0
    text = ""

    explanation: str
    source: str

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return ()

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
