"""1.3.3 हलन्त्यम्.

See https://ashtadhyayi.com/sutraani/msk1.
"""

from pratyahara import adir_antyena_sah_eta
from step import DerivationState, ElementRef, Varna, VarnaGroup
from sutras.adhyaya_01.pada_03._it import EdgeItSutra
from sutras.adhyaya_01.pada_03.sutra_004 import TUSMAH, NaVibhaktauTusmah
from sutras.adhyaya_01.pada_03.varttika_ir_it import ir_endings

_HAL = frozenset(adir_antyena_sah_eta("ह्", "ल्")[0].sounds)


class Halantyam(EdgeItSutra):
    """Assign इत् to the final consonant of a taught form."""

    chapter, quarter, number = 1, 3, 3
    text = "हलन्त्यम्"
    initial = False
    required_designations = ()

    def accepts(self, state: DerivationState, group: VarnaGroup, varna: Varna) -> bool:
        if varna.sound not in _HAL:
            return False
        if varna.sound == "र्" and any(
            final == varna.ref for _, final in ir_endings(state)
        ):
            return False
        protection = NaVibhaktauTusmah()
        if protection.accepts(state, group, varna):
            return False
        if varna.sound in TUSMAH and group.pratyaya is not None:
            # An unclassified affix could be a विभक्ति. Wait for evidence.
            return (
                group.pratyaya.vibhakti is False
                or protection.exception_source(group) is not None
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
