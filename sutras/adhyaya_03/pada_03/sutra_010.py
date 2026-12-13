"""3.3.10 तुमुन्ण्वुलौ क्रियायां क्रियार्थायाम्."""

from dataclasses import replace

from pratyaya import Pratyaya
from step import DerivationState, Designation, ElementRef, Step
from sutra import Sutra
from sutras.adhyaya_03.pada_01.sutra_005 import GuptijkidbhyahSan
from sutras.adhyaya_03.pada_01.sutra_006 import ManbadhadanShanbhyoDirghashcha
from sutras.adhyaya_03.pada_01.sutra_025 import SatyapadibhyahNic


class TumunnvulauKriyayamKriyarthayam(Sutra):
    """Introduce the selected तुमुन् branch for a future purpose action.

    The caller asserts the क्रियार्था क्रिया context: another action is
    undertaken for the future action expressed by this dhātu (in order to …).
    No affix is added without that choice. This implementation selects तुमुन्;
    the alternative ण्वुल् and other contexts licensing तुमुन् are separate work.
    Nyāsa identifies final न् as इत् and the preceding उ as pronunciation-only.
    इट् is supplied separately by 7.2.35, subject to 7.2.10; later operations
    needed for completed infinitives remain separate rules.
    """

    chapter, quarter, number = 3, 3, 10
    text = "तुमुन्ण्वुलौ क्रियायां क्रियार्थायाम्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.3.10.htm"
    )
    introduces_pratyaya = True

    def __init__(self, *, purpose_infinitive: bool = False) -> None:
        self.purpose_infinitive = purpose_infinitive

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        if (
            not self.purpose_infinitive
            or SatyapadibhyahNic().find_targets(state)
            or GuptijkidbhyahSan().find_targets(state)
            or ManbadhadanShanbhyoDirghashcha().introduction_targets(state)
        ):
            return ()
        # Attach to the prepared outer dhātu, not the original root inside a
        # सनाद्यन्त community, nor a base that already has an attached affix.
        components = {ref for group in state.groups for ref in group.components}
        used = {link.base for link in state.attachments}
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        refs = tuple(
            group.ref
            for group in state.groups
            if group.ref in roots
            and group.ref not in components | used
            and state.visible_varnas(group)
        )
        return (refs,) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        for target in targets:
            base = next(g for g in state.groups if g.ref == target)
            state = state.attach_pratyaya(
                base,
                Pratyaya(
                    "तुमुन्", self.sutra_id, vibhakti=False, taddhita=False, dhatoh=True
                ),
            )
            affix_ref = state.attachments[-1].affix
            affix = next(g for g in state.groups if g.ref == affix_ref)
            # त् उ म् उ न्: the second उ is उच्चारणार्थ, not nasalized इत्.
            state = replace(
                state,
                designations=state.designations
                + (
                    Designation(affix.members[-2], "उच्चारणार्थ", "source.pronunciation"),
                ),
            )
        return state

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "The selected context is a future action intended as the purpose of "
            "another action (in order to …). Introduce तुमुन् after the prepared धातु. "
            "The ण्वुल् alternative is not selected."
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("3.1.2",),
            rule_explanations=(
                self.detail(
                    "Nyāsa on 3.3.10 identifies the final न् as इत् and the second उ as उच्चारणार्थ. The retained affix is तुम्."
                ),
            ),
        )
