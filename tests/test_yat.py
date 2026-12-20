"""यत् selection and dependent stem operations."""

from unittest import TestCase

from derivation_meanings import available_arthas, available_pratyayas
from derivation_options import krtya_rules, verbal_derivation_state
from dhatupatha import find_dhatus
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Designation
from dataclasses import replace
from sutras import SUTRAS
from sutras.adhyaya_01.pada_02.sutra_001 import affix_it_sounds
from sutras.adhyaya_03.pada_01.sutra_096 import KrtyaAffix
from sutras.adhyaya_03.pada_01.sutra_097 import AchoYat


class YatTest(TestCase):
    def test_stems_and_affix_metadata(self) -> None:
        for index, expected, dependent in (
            ("05.0005", "चेय", "7.3.84"),
            ("03.0010", "देय", "6.4.65"),
            ("01.0001", "भव्य", "6.1.80"),
            ("10.0001", "चोर्य", "6.4.51"),
        ):
            with self.subTest(index=index):
                result = derive(
                    verbal_derivation_state(find_dhatus(index)[0]), krtya_rules("यत्")
                )
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                self.assertIn(dependent, [step.sutra for step in result.steps])
                affix = next(
                    group
                    for group in result.state.groups
                    if group.pratyaya and group.pratyaya.aupadeshika == "यत्"
                )
                assert affix.pratyaya is not None
                self.assertEqual(affix.pratyaya.scope_sutra, "3.1.97")
                self.assertEqual(affix_it_sounds(result.state, affix), {"त्"})
                self.assertTrue(
                    {"प्रत्यय", "कृत्", "कृत्य", "आर्धधातुक"}
                    <= {fact.name for fact in result.state.designations_for(affix.ref)}
                )
                self.assertEqual(derive(result.state, krtya_rules("यत्")).steps, ())

    def test_requires_selection_and_vowel_final_dhatu(self) -> None:
        self.assertIsInstance(SUTRAS["3.1.97"], AchoYat)
        for form, eligible in (
            ("चि", True),
            ("दा", True),
            ("पच्", False),
            ("कृ", False),
            ("कॄ", False),
        ):
            state = DerivationState.from_forms(form)
            self.assertEqual(AchoYat(selected=True).find_targets(state), ())
            state = replace(
                state, designations=(Designation(state.groups[0].ref, "धातु", "1.3.1"),)
            )
            self.assertEqual(bool(AchoYat(selected=True).find_targets(state)), eligible)
            self.assertEqual(AchoYat().find_targets(state), ())

    def test_varttikas_derive_the_documented_stems(self) -> None:
        from audit_registry import run_audit

        cases = {
            "01.0124": "तक्य",
            "01.0828": "शस्य",
            "01.1003": "चत्य",
            "01.0030": "यत्य",
            "04.0044": "जन्य",
            "02.0002": "वध्य",
        }
        entries = [find_dhatus(index)[0] for index in cases]
        for row in run_audit("yat", entries).rows:
            with self.subTest(root=row.entry.base_index):
                han = row.entry.base_index == "02.0002"
                rule = "varttika.hano-va-vadha" if han else "varttika.takishasi-yat"
                self.assertEqual(
                    (row.status, row.actual), ("Matching", cases[row.entry.base_index])
                )
                self.assertIn(rule, row.rules)
                if han:
                    self.assertLess(row.rules.index(rule), row.rules.index("6.4.48"))

    def test_yat_varttika_does_not_cover_homonyms_or_other_affixes(self) -> None:
        cases: tuple[tuple[str, KrtyaAffix], ...] = (
            ("01.0716", "यत्"),
            ("03.0025", "यत्"),
            ("02.0002", "तव्य"),
        )
        for index, affix in cases:
            with self.subTest(index=index, affix=affix):
                result = derive(
                    verbal_derivation_state(find_dhatus(index)[0]), krtya_rules(affix)
                )
                self.assertFalse(
                    {"varttika.hano-va-vadha", "varttika.takishasi-yat"}
                    & {s.sutra for s in result.steps}
                )

    def test_arya_uses_the_specific_rule_and_senses(self) -> None:
        from audit_registry import run_audit

        roots = find_dhatus("ऋ")
        self.assertEqual({root.base_index for root in roots}, {"01.1086", "03.0017"})
        for root in roots:
            self.assertEqual(available_arthas(root, "यत्"), {"कृत्याः": ("स्वामिन्", "वैश्य")})
            for sense in ("स्वामिन्", "वैश्य", None, "भावे"):
                with self.subTest(root=root.base_index, sense=sense):
                    result = derive(
                        verbal_derivation_state(root), krtya_rules("यत्", sense=sense)
                    )
                    applies = sense in ("स्वामिन्", "वैश्य")
                    self.assertIs(result.stop_reason, StopReason.SETTLED)
                    self.assertEqual(
                        render_varnas(result.state.visible_varnas()),
                        "अर्य" if applies else "ऋ",
                    )
                    self.assertEqual(
                        "3.1.103" in {s.sutra for s in result.steps}, applies
                    )
        self.assertEqual(run_audit("yat", roots).count("Matching"), 2)

    def test_consonant_final_roots_take_yat_by_the_specific_rule(self) -> None:
        from audit_registry import run_audit

        cases = {
            "01.1155": ("शप्य", "3.1.98"),
            "01.1130": ("लभ्य", "3.1.98"),
            "05.0017": ("शक्य", "3.1.99"),
            "01.0988": ("सह्य", "3.1.99"),
            "01.0054": ("गद्य", "3.1.100"),
            "04.0105": ("मद्य", "3.1.100"),
            "01.0640": ("चर्य", "3.1.100"),
            "01.1139": ("यम्य", "3.1.100"),
        }
        for row in run_audit("yat", (find_dhatus(i)[0] for i in cases)).rows:
            with self.subTest(index=row.entry.base_index):
                expected, rule = cases[row.entry.base_index]
                self.assertEqual((row.actual, row.status), (expected, "Matching"))
                self.assertIn(rule, row.rules)

    def test_yat_restrictions_for_prefixed_yam_and_other_roots(self) -> None:
        for index, excluded in (("05.0016", "3.1.98"), ("04.0084", "3.1.99")):
            result = derive(
                verbal_derivation_state(find_dhatus(index)[0]), krtya_rules("यत्")
            )
            self.assertNotIn(excluded, [s.sutra for s in result.steps])
        for index in ("01.0054", "01.0927", "01.0640", "01.1139"):
            with self.subTest(index=index):
                state = DerivationState.from_forms("प्र", find_dhatus(index)[0])
                state = replace(
                    state,
                    designations=(
                        *state.designations,
                        Designation(state.groups[0].ref, "उपसर्ग", "1.4.59"),
                    ),
                )
                result = derive(state, krtya_rules("यत्"))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertFalse(
                    any(
                        g.pratyaya and g.pratyaya.aupadeshika == "यत्"
                        for g in result.state.groups
                    )
                )

    def test_ayadi_audit_derives_yat_from_the_extended_roots(self) -> None:
        from audit_registry import run_audit

        cases = {
            "01.0461": ("गोपाय्य", "3.1.28"),
            "01.0462": ("धूपाय्य", "3.1.28"),
            "06.0159": ("विच्छाय्य", "3.1.28"),
            "01.0507": ("पणाय्य", "3.1.28"),
            "01.0508": ("पनाय्य", "3.1.28"),
            "01.1166": ("ऋतीय्य", "3.1.29"),
        }
        entries = [find_dhatus(index)[0] for index in cases]
        for row in run_audit("yat", entries).rows:
            with self.subTest(index=row.entry.base_index):
                expected, rule = cases[row.entry.base_index]
                self.assertEqual((row.actual, row.status), (expected, "Matching"))
                order = (rule, "3.1.32", "3.1.97", "6.4.48")
                self.assertEqual([s for s in row.rules if s in order], list(order))
        self.assertFalse(
            {"3.1.28", "3.1.29"}
            & {
                s.sutra
                for entry in entries
                for s in derive(
                    verbal_derivation_state(entry),
                    krtya_rules("यत्", include_ayadi=False),
                ).steps
            }
        )

    def test_vahya_requires_the_instrument_sense(self) -> None:
        from audit_registry import run_audit

        entry = find_dhatus("01.1159")[0]
        self.assertEqual(available_arthas(entry, "यत्"), {"कृत्याः": ("करणे",)})
        (row,) = run_audit("yat", [entry]).rows
        self.assertEqual((row.status, row.actual), ("Matching", "वह्य"))
        self.assertIn("3.1.102", row.rules)
        for sense in (None, "कर्मणि"):
            result = derive(
                verbal_derivation_state(entry), krtya_rules("यत्", sense=sense)
            )
            self.assertNotIn("3.1.102", [s.sutra for s in result.steps])

    def test_available_in_krtya_selection(self) -> None:
        entry = find_dhatus("05.0005")[0]
        self.assertIn("यत्", available_pratyayas(entry))
        self.assertIn("कृत्याः", available_arthas(entry, "यत्"))
