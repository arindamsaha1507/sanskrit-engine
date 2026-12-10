"""1.1.2 अदेङ्गुणः."""

from sutra import SupportingSutra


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
    )

    @classmethod
    def contains(cls, sound: str) -> bool:
        return sound in cls.sounds
