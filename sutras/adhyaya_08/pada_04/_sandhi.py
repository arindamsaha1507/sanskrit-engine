"""Shared logic for the सवर्ण-style assimilations of 8.4.40 and 8.4.41."""

from dataclasses import replace
from typing import ClassVar

from step import BlockedApplication, DerivationState, ElementRef, Step, Varna
from sutra import Sutra
from sutras.adhyaya_08.pada_02._consonants import visible_for


class AssimilationSutra(Sutra):
    """Replace a स् or त-वर्ग sound that touches a trigger with its counterpart."""

    triggers: ClassVar[frozenset[str]]
    counterparts: ClassVar[dict[str, str]]
    operation: ClassVar[str]

    def _matches(self, state: DerivationState) -> dict[ElementRef, tuple[Varna, Varna]]:
        visible = visible_for(state, self.sutra_id)
        matches: dict[ElementRef, tuple[Varna, Varna]] = {}
        for index, varna in enumerate(visible):
            if varna.sound not in self.counterparts:
                continue
            neighbours = (
                visible[max(index - 1, 0) : index] + visible[index + 1 : index + 2]
            )
            trigger = next((n for n in neighbours if n.sound in self.triggers), None)
            if trigger is not None:
                matches[varna.ref] = (varna, trigger)
        return matches

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple((ref,) for ref in self._matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        match = self._matches(state).get(targets[0]) if len(targets) == 1 else None
        if match is None:
            return None
        target, _ = match
        return replace(
            state,
            varnas=tuple(
                replace(varna, sound=self.counterparts[varna.sound])
                if varna.ref == target.ref
                else varna
                for varna in state.varnas
            ),
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        # 8.4.53 is asiddha for this earlier rule, so it acts only on the result.
        return replace(
            super().record(before, after, targets),
            blocked_applications=(BlockedApplication("8.4.53", targets),),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        target, trigger = self._matches(before)[targets[0]]
        return (
            f"{target.sound} touches {trigger.sound} in संहिता. "
            f"{self.operation} changes {target.sound} to {self.counterparts[target.sound]}."
        )
