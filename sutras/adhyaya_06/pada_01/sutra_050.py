"""6.1.50 मीनातिमिनोतिदीङां ल्यपि च."""

from dataclasses import replace

from step import BlockedApplication, DerivationState, ElementRef, Step
from sutras.adhyaya_01.pada_02.sutra_001 import affix_it_sounds
from sutras.adhyaya_06.pada_01.sutra_045 import AdechaUpadesheShiti
from sutras.adhyaya_07.pada_02.sutra_115 import AchoNniti
from sutras.adhyaya_07.pada_03.sutra_084 import Sarvadhatukardhadhatukayoh

ROOTS = frozenset({"09.0004", "05.0004", "04.0029"})


class MinatiminotidingamLyapiCha(AdechaUpadesheShiti):
    """Give मीञ्, डुमिञ् and दीङ् final आ in a ल्यप् or अशित् एच् context.

    The inherited उपदेशे places the change before suffix selection. The final
    vowel of the changed root determines which suffix rules can apply. The
    Nyāsa illustrates this with उपदायः, formed using घञ् and युक्.
    """

    chapter, quarter, number = 6, 1, 50
    text = "मीनातिमिनोतिदीङां ल्यपि च"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/6/6.1.50.htm"
    )

    def __init__(self, *, anticipate_ech: bool = False) -> None:
        self.anticipate_ech = anticipate_ech

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        prepared = {f.bearer for f in state.designations if f.name == "धातु"} - {
            f.bearer for f in state.designations if f.name == "उपदेश"
        }
        # 6.4.65 reuses the original occurrence when it creates ई from आ.
        # That ई belongs to the यत् derivation, after the उपदेश substitution.
        yat_substitutes = {
            fact.bearer
            for fact in state.designations
            if fact.name == "आदेश" and fact.sutra == "6.4.65"
        }
        endings = {
            group.ref: part[-1].ref
            for group in state.groups
            if group.ref in prepared
            and (entry := group.dhatu_adesha or group.dhatupatha_entry) is not None
            and entry.base_index in ROOTS
            and (part := state.visible_varnas(group))
            and part[-1].sound in {"इ", "ई"}
            and part[-1].ref not in yat_substitutes
        }
        if not endings:
            return ()

        attached = {link.base for link in state.attachments}
        refs = [
            vowel
            for base, vowel in endings.items()
            if self.anticipate_ech and base not in attached
        ]
        if endings.keys() & attached:
            groups = {group.ref: group for group in state.groups}
            visible = {v.ref: i for i, v in enumerate(state.visible_varnas())}
            guna = Sarvadhatukardhadhatukayoh().targets_by_prohibition(
                state, prohibited=False
            )
            grade_refs = set(guna)
            grade_refs.update(
                ref for part in AchoNniti().find_targets(state) for ref in part
            )
            for link in state.attachments:
                vowel = endings.get(link.base)
                if vowel is None:
                    continue
                affix = groups[link.affix]
                right = state.visible_varnas(affix)
                names = {f.name for f in state.designations_for(affix.ref)}
                if (
                    affix.pratyaya is None
                    or not right
                    or visible[right[0].ref] != visible[vowel] + 1
                    or "प्रत्यय" not in names
                    or "उपदेश" in names
                ):
                    continue
                if affix.pratyaya.aupadeshika == "ल्यप्" or (
                    vowel in grade_refs
                    and "शित्" not in names
                    and "श्" not in affix_it_sounds(state, affix)
                ):
                    refs.append(vowel)
        return (tuple(dict.fromkeys(refs)),) if refs else ()

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "The intended affix is ल्यप् or an अशित् affix that would give the root "
            "an एच् ending. Give the final इ or ई of मीञ्, डुमिञ्, or दीङ् "
            "the आ substitute in उपदेश."
        )

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        reason = self.detail("The specific आ substitution preempts the एच् grade.")
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("6.1.45", "1.1.51"),
            blocked_applications=tuple(
                BlockedApplication(rule.sutra_id, refs, reason)
                for rule in (AchoNniti(), Sarvadhatukardhadhatukayoh())
                for refs in rule.find_targets(before)
                if set(targets).intersection(refs)
            ),
            rule_explanations=(
                self.detail(
                    "Inherited उपदेशे places आ before suffix selection. In उपदायः, "
                    "दीङ् becomes दा first. The इवर्ण condition for 3.3.56 एरच् then drops out, "
                    "and the Nyāsa derives the noun with घञ् (3.3.18 भावे) and युक् "
                    "(7.3.33 आतो युक् चिण्कृतोः). With तुमुन् already fixed, the engine can "
                    "also reach दातुम् after attachment if 6.1.50 still precedes गुण."
                ),
            ),
        )
