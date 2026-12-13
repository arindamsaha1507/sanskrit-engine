"""2.4.52 अस्तेर्भूः."""

from sutras.adhyaya_02.pada_04._dhatu_adesha import DhatuAdesha


class AsterBhuh(DhatuAdesha):
    """Substitute भू for अस् भुवि in an आर्धधातुक context."""

    chapter, quarter, number = 2, 4, 52
    text = "अस्तेर्भूः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/2/2.4.52.htm"
    )
    source_index = "02.0060"
    substitute_index = "01.0001"
