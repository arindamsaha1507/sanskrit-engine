"""1.1.5 क्ङिति च."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, RuleExplanation, Step
from sutra import Sutra
from sutras.adhyaya_01.pada_01._grade import grade_target_groups
from sutras.adhyaya_07.pada_02.sutra_114 import MrijerVriddhih
from sutras.adhyaya_07.pada_03.sutra_084 import Sarvadhatukardhadhatukayoh
from sutras.adhyaya_07.pada_03.sutra_086 import PugantalaghupadhasyaCha


class KngitiCha(Sutra):
    """Prohibit इक्-based guṇa and vṛddhi occasioned by गित्, कित्, or ङित्.

    The इक्-based operations include 7.2.114, 7.3.84 and 7.3.86.
    The explicit अच् and अ of 7.2.115–116 have their own scope.
    """

    chapter, quarter, number = 1, 1, 5
    text = "क्ङिति च"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/1.1.5.html"

    def _blocks(self, state: DerivationState) -> tuple[BlockedApplication, ...]:
        return tuple(
            BlockedApplication(rule.sutra_id, refs)
            for rule in (
                MrijerVriddhih(),
                Sarvadhatukardhadhatukayoh(),
                PugantalaghupadhasyaCha(),
            )
            for refs in grade_target_groups(
                state, rule.targets_by_prohibition(state, prohibited=True)
            )
        )

    def _ngidvat_reasons(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> tuple[tuple[str, str], ...]:
        """Identify adjacent affixes with recorded ङित् treatment on these bases."""
        treatments = {f.bearer: f for f in state.designations if f.name == "ङिद्वत्"}
        if not treatments:
            return ()
        groups = {group.ref: group for group in state.groups}
        positions = {v.ref: i for i, v in enumerate(state.visible_varnas())}
        reasons = []
        for link in state.attachments:
            fact = treatments.get(link.affix)
            base, affix = groups[link.base], groups[link.affix]
            if fact is None or not set(targets).intersection(base.members):
                continue
            left, right = state.visible_varnas(base), state.visible_varnas(affix)
            if (
                left
                and right
                and positions[right[0].ref] == positions[left[-1].ref] + 1
            ):
                reasons.append(
                    (
                        f"{affix.original_form} is treated as ङित् under {fact.sutra}, so 1.1.5 prevents the grade change to {base.original_form}.",
                        f"{affix.original_form} → ङित् ({fact.sutra})",
                    )
                )
        return tuple(dict.fromkeys(reasons))

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple(dict.fromkeys(block.targets for block in self._blocks(state)))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        return state if targets in self.find_targets(state) else None

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        reasons = self._ngidvat_reasons(before, targets)
        explanation = (
            RuleExplanation(
                self.sutra_id,
                " ".join(reason for reason, _ in reasons),
                " · ".join(dict.fromkeys(summary for _, summary in reasons)),
            )
            if reasons
            else None
        )
        return replace(
            super().record(before, after, targets),
            blocked_applications=tuple(
                replace(block, explanation=explanation)
                for block in self._blocks(before)
                if block.targets == targets
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "1.1.5 prohibits इक्-based गुण or वृद्धि for a गित्, कित्, or ङित् affix. "
            "An affix treated as ङित् (ङिद्वत्) also triggers the prohibition."
        )
