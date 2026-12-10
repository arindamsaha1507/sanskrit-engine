"""3.1.25 सत्यापपाशरूपवीणातूलश्लोकसेनालोमत्वचवर्मवर्णचूर्णचुरादिभ्यो णिच्.

Kāśikā and Nyāsa:
https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.25.htm
"""

from dataclasses import replace

from pratyaya import Pratyaya
from step import DerivationState, ElementRef, Step, Varna, VarnaGroup
from sutra import Sutra

# त्वच is the a-final nominal explicitly distinguished in the Kāśikā.
# सत्य receives the sūtra-specific सत्याप nipātana here.
# Other nominal-stem operations are separate rules.
NAMED_BASES = frozenset(
    {
        "सत्य",
        "पाश",
        "रूप",
        "वीणा",
        "तूल",
        "श्लोक",
        "सेना",
        "लोमन्",
        "त्वच",
        "वर्मन्",
        "वर्ण",
        "चूर्ण",
    }
)


class SatyapadibhyahNic(Sutra):
    """Introduce णिच् after चुरादि roots and the named nominal bases in verbal use.

    Optional चुरादि entries take the णिच् branch by default; construct this rule
    with include_optional=False to omit that branch. This introduces the affix,
    not the later गुण, अयादेश, or finite endings needed for चोरयति etc.
    """

    introduces_pratyaya = True
    chapter, quarter, number = 3, 1, 25
    text = "सत्यापपाशरूपवीणातूलश्लोकसेनालोमत्वचवर्मवर्णचूर्णचुरादिभ्यो णिच्"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/3/3.1.25.htm"
    )

    def __init__(self, *, include_optional: bool = True) -> None:
        self.include_optional = include_optional

    def find_targets(
        self, state: DerivationState
    ) -> tuple[tuple[ElementRef, ...], ...]:
        groups = {group.ref: group for group in state.groups}
        already_attached = {
            link.base
            for link in state.attachments
            if link.affix in groups
            and groups[link.affix].pratyaya is not None
            and groups[link.affix].original_form == "णिच्"
        }
        roots = {fact.bearer for fact in state.designations if fact.name == "धातु"}
        eligible = tuple(
            group.ref
            for group in state.groups
            if group.ref not in already_attached
            and state.visible_varnas(group)
            and self._eligible(group, roots)
        )
        return (eligible,) if eligible else ()

    def _eligible(self, group: VarnaGroup, roots: set[ElementRef]) -> bool:
        entry = group.dhatupatha_entry
        if entry is not None:
            return (
                entry.gana == 10
                and group.ref in roots
                and "ganasutra" not in entry.tags
                and (self.include_optional or "णिज्विकल्पः" not in entry.tags)
            )
        nominal = group.pratipadika
        return (
            nominal is not None
            and nominal.dhatvartha
            and nominal.aupadeshika in NAMED_BASES
        )

    def transform(
        self, state: DerivationState, targets: tuple[ElementRef, ...]
    ) -> DerivationState | None:
        if targets not in self.find_targets(state):
            return None
        for target in targets:
            base = next(group for group in state.groups if group.ref == target)
            prepared = self._prepare_base(state, base)
            if prepared is None:
                return None
            state, base = prepared
            state = state.attach_pratyaya(
                base,
                Pratyaya(
                    "णिच्",
                    self.sutra_id,
                    vibhakti=False,
                    taddhita=False,
                    dhatoh=base.dhatupatha_entry is not None,
                ),
            )
        return state

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets), supporting_sutras=("3.1.2",)
        )

    @staticmethod
    def _prepare_base(
        state: DerivationState, base: VarnaGroup
    ) -> tuple[DerivationState, VarnaGroup] | None:
        if base.pratipadika is not None and base.original_form == "सत्य":
            # The nipātana सत्याप changes final अ to आ and supplies प्.
            final = state.visible_varnas(base)[-1]
            if final.sound != "अ":
                return None
            new_ref = ElementRef(
                1
                + max(
                    [v.ref.id for v in state.varnas] + [g.ref.id for g in state.groups]
                )
            )
            at = next(i for i, v in enumerate(state.varnas) if v.ref == final.ref)
            updated = replace(base, members=base.members + (new_ref,))
            state = replace(
                state,
                varnas=(
                    *state.varnas[:at],
                    replace(final, sound="आ"),
                    Varna(new_ref, "प्"),
                    *state.varnas[at + 1 :],
                ),
                groups=tuple(updated if g.ref == base.ref else g for g in state.groups),
            )
            base = updated
        return state, base

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        return " ".join(
            self._explain_base(
                next(group for group in before.groups if group.ref == target)
            )
            for target in targets
        )

    @staticmethod
    def _explain_base(base: VarnaGroup) -> str:
        entry = base.dhatupatha_entry
        if entry is not None:
            choice = (
                " This entry permits optional णिच्; this derivation takes that branch."
                if "णिज्विकल्पः" in entry.tags
                else ""
            )
            return (
                f"Dhātupāṭha {entry.base_index} ({entry.aupadeshika}) belongs to "
                f"चुरादिगण. Introduce णिच् after it in its own sense (स्वार्थे).{choice}"
            )
        special = (
            " The nipātana सत्याप supplies the prepared base."
            if base.original_form == "सत्य"
            else ""
        )
        return (
            f"{base.original_form} is a named nominal base supplied in its "
            f"conventional verbal sense. Introduce णिच् after it.{special}"
        )
