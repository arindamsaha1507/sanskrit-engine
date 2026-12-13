"""जक्षित्यादि designation and final आ elision."""

from unittest import TestCase

from audit_registry import run_audit
from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Designation


class AbhyastaTest(TestCase):
    def test_jakshityadi_designation_includes_jaksh_and_the_next_six(self):
        entries = [find_dhatus(f"02.{index:04d}")[0] for index in range(66, 73)]
        entries.append(find_dhatus("02.0012")[0])  # शासुँ इच्छायाम्
        result = derive(DerivationState.from_forms(*entries))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(
            {f.bearer for f in result.state.designations if f.name == "अभ्यस्त"},
            {group.ref for group in result.state.groups[:7]},
        )

    def test_aa_lopa_requires_a_qualifying_sarvadhatuka_affix(self):
        initial = DerivationState.from_forms(find_dhatus("02.0068")[0])
        for affix, suffix_rule, expected_base in (
            (Pratyaya("आताम्", "3.4.78", taddhita=False), "6.4.112", "दरिद्र्"),
            (Pratyaya("तिप्", "3.4.78", taddhita=False), None, "दरिद्रा"),
            (Pratyaya("क्त", "3.2.102", taddhita=False), None, "दरिद्रा"),
        ):
            with self.subTest(affix=affix.aupadeshika):
                result = derive(initial.attach_pratyaya(initial.groups[0], affix))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                base = result.state.groups[0]
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(base)), expected_base
                )
                self.assertEqual(
                    "6.4.112" in [s.sutra for s in result.steps],
                    suffix_rule is not None,
                )

    def test_shna_lopa_marks_the_vikarana_vowel(self):
        state = DerivationState.from_forms("लू")
        state = state.attach_pratyaya(
            state.groups[0], Pratyaya("आताम्", "3.4.78", taddhita=False)
        )
        state = state.attach_pratyaya(
            state.groups[0], Pratyaya("श्ना", "3.1.83", taddhita=False)
        )
        result = derive(state)
        shna = result.state.groups[1]
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas(shna)), "न्")
        self.assertIn(
            Designation(shna.members[-1], "लोप", "6.4.112"), result.state.designations
        )

    def test_daridra_tumun_uses_the_ardhadhatuka_varttika(self):
        (row,) = run_audit("tumun", find_dhatus("02.0068")).rows
        self.assertEqual((row.actual, row.status), ("दरिद्रितुम्", "Matching"))
        self.assertNotIn("6.4.112", row.rules)
        lopa = row.rules.index("varttika.daridra-aa-lopa")
        self.assertLess(row.rules.index("6.1.6"), lopa)
        self.assertLess(lopa, row.rules.index("3.3.10"))
