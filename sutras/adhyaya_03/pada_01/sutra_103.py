"""3.1.103 अर्यः स्वामिवैश्ययोः."""

from step import DerivationState, ElementRef
from sutras.adhyaya_03.pada_01.sutra_096 import TavyaHeadingAffix

ARYA_ROOTS = frozenset({"01.1086", "03.0017"})
ARYA_SENSES = ("स्वामिन्", "वैश्य")


class AryahSvamivaishyayoh(TavyaHeadingAffix):
    """Prescribe the यत् stem अर्य from bare ऋ in the two named senses."""

    chapter, quarter, number = 3, 1, 103
    text = "अर्यः स्वामिवैश्ययोः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.103.htm"
    )

    def __init__(self, *, sense: str | None = None) -> None:
        super().__init__(affix="यत्" if sense in ARYA_SENSES else None)
        self.sense = sense

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        candidates = super().find_targets(state)
        if not candidates:
            return ()
        roots = {
            group.ref
            for group in state.groups
            if group.dhatupatha_entry is not None
            and group.dhatupatha_entry.base_index in ARYA_ROOTS
            and tuple(v.sound for v in state.visible_varnas(group)) == ("ऋ",)
        }
        return tuple(
            eligible
            for targets in candidates
            if (eligible := tuple(ref for ref in targets if ref in roots))
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return f"To form अर्य in the sense {self.sense}, prescribe यत् after ऋ. Subsequent गुण gives अर् before य."

    def supporting_rules(self) -> tuple[str, ...]:
        return (*super().supporting_rules(), "3.1.97")
