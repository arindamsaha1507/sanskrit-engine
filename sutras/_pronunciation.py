"""Remove explicitly identified pronunciation-only sounds."""

from dataclasses import replace

from step import DerivationState, ElementRef
from sutra import Sutra


class _SourceOmission(Sutra):
    """Omit explicitly identified non-root sounds."""

    chapter = quarter = number = 0

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(varna, lupta=True) if varna.ref in targets else varna
                for varna in state.varnas
            ),
        )


class PronunciationOnly(_SourceOmission):
    """Omit a sound explicitly supplied as उच्चारणार्थ, not as इत्."""

    text = "उच्चारणार्थ"

    @property
    def sutra_id(self) -> str:
        return "source.pronunciation"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        visible = {varna.ref for varna in state.visible_varnas()}
        return tuple(
            (fact.bearer,)
            for fact in state.designations
            if fact.name == "उच्चारणार्थ" and fact.bearer in visible
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        varna = next(varna for varna in before.varnas if varna.ref == targets[0])
        return f"{varna.sound} is explicitly identified as उच्चारणार्थ, so it is omitted."


class CitationOnly(_SourceOmission):
    """Omit explicitly identified citation material outside the root."""

    text = "धातु-निर्देश"

    @property
    def sutra_id(self) -> str:
        return "source.citation"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        marked = {fact.bearer for fact in state.designations if fact.name == "निर्देशार्थ"}
        visible = {varna.ref for varna in state.visible_varnas()}
        return tuple(
            targets
            for group in state.groups
            if group.dhatupatha_entry is not None
            and (
                targets := tuple(
                    ref for ref in group.members if ref in marked & visible
                )
            )
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        sounds = ", ".join(
            varna.sound for varna in before.varnas if varna.ref in targets
        )
        return f"{sounds} is explicitly identified as citation material, not part of the root."
