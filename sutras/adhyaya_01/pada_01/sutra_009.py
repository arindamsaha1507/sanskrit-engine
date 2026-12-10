"""1.1.9 तुल्यास्यप्रयत्नं सवर्णम्."""

from typing import ClassVar
from sutra import SupportingSutra


class TulyasyaprayatnamSavarnam(SupportingSutra):
    chapter, quarter, number = 1, 1, 9
    text = "तुल्यास्यप्रयत्नं सवर्णम्"
    source_url = "https://ashtadhyayi.com/sutraani/1/1/9"
    description = (
        "Sounds are सवर्ण when they share their place of articulation in the "
        "mouth and their internal articulatory effort. For stops, this relates "
        "the sounds within each of the five vargas, including its nasal."
    )

    stop_vargas: ClassVar[tuple[tuple[str, ...], ...]] = (
        ("क्", "ख्", "ग्", "घ्", "ङ्"),
        ("च्", "छ्", "ज्", "झ्", "ञ्"),
        ("ट्", "ठ्", "ड्", "ढ्", "ण्"),
        ("त्", "थ्", "द्", "ध्", "न्"),
        ("प्", "फ्", "ब्", "भ्", "म्"),
    )
