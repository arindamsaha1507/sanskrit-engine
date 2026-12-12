"""8.2.30–31, 39–40: term/pada boundaries, धा exception and असिद्धत्व."""

from dataclasses import replace
from unittest import TestCase

from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Designation
from sutras import SUTRAS


def pada(*forms):
    state = DerivationState.from_forms(*forms)
    return replace(
        state, designations=(Designation(state.groups[0].ref, "पद", "test"),)
    )


class TripadiConsonantsTest(TestCase):
    def test_guh_tumun_with_and_without_it(self):
        initial = DerivationState.from_forms(find_dhatus("01.1043")[0])
        result = derive(initial, tumun_rules())
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "गूहितुम्")
        self.assertEqual([s.sutra for s in result.steps][-2:], ["7.2.35", "6.4.89"])
        self.assertTrue(
            any(
                block.blocker.sutra == "6.4.89" and block.candidate.sutra == "7.3.86"
                for round_ in result.rounds
                for block in round_.blocks
            )
        )

        # Exercise the reference's इट्-less variant with 7.2.35 disabled.
        result = derive(
            initial, [rule for rule in tumun_rules() if rule.sutra_id != "7.2.35"]
        )
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "गोढुम्")
        self.assertEqual(
            [s.sutra for s in result.steps][-5:],
            ["7.3.86", "8.2.31", "8.2.40", "8.4.41", "8.3.13"],
        )
        lopa = result.steps[-1]
        self.assertIn(
            Designation(lopa.targets[0], "लोप", "8.3.13"), result.state.designations
        )

    def test_guh_lengthening_requires_a_guna_licensing_affix(self):
        root = DerivationState.from_forms(find_dhatus("01.1043")[0])
        result = derive(
            root.attach_pratyaya(root.groups[0], Pratyaya("अङ्", "3.1.55", dhatoh=True))
        )
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "गुह")
        self.assertNotIn("6.4.89", [step.sutra for step in result.steps])

    def test_dha_lopa_sees_adjacent_dha_and_respects_prior_jastva(self):
        result = derive(DerivationState.from_forms("ढ्", "ढ"))
        self.assertEqual(render_varnas(result.state.visible_varnas()), "ढ")
        self.assertEqual([step.sutra for step in result.steps], ["8.3.13"])
        result = derive(pada("ढ्", "ढ"))
        self.assertEqual(render_varnas(result.state.visible_varnas()), "ड्ढ")
        self.assertEqual([step.sutra for step in result.steps], ["8.2.39"])

    def test_krip_latva_applies_to_vocalic_r_without_guna(self):
        result = derive(DerivationState.from_forms(find_dhatus("01.0866")[0]))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        step = result.steps[-1]
        self.assertEqual(step.sutra, "8.2.18")
        self.assertEqual(render_varnas(step.before.visible_varnas()), "कृप्")
        self.assertEqual(render_varnas(step.after.visible_varnas()), "कॢप्")
        self.assertFalse(derive(result.state).steps)

    def test_krip_latva_follows_guna_for_the_two_named_roots(self):
        for index, expected in (("01.0866", "कल्पितुम्"), ("10.0278", "कल्पयितुम्")):
            with self.subTest(index=index):
                root = find_dhatus(index)[0]
                result = derive(DerivationState.from_forms(root), tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                rules = [step.sutra for step in result.steps]
                self.assertLess(rules.index("7.3.86"), rules.index("8.2.18"))

    def test_krip_latva_marks_the_ashtadhyayi_exception(self):
        root = find_dhatus("01.0875")[0]
        result = derive(DerivationState.from_forms(root), tumun_rules())
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "कल्पितुम्")
        step = next(step for step in result.steps if step.sutra == "8.2.18")
        self.assertIn("Exception for 01.0875", step.reason)
        self.assertIn("Ashtadhyayi.com", step.reason)

        krap = find_dhatus("01.0876")[0]
        result = derive(DerivationState.from_forms(krap), tumun_rules())
        self.assertEqual(render_varnas(result.state.visible_varnas()), "क्रपितुम्")
        self.assertNotIn("8.2.18", [step.sutra for step in result.steps])

    def test_vrashchadi_substitution_before_tumun(self):
        for index, expected in (
            ("01.1157", "यष्टुम्"),
            ("01.0992", "क्रोष्टुम्"),
            ("06.0149", "प्रष्टुम्"),
        ):
            with self.subTest(index=index):
                root = find_dhatus(index)[0]
                result = derive(DerivationState.from_forms(root), tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                rules = [s.sutra for s in result.steps]
                self.assertLess(rules.index("8.2.36"), rules.index("8.4.41"))
                self.assertNotIn("8.2.30", rules)
                self.assertFalse(derive(result.state, tumun_rules()).steps)
                if index == "01.1157":
                    self.assertTrue(
                        any(
                            b.blocker.sutra == "8.2.36"
                            and b.candidate.sutra == "8.2.30"
                            for round_ in result.rounds
                            for b in round_.blocks
                        )
                    )

    def test_vrashchadi_padanta_and_kutva_on_separate_targets(self):
        result = derive(pada("दिश्", "अपच्", "त"))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(
            [s.sutra for s in result.steps], ["8.2.30", "8.2.36", "8.2.39"]
        )
        self.assertEqual(render_varnas(result.state.visible_varnas()), "दिडपक्त")
        self.assertFalse(SUTRAS["8.2.36"].apply(DerivationState.from_forms("दिश्", "इ")))

    def test_tumun_applies_shcutva_and_shtutva(self):
        for index, expected, sutra, operation in (
            ("01.0229", "सज्जितुम्", "8.4.40", "श्चुत्व"),
            ("02.0003", "द्वेष्टुम्", "8.4.41", "ष्टुत्व"),
        ):
            with self.subTest(index=index):
                root = find_dhatus(index)[0]
                result = derive(DerivationState.from_forms(root), tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                self.assertTrue(
                    any(
                        step.sutra == sutra and operation in step.reason
                        for step in result.steps
                    )
                )

    def test_later_parasavarna_cannot_feed_shcutva(self):
        result = derive(DerivationState.from_forms("त्ंच"))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "त्ञ्च")
        self.assertEqual([step.sutra for step in result.steps], ["8.4.58"])

    def test_ku_substitution_at_boundary_and_all_five_members(self):
        for old, new in (("च्", "क्"), ("छ्", "ख्"), ("ज्", "ग्"), ("झ्", "घ्"), ("ञ्", "ङ्")):
            with self.subTest(old=old):
                step = SUTRAS["8.2.30"].apply(DerivationState.from_forms(old, "त"))[0]
                self.assertEqual(step.after.varnas[0].sound, new)
        for form in ("उज्झ्", "पिच्च्", "क्रुञ्च्"):
            self.assertFalse(SUTRAS["8.2.30"].apply(DerivationState.from_forms(form)))
        self.assertFalse(SUTRAS["8.2.30"].apply(DerivationState.from_forms("पच्", "इ")))
        self.assertTrue(SUTRAS["8.2.30"].apply(pada("वाच्", "इ")))

    def test_ho_dhah_before_jhal_and_at_pada_end(self):
        self.assertFalse(SUTRAS["8.2.31"].apply(DerivationState.from_forms("लिह्")))
        for state in (pada("लिह्"), DerivationState.from_forms("लिह्", "त")):
            step = SUTRAS["8.2.31"].apply(state)[0]
            self.assertEqual(
                step.after.visible_varnas(step.after.groups[0])[-1].sound, "ढ्"
            )
        self.assertFalse(SUTRAS["8.2.31"].apply(DerivationState.from_forms("लिह्", "इ")))

    def test_padanta_jashtva_uses_real_pada_boundary(self):
        for sound, expected in (
            ("क्", "ग्"),
            ("ख्", "ग्"),
            ("घ्", "ग्"),
            ("थ्", "द्"),
            ("भ्", "ब्"),
            ("ष्", "ड्"),
        ):
            with self.subTest(sound=sound):
                self.assertFalse(
                    SUTRAS["8.2.39"].apply(DerivationState.from_forms(sound))
                )
                step = SUTRAS["8.2.39"].apply(pada(sound))[0]
                self.assertEqual(step.after.varnas[0].sound, expected)
        self.assertFalse(SUTRAS["8.2.39"].apply(pada("अन्")))
        for form, expected, first in (
            ("वाच्", "वाग्", "8.2.30"),
            ("लिह्", "लिड्", "8.2.31"),
        ):
            result = derive(pada(form))
            self.assertIs(result.stop_reason, StopReason.SETTLED)
            self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
            self.assertEqual([s.sutra for s in result.steps], [first, "8.2.39"])

    def test_dhatva_aspirates_only_and_dha_exception(self):
        for left in ("झ्", "भ्", "घ्", "ढ्", "ध्"):
            for right in ("त", "थ"):
                state = DerivationState.from_forms(left, right)
                step = SUTRAS["8.2.40"].apply(state)[0]
                self.assertEqual(step.after.varnas[1].sound, "ध्")
        for left in ("ज्", "ब्", "ग्", "ड्", "द्", "ह्"):
            self.assertFalse(
                SUTRAS["8.2.40"].apply(DerivationState.from_forms(left, "त"))
            )
        # A later form of धा keeps its lexical identity through substitutions.
        state = DerivationState.from_forms(find_dhatus("03.0011")[0], "थ")
        root = state.groups[0]
        last = root.members[-1]
        state = replace(
            state,
            varnas=tuple(
                replace(v, sound="ध्" if v.ref == last else v.sound, lupta=v.ref != last)
                if v.ref in root.members
                else v
                for v in state.varnas
            ),
        )
        self.assertFalse(SUTRAS["8.2.40"].apply(state))

    def test_later_palatal_is_invisible_to_ku_rule(self):
        initial = DerivationState.from_forms("त्", "च")
        later = SUTRAS["8.4.40"].apply(initial)[0].after
        self.assertEqual(later.varnas[0].sound, "च्")
        self.assertFalse(SUTRAS["8.2.30"].apply(later))

    def test_tumun_examples_and_blocked_it_do_not_stall_tripadi(self):
        for index, expected, rules in (
            ("01.1151", "पक्तुम्", ("8.2.30",)),
            ("01.1130", "लब्धुम्", ("8.2.40", "8.4.53")),
            ("04.0068", "बोद्धुम्", ("8.2.40", "8.4.53")),
        ):
            with self.subTest(index=index):
                result = derive(
                    DerivationState.from_forms(find_dhatus(index)[0]),
                    reversed(tumun_rules()),
                )
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                applied = [s.sutra for s in result.steps]
                self.assertEqual([r for r in applied if r in rules], list(rules))
                self.assertEqual(derive(result.state, tumun_rules()).steps, ())
