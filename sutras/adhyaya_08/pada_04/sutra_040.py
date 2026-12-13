"""8.4.40 स्तोः श्चुना श्चुः.

See https://ashtadhyayi.com/sutraani/8/4/40.
"""

from sutras.adhyaya_08.pada_04._sandhi import AssimilationSutra


class StohShchunaShchuh(AssimilationSutra):
    """स् and त-वर्ग become श् and च-वर्ग next to श् or च-वर्ग."""

    chapter, quarter, number = 8, 4, 40
    text = "स्तोः श्चुना श्चुः"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.4.40.html"
    operation = "श्चुत्व"
    triggers = frozenset(("श्", "च्", "छ्", "ज्", "झ्", "ञ्"))
    counterparts = {
        "स्": "श्",
        "त्": "च्",
        "थ्": "छ्",
        "द्": "ज्",
        "ध्": "झ्",
        "न्": "ञ्",
    }
