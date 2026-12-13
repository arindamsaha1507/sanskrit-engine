"""7.2.10 एकाच उपदेशेऽनुदात्तात्."""

from dataclasses import replace

from dhatupatha import original_dhatu_reference
from pratyahara import adir_antyena_sah_eta
from step import DerivationState, ElementRef, Step, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_07.pada_02.sutra_035 import ArdhadhatukasyaIdValadeh

AC = frozenset((*adir_antyena_sah_eta("अ", "च्")[0].sounds, "आ", "ई", "ऊ", "ॠ", "ॡ"))


def ekach_anudatta(state: DerivationState, base: VarnaGroup) -> bool:
    """Read the taught root, excluding इत् and source-only material, not its विकार."""
    entry = base.dhatu_adesha or base.dhatupatha_entry
    if entry is None or base.components:
        return False
    reference = original_dhatu_reference(entry)
    original = DerivationState.from_forms(reference.aupadeshika).varnas
    # Source occurrences are allocated consecutively before any inserted sounds.
    # Membership order can change through नुम् or गुण; allocation order cannot.
    refs = sorted(base.members, key=lambda ref: ref.id)[: len(original)]
    excluded = {
        fact.bearer
        for fact in state.designations
        if fact.name in {"इत्", "उच्चारणार्थ", "निर्देशार्थ"}
    }
    excluded.update(
        member
        for group in state.groups
        if group.ref in excluded
        for member in group.members
    )
    vowels = [
        v
        for ref, v in zip(refs, original, strict=True)
        if v.sound in AC and ref not in excluded
    ]
    return len(vowels) == 1 and (
        vowels[0].svara == "॒"
        or (vowels[0].svara is None and "अनुदात्तोपदेशः" in entry.tags)
    )


class EkachaUpadesheAnudattat(Sutra):
    """Prohibit 7.2.35 for an originally एकाच्, अनुदात्त root."""

    chapter, quarter, number = 7, 2, 10
    text = "एकाच उपदेशेऽनुदात्तात्"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/7.2.10.html"

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        return tuple(
            (ref,)
            for ref, base in ArdhadhatukasyaIdValadeh().matches(state).items()
            if ekach_anudatta(state, base)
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
        base = ArdhadhatukasyaIdValadeh().matches(before)[targets[0]]
        entry = base.dhatu_adesha or base.dhatupatha_entry
        assert entry is not None
        reference = original_dhatu_reference(entry)
        bearer = "The substitute’s उपदेश" if base.dhatu_adesha else "The original उपदेश"
        return f"{bearer} {reference.aupadeshika} ({reference.source_name}) has one non-it vowel, identified as अनुदात्त by its accent or the Dhātupāṭha's explicit अनुदात्तोपदेशः annotation. 7.2.10 therefore blocks the इट् proposed by 7.2.35."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(super().record(before, after, targets), blocked_sutra="7.2.35")
