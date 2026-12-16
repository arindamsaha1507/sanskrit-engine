"""7.1.64 लभेश्च."""

from sutras.adhyaya_07.pada_01.sutra_063 import RabherAshablitoh


class LabheshCha(RabherAshablitoh):
    """Extend the नुम् rule of 7.1.63 to लभ्."""

    chapter, quarter, number = 7, 1, 64
    text = "लभेश्च"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.1.64.htm"
    )
    root_indices = frozenset({"01.1130"})

    def supporting_rules(self) -> tuple[str, ...]:
        return (*super().supporting_rules(), "7.1.63")
