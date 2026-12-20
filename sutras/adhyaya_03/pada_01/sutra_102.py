"""3.1.102 वह्यं करणम्."""

from step import DerivationState, ElementRef, VarnaGroup
from sutras.adhyaya_03.pada_01.sutra_097 import AchoYat
from sutras.adhyaya_03.pada_01.sutra_100 import has_upasarga

VAH_PRAPANE = "01.1159"
VAHYA_SENSE = "करणे"


class VahyamKaranam(AchoYat):
    chapter, quarter, number = 3, 1, 102
    text = "वह्यं करणम्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.102.htm"
    )

    def __init__(self, *, sense: str | None = None) -> None:
        super().__init__(selected=sense == VAHYA_SENSE)

    def eligible(self, state: DerivationState, group: VarnaGroup) -> bool:
        return (
            group.dhatupatha_entry is not None
            and group.dhatupatha_entry.base_index == VAH_PRAPANE
            and group.dhatu_adesha is None
            and not has_upasarga(state, group)
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Prescribe यत् after unprefixed वह् to form वह्य in the sense of a means of carrying, as in वह्यं शकटम्."
