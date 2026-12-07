"""इँर इत्संज्ञा वाच्या.

See https://ashtadhyayi.com/sutraani/sk3 and
https://ashtadhyayi.com/sutraani/7/1/58.
"""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_01.pada_03._it import mark_it_group, upadesha_groups


def ir_endings(state: DerivationState) -> dict[tuple[ElementRef, ...], VarnaGroup]:
    """Find इँ + र् at the original end of a root's taught form."""
    varnas = {varna.ref: varna for varna in state.varnas}
    roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
    endings: dict[tuple[ElementRef, ...], VarnaGroup] = {}
    for group in upadesha_groups(state):
        if len(group.members) < 2 or (
            group.dhatupatha_entry is None and group.ref not in roots
        ):
            continue
        vowel_ref, consonant_ref = group.members[-2:]
        vowel = varnas.get(vowel_ref)
        consonant = varnas.get(consonant_ref)
        if (
            vowel is not None
            and vowel.sound == "इ"
            and vowel.nasalized
            and consonant is not None
            and consonant.sound == "र्"
        ):
            endings.setdefault((vowel_ref, consonant_ref), group)
    return endings


class IrItSanjnaVachya(Sutra):
    """Give group-level इत् to इँर् and block individual designation."""

    chapter = quarter = number = 0
    text = "इँर इत्संज्ञा वाच्या"

    @property
    def sutra_id(self) -> str:
        return "varttika.ir-it"

    def propose(self, state: DerivationState) -> tuple[Step, ...]:
        # Keep the two exclusions active after the compound marker is recorded.
        assigned = {
            fact.bearer
            for fact in state.designations
            if fact.name == "इत्" and fact.sutra == self.sutra_id
        }
        recorded = {group.members for group in state.groups if group.ref in assigned}
        return (
            *self.apply(state),
            *(
                self.record(state, state, refs)
                for refs in ir_endings(state)
                if refs in recorded
            ),
        )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        visible = {varna.ref for varna in state.visible_varnas()}
        marked = {fact.bearer for fact in state.designations if fact.name == "इत्"}
        marked_spans = {group.members for group in state.groups if group.ref in marked}
        return tuple(
            refs
            for refs in ir_endings(state)
            if refs not in marked_spans and visible.issuperset(refs)
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return mark_it_group(state, targets, "इँर्", self.sutra_id)

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        vowel, consonant = targets
        return replace(
            super().record(before, after, targets),
            blocked_applications=(
                BlockedApplication("1.3.2", (vowel,)),
                BlockedApplication("1.3.3", (consonant,)),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        root = ir_endings(before)[targets]
        return (
            f"The final इँर् in {root.original_form} receives इत् as one group. "
            "The vārttika blocks 1.3.2 on इँ and 1.3.3 on र् separately."
        )
