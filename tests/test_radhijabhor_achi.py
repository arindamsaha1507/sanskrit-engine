"""Conditional नुम् for रध् and जभ्."""

from dataclasses import replace
from unittest import TestCase

from audit_registry import run_audit
from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Designation
from sutras import SUTRAS
from sutras.adhyaya_01.pada_01.sutra_046 import AdyantauTakitau


class RadhijabhorAchiTest(TestCase):
    def test_tumun_counts_it_as_a_vowel_for_jabhi_only(self):
        entries = [find_dhatus(index)[0] for index in ("01.0453", "01.0150")]
        affected, homograph = run_audit("tumun", entries).rows
        self.assertEqual((affected.actual, affected.status), ("जम्भितुम्", "Matching"))
        self.assertLess(affected.rules.index("7.2.35"), affected.rules.index("7.1.61"))
        self.assertEqual((homograph.actual, homograph.status), ("जभितुम्", "Matching"))
        self.assertNotIn("7.1.61", homograph.rules)

    def test_radh_accepts_an_initial_vowel_but_not_it(self):
        initial = DerivationState.from_forms(find_dhatus("04.0090")[0])
        with_aniyar = initial.attach_pratyaya(
            initial.groups[0], Pratyaya("अनीयर्", "3.1.96", dhatoh=True)
        )
        result = derive(with_aniyar)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "रन्धनीय")
        self.assertIn("7.1.61", [step.sutra for step in result.steps])

        # Exercise the इट् variant of रध् by allowing 7.2.35 to add it.
        result = derive(
            initial, [rule for rule in tumun_rules() if rule.sutra_id != "7.2.10"]
        )
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "रधितुम्")
        rules = [step.sutra for step in result.steps]
        self.assertIn("7.2.35", rules)
        self.assertNotIn("7.1.61", rules)
        self.assertTrue(
            any(
                block.blocker.sutra == "7.1.62" and block.candidate.sutra == "7.1.61"
                for round_ in result.rounds
                for block in round_.blocks
            )
        )

    def test_lit_with_it_retain_num_and_do_not_trigger_7_1_62(self):
        initial = DerivationState.from_forms(find_dhatus("04.0090")[0])
        initial = initial.attach_pratyaya(initial.groups[0], Pratyaya("थल्", "3.4.82"))
        preparation = [
            rule
            for key, rule in SUTRAS.items()
            if key.startswith("1.3.") or key == "3.1.1"
        ]
        prepared = derive(initial, preparation).state
        affix = prepared.groups[1]
        prepared = AdyantauTakitau.place_tit(
            prepared, prepared.visible_varnas(affix)[0], "इ", "इट्", "7.2.45"
        )
        prepared = replace(
            prepared,
            designations=(
                *prepared.designations,
                Designation(affix.ref, "लिट्", "3.2.115"),
            ),
        )
        result = derive(prepared, [SUTRAS["7.1.61"], SUTRAS["7.1.62"]])
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual([step.sutra for step in result.steps], ["7.1.61"])
        self.assertFalse(any(round_.blocks for round_ in result.rounds))

    def test_num_precedes_upadha_vriddhi_before_nic(self):
        for index, form in (("04.0090", "रन्धि"), ("01.0453", "जम्भि")):
            with self.subTest(index=index):
                initial = DerivationState.from_forms(find_dhatus(index)[0])
                with_nic = initial.attach_pratyaya(
                    initial.groups[0], Pratyaya("णिच्", "3.1.26", dhatoh=True)
                )
                result = derive(with_nic)
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), form)
                self.assertEqual(
                    [
                        block.candidate.sutra
                        for round_ in result.rounds
                        for block in round_.blocks
                        if block.blocker.sutra == "7.1.61"
                    ],
                    ["7.2.116"],
                )


class RabherAshablitohTest(TestCase):
    def test_rabh_takes_num_before_aniiyar_and_retains_rabh_before_tumun(self):
        entries = find_dhatus("01.1129")
        (aniiyar,) = run_audit("aniiyar", entries).rows
        self.assertEqual((aniiyar.actual, aniiyar.status), ("रम्भणीय", "Matching"))
        self.assertLess(aniiyar.rules.index("7.1.63"), aniiyar.rules.index("8.4.58"))
        (tumun,) = run_audit("tumun", entries).rows
        self.assertEqual((tumun.actual, tumun.status), ("रब्धुम्", "Matching"))
        self.assertNotIn("7.1.63", tumun.rules)

    def test_rabh_excludes_shap_and_lit_even_when_vowel_initial(self):
        initial = DerivationState.from_forms(find_dhatus("01.1129")[0])
        for form, source in (("शप्", "3.1.68"), ("एश्", "3.4.81"), ("अतुस्", "3.4.82")):
            with self.subTest(affix=form):
                affix = Pratyaya(form, source, vibhakti=False, taddhita=False)
                result = derive(initial.attach_pratyaya(initial.groups[0], affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertNotIn("7.1.63", [step.sutra for step in result.steps])

    def test_rabh_num_blocks_upadha_vriddhi_before_nic(self):
        state = DerivationState.from_forms(find_dhatus("01.1129")[0])
        nic = Pratyaya("णिच्", "3.1.26", dhatoh=True)
        result = derive(state.attach_pratyaya(state.groups[0], nic))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "रम्भि")
        self.assertTrue(
            any(
                (block.blocker.sutra, block.candidate.sutra) == ("7.1.63", "7.2.116")
                for round_ in result.rounds
                for block in round_.blocks
            )
        )


class LabheshChaTest(TestCase):
    def test_labh_takes_num_before_aniiyar(self):
        (row,) = run_audit("aniiyar", find_dhatus("01.1130")).rows
        self.assertEqual((row.actual, row.status), ("लम्भनीय", "Matching"))
        self.assertLess(row.rules.index("7.1.64"), row.rules.index("8.4.58"))

    def test_labh_excludes_shap_and_lit_even_when_vowel_initial(self):
        initial = DerivationState.from_forms(find_dhatus("01.1130")[0])
        for form, source in (("शप्", "3.1.68"), ("एश्", "3.4.81"), ("अतुस्", "3.4.82")):
            with self.subTest(affix=form):
                affix = Pratyaya(form, source, vibhakti=False, taddhita=False)
                result = derive(initial.attach_pratyaya(initial.groups[0], affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertNotIn("7.1.64", [step.sutra for step in result.steps])
