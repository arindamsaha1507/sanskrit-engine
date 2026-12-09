"""6.1.65 णो नः.

See https://ashtadhyayi.com/sutraani/6/1/65.
"""

from sutras.adhyaya_06.pada_01._initial import RootInitialSutra


class NoNah(RootInitialSutra):
    """A धातु's initial ण् becomes न्."""

    chapter, quarter, number = 6, 1, 65
    text = "णो नः"
    old, new = "ण्", "न्"
