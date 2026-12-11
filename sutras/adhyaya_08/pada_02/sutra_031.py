"""8.2.31 हो ढः."""

from sutras.adhyaya_08.pada_02._consonants import BeforeJhalOrPadaEnd


class HoDhah(BeforeJhalOrPadaEnd):
    """Replace ह् by ढ् before झल् or at पदान्त; later exceptions are separate."""

    chapter, quarter, number = 8, 2, 31
    text = "हो ढः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.2.31.html"
    replacements = {"ह्": "ढ्"}
