"""7.2.114 मृजेर्वृद्धिः."""

from dataclasses import replace

from step import (
    BlockedApplication,
    DerivationState,
    ElementRef,
    Step,
    Varna,
    VarnaGroup,
)
from sutras.adhyaya_01.pada_01.sutra_001 import VriddhirAdaich
from sutras.adhyaya_01.pada_01.sutra_003 import IK_VRIDDHI
from sutras.adhyaya_07.pada_03.sutra_084 import (
    Sarvadhatukardhadhatukayoh,
    substitute_vowels,
)
from sutras.adhyaya_07.pada_03.sutra_086 import PugantalaghupadhasyaCha

MRIJ_ROOTS = frozenset({"02.0061", "10.0386"})


class MrijerVriddhih(Sarvadhatukardhadhatukayoh):
    """Apply वृद्धि to इक् in मृज् before a verbal affix, subject to 1.1.5."""

    chapter, quarter, number = 7, 2, 114
    text = "मृजेर्वृद्धिः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.2.114.htm"
    )

    def candidates(self, state: DerivationState, base: VarnaGroup) -> tuple[Varna, ...]:
        root = base.dhatu_adesha or base.dhatupatha_entry
        if root is None or root.base_index not in MRIJ_ROOTS:
            return ()
        return tuple(v for v in state.visible_varnas(base) if v.sound in IK_VRIDDHI)

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return substitute_vowels(state, targets, IK_VRIDDHI)

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "A verbal affix follows मृज्. Apply वृद्धि to ऋ, giving आर्. "
            "This अपवाद takes precedence over गुण on the same vowel."
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        explanation = self.detail("मृजेर्वृद्धिः is the अपवाद to competing गुण on मृज्.")
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("1.1.1", "1.1.3", "1.1.51"),
            rule_explanations=(VriddhirAdaich().detail(VriddhirAdaich.description),),
            blocked_applications=tuple(
                BlockedApplication(rule.sutra_id, refs, explanation)
                for rule in (Sarvadhatukardhadhatukayoh(), PugantalaghupadhasyaCha())
                for refs in rule.find_targets(before)
                if set(targets).intersection(refs)
            ),
        )
