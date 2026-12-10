"""Integrity checks for the bundled Aṣṭādhyāyī snapshot."""

from collections import Counter
from unittest import TestCase

from sutra_catalogue import filter_sutras, load_sutras
from sutras import SUTRAS


class SutraCatalogueTestCase(TestCase):
    def test_source_coverage_and_order(self) -> None:
        entries = load_sutras()
        keys = [(e.chapter, e.quarter, e.number) for e in entries]
        self.assertEqual(len(keys), 3983)
        self.assertEqual(keys, sorted(set(keys)))
        self.assertEqual(
            Counter(e.chapter for e in entries),
            {1: 351, 2: 268, 3: 631, 4: 635, 5: 555, 6: 736, 7: 438, 8: 369},
        )
        self.assertEqual(len({(e.chapter, e.quarter) for e in entries}), 32)
        self.assertTrue(all(e.text.strip() for e in entries))
        self.assertTrue(SUTRAS.keys() <= {e.sutra_id for e in entries})

    def test_combined_filters_and_devanagari_reference(self) -> None:
        entries = load_sutras()
        matches = filter_sutras(entries, " १.३.२ ", 1, 3)
        self.assertEqual([e.sutra_id for e in matches], ["1.3.2"])
        self.assertEqual(filter_sutras(entries, "1.3.2", 8, 3), ())
        self.assertEqual(filter_sutras(entries, "उपदेशेऽजनुनासिक"), matches)
