"""खरि च: चर्त्व, environment boundaries, and tripādī integration."""

from unittest import TestCase

from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState
from sutras import SUTRAS
from tests.test_tripadi_consonants import pada


class KhariChaTest(TestCase):
    def test_stop_classes_and_khar_triggers(self):
        for row, expected in (
            ("ख् ग् घ्", "क्"),
            ("छ् ज् झ्", "च्"),
            ("ठ् ड् ढ्", "ट्"),
            ("थ् द् ध्", "त्"),
            ("फ् ब् भ्", "प्"),
        ):
            for old in row.split():
                for following in (
                    "क",
                    "ख",
                    "च",
                    "छ",
                    "ट",
                    "ठ",
                    "त",
                    "थ",
                    "प",
                    "फ",
                    "श",
                    "ष",
                    "स",
                ):
                    with self.subTest(old=old, following=following):
                        state = DerivationState.from_forms(old, following)
                        step = SUTRAS["8.4.55"].apply(state)[0]
                        self.assertEqual(step.after.varnas[0].sound, expected)
                        self.assertEqual(step.after.varnas[1:], state.varnas[1:])
                        self.assertFalse(SUTRAS["8.4.55"].apply(step.after))

    def test_vowels_voiced_sounds_nasals_and_pause_do_not_trigger(self):
        for following in (
            "अ",
            "आ",
            "इ",
            "ग",
            "घ",
            "ज",
            "झ",
            "ड",
            "ढ",
            "द",
            "ध",
            "ब",
            "भ",
            "न",
            "म",
            "य",
            "व",
            "ह",
        ):
            self.assertFalse(
                SUTRAS["8.4.55"].apply(DerivationState.from_forms("द्", following))
            )
        self.assertFalse(SUTRAS["8.4.55"].apply(pada("तद्")))

    def test_char_sibilants_and_non_jhal_are_unchanged(self):
        for sound in ("क्", "च्", "ट्", "त्", "प्", "श्", "ष्", "स्", "न्", "म्", "र्", "य्", "अ"):
            self.assertFalse(
                SUTRAS["8.4.55"].apply(DerivationState.from_forms(sound, "क"))
            )

    def test_padanta_jashtva_does_not_cycle_after_chartva(self):
        result = derive(pada("वाक्", "तु"))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "वाक्तु")
        self.assertEqual([s.sutra for s in result.steps], ["8.2.39", "8.4.55"])
        self.assertFalse(derive(result.state).steps)

    def test_tumun_forms_and_kutva_before_chartva(self):
        for index, expected in (
            ("07.0002", "भेत्तुम्"),
            ("01.1153", "भक्तुम्"),
            ("01.1141", "त्यक्तुम्"),
            ("06.0153", "भोक्तुम्"),
        ):
            with self.subTest(index=index):
                result = derive(
                    DerivationState.from_forms(find_dhatus(index)[0]),
                    reversed(tumun_rules()),
                )
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                applied = [s.sutra for s in result.steps]
                self.assertIn("8.4.55", applied)
                if index != "07.0002":
                    self.assertLess(applied.index("8.2.30"), applied.index("8.4.55"))
                self.assertFalse(derive(result.state, tumun_rules()).steps)
