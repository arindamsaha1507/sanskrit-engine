"""7.1.63 रभेरशब्लिटोः."""

from step import VarnaGroup
from sutras.adhyaya_07.pada_01.sutra_061 import RadhijabhorAchi


class RabherAshablitoh(RadhijabhorAchi):
    """Insert नुम् in रभ् before a vowel-initial affix outside शप् and लिट्."""

    chapter, quarter, number = 7, 1, 63
    text = "रभेरशब्लिटोः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.1.63.htm"
    )
    root_indices = frozenset({"01.1129"})

    def allows_affix(self, affix: VarnaGroup, names: set[str]) -> bool:
        return (
            super().allows_affix(affix, names)
            and not names.intersection({"शप्", "लिट्"})
            and affix.original_form not in {"शप्", "लिट्", "लिँट्"}
            and (
                affix.pratyaya is None
                or affix.pratyaya.introduced_by not in {"3.4.81", "3.4.82"}
            )
        )

    def supporting_rules(self) -> tuple[str, ...]:
        return (*super().supporting_rules(), "7.1.61")
