"""8.4.2 अट्कुप्वाङ्नुम्व्यवायेऽपि."""

from step import ElementRef, Varna
from sutra import SupportingSutra
from sutras.adhyaya_01.pada_01.sutra_009 import TulyasyaprayatnamSavarnam
from sutras.adhyaya_01.pada_01.sutra_071 import AdirAntyenaSaheta
from sutras.adhyaya_08.pada_04.sutra_001 import RashabhyamNoNahSamanapade


class AtKupvangNumVyavayePi(SupportingSutra):
    chapter, quarter, number = 8, 4, 2
    text = "अट्कुप्वाङ्नुम्व्यवायेऽपि"
    source_url = "https://sanskritdocuments.org/~sanskrit/learning_tools/ashtadhyayi/vyakhya/8/8.4.2.htm"
    description = (
        "The same-pada णत्व of 8.4.1 can extend across sounds of अट्, "
        "the क् and प् vargas, आङ्, or नुम्, alone or in combination. "
        "The Kāśikā reads नुम् here as indicating audible अनुस्वार. "
        "The isolated-root analysis uses the existing नुम् designation."
    )
    # Only the classes and augment represented in the isolated-root trace.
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
