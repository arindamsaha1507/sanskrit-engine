"""8.4.2 अट्कुप्वाङ्नुम्व्यवायेऽपि."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna
from sutras.adhyaya_01.pada_01.sutra_009 import TulyasyaprayatnamSavarnam
from sutras.adhyaya_01.pada_01.sutra_071 import AdirAntyenaSaheta
from sutras.adhyaya_08.pada_04.sutra_001 import RashabhyamNoNahSamanapade


class AtKupvangNumVyavayePi(RashabhyamNoNahSamanapade):
    """Extend same-pada णत्व across permitted intervening sounds."""

    chapter, quarter, number = 8, 4, 2
    text = "अट्कुप्वाङ्नुम्व्यवायेऽपि"
    source_url = "https://sanskritdocuments.org/~sanskrit/learning_tools/ashtadhyayi/vyakhya/8/8.4.2.htm"
    description = (
        "The same-pada णत्व of 8.4.1 can extend across sounds of अट्, "
        "the क् and प् vargas, आङ्, or नुम्, alone or in combination. "
        "The Kāśikā reads नुम् here as indicating audible अनुस्वार. "
        "The isolated-root analysis uses the existing नुम् designation."
    )
    requires_interveners = True

    _at = frozenset(
        (*AdirAntyenaSaheta.expand("अ", "ट्")[0].sounds, "आ", "ई", "ऊ", "ॠ", "ॡ")
    )
    _ku, _, _, _, _pu = TulyasyaprayatnamSavarnam.stop_vargas

    @classmethod
    def intervener_class(cls, varna: Varna, num: set[ElementRef]) -> str | None:
        if varna.sound in RashabhyamNoNahSamanapade.triggers:
            return None
        sound = varna.sound.removesuffix("३")
        if sound in cls._at:
            return "अट्"
        if sound in cls._ku:
            return "कवर्ग"
        if sound in cls._pu:
            return "पवर्ग"
        if varna.ref in num:
            return "नुम्"
        return None

    def forward_intervener(self, varna: Varna) -> str | None:
        if varna.sound == "ं":
            return "अनुस्वार"
        # The forward rule follows Kāśikā. The legacy source reversal still
        # consults its own नुम् designations via intervener_class.
        return self.intervener_class(varna, set())

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        contexts = self.environments(before)
        descriptions = []
        for ref in targets:
            trigger, between = contexts[ref]
            sounds = ", ".join(
                f"{v.sound} ({self.forward_intervener(v)})" for v in between
            )
            descriptions.append(f"{trigger.sound} triggers णत्व across {sounds}")
        return ". ".join(descriptions) + ". The न् becomes ण् within the same पद."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("8.4.1", "8.2.1"),
        )
