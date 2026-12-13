"""8.4.41 ष्टुना ष्टुः.

See https://ashtadhyayi.com/sutraani/8/4/41.
"""

from sutras.adhyaya_08.pada_04._sandhi import AssimilationSutra


class ShtunaShtuh(AssimilationSutra):
    """स् and त-वर्ग become ष् and ट-वर्ग next to ष् or ट-वर्ग."""

    chapter, quarter, number = 8, 4, 41
    text = "ष्टुना ष्टुः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.4.41.html"
    operation = "ष्टुत्व"
    triggers = frozenset(("ष्", "ट्", "ठ्", "ड्", "ढ्", "ण्"))
    counterparts = {
        "स्": "ष्",
        "त्": "ट्",
        "थ्": "ठ्",
        "द्": "ड्",
        "ध्": "ढ्",
        "न्": "ण्",
    }
