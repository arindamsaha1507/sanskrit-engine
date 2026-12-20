"""3.1.99 शकिसहोश्च."""

from step import DerivationState, ElementRef, VarnaGroup
from sutras.adhyaya_03.pada_01.sutra_097 import AchoYat

ROOTS = frozenset({"05.0017", "01.0988"})  # शकॢँ शक्तौ, षहँ मर्षणे


class ShakisahoshCha(AchoYat):
    chapter, quarter, number = 3, 1, 99
    text = "शकिसहोश्च"
    source_url = "https://avg-sanskrit.org/sutras/3-1-99.html"

    def eligible(self, state: DerivationState, group: VarnaGroup) -> bool:
        entry = group.dhatu_adesha or group.dhatupatha_entry
        return entry is not None and entry.base_index in ROOTS

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Attach यत् after शकॢँ शक्तौ or षहँ मर्षणे."
