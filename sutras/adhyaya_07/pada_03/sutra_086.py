"""7.3.86 पुगन्तलघूपधस्य च."""

from dataclasses import replace

from step import DerivationState, ElementRef, Step, Varna, VarnaGroup
from sutras.adhyaya_07.pada_03.sutra_084 import GUNA, Sarvadhatukardhadhatukayoh


class PugantalaghupadhasyaCha(Sarvadhatukardhadhatukayoh):
    """Apply guṇa to a short इक् upadhā, or the इक् before final पुक्.

    The preceding rule supplies the affix condition. पुक् must be recorded
    as an augment; a final प् by itself is not evidence of पुक्. Insertion
    of पुक् is a separate operation, not supplied by this rule.
    """

    chapter, quarter, number = 7, 3, 86
    text = "पुगन्तलघूपधस्य च"
    source_url = (
        "https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/7/7.3.86.htm"
    )

    def candidates(self, state: DerivationState, base: VarnaGroup) -> tuple[Varna, ...]:
        visible = state.visible_varnas(base)
        if len(visible) < 2 or not visible[-1].sound.endswith("्"):
            return ()
        upadha, final = visible[-2:]
        if any(f.sutra == "6.4.92" for f in state.designations_for(upadha.ref)):
            return ()
        puk = any(f.name == "पुक्" and f.bearer == final.ref for f in state.designations)
        if upadha.sound in {"इ", "उ", "ऋ", "ऌ"} or (
            puk and final.sound == "प्" and upadha.sound in GUNA
        ):
            return (upadha,)
        return ()

    def explain(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> str:
        changes = ", ".join(
            v.sound + " → " + "".join(GUNA[v.sound])
            for v in before.varnas
            if v.ref in targets
        )
        return f"Before an attached सार्वधातुक/आर्धधातुक affix, apply गुण to the short इक् उपधा or the इक् before recorded पुक्: {changes}."

    def record(
        self,
        before: DerivationState,
        after: DerivationState,
        targets: tuple[ElementRef, ...],
    ) -> Step:
        return replace(
            super().record(before, after, targets),
            supporting_sutras=("7.3.84", "1.1.65", "1.1.2", "1.1.3", "1.1.51"),
        )
