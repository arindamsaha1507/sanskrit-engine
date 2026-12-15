"""8.4.1 रषाभ्यां नो णः समानपदे."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna
from sutras.adhyaya_08.pada_02._consonants import (
    ConsonantSubstitution,
    pada_ends,
    visible_for,
)
from sutras.adhyaya_08.pada_04.varttika_r_varna_natva import RVarnaNatva


def pada_members(state: DerivationState) -> tuple[frozenset[ElementRef], ...]:
    """Read explicit padas and the domains of the app's derived kṛt forms."""
    groups = {g.ref: g for g in state.groups}
    explicit = {f.bearer for f in state.designations if f.name == "पद"}
    domains = [frozenset(g.members) for g in state.groups if g.ref in explicit]
    for link in state.attachments:
        base, affix = groups[link.base], groups[link.affix]
        if affix.pratyaya is None or (
            affix.pratyaya.aupadeshika,
            affix.pratyaya.scope_sutra,
        ) not in {
            ("तुमुन्", "3.3.10"),
            ("तव्य", "3.1.96"),
            ("तव्यत्", "3.1.96"),
            ("अनीयर्", "3.1.96"),
            ("केलिमर्", "3.1.96"),
        }:
            continue
        names = {f.name for f in state.designations_for(affix.ref)}
        if "प्रत्यय" in names and "उपदेश" not in names and state.visible_varnas(affix):
            domains.append(frozenset((*base.members, *affix.members)))
    return tuple(domains)


class RashabhyamNoNahSamanapade(ConsonantSubstitution):
    """Retroflex न् immediately after र् or ष् in the same pada."""

    chapter, quarter, number = 8, 4, 1
    text = "रषाभ्यां नो णः समानपदे"
    source_url = "https://ashtadhyayi-lite.github.io/sutra/8.4.1.html"
    description = (
        "न् becomes ण् after र् or ष् within the same pada. 8.4.2 extends "
        "this to permitted intervening sounds."
    )
    triggers = frozenset(("र्", "ष्"))
    replacements = {"न्": "ण्"}
    requires_interveners = False

    def forward_intervener(self, varna: Varna) -> str | None:
        return None

    def environments(
        self, state: DerivationState
    ) -> dict[ElementRef, tuple[Varna, tuple[Varna, ...]]]:
        domains = pada_members(state)
        if not domains:
            return {}
        visible = visible_for(state, self.sutra_id)
        ends = pada_ends(state)
        triggers = self.triggers | RVarnaNatva.triggers
        matches = {}
        for index, nasal in enumerate(visible):
            if nasal.sound != "न्" or nasal.ref in ends:
                continue
            # A final न् in an explicit pada is
            # excluded under 8.4.37. Neither rule may cross a marked boundary.
            for start in range(index - 1, -1, -1):
                trigger = visible[start]
                if trigger.ref in ends:
                    break
                if trigger.sound.removesuffix("३") in triggers:
                    between = visible[start + 1 : index]
                    span = {v.ref for v in visible[start : index + 1]}
                    if bool(between) == self.requires_interveners and any(
                        span <= domain for domain in domains
                    ):
                        matches[nasal.ref] = (trigger, between)
                    break
                if self.forward_intervener(trigger) is None:
                    break
        return matches

    def matches(self, state: DerivationState) -> tuple[ElementRef, ...]:
        return tuple(self.environments(state))

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        contexts = self.environments(before)
        triggers = ", ".join(contexts[ref][0].sound for ref in targets)
        return f"न् immediately follows {triggers} within the same पद, so it becomes ण्."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        step = super().record(before, after, targets)
        contexts = self.environments(before)
        r_vowels = tuple(
            dict.fromkeys(
                contexts[ref][0].sound
                for ref in targets
                if contexts[ref][0].sound.removesuffix("३") in RVarnaNatva.triggers
            )
        )
        if not r_vowels:
            return step
        return replace(
            step,
            rule_explanations=(
                RVarnaNatva().detail(
                    f"The trigger here belongs to ऋवर्ण ({', '.join(r_vowels)})."
                ),
            ),
        )
