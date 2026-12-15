"""Vārttikas on 3.1.96 under the कृत्य heading."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef
from sutras.adhyaya_03.pada_01.sutra_096 import TavyaHeadingAffix


VAS_NIVASE = "01.1160"


class VasestavyatKartariNichCha(TavyaHeadingAffix):
    """Prescribe णित् तव्यत् in कर्तरि after वस् in the sense of dwelling."""

    chapter = quarter = number = 0
    text = "वसेस्तव्यत् कर्तरि णिच्च"

    def __init__(self, *, kartari: bool = False) -> None:
        super().__init__(affix="तव्यत्" if kartari else None)

    @property
    def sutra_id(self) -> str:
        return "varttika.vases-tavyat"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        dwelling = {
            group.ref
            for group in state.groups
            if group.dhatupatha_entry is not None
            and group.dhatupatha_entry.base_index == VAS_NIVASE
        }
        return tuple(
            eligible
            for targets in super().find_targets(state)
            if (eligible := tuple(ref for ref in targets if ref in dwelling))
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        attached = super().transform(state, targets)
        if attached is None:
            return None
        return replace(
            attached,
            designations=attached.designations
            + tuple(
                Designation(link.affix, "णित्", self.sutra_id)
                for link in attached.attachments[len(state.attachments) :]
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "In कर्तरि, attach तव्यत् to वस् निवासे and treat the affix as णित्. This licenses उपधावृद्धि by 7.2.116."

    def supporting_rules(self) -> tuple[str, ...]:
        return ("3.1.96", "3.1.95", "7.2.116")


class KelimaraUpasankhyanam(TavyaHeadingAffix):
    """Add केलिमर् to the कृत्य series, including the Kāśikā's कर्मकर्तरि usage."""

    chapter = quarter = number = 0
    text = "केलिमर उपसङ्ख्यानम्"

    def __init__(self, *, kelimar: bool = False) -> None:
        super().__init__(affix="केलिमर्" if kelimar else None)

    @property
    def sutra_id(self) -> str:
        return "varttika.kelimar"

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Attach केलिमर् as a कृत्य affix. Initial क् and final र् are इत् markers, leaving एलिम."

    def supporting_rules(self) -> tuple[str, ...]:
        return (*super().supporting_rules(), "3.1.96", "1.3.8", "1.3.3", "1.1.5")
