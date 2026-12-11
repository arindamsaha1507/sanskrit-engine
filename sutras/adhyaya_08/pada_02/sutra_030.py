"""8.2.30 चोः कुः."""

from sutras.adhyaya_08.pada_02._consonants import BeforeJhalOrPadaEnd


class ChohKuh(BeforeJhalOrPadaEnd):
    """Replace च-वर्ग by corresponding क-वर्ग before झल् or at पदान्त."""

    chapter, quarter, number = 8, 2, 30
    text = "चोः कुः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.2.30.html"
    replacements = dict(zip(("च्", "छ्", "ज्", "झ्", "ञ्"), ("क्", "ख्", "ग्", "घ्", "ङ्")))
