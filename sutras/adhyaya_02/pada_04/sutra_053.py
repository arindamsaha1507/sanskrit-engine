"""2.4.53 ब्रुवो वचिः."""

from sutras.adhyaya_02.pada_04._dhatu_adesha import DhatuAdesha


class BruvoVachih(DhatuAdesha):
    """Substitute वच् for ब्रू in an आर्धधातुक context."""

    chapter, quarter, number = 2, 4, 53
    text = "ब्रुवो वचिः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.4.53.htm"
    )
    source_index = "02.0039"
    substitute_index = "02.0058"
