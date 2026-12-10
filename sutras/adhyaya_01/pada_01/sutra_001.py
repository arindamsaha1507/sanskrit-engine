"""1.1.1 वृद्धिरादैच्."""

from sutra import SupportingSutra
from sutras.adhyaya_01.pada_01.sutra_070 import TaparasTatkalasya


class VriddhirAdaich(SupportingSutra):
    """Define वृद्धि as a vowel class, not an instruction to replace vowels."""

    chapter, quarter, number = 1, 1, 1
    text = "वृद्धिरादैच्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.1.1.htm"
    )
    sounds = frozenset({"आ", "ऐ", "औ"})
    description = (
        "आ, ऐ and औ have वृद्धि-संज्ञा, whether original or produced by "
        "substitution. This definition identifies the vowel class; a separate "
        "rule such as 7.2.115 or 7.2.116 prescribes its substitution. "
        "अर्/आर् and अल्/आल् involve additional treatment of ऋ/ऌ; "
        "र् and ल् are not members of the वृद्धि class."
        " The त् in आत् + ऐच् also governs the following ऐच् under 1.1.70, restricting ऐ/औ to their stated duration."
    )

    @classmethod
    def contains(cls, sound: str) -> bool:
        reference = sound.removesuffix("३")
        return reference in cls.sounds and TaparasTatkalasya.same_duration(
            reference, sound
        )
