"""Regression checks for the two worked paths to अन्वय."""

from unittest import TestCase

from dhatupatha import find_dhatus
from tests.anvaya_example import derive


class AnvayaTest(TestCase):
    def test_worked_derivations(self) -> None:
        for sense, licensing_rule in (("भावार्थ", "3.3.56"), ("कर्त्रर्थ", "3.1.134")):
            with self.subTest(sense=sense):
                steps = derive("अनु", "इणँ", sense)
                rule_ids = [step.sutra for step in steps]
                self.assertIn(licensing_rule, rule_ids)
                self.assertLess(rule_ids.index("1.4.2"), rule_ids.index("7.3.84"))
                self.assertEqual((steps[-1].sutra, steps[-1].form), ("1.2.46", "अन्वय"))

    def test_catalogue_lookup_retains_distinct_roots(self) -> None:
        roots = find_dhatus("इ")
        self.assertGreater(len({root.base_index for root in roots}), 1)
        self.assertEqual(find_dhatus("01.0001")[0].aupadeshika, "भू")
