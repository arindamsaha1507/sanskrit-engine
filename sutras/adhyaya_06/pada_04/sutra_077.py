"""6.4.77 अचि श्नुधातुभ्रुवां य्वोरियङुवङौ."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_01.pada_01._grade import DIDHI_VEVI
from sutras.adhyaya_06.pada_01.sutra_077 import IkoYanAchi
from sutras.adhyaya_06.pada_01.sutra_078 import AC
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels

SUBSTITUTES: dict[str, tuple[str, ...]] = {
    "इ": ("इ", "य्"),
    "ई": ("इ", "य्"),
    "इ३": ("इ", "य्"),
    "उ": ("उ", "व्"),
    "ऊ": ("उ", "व्"),
    "उ३": ("उ", "व्"),
}


def is_shnu(group: VarnaGroup) -> bool:
    return group.pratyaya is not None and group.pratyaya.aupadeshika == "श्नु"


class AchiShnudhatubhruvam(Sutra):
    """Replace final इ/ई or उ/ऊ before an attached vowel-initial प्रत्यय.

    The base must be a धातु, भ्रू, or end with the श्नु vikaraṇa.
    Only the visible इय्/उव् of the substitute is inserted.
    """

    chapter, quarter, number = 6, 4, 77
    text = "अचि श्नुधातुभ्रुवां य्वोरियङुवङौ"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.4.77.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        visible = state.visible_varnas()
        refs = []
        lopa_refs = []
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            names = {f.name for f in state.designations_for(affix.ref)}
            if "प्रत्यय" not in names or "उपदेश" in names:
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if not left or not right or left[-1].sound not in SUBSTITUTES:
                continue
            initial = right[0].sound.removesuffix("३")
            if initial not in AC or (
                visible.index(right[0]) != visible.index(left[-1]) + 1
            ):
                continue
            if (
                any(f.name == "धातु" for f in state.designations_for(base.ref))
                or base.original_form == "भ्रू"
                or any(
                    is_shnu(group) and left[-1].ref in group.members
                    for group in state.groups
                )
            ):
                entry = base.dhatu_adesha or base.dhatupatha_entry
                if (
                    entry is not None
                    and entry.base_index in DIDHI_VEVI
                    and initial in {"इ", "ई"}
                ):
                    lopa_refs.append(left[-1].ref)
                else:
                    refs.append(left[-1].ref)
        # 7.4.53 blocks only the competing इयङ्, leaving other junctions active.
        return tuple(tuple(dict.fromkeys(part)) for part in (refs, lopa_refs) if part)

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(state, targets, SUBSTITUTES)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(
            v.sound + " → " + "".join(SUBSTITUTES[v.sound])
            for v in before.varnas
            if v.ref in targets
        )
        return f"A vowel-initial प्रत्यय follows a धातु, भ्रू, or a श्नु-ending base. Apply the final इयङ् or उवङ् substitution ({changes})."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.53", "1.3.3", "1.3.9"),
            blocked_applications=tuple(
                BlockedApplication(
                    "6.1.77",
                    refs,
                    self.detail(
                        "The Nyāsa describes 6.4.77 as a यणादेशापवाद. At this junction, the narrower इयङ् or उवङ् rule displaces 6.1.77.",
                    ),
                )
                for refs in IkoYanAchi().find_targets(before)
                if set(targets).intersection(refs)
            ),
            rule_explanations=(
                self.detail(
                    "Final ङ् marks इयङ् and उवङ् as ङित्, so they replace only the final sound under 1.1.53. The ङ् elides and the pronunciation अ is omitted, leaving इय् or उव्."
                ),
            ),
        )
