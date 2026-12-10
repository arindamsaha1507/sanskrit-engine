"""Guṇa targets, attachment scope, blockers and nested group integrity."""

from dataclasses import replace
from unittest import TestCase

from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Designation
from sutras import SUTRAS


def attached(base: str, affix: Pratyaya | None = None) -> DerivationState:
    state = DerivationState.from_forms(base)
    return state.attach_pratyaya(
        state.groups[0],
        affix or Pratyaya("णिच्", "3.1.25", vibhakti=False, taddhita=False, dhatoh=True),
    )


class GunaTest(TestCase):
    def test_chur_changes_to_chor_within_the_nested_dhatu(self) -> None:
        result = derive(DerivationState.from_forms(find_dhatus("10.0001")[0]))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "चोरि")
        step = next(s for s in result.steps if s.sutra == "7.3.86")
        self.assertEqual(len(step.targets), 1)
        self.assertIn("उ → ओ", step.reason)
        root = next(g for g in result.state.groups if g.dhatupatha_entry)
        self.assertEqual(root.original_form, "चुरँ")
        self.assertEqual(render_varnas(result.state.visible_varnas(root)), "चोर्")
        self.assertEqual(derive(result.state).steps, ())

    def test_final_ik_guna_and_multi_sound_replacements(self) -> None:
        for base, expected in (
            ("नी", "ने"),
            ("भू", "भो"),
            ("कृ", "कर्"),
            ("कॄ", "कर्"),
            ("कॢ", "कल्"),
        ):
            with self.subTest(base=base):
                result = derive(attached(base))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertIn("7.3.84", [s.sutra for s in result.steps])
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(result.state.groups[0])),
                    expected,
                )
                parent = next(g for g in result.state.groups if g.components)
                children = [
                    g for g in result.state.groups if g.ref in parent.components
                ]
                self.assertEqual(
                    set(parent.members), {r for g in children for r in g.members}
                )
                ids = [v.ref.id for v in result.state.varnas] + [
                    g.ref.id for g in result.state.groups
                ]
                self.assertEqual(len(ids), len(set(ids)))

    def test_short_upadha_but_not_long_vowel_or_cluster(self) -> None:
        for base, expected in (
            ("भिद्", "भेद्"),
            ("बुध्", "बोध्"),
            ("वृत्", "वर्त्"),
            ("जीव्", "जीव्"),
            ("कुन्द्", "कुन्द्"),
        ):
            with self.subTest(base=base):
                result = derive(attached(base))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(result.state.groups[0])),
                    expected,
                )

    def test_kit_ngit_and_apit_sarvadhatuka_prevent_guna(self) -> None:
        for affix in (
            Pratyaya("क्त", "3.2.102", taddhita=False),
            Pratyaya("ङिच्", "3.3.1", taddhita=False),
            Pratyaya("तस्", "3.4.78", vibhakti=True),
            Pratyaya("शस्", "4.1.2", vibhakti=True),
        ):
            with self.subTest(affix=affix):
                result = derive(attached("भू", affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertNotIn("7.3.84", [s.sutra for s in result.steps])
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(result.state.groups[0])),
                    "भू",
                )
        result = derive(
            attached("भू", Pratyaya("शप्", "3.1.68", taddhita=False, dhatoh=True))
        )
        self.assertIn("7.3.84", [s.sutra for s in result.steps])

    def test_puk_requires_provenance_for_long_vowel(self) -> None:
        state = attached("ह्रीप्")
        result = derive(state)
        self.assertNotIn("7.3.86", [s.sutra for s in result.steps])
        puk = state.groups[0].members[-1]
        state = replace(
            state, designations=state.designations + (Designation(puk, "पुक्", "7.3.36"),)
        )
        result = derive(state)
        self.assertIn("7.3.86", [s.sutra for s in result.steps])
        self.assertEqual(
            render_varnas(result.state.visible_varnas(result.state.groups[0])), "ह्रेप्"
        )

    def test_adjacency_alone_does_not_establish_attachment(self) -> None:
        state = DerivationState.from_forms(
            "भू", Pratyaya("तिप्", "3.4.78", vibhakti=True)
        )
        result = derive(state)
        self.assertEqual(SUTRAS["7.3.84"].apply(result.state), ())
