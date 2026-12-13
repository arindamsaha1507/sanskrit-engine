"""The ऋवर्ण extension of same-pada णत्व."""

from sutra import SupportingSutra


class RVarnaNatva(SupportingSutra):
    """Supply ऋवर्ण as a trigger for both direct and intervening णत्व."""

    chapter = quarter = number = 0
    text = "ऋवर्णात् नस्य णत्वं वाच्यम्"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.4.1.html"
    description = (
        "ऋ and ॠ can trigger णत्व under 8.4.1 and across the sounds permitted by 8.4.2."
    )
    triggers = frozenset(("ऋ", "ॠ"))

    @property
    def sutra_id(self) -> str:
        return "varttika.r-varna-natva"
