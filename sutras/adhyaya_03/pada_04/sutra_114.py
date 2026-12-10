"""3.4.114 आर्धधातुकं शेषः."""

from step import DerivationState, ElementRef
from sutras.adhyaya_03.pada_04.sutra_113 import TingshitSarvadhatukam


class ArdhadhatukamSheshah(TingshitSarvadhatukam):
    """Designate the remaining affixes prescribed from a धातु as आर्धधातुक.

    The affix must be prescribed with धातु scope, not merely occur after
    a root. तिङ् and शित् are excluded. In particular, सन् under 3.1.5 and
    nominal endings do not acquire this designation through adjacency.
    """

    chapter, quarter, number = 3, 4, 114
    text = "आर्धधातुकं शेषः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.4.114.htm"
    )
    designation = "आर्धधातुक"
    kind = False

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "These affixes are prescribed from a धातु and are neither तिङ् nor शित्; as the remainder they receive आर्धधातुक-संज्ञा."
