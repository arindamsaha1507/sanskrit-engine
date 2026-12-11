"""The documented सत्व prohibition associated with 6.1.64."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_06.pada_01.sutra_064 import DhatvaderShahSah


class SatvaPratishedha(Sutra):
    """Expose the retained-root exceptions as explicit blocking applications.

    This covers the installed ष्ठिवु/ष्वष्क/ष्वक्क cases. The broader
    सुब्धातु clause of the vārttika is outside this implementation.
    """

    chapter = quarter = number = 0
    text = "सुब्धातुष्ठिवुष्वष्कतीनां सत्वप्रतिषेधो वक्तव्यः"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.1.64.htm"
    )
    exceptions = frozenset(("ष्ठिवुँ", "ष्वष्कँ", "ष्वक्कँ"))

    @property
    def sutra_id(self) -> str:
        return "varttika.satva-pratishedha"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple(
            (ref,)
            for ref, (group, _, _) in DhatvaderShahSah()._matches(state).items()
            if group.original_form.translate(str.maketrans("", "", "॒॑᳚᳛"))
            in self.exceptions
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        return state if targets in self.find_targets(state) else None

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        group = next(g for g in before.groups if g.ref == targets[0])
        return (
            f"{group.original_form} is an exception to धात्वादेः षः सः (6.1.64). "
            "The सत्व-प्रतिषेध vārttika retains initial ष्; the Nyāsa explicitly "
            "includes ष्वक्क् and gives ष्वक्कते. Therefore ष् → स् is blocked."
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        step = super().record(before, after, targets)
        return replace(
            step,
            blocked_applications=(
                BlockedApplication("6.1.64", targets, self.detail(step.reason)),
            ),
        )
