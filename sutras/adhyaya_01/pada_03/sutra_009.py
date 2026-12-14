"""1.3.9 तस्य लोपः.

See https://ashtadhyayi.com/sutraani/1/3/9.
"""

from dataclasses import replace

from render import varna_text
from step import DerivationState, ElementRef, LopaKind, Step
from sutra import Sutra
from sutras.adhyaya_01.pada_01.sutra_060 import AdarshanamLopah


class TasyaLopah(Sutra):
    """Elide visible इत् together and finish the current उपदेश phase."""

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
        has_upadesha = any(fact.name == "उपदेश" for fact in state.designations)
        return (tuple(markers),) if markers or has_upadesha else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        marked = set(targets)
        prepared = replace(
            state,
            designations=tuple(
                fact for fact in state.designations if fact.name != "उपदेश"
            ),
            groups=tuple(
                replace(group, elision=LopaKind.LOPA) if group.ref in marked else group
                for group in state.groups
            ),
            varnas=tuple(
                replace(varna, lupta=True) if varna.ref in marked else varna
                for varna in state.varnas
            ),
        )
        taught_affixes = {
            group.ref for group in state.groups if group.pratyaya is not None
        }.intersection(f.bearer for f in state.designations if f.name == "उपदेश")
        if not taught_affixes:
            return prepared
        return replace(
            prepared,
            groups=tuple(
                replace(group, upadesha_final=visible[-1].sound)
                if group.ref in taught_affixes
                and (visible := prepared.visible_varnas(group))
                else group
                for group in prepared.groups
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
                for target in targets
                for fact in before.designations_for(target)
                if fact.name == "इत्"
            )
        )
        return replace(
            super().record(before, after, targets),
            supporting_sutras=sources,
            rule_explanations=(
                AdarshanamLopah().detail(
                    "All targeted इत् bearers disappear from the visible form together. "
                    "Their original occurrences and इत् designations remain available."
                ),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        groups = {group.ref: group for group in before.groups}
        varnas = {varna.ref: varna for varna in before.varnas}
        bearers = [
            f"group {groups[target].original_form}"
            if target in groups
            else f"वर्ण {varna_text(varnas[target])}"
            for target in targets
        ]
        elision = (
            f"All visible इत् markers undergo लोप together: {', '.join(bearers)}. "
            if bearers
            else "No visible इत् markers remain to elide. "
        )
        return elision + "The उपदेश phase is complete; remove its उपदेश labels."
