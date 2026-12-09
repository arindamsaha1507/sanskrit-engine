"""1.1.65 अलोऽन्त्यात्पूर्व उपधा.

See https://ashtadhyayi.com/sutraani/1/1/65.
"""

from step import DerivationState, ElementRef, Varna, VarnaGroup
from sutra import Sutra


class AloNtyatPurvaUpadha(Sutra):
    """The अल् before the final अल् of a form is its उपधा.

    This saṃjñā never changes a derivation by itself. It is computed from the
    visible sequence, so it follows later elision and augments.
    """

    chapter, quarter, number = 1, 1, 65
    text = "अलोऽन्त्यात्पूर्व उपधा"

    @staticmethod
    def of(state: DerivationState, group: VarnaGroup) -> Varna | None:
        """Find the उपधा of a form, which is absent if it has a single varṇa."""
        visible = state.visible_varnas(group)
        return visible[-2] if len(visible) > 1 else None

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        return None

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "The अल् before the final अल् is called उपधा."
