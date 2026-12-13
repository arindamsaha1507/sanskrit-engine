"""ज्ञपादयो मितः, the चुरादि gaṇasūtra listed as 10.0493."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef
from sutra import Sutra

# The Dhātupāṭha marks the range from ज्ञपँ through चिञ्, including the
# variant चपँ इत्येके, and closes the range with वृत् before घट्टँ.
JNAPADI = frozenset(f"10.{index:04d}" for index in range(118, 125))


class JnapadayoMitah(Sutra):
    """Assign मित् to ज्ञपादि roots and carry it onto their णिजन्त forms."""

    chapter = quarter = number = 0
    text = "ज्ञपादयो मितः"
    source_url = "https://sanskritdocuments.org/doc_z_misc_major_works/dhatupatha.html"

    @property
    def sutra_id(self) -> str:
        return "ganasutra.10.0493"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        targets = []
        for group in state.groups:
            names = {f.name for f in state.designations_for(group.ref)}
            if "धातु" not in names or "मित्" in names:
                continue
            entry = group.dhatupatha_entry
            if entry is not None and entry.base_index in JNAPADI:
                targets.append((group.ref,))
            elif len(group.components) == 2:
                base, suffix = group.components
                affix = groups[suffix].pratyaya
                if (
                    affix is not None
                    and affix.aupadeshika == "णिच्"
                    and any(
                        f.name == "मित्" and f.sutra == self.sutra_id
                        for f in state.designations_for(base)
                    )
                ):
                    targets.append((group.ref,))
        return tuple(targets)

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            designations=(
                *state.designations,
                Designation(targets[0], "मित्", self.sutra_id),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        group = next(group for group in before.groups if group.ref == targets[0])
        if group.components:
            return (
                "The combined णिजन्त धातु carries the मित् designation of its ज्ञपादि base."
            )
        return "This धातु belongs to the ज्ञपादि group in the चुरादि gaṇa. ज्ञपादयो मितः assigns मित् to the root, with no added sound."
