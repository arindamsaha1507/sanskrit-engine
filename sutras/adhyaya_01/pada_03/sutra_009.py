"""1.3.9 तस्य लोपः.

See https://ashtadhyayi.com/sutraani/1/3/9.
"""

from dataclasses import replace

from step import DerivationState, ElementRef, LopaKind, Step
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_060 import AdarshanamLopah


class TasyaLopah(Sutra):
    """Hide each visible इत् bearer, including a whole marked group."""

    chapter, quarter, number = 1, 3, 9
    text = "तस्य लोपः"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        visible = {varna.ref for varna in state.visible_varnas()}
        visible_bearers = visible | {
            group.ref
            for group in state.groups
            if group.elision is None and visible.intersection(group.members)
        }
        markers = dict.fromkeys(
            fact.bearer
            for fact in state.designations
            if fact.name == "इत्" and fact.bearer in visible_bearers
        )
        return tuple((ref,) for ref in markers)

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        (target,) = targets
        if any(group.ref == target for group in state.groups):
            return replace(
                state,
                groups=tuple(
                    replace(group, elision=LopaKind.LOPA)
                    if group.ref == target
                    else group
                    for group in state.groups
                ),
            )
        return replace(
            state,
            varnas=tuple(
                replace(varna, lupta=True) if varna.ref == target else varna
                for varna in state.varnas
            ),
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        sources = tuple(
            dict.fromkeys(
                fact.sutra
                for fact in before.designations_for(targets[0])
                if fact.name == "इत्"
            )
        )
        return replace(
            super().record(before, after, targets),
            supporting_sutras=sources,
            rule_explanations=(
                AdarshanamLopah().detail(
                    "The इत् bearer disappears from the visible form. "
                    "Its original occurrence and इत् designation remain available."
                ),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        (target,) = targets
        for group in before.groups:
            if group.ref == target:
                return f"The entire इत् group {group.original_form} undergoes लोप."
        varna = next(varna for varna in before.varnas if varna.ref == target)
        return f"The इत्-marked वर्ण {varna.sound} undergoes लोप."
