"""6.4.51 णेरनिटि."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, Designation, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_06.pada_01.sutra_077 import IkoYanAchi
from sutras.adhyaya_06.pada_04.sutra_077 import AchiShnudhatubhruvam
from sutras.adhyaya_06.pada_04.sutra_082 import ErAnekachoAsamyogapurvasya
from sutras.adhyaya_07.pada_02.sutra_115 import AchoNniti
from sutras.adhyaya_07.pada_03.sutra_084 import Sarvadhatukardhadhatukayoh


class NerAniti(Sutra):
    """Elide the final इ of णिच् or णिङ् before an इट्-free आर्धधातुक affix."""

    chapter, quarter, number = 6, 4, 51
    text = "णेरनिटि"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.4.51.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        positions = {varna.ref: i for i, varna in enumerate(state.visible_varnas())}
        it_augments = {fact.bearer for fact in state.designations if fact.name == "इट्"}
        refs = []
        for link in state.attachments:
            base, following = groups[link.base], groups[link.affix]
            if not base.components or following.pratyaya is None:
                continue
            ni = groups[base.components[-1]]
            if ni.pratyaya is None or ni.pratyaya.aupadeshika not in {"णिच्", "णिङ्"}:
                continue
            names = {fact.name for fact in state.designations_for(following.ref)}
            if "आर्धधातुक" not in names or "उपदेश" in names:
                continue
            ending = state.visible_varnas(ni)
            suffix = state.visible_varnas(following)
            if (
                len(ending) == 1
                and ending[0].sound == "इ"
                and suffix
                and suffix[0].ref not in it_augments
                and positions[ending[0].ref] + 1 == positions[suffix[0].ref]
            ):
                refs.append(ending[0].ref)
        return tuple((ref,) for ref in dict.fromkeys(refs))

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        (target,) = targets
        return replace(
            state,
            varnas=tuple(
                replace(varna, lupta=True) if varna.ref == target else varna
                for varna in state.varnas
            ),
            designations=(
                *state.designations,
                Designation(target, "लोप", self.sutra_id),
            ),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return "The following आर्धधातुक affix begins without the इट् augment. Elide the retained इ of णि."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        reason = self.detail(
            "The Kāśikā gives णिलोप precedence over इयङ्, यण्, गुण, वृद्धि and दीर्घ at this junction."
        )
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("6.4.48", "3.4.114", "7.2.35", "1.1.57"),
            rule_explanations=(
                self.detail(
                    "Under 1.1.57, this affix-conditioned deletion does not expose a new vowel for preceding गुण or वृद्धि."
                ),
            ),
            blocked_applications=tuple(
                BlockedApplication(rule.sutra_id, refs, reason)
                for rule in (
                    IkoYanAchi(),
                    AchiShnudhatubhruvam(),
                    ErAnekachoAsamyogapurvasya(),
                    Sarvadhatukardhadhatukayoh(),
                    AchoNniti(),
                )
                for refs in rule.find_targets(before)
                if set(targets).intersection(refs)
            ),
        )
