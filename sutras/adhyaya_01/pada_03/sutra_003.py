"""1.3.3 हलन्त्यम्.

See https://ashtadhyayi.com/sutraani/msk1.
"""

from dataclasses import replace
from step import DerivationState, ElementRef, Step, Varna, VarnaGroup
from sutras.adhyaya_01.pada_01.sutra_071 import AdirAntyenaSaheta
from sutras.adhyaya_01.pada_03._it import EdgeItSutra
from sutras.adhyaya_01.pada_03.sutra_004 import TUSMAH, NaVibhaktauTusmah
from sutras.adhyaya_01.pada_03.varttika_ir_it import ir_endings

_HAL = frozenset(AdirAntyenaSaheta.expand("ह्", "ल्")[0].sounds)


class Halantyam(EdgeItSutra):
    """Assign इत् to the final consonant of a taught form."""

    chapter, quarter, number = 1, 3, 3
    text = "हलन्त्यम्"
    initial = False
    required_designations = ()

    def blocked_refs(self, state: DerivationState) -> set[ElementRef]:
        return {final for _, final in ir_endings(state)} | {
            targets[0] for targets in NaVibhaktauTusmah().find_targets(state)
        }

    def accepts(self, state: DerivationState, group: VarnaGroup, varna: Varna) -> bool:
        if varna.sound not in _HAL:
            return False
        if varna.sound in TUSMAH and group.pratyaya is not None:
            # Eligibility is conditional when the affix classification is unknown.
            return (
                group.pratyaya.vibhakti is not None
                or NaVibhaktauTusmah().accepts(state, group, varna)
                or NaVibhaktauTusmah.exception_source(group) is not None
            )
        return True

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        explanation = super().explain(before, after, targets)
        group, _ = self.matches(before)[targets[0]]
        exception = NaVibhaktauTusmah.exception_source(group)
        if exception is not None:
            explanation += (
                f" {group.original_form} from {exception} is an exception to 1.3.4."
            )
        return explanation

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        _, varna = self.matches(before)[targets[0]]
        return replace(
            super().record(before, after, targets),
            rule_explanations=(
                AdirAntyenaSaheta().membership(varna.sound, "हल्", "ह्", "ल्"),
            ),
        )
