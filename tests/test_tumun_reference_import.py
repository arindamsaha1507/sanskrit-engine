"""Import and review the same कृदन्त records used by Ashtadhyayi.com."""

import json
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts.import_tumun_reference import extract, import_reference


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

    def test_new_pratyaya_requires_reviews_before_writing(self):
        source = {
            "01.0114": {"क्त्वा": "स्वक्कित्वा"},
            "02.0007": {"क्त्वा": "चष्ट्वा"},
            "06.0174": {"क्त्वा": "फोलित्वा"},
        }
        with (
            TemporaryDirectory() as directory,
            patch("scripts.import_tumun_reference.DATA_DIR", Path(directory)),
            patch(
                "scripts.import_tumun_reference.urlopen",
                return_value=StringIO(json.dumps(source)),
            ),
        ):
            with self.assertRaises(ValueError) as error:
                import_reference("ktva", "क्त्वा")
            for index in source:
                self.assertIn(index, str(error.exception))
                self.assertIn(source[index]["क्त्वा"], str(error.exception))
            self.assertFalse((Path(directory) / "ktva-reference.json").exists())

    def test_import_uses_reviewed_forms_and_preserves_provenance(self):
        source = {"06.0174": {"क्त्वा": "फोलित्वा"}}
        overrides = {
            "06.0174": {
                "upstream_forms": ["फोलित्वा"],
                "forms": ["फुलित्वा"],
                "note": "Test override for कुटादि.",
                "source_url": "https://example.org/",
            },
        }
        with (
            TemporaryDirectory() as directory,
            patch("scripts.import_tumun_reference.DATA_DIR", Path(directory)),
            patch("scripts.import_tumun_reference.urlopen") as fetch,
        ):
            data_dir = Path(directory)
            (data_dir / "ktva-reference-overrides.json").write_text(
                json.dumps(overrides), encoding="utf-8"
            )
            fetch.return_value = StringIO(json.dumps(source))
            import_reference("ktva", "क्त्वा")
            snapshot = data_dir / "ktva-reference.json"
            saved = snapshot.read_text(encoding="utf-8")
            self.assertEqual(json.loads(saved)["forms"], {"06.0174": ["फुलित्वा"]})
            self.assertEqual(json.loads(saved)["overrides"], overrides)

            source["06.0174"]["क्त्वा"] = "फुलित्वा"
            fetch.return_value = StringIO(json.dumps(source))
            with self.assertRaisesRegex(ValueError, "06.0174 changed"):
                import_reference("ktva", "क्त्वा")
            self.assertEqual(snapshot.read_text(encoding="utf-8"), saved)
