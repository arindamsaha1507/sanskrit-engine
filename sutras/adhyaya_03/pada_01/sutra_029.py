"""3.1.29 ऋतेरीयङ्."""

from sutras.adhyaya_03.pada_01.sutra_028 import AyadiIntroduction


class RiterIyang(AyadiIntroduction):
    chapter, quarter, number = 3, 1, 29
    text = "ऋतेरीयङ्"
    source_url = "https://sanskritvidya.com/hi/panini/3/1/29"
    affix = "ईयङ्"
    # The catalogue's ऋति is a citation. Its इ is already hidden when the root is prepared.
    root_indices = frozenset({"01.1166"})
