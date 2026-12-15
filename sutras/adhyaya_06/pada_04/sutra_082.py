"""6.4.82 एरनेकाचोऽसंयोगपूर्वस्य."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step
from sutras.adhyaya_06.pada_01.sutra_077 import IkoYanAchi
from sutras.adhyaya_06.pada_01.sutra_078 import AC
from sutras.adhyaya_06.pada_04.sutra_077 import AchiShnudhatubhruvam


class ErAnekachoAsamyogapurvasya(IkoYanAchi):
    """Give यण् to final इ/ई of a multisyllabic dhātu before a vowel-initial affix."""

    chapter, quarter, number = 6, 4, 82
    text = "एरनेकाचोऽसंयोगपूर्वस्य"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.4.82.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        positions = {
            varna.ref: index for index, varna in enumerate(state.visible_varnas())
        }
        refs = []
        for link in state.attachments:
            if link.base not in roots:
                continue
            names = {f.name for f in state.designations_for(link.affix)}
            if "प्रत्यय" not in names or "उपदेश" in names:
                continue
            base = state.visible_varnas(groups[link.base])
            affix = state.visible_varnas(groups[link.affix])
            if (
                base
                and affix
                and base[-1].sound in {"इ", "ई"}
                and affix[0].sound.removesuffix("३") in AC
                and positions[base[-1].ref] + 1 == positions[affix[0].ref]
                and sum(v.sound.removesuffix("३") in AC for v in base) >= 2
                and not all(v.sound.endswith("्") for v in base[-3:-1])
            ):
                refs.append(base[-1].ref)
        return tuple((ref,) for ref in dict.fromkeys(refs))

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "Before the vowel-initial affix, replace final इ or ई with य्. The धातु has more than one vowel and no consonant cluster immediately before its final vowel."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        reason = self.detail(
            "This specific यण् rule governs the junction and displaces इयङ्."
        )
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("6.4.77", "6.4.81"),
            blocked_applications=tuple(
                BlockedApplication(rule.sutra_id, refs, reason)
                for rule in (IkoYanAchi(), AchiShnudhatubhruvam())
                for refs in rule.find_targets(before)
                if set(targets).intersection(refs)
            ),
        )
