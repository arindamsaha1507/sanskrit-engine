"""1.3.5 आदिर्ञिटुडवः.

See https://ashtadhyayi.com/kashika/4.
"""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_01.pada_03._it import upadesha_groups

_MARKERS = {("ञ्", "इ"): "ञि", ("ट्", "उ"): "टु", ("ड्", "उ"): "डु"}


class AdirNitudavah(Sutra):
    """Mark the initial ञि, टु, or डु of a taught root as a single इत्."""

    chapter, quarter, number = 1, 3, 5
    text = "आदिर्ञिटुडवः"

    def _matches(
        self, state: DerivationState
    ) -> dict[tuple[ElementRef, ...], tuple[VarnaGroup, str]]:
        visible = {varna.ref: varna.sound for varna in state.visible_varnas()}
        marked = {fact.bearer for fact in state.designations if fact.name == "इत्"}
        marked_spans = {group.members for group in state.groups if group.ref in marked}
        matches: dict[tuple[ElementRef, ...], tuple[VarnaGroup, str]] = {}
        for group in upadesha_groups(state, "धातु"):
            prefix = group.members[:2]
            if len(prefix) != 2 or prefix in marked_spans:
                continue
            marker = _MARKERS.get(
                (visible.get(prefix[0], ""), visible.get(prefix[1], ""))
            )
            if marker is not None:
                matches.setdefault(prefix, (group, marker))
        return matches

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple(self._matches(state))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        match = self._matches(state).get(targets)
        if match is None:
            return None
        _, marker = match
        last_ref = max(
            [group.ref.id for group in state.groups]
            + [varna.ref.id for varna in state.varnas]
        )
        group = VarnaGroup(ElementRef(last_ref + 1), targets, marker)
        fact = Designation(group.ref, "इत्", self.sutra_id)
        return replace(
            state,
            groups=state.groups + (group,),
            designations=state.designations + (fact,),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        root, marker = self._matches(before)[targets]
        return f"The initial {marker} in उपदेश {root.original_form} receives इत् as one group."
