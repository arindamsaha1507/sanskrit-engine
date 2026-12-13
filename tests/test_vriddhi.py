"""Vṛddhi rules and their precedence over guṇa."""

from unittest import TestCase

from audit_registry import run_audit
from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState
from sutras import SUTRAS
from sutras.adhyaya_01.pada_01.sutra_046 import AdyantauTakitau
from tests.test_guna import attached


class VriddhiTest(TestCase):
    def test_didhi_vevi_it_blocks_guna_without_suppressing_it_insertion(self):
        for index in ("02.0071", "02.0072"):
            with self.subTest(index=index):
                entry = find_dhatus(index)[0]
                result = derive(DerivationState.from_forms(entry), tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                rules = {s.sutra for s in result.steps}
                self.assertIn("7.2.35", rules)
                self.assertNotIn("7.3.84", rules)
                self.assertTrue(
                    any(
                        (block.blocker.sutra, block.candidate.sutra)
                        == ("1.1.6", "7.3.84")
                        for round_ in result.rounds
                        for block in round_.blocks
                    )
                )

    def test_didhi_vevi_it_blocks_vriddhi_on_didhi_only(self):
        initial = DerivationState.from_forms(find_dhatus("02.0071")[0], "नी")
        didhi, ni = initial.groups
        affix = Pratyaya("ण्यत्", "3.1.124", taddhita=False)
        result = derive(
            initial.attach_pratyaya(didhi, affix).attach_pratyaya(ni, affix)
        )
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertTrue(
            any(
                (block.blocker.sutra, block.candidate.sutra) == ("1.1.6", "7.2.115")
                for round_ in result.rounds
                for block in round_.blocks
            )
        )
        (vriddhi,) = [step for step in result.steps if step.sutra == "7.2.115"]
        self.assertEqual(vriddhi.targets, (ni.members[-1],))

    def test_recorded_it_augment_keeps_its_grade(self):
        initial = DerivationState.from_forms("त्")
        base = initial.groups[0]
        initial = AdyantauTakitau.place_tit(
            initial, initial.visible_varnas(base)[0], "इ", "इट्", "7.2.35"
        )
        state = initial.attach_pratyaya(
            initial.groups[0], Pratyaya("अ", "3.3.1", taddhita=False)
        )
        result = derive(state)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "इत")
        self.assertTrue(
            any(
                (block.blocker.sutra, block.candidate.sutra) == ("1.1.6", "7.3.86")
                for round_ in result.rounds
                for block in round_.blocks
            )
        )

    def test_mrij_vriddhi_in_tumun_and_nijanta_tumun(self) -> None:
        for index, expected in (("02.0061", "मार्जितुम्"), ("10.0386", "मार्जयितुम्")):
            with self.subTest(index=index):
                entry = find_dhatus(index)[0]
                (row,) = run_audit("tumun", [entry]).rows
                self.assertEqual((row.actual, row.status), (expected, "Matching"))
                self.assertNotIn("7.3.86", row.rules)
                result = derive(DerivationState.from_forms(entry), tumun_rules())
                self.assertTrue(
                    any(
                        (block.blocker.sutra, block.candidate.sutra)
                        == ("7.2.114", "7.3.86")
                        for round_ in result.rounds
                        for block in round_.blocks
                    )
                )

    def test_mrij_vriddhi_without_it_and_its_prohibition_before_kta(self) -> None:
        entry = find_dhatus("02.0061")[0]
        initial = DerivationState.from_forms(entry)
        no_it = tuple(rule for rule in tumun_rules() if rule.sutra_id != "7.2.35")
        result = derive(initial, no_it)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "मार्ष्टुम्")
        self.assertEqual(
            [s.sutra for s in result.steps][-3:], ["7.2.114", "8.2.36", "8.4.41"]
        )

        kta = initial.attach_pratyaya(
            initial.groups[0], Pratyaya("क्त", "3.2.102", taddhita=False)
        )
        result = derive(kta, no_it)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "मृष्ट")
        self.assertTrue(
            any(
                (b.blocker.sutra, b.candidate.sutra) == ("1.1.5", "7.2.114")
                for round_ in result.rounds
                for b in round_.blocks
            )
        )

    def test_final_vowels_take_vriddhi_instead_of_guna(self) -> None:
        for base, expected in (
            ("नी", "नाय्"),
            ("भू", "भाव्"),
            ("कृ", "कार्"),
            ("कॄ", "कार्"),
            ("कॢ", "काल्"),
            ("गो", "गाव्"),
        ):
            with self.subTest(base=base):
                result = derive(attached(base))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                rules = [s.sutra for s in result.steps]
                self.assertIn("7.2.115", rules)
                self.assertNotIn("7.3.84", rules)
                root = result.state.groups[0]
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(root)), expected
                )
                parent = next(g for g in result.state.groups if g.components)
                self.assertEqual(
                    set(parent.members),
                    {
                        r
                        for g in result.state.groups
                        if g.ref in parent.components
                        for r in g.members
                    },
                )
                self.assertEqual(derive(result.state).steps, ())

    def test_both_rules_propose_but_apavada_blocks_guna(self) -> None:
        state = attached("नी")
        preparation = [
            r
            for key, r in SUTRAS.items()
            if key not in {"7.2.115", "7.2.116", "7.3.84", "7.3.86"}
        ]
        state = derive(state, preparation).state
        self.assertTrue(SUTRAS["7.3.84"].apply(state))
        self.assertTrue(SUTRAS["7.2.115"].apply(state))
        for rules in (
            (SUTRAS["7.3.84"], SUTRAS["7.2.115"]),
            (SUTRAS["7.2.115"], SUTRAS["7.3.84"]),
        ):
            result = derive(state, rules)
            self.assertIs(result.stop_reason, StopReason.SETTLED)
            self.assertEqual([s.sutra for s in result.steps], ["7.2.115"])
            self.assertTrue(
                any(
                    d.blocker.sutra == "7.2.115" and d.candidate.sutra == "7.3.84"
                    for round_ in result.rounds
                    for d in round_.blocks
                )
            )

    def test_a_upadha_only_and_ik_upadha_still_gets_guna(self) -> None:
        for base, expected, rule in (
            ("पच्", "पाच्", "7.2.116"),
            ("पठ्", "पाठ्", "7.2.116"),
            ("चुर्", "चोर्", "7.3.86"),
            ("भिद्", "भेद्", "7.3.86"),
        ):
            with self.subTest(base=base):
                result = derive(attached(base))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertIn(rule, [s.sutra for s in result.steps])
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(result.state.groups[0])),
                    expected,
                )
        result = derive(attached("तक्ष्"))
        self.assertNotIn("7.2.116", [s.sutra for s in result.steps])

    def test_nyit_affix_and_non_dhatu_affix_scope(self) -> None:
        for affix in (
            Pratyaya("घञ्", "3.3.18", taddhita=False),
            Pratyaya("अञ्", "4.1.1", taddhita=True),
        ):
            result = derive(attached("नी", affix))
            self.assertIs(result.stop_reason, StopReason.SETTLED)
            self.assertIn("7.2.115", [s.sutra for s in result.steps])
            self.assertEqual(
                render_varnas(result.state.visible_varnas(result.state.groups[0])),
                "नाय्",
            )
        result = derive(attached("पच्", Pratyaya("तुमुन्", "3.3.10", taddhita=False)))
        self.assertNotIn("7.2.116", [s.sutra for s in result.steps])

    def test_blocking_does_not_lose_guna_on_another_base(self) -> None:
        state = DerivationState.from_forms("नी", "भू")
        first, second = state.groups
        state = state.attach_pratyaya(
            first, Pratyaya("णिच्", "3.1.25", taddhita=False, dhatoh=True)
        )
        state = state.attach_pratyaya(second, Pratyaya("तुमुन्", "3.3.10", taddhita=False))
        result = derive(state)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        for ref, expected in ((first.ref, "नाय्"), (second.ref, "भव्")):
            group = next(g for g in result.state.groups if g.ref == ref)
            self.assertEqual(
                render_varnas(result.state.visible_varnas(group)), expected
            )
