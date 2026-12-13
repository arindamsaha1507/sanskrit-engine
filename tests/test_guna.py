"""Guṇa targets, attachment scope, blockers and nested group integrity."""

from dataclasses import replace
from unittest import TestCase

from derivation_options import tumun_rules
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
    def test_vija_it_blocks_guna_only_after_it_for_both_o_viji_entries(self) -> None:
        rules = tumun_rules()
        without_it = tuple(rule for rule in rules if rule.sutra_id != "7.2.35")
        for index in ("06.0009", "07.0023"):
            with self.subTest(index=index):
                state = DerivationState.from_forms(find_dhatus(index)[0])
                result = derive(state, rules)
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), "विजितुम्")
                ids = [step.sutra for step in result.steps]
                self.assertLess(ids.index("7.2.35"), ids.index("1.2.2"))
                designation = next(
                    step for step in result.steps if step.sutra == "1.2.2"
                )
                self.assertIn(
                    Designation(designation.targets[0], "ङिद्वत्", "1.2.2"),
                    result.state.designations,
                )
                self.assertTrue(
                    any(
                        (block.blocker.sutra, block.candidate.sutra)
                        == ("1.1.5", "7.3.86")
                        for round_ in result.rounds
                        for block in round_.blocks
                    )
                )
                result = derive(state, without_it)
                ids = [step.sutra for step in result.steps]
                self.assertNotIn("1.2.2", ids)
                self.assertIn("7.3.86", ids)

    def test_kutadi_tumun_is_ngidvat_and_blocks_upadha_guna(self) -> None:
        root = find_dhatus("06.0093")[0]
        result = derive(DerivationState.from_forms(root), tumun_rules())
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "कुटितुम्")
        designation = next(step for step in result.steps if step.sutra == "1.2.1")
        self.assertIn(
            Designation(designation.targets[0], "ङिद्वत्", "1.2.1"),
            result.state.designations,
        )
        self.assertTrue(
            any(
                (b.blocker.sutra, b.candidate.sutra) == ("1.1.5", "7.3.86")
                for round_ in result.rounds
                for b in round_.blocks
            )
        )

    def test_kutadi_rule_excludes_nit_affix_and_lexical_gang(self) -> None:
        affix = Pratyaya("णिच्", "3.1.25", taddhita=False, dhatoh=True)
        state = DerivationState.from_forms(find_dhatus("06.0093")[0])
        result = derive(state.attach_pratyaya(state.groups[0], affix))
        self.assertNotIn("1.2.1", [s.sutra for s in result.steps])
        self.assertIn("7.3.86", [s.sutra for s in result.steps])
        state = DerivationState.from_forms(find_dhatus("01.1101")[0])
        result = derive(state, tumun_rules())
        self.assertNotIn("1.2.1", [s.sutra for s in result.steps])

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

    def test_krit_upadha_becomes_ir_before_tripadi_lengthening(self) -> None:
        root = find_dhatus("10.0155")[0]
        initial = DerivationState.from_forms(root)
        result = derive(initial, tumun_rules())
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "कीर्तयितुम्")
        ids = [step.sutra for step in result.steps]
        self.assertLess(ids.index("7.1.101"), ids.index("8.2.78"))
        (step,) = [step for step in result.steps if step.sutra == "7.1.101"]
        base = next(
            group for group in step.after.groups if group.dhatupatha_entry == root
        )
        nested = next(
            group for group in step.after.groups if base.ref in group.components
        )
        self.assertEqual(render_varnas(step.after.visible_varnas(base)), "किर्त्")
        self.assertEqual(render_varnas(step.after.visible_varnas(nested)), "किर्ति")

    def test_final_ik_guna_and_multi_sound_replacements(self) -> None:
        for base, expected in (
            ("नी", "ने"),
            ("भू", "भो"),
            ("कृ", "कर्"),
            ("कॄ", "कर्"),
            ("कॢ", "कल्"),
        ):
            with self.subTest(base=base):
                result = derive(
                    attached(base, Pratyaya("तुमुन्", "3.3.10", taddhita=False))
                )
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertIn("7.3.84", [s.sutra for s in result.steps])
                guna_state = next(s.after for s in result.steps if s.sutra == "7.3.84")
                self.assertEqual(
                    render_varnas(guna_state.visible_varnas(guna_state.groups[0])),
                    expected,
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
        for affix, expected_base in (
            (Pratyaya("क्त", "3.2.102", taddhita=False), "भ्व्"),
            (Pratyaya("ङिच्", "3.3.1", taddhita=False), "भ्व्"),
            (Pratyaya("तस्", "3.4.78", vibhakti=True), "भू"),
            (Pratyaya("शस्", "4.1.2", vibhakti=True), "भू"),
        ):
            with self.subTest(affix=affix):
                result = derive(attached("भू", affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertNotIn("7.3.84", [s.sutra for s in result.steps])
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(result.state.groups[0])),
                    expected_base,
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
