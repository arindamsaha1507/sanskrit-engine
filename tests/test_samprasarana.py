"""Root and affix scope of 6.1.16 and the व्यच् vārttika."""

from unittest import TestCase

from audit_registry import run_audit
from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import DerivationResult, derive
from step import DerivationState

VARTTIKA = "varttika.vyaceh-kutaditvam"


def derive_with_affix(index: str, form: str, source: str) -> DerivationResult:
    state = DerivationState.from_forms(find_dhatus(index)[0])
    affix = Pratyaya(form, source, taddhita=False)
    return derive(state.attach_pratyaya(state.groups[0], affix))


class SamprasaranaTest(TestCase):
    def test_vyach_tumun_uses_varttika_ngidvat_and_samprasarana_in_order(self) -> None:
        (row,) = run_audit("tumun", find_dhatus("06.0013")).rows
        self.assertEqual(row.status, "Matching")
        self.assertEqual(row.actual, "विचितुम्")
        self.assertLess(row.rules.index(VARTTIKA), row.rules.index("1.2.1"))
        self.assertLess(row.rules.index("1.2.1"), row.rules.index("6.1.16"))
        self.assertEqual(row.rules.count("6.1.16"), 1)

    def test_varttika_excludes_as_and_non_krt_affixes(self) -> None:
        for form, source in (("असुन्", "3.3.1"), ("तिप्", "3.4.78")):
            with self.subTest(form=form):
                result = derive_with_affix("06.0013", form, source)
                self.assertNotIn(VARTTIKA, [step.sutra for step in result.steps])

    def test_grahi_roots_undergo_samprasarana_before_kit(self) -> None:
        for index, stem in (
            ("09.0071", "गृह्"),
            ("04.0078", "विध्"),
            ("02.0075", "उश्"),
            ("06.0149", "पृछ्"),
        ):
            with self.subTest(index=index):
                result = derive_with_affix(index, "क्त", "3.2.102")
                (step,) = [step for step in result.steps if step.sutra == "6.1.16"]
                self.assertEqual(
                    render_varnas(step.after.visible_varnas(step.after.groups[0])), stem
                )
                self.assertNotIn(VARTTIKA, [step.sutra for step in result.steps])

    def test_ve_is_eligible_only_in_its_vayi_substitute_form(self) -> None:
        result = derive_with_affix("01.1161", "क्त", "3.2.102")
        self.assertNotIn("6.1.16", [step.sutra for step in result.steps])
