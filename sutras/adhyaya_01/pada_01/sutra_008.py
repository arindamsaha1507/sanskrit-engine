"""1.1.8 मुखनासिकावचनोऽनुनासिकः."""

from step import Varna
from sutra import SupportingSutra


class MukhanasikavachanoNunasikah(SupportingSutra):
    chapter, quarter, number = 1, 1, 8
    text = "मुखनासिकावचनोऽनुनासिकः"
    source_url = "https://ashtadhyayi.com/sutraani/1/1/8"
    description = (
        "A sound articulated through both the mouth and the nose is अनुनासिक. "
        "In the taught forms, the candrabindu records this quality on a vowel."
    )

    @staticmethod
    def is_anunasika(varna: Varna) -> bool:
        return varna.nasalized or varna.sound in {"ङ्", "ञ्", "ण्", "न्", "म्"}
