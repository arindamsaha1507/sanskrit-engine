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
    Once the first त्रिपादी operation takes effect, the resolver continues in that
    section using the results of the completed सपादसप्ताध्यायी.
    """

    chapter, quarter, number = 8, 2, 1
    text = "पूर्वत्रासिद्धम्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/8/8.2.1.htm"
    )

    @staticmethod
    def in_tripadi(sutra_id: str) -> bool:
        position = _position(sutra_id)
        return position is not None and position >= (8, 2, 1)

    @classmethod
    def has_started(cls, state: DerivationState) -> bool:
        """Also recognize recorded effects in states made before the phase flag."""
        return (
            state.tripadi_started
            or any(v.sound_history for v in state.varnas)
            or any(cls.in_tripadi(fact.sutra) for fact in state.designations)
        )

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
        cls, steps: tuple[Step, ...], active: tuple[Step, ...] | None = None
    ) -> tuple[tuple[Step, ...], tuple[Step, ...]]:
        """Split candidates into those that may act now and those that must wait.

        Tripādī candidates wait while an unblocked earlier rule can change the
        state. Within tripādī, later candidates wait for earlier applications.
        """
        active = steps if active is None else active
        earlier_can_act = any(
            not cls.in_tripadi(step.sutra) and step.before != step.after
            for step in active
        )
        if not earlier_can_act:
            tripadi = [
                step
                for step in active
                if cls.in_tripadi(step.sutra) and step.before != step.after
            ]
            if not tripadi:
                return steps, ()
            first = min(_position(step.sutra) or (0, 0, 0) for step in tripadi)
            deferred = tuple(
                step
                for step in steps
                if cls.in_tripadi(step.sutra)
                and (_position(step.sutra) or (0, 0, 0)) > first
            )
            return tuple(step for step in steps if step not in deferred), deferred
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
