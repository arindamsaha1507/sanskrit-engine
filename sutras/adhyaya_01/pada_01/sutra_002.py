"""1.1.2 अदेङ्गुणः."""

from sutra import SupportingSutra
from sutras.adhyaya_01.pada_01.sutra_070 import TaparasTatkalasya


class Adengunah(SupportingSutra):
    """Define गुण as अ, ए, ओ, including vowels not produced by guṇa."""

    chapter, quarter, number = 1, 1, 2
    text = "अदेङ्गुणः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.1.2.htm"
    )
    sounds = frozenset({"अ", "ए", "ओ"})
    description = (
        "अ, ए and ओ have गुण-संज्ञा, whether original or produced by "
        "substitution. आ is not included. This definition supplies the class "
        "used by rules such as 7.3.84 and 7.3.86; it does not itself change "
        "a vowel. In अर्/अल्, only अ belongs to the गुण class."
        " Under 1.1.70, अत् restricts अ to short duration, and the following एङ् denotes two-mātrā ए/ओ, not their pluta forms."
    )

    @classmethod
    def contains(cls, sound: str) -> bool:
        reference = sound.removesuffix("३")
        return reference in cls.sounds and TaparasTatkalasya.same_duration(
            reference, sound
        )
