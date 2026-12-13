"""1.2.1 गाङ्कुटादिभ्योऽञ्णिन्ङित्."""

from dataclasses import replace

from step import DerivationState, Designation, ElementRef, VarnaGroup
from sutra import Sutra
from sutras.adhyaya_01.pada_02.varttika_vyaceh_kutaditvam import KUTADIVAT


def affix_it_sounds(state: DerivationState, affix: VarnaGroup) -> set[str]:
    """Read retained इत् designations, including sounds already elided."""
    marked = {f.bearer for f in state.designations if f.name == "इत्"}
    marked_members = marked.intersection(affix.members)
    return {v.sound for v in state.varnas if v.ref in marked_members}


class GangkutadibhyoNninNgit(Sutra):
    """Treat a non-ञित्, non-णित् affix after कुटादि or substituted गाङ् as ङित्."""

    chapter, quarter, number = 1, 2, 1
    text = "गाङ्कुटादिभ्योऽञ्णिन्ङित्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/1/1.2.1.htm"
    )

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {g.ref: g for g in state.groups}
        refs = []
        for link in state.attachments:
            base, affix = groups[link.base], groups[link.affix]
            entry = base.dhatupatha_entry
            kutadi = (
                entry is not None and entry.gana == 6 and "कुटादिः" in entry.antarganas
            )
            substituted_gang = any(
                f.name == "गाङादेश" and f.sutra in {"2.4.48", "2.4.49", "2.4.50"}
                for f in state.designations_for(base.ref)
            )
            names = {f.name for f in state.designations_for(affix.ref)}
            if not (kutadi or substituted_gang or KUTADIVAT in names):
                continue
            if "प्रत्यय" not in names or names & {"उपदेश", "ञित्", "णित्", "ङित्", "ङिद्वत्"}:
                continue
            if affix_it_sounds(state, affix) & {"ञ्", "ण्", "ङ्"}:
                continue
            refs.append(affix.ref)
        return (tuple(dict.fromkeys(refs)),) if refs else ()

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        return replace(
            state,
            designations=state.designations
            + tuple(Designation(ref, "ङिद्वत्", self.sutra_id) for ref in targets),
        )

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return (
            "The affix follows a कुटादि root, a root treated as कुटादि by the "
            "व्यच् vārttika, or the गाङ् substitute for इङ्. "
            "Since the affix is neither ञित् nor णित्, treat it as ङित् (ङिद्वत्)."
        )
