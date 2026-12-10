"""Foundational vowel classes and their use in substitution explanations."""

from unittest import TestCase

from pratyaya import Pratyaya
from resolver import derive
from step import DerivationState
from sutras import SUTRAS
from sutras.adhyaya_01.pada_01.sutra_001 import VriddhirAdaich
from sutras.adhyaya_01.pada_01.sutra_002 import Adengunah
from sutras.adhyaya_01.pada_01.sutra_003 import IkoGunavriddhi
from tests.test_guna import attached


class VowelDefinitionsTest(TestCase):
    def test_classes_include_only_the_specified_vowels(self) -> None:
        for sound in (
            "अ",
            "आ",
            "इ",
            "ई",
            "उ",
            "ऊ",
            "ऋ",
            "ए",
            "ऐ",
            "ओ",
            "औ",
            "र्",
            "अ३",
            "आ३",
        ):
            self.assertEqual(VriddhirAdaich.contains(sound), sound in {"आ", "ऐ", "औ"})
            self.assertEqual(Adengunah.contains(sound), sound in {"अ", "ए", "ओ"})
        self.assertEqual(derive(DerivationState.from_forms("आ", "ए")).steps, ())

    def test_implicit_ik_scope_does_not_include_explicit_other_vowels(self) -> None:
        self.assertEqual(IkoGunavriddhi.guna_of("ऊ"), ("ओ",))
        self.assertEqual(IkoGunavriddhi.vriddhi_of("ऋ"), ("आ", "र्"))
        for sound in ("अ", "आ", "ए", "ओ", "क्", "इ३"):
            self.assertIsNone(IkoGunavriddhi.guna_of(sound))
            self.assertIsNone(IkoGunavriddhi.vriddhi_of(sound))
        # Explicit अच् in 7.2.115 still permits ओ → औ.
        result = derive(attached("गो"))
        self.assertIn("7.2.115", [step.sutra for step in result.steps])

    def test_registered_definitions_are_used_in_trace_details(self) -> None:
        for key in ("1.1.1", "1.1.2", "1.1.3"):
            self.assertIn(key, SUTRAS)
            self.assertTrue(SUTRAS[key].source_url)
        result = derive(attached("नी", Pratyaya("तुमुन्", "3.3.10", taddhita=False)))
        guna = next(s for s in result.steps if s.sutra == "7.3.84")
        self.assertEqual(
            [d.sutra for d in guna.rule_explanations], ["1.1.2", "1.1.3", "1.1.70"]
        )
        result = derive(attached("पच्"))
        vriddhi = next(s for s in result.steps if s.sutra == "7.2.116")
        self.assertIn("1.1.1", [d.sutra for d in vriddhi.rule_explanations])

    def test_tapara_duration_and_definition_links(self) -> None:
        from sutras.adhyaya_01.pada_01.sutra_070 import TaparasTatkalasya

        self.assertIn("1.1.70", SUTRAS)
        for reference, candidate, expected in (
            ("अ", "अ", True),
            ("अ", "आ", False),
            ("अ", "अ३", False),
            ("ऐ", "ऐ", True),
            ("ऐ", "ऐ३", False),
            ("ए", "ए३", False),
            ("आ", "आ", True),
            ("क्", "क्", False),
        ):
            self.assertEqual(
                TaparasTatkalasya.same_duration(reference, candidate), expected
            )
        for sound in ("आ३", "ऐ३", "औ३", "अ३", "ए३", "ओ३"):
            self.assertFalse(VriddhirAdaich.contains(sound))
            self.assertFalse(Adengunah.contains(sound))
        result = derive(attached("नी"))
        step = next(s for s in result.steps if s.sutra == "7.2.115")
        self.assertIn("1.1.70", [d.sutra for d in step.rule_explanations])
        self.assertEqual(SUTRAS["1.1.70"].apply(DerivationState.from_forms("अत्")), ())
