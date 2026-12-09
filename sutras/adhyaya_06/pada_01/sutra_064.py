"""6.1.64 धात्वादेः षः सः.

See https://ashtadhyayi.com/sutraani/6/1/64.
"""

from sutras.adhyaya_06.pada_01._initial import RootInitialSutra


class DhatvaderShahSah(RootInitialSutra):
    """A धातु's initial ष् becomes स्."""

    chapter, quarter, number = 6, 1, 64
    text = "धात्वादेः षः सः"
    old, new = "ष्", "स्"
    # The ṣ is retained in these roots (the ṣṭivu-ṣvaṣk exceptions).
    exceptions = frozenset(("ष्ठिवुँ", "ष्वष्कँ", "ष्वक्कँ"))
    # With the ष् gone, a ṣ-conditioned ट-वर्ग sound returns to त-वर्ग.
    reverts = {"ट्": "त्", "ठ्": "थ्", "ड्": "द्", "ढ्": "ध्", "ण्": "न्"}
