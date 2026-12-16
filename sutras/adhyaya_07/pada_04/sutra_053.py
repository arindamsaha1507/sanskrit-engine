"""7.4.53 यीवर्णयोर्दीधीवेव्योः."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, Designation, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_01.pada_01._grade import DIDHI_VEVI
from sutras.adhyaya_06.pada_04.sutra_077 import AchiShnudhatubhruvam
from sutras.adhyaya_06.pada_04.sutra_082 import ErAnekachoAsamyogapurvasya

IVARNA = frozenset({"इ", "ई"})


class YivarnayorDidhiVevyoh(Sutra):
    """Elide final ई of दीधीङ् and वेवीङ् before य् or इवर्ण."""

    chapter, quarter, number = 7, 4, 53
    text = "यीवर्णयोर्दीधीवेव्योः"
    source_url = "https://avg-sanskrit.org/sutras/7-4-53.html"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        visible = state.visible_varnas()
        refs = []
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            entry = base.dhatu_adesha or base.dhatupatha_entry
            if entry is None or entry.base_index not in DIDHI_VEVI:
                continue
            names = {f.name for f in state.designations_for(affix.ref)}
            if "प्रत्यय" not in names or "उपदेश" in names:
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if (
                left
                and right
                and left[-1].sound.removesuffix("३") in IVARNA
                and right[0].sound.removesuffix("३") in (IVARNA | {"य्"})
                and visible.index(right[0]) == visible.index(left[-1]) + 1
            ):
                refs.append(left[-1].ref)
        return (tuple(dict.fromkeys(refs)),) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            varnas=tuple(
                replace(v, lupta=True) if v.ref in targets else v for v in state.varnas
            ),
            designations=state.designations
            + tuple(Designation(ref, "लोप", self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Elide final ई of दीधीङ् or वेवीङ् before a प्रत्यय beginning with य्, इ, or ई. The इ of an इट् augment can supply this condition."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        explanation = self.detail(
            "This specific लोप takes precedence over इयङ् or यण् on the same vowel."
        )
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.51", "1.1.60"),
            blocked_applications=tuple(
                BlockedApplication(rule.sutra_id, refs, explanation)
                for rule in (AchiShnudhatubhruvam(), ErAnekachoAsamyogapurvasya())
                for refs in rule.find_targets(before)
                if set(targets).intersection(refs)
            ),
        )
