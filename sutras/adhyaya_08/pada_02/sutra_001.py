"""8.2.1 पूर्वत्रासिद्धम्.

See https://ashtadhyayi.com/sutraani/8/2/1.
"""

from step import DerivationState, ElementRef, Step
from sutra import Sutra


def _position(sutra_id: str) -> tuple[int, int, int] | None:
    try:
        chapter, quarter, number = (int(part) for part in sutra_id.split("."))
    except ValueError:
        return None
    return chapter, quarter, number


class PurvatraAsiddham(Sutra):
    """The tripādī (8.2.1 onwards) is asiddha for the rules before it.

    This paribhāṣā never changes a derivation by itself. It tells the resolver
    which candidates must wait, and tells a rule which later effects it cannot see.
    """

    chapter, quarter, number = 8, 2, 1
    text = "पूर्वत्रासिद्धम्"

    @staticmethod
    def in_tripadi(sutra_id: str) -> bool:
        position = _position(sutra_id)
        return position is not None and position >= (8, 2, 1)

    @classmethod
    def is_asiddha_for(cls, sutra_id: str, effect_sutra: str) -> bool:
        """Whether the effect of `effect_sutra` is invisible to `sutra_id`."""
        if not cls.in_tripadi(effect_sutra):
            return False
        position, effect = _position(sutra_id), _position(effect_sutra)
        return (
            position is not None
            and effect is not None
            and (not cls.in_tripadi(sutra_id) or effect > position)
        )

    @classmethod
    def defer(
        cls, steps: tuple[Step, ...]
    ) -> tuple[tuple[Step, ...], tuple[Step, ...]]:
        """Split candidates into those that may act now and those that must wait.

        Tripādī candidates wait while any earlier rule can still change the state.
        """
        earlier_can_act = any(
            not cls.in_tripadi(step.sutra) and step.before != step.after
            for step in steps
        )
        if not earlier_can_act:
            return steps, ()
        return (
            tuple(step for step in steps if not cls.in_tripadi(step.sutra)),
            tuple(step for step in steps if cls.in_tripadi(step.sutra)),
        )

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
        return "पूर्वत्रासिद्धम् orders the rules; it makes no change itself."
