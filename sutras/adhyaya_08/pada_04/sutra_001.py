"""8.4.1 रषाभ्यां नो णः समानपदे."""

from sutra import SupportingSutra


class RashabhyamNoNahSamanapade(SupportingSutra):
    chapter, quarter, number = 8, 4, 1
    text = "रषाभ्यां नो णः समानपदे"
    source_url = "https://ashtadhyayi.com/sutraani/8/4/1"
    description = (
        "न् becomes ण् after र् or ष् within the same pada. 8.4.2 specifies "
        "which intervening material permits the effect to reach the न्. "
        "The shared pada matters. In अग्निर्नयति, for example, the र् and न् "
        "belong to different padas."
    )
    triggers = frozenset(("र्", "ष्"))
