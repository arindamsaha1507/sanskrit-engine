"""6.1.64 धात्वादेः षः सः.

See https://ashtadhyayi.com/sutraani/6/1/64.
"""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna
from sutras.adhyaya_06.pada_01._initial import RootInitialSutra
from sutras.adhyaya_08.pada_04.sutra_001 import RashabhyamNoNahSamanapade
from sutras.adhyaya_08.pada_04.sutra_002 import AtKupvangNumVyavayePi


class DhatvaderShahSah(RootInitialSutra):
    """A धातु's initial ष् becomes स्.

    The taught spelling can already contain ष्-conditioned ष्टुत्व or णत्व.
    Infer those effects from the sounds in the same root and reverse them when
    their conditioning ष् disappears.
    """

    chapter, quarter, number = 6, 1, 64
    text = "धात्वादेः षः सः"
    old, new = "ष्", "स्"
    # Retained ष् exceptions are proposed separately by SatvaPratishedha,
    # allowing the resolver to show their prohibition in the trace.
    # With the ष् gone, a ṣ-conditioned ट-वर्ग sound returns to त-वर्ग.
    reverts = {"ट्": "त्", "ठ्": "थ्", "ड्": "द्", "ढ्": "ध्", "ण्": "न्"}

    def _dependent_reversions(
        self, state: DerivationState, visible: tuple[Varna, ...]
    ) -> tuple[Varna, ...]:
        reverted = super()._dependent_reversions(state, visible)
        num = {fact.bearer for fact in state.designations if fact.name == "नुम्"}
        for varna in visible[1:]:
            if varna.sound == "ण्":
                return reverted if varna in reverted else (*reverted, varna)
            if AtKupvangNumVyavayePi.intervener_class(varna, num) is None:
                break
        return reverted

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        step = super().record(before, after, targets)
        group, _, followers = self._matches(before)[targets[0]]
        nasal = next((varna for varna in followers if varna.sound == "ण्"), None)
        if nasal is None:
            return step

        details = [
            RashabhyamNoNahSamanapade().detail(
                "Initial ष् can condition णत्व in the same pada. Here the root's "
                "taught ण् is treated as depending on that ष्. When ष् becomes स्, "
                "the condition for that णत्व disappears and न् is restored."
            )
        ]
        visible = before.visible_varnas(group)
        intervening = visible[1 : visible.index(nasal)]
        if intervening:
            num = {fact.bearer for fact in before.designations if fact.name == "नुम्"}
            sounds = ", ".join(
                f"{varna.sound} ({AtKupvangNumVyavayePi.intervener_class(varna, num)})"
                for varna in intervening
            )
            details.append(
                AtKupvangNumVyavayePi().detail(
                    f"The permitted intervening sounds are {sounds}. They allow the initial "
                    "ष् to condition that ण्."
                )
            )
        return replace(step, rule_explanations=tuple(details))
