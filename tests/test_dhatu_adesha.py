"""आर्धधातुक root substitutions and the resulting इट् decisions."""

from unittest import TestCase

from audit_registry import run_audit
from cards import state_cards
from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from resolver import StopReason, derive
from step import DerivationState
from sutras.adhyaya_02.pada_04.sutra_056 import AjerVyaghanApoh


class DhatuAdeshaTest(TestCase):
    def test_substitution_precedes_tumun_and_uses_the_substitutes_it_status(self):
        for index, substitute, rule, expected in (
            ("02.0039", "02.0058", "2.4.53", "वक्तुम्"),
            ("02.0060", "01.0001", "2.4.52", "भवितुम्"),
        ):
            with self.subTest(index=index):
                entry = find_dhatus(index)[0]
                (row,) = run_audit("tumun", [entry]).rows
                self.assertEqual((row.actual, row.status), (expected, "Matching"))
                self.assertLess(row.rules.index(rule), row.rules.index("3.3.10"))
                initial = DerivationState.from_forms(entry)
                self.assertNotIn(rule, [step.sutra for step in derive(initial).steps])
                result = derive(initial, tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                step = next(s for s in result.steps if s.sutra == rule)
                self.assertIn("आर्धधातुकविवक्षा", step.reason)
                self.assertIn("Then attach तुमुन्", step.reason)
                (detail,) = step.rule_explanations
                self.assertEqual(detail.sutra, "2.4.35")
                self.assertIn("3.1.97 अचो यत्", detail.reason)
                base = result.state.groups[0]
                self.assertEqual(base.dhatupatha_entry, entry)
                self.assertEqual(base.dhatu_adesha, find_dhatus(substitute)[0])
                self.assertIn(">आदेश</a>", state_cards(result.state))
                self.assertFalse(derive(result.state, tumun_rules()).steps)
                if index == "02.0039":
                    self.assertTrue(
                        any(
                            decision.blocker.sutra == "7.2.10"
                            and decision.candidate.sutra == "7.2.35"
                            and "व॒चँ" in decision.blocker.reason
                            for round_ in result.rounds
                            for decision in round_.blocks
                        )
                    )
                else:
                    self.assertIn("7.2.35", row.rules)

    def test_an_attached_ardhadhatuka_affix_licenses_the_substitution(self):
        for index, rule in (
            ("02.0039", "2.4.53"),
            ("02.0060", "2.4.52"),
            ("02.0007", "2.4.54"),
        ):
            with self.subTest(index=index):
                initial = DerivationState.from_forms(find_dhatus(index)[0])
                for affix, licensing in (
                    (Pratyaya("णिच्", "3.1.26", taddhita=False, dhatoh=True), True),
                    (Pratyaya("तिप्", "3.4.78", taddhita=False), False),
                ):
                    result = derive(initial.attach_pratyaya(initial.groups[0], affix))
                    self.assertIs(result.stop_reason, StopReason.SETTLED)
                    self.assertEqual(
                        rule in [step.sutra for step in result.steps], licensing
                    )

    def test_chakshing_uses_khyan_for_tumun(self):
        entry = find_dhatus("02.0007")[0]
        (row,) = run_audit("tumun", [entry]).rows
        self.assertEqual((row.actual, row.status), ("ख्यातुम्", "Matching"))
        self.assertEqual(row.expected, ("ख्यातुम्", "क्शातुम्"))
        self.assertIn("slide 14", row.reference_note)
        self.assertLess(row.rules.index("2.4.54"), row.rules.index("3.3.10"))
        self.assertNotIn("7.2.35", row.rules)

        initial = DerivationState.from_forms(entry)
        result = derive(initial, tumun_rules())
        base = result.state.groups[0]
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(base.dhatupatha_entry, entry)
        assert base.dhatu_adesha is not None
        self.assertEqual(
            (base.dhatu_adesha.aupadeshika, base.dhatu_adesha.pada), ("ख्याञ्", "U")
        )
        self.assertTrue(
            any(
                step.sutra == "1.3.3" and "ख्याञ्" in step.reason for step in result.steps
            )
        )
        self.assertFalse(derive(result.state, tumun_rules()).steps)

    def test_aj_uses_vi_and_matches_the_listed_alternatives(self):
        entries = find_dhatus("01.0262")
        for audit, form, introduction in (
            ("aniiyar", "वयनीय", "3.1.96"),
            ("tumun", "वेतुम्", "3.3.10"),
            ("tavya", "वेतव्य", "3.1.96"),
            ("tavyat", "वेतव्य", "3.1.96"),
        ):
            with self.subTest(audit=audit):
                (row,) = run_audit(audit, entries).rows
                self.assertEqual((row.actual, row.status), (form, "Matching"))
                self.assertLess(
                    row.rules.index("2.4.56"), row.rules.index(introduction)
                )
                self.assertNotIn("7.2.35", row.rules)

    def test_aj_substitution_excludes_ghan_ap_and_kyap(self):
        initial = DerivationState.from_forms(find_dhatus("01.0262")[0])
        prepared = derive(initial).state
        self.assertEqual(prepared.visible_varnas()[0].sound, "अ")
        for name, source in (("घञ्", "3.3.18"), ("अप्", "3.3.57"), ("क्यप्", "3.3.99")):
            with self.subTest(affix=name):
                self.assertFalse(AjerVyaghanApoh(intended_affix=name).apply(prepared))
                starting = prepared.attach_pratyaya(
                    prepared.groups[0], Pratyaya(name, source)
                )
                self.assertNotIn(
                    "2.4.56", [step.sutra for step in derive(starting).steps]
                )
        affix = Pratyaya("अनीयर्", "3.1.96")
        attached = prepared.attach_pratyaya(prepared.groups[0], affix)
        self.assertIn("2.4.56", [step.sutra for step in derive(attached).steps])

    def test_other_as_entries_keep_their_lexical_forms(self):
        for index in ("01.1029", "04.0106"):
            with self.subTest(index=index):
                (row,) = run_audit("tumun", find_dhatus(index)).rows
                self.assertEqual((row.actual, row.status), ("असितुम्", "Matching"))
                self.assertNotIn("2.4.52", row.rules)
