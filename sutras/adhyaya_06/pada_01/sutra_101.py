"""6.1.101 अकः सवर्णे दीर्घः at the अनीयर् junction."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, Step
from sutra import Sutra


class AkahSavarnedirghah(Sutra):
    """Merge final अ or आ with the initial अ of अनीयर्."""

    chapter, quarter, number = 6, 1, 101
    text = "अकः सवर्णे दीर्घः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.1.101.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        visible = {
            varna.ref: index for index, varna in enumerate(state.visible_varnas())
        }
        targets = []
        for link in state.attachments:
            affix = groups[link.affix]
            if affix.pratyaya is None or affix.pratyaya.aupadeshika != "अनीयर्":
                continue
            base = state.visible_varnas(groups[link.base])
            ending = state.visible_varnas(affix)
            names = {fact.name for fact in state.designations_for(affix.ref)}
            if (
                base
                and ending
                and base[-1].sound in {"अ", "आ"}
                and ending[0].sound == "अ"
                and ending[0].ref == affix.members[0]
                and visible[base[-1].ref] + 1 == visible[ending[0].ref]
                and "आर्धधातुक" in names
                and "उपदेश" not in names
                # A final short अ present at affix introduction is subject
                # to 6.4.48 before this junction is evaluated.
                and not (
                    link.base_final is not None
                    and link.base_final.sound == "अ"
                    and link.base_final.ref == base[-1].ref
                )
            ):
                targets.append((base[-1].ref, ending[0].ref))
        return tuple(targets)

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        left, right = targets
        varnas = []
        for varna in state.varnas:
            if varna.ref == left:
                varna = replace(varna, sound="आ")
            elif varna.ref == right:
                varna = replace(varna, lupta=True)
            varnas.append(varna)
        return replace(
            state,
            varnas=tuple(varnas),
            designations=(
                *state.designations,
                Designation(left, "एकादेश", self.sutra_id),
                Designation(right, "एकादेश", self.sutra_id),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Replace the two सवर्ण vowels at the अनीयर् junction with one long आ."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.9", "6.1.84"),
        )
