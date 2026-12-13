"""Decode the same कृदन्त records used by the Ashtadhyayi.com page."""

from unittest import TestCase

from scripts.import_tumun_reference import extract


class TumunReferenceImportTest(TestCase):
    def test_indeclinables_alternatives_and_missing_entries(self):
        self.assertEqual(
            extract(
                {
                    "01.0023": {"तुमुन्": "गूर्दितुम्,,,"},
                    "01.0050": {"तुमुन्": "सेद्धुम्,,,;सेधितुम्,,,;सेद्धुम्,,,"},
                    "variants": {"तुमुन्": "कर्तुम्/करितुम्,unused,unused,unused"},
                    "missing": {},
                    "empty": {"तुमुन्": ""},
                }
            ),
            {
                "01.0023": ["गूर्दितुम्"],
                "01.0050": ["सेद्धुम्", "सेधितुम्"],
                "variants": ["कर्तुम्", "करितुम्"],
            },
        )
