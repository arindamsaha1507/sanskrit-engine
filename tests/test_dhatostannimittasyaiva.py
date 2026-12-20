"""Affix causation and nominal exceptions under 6.1.80."""

from dataclasses import replace
from unittest import TestCase

from derivation_options import krtya_rules, verbal_derivation_state
from dhatupatha import find_dhatus
from pratipadika import Pratipadika
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Designation, ElementRef
from sutras import SUTRAS
from sutras.adhyaya_06.pada_01.sutra_080 import Dhatostannimittasyaiva
from sutras.adhyaya_07.pada_03.sutra_084 import substitute_vowels


def root_with_affix(form, affix="यत्"):
    state = DerivationState.from_forms(form)
    state = replace(
        state, designations=(Designation(state.groups[0].ref, "धातु", "1.3.1"),)
    )
    state = state.attach_pratyaya(
        state.groups[0],
        Pratyaya(affix, "3.1.97", vibhakti=False, taddhita=False, dhatoh=True),
    )

    return replace(
        state,
        designations=(
            *state.designations,
            Designation(state.groups[1].ref, "प्रत्यय", "3.1.1"),
        ),
    )


class DhatostannimittasyaivaTest(TestCase):
    def test_registered_and_blocks_original_root_diphthongs(self):
        self.assertIsInstance(SUTRAS["6.1.80"], Dhatostannimittasyaiva)
        for form in ("ओ", "औ", "गो", "गौ"):
            with self.subTest(form=form):
                result = derive(
                    root_with_affix(form, "य"), (SUTRAS["6.1.79"], SUTRAS["6.1.80"])
                )
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(
                    render_varnas(result.state.visible_varnas()), form + "य"
                )
                self.assertNotIn("6.1.79", [s.sutra for s in result.steps])
                self.assertTrue(
                    any(
                        b.blocker.sutra == "6.1.80" and b.candidate.sutra == "6.1.79"
                        for round_ in result.rounds
                        for b in round_.blocks
                    )
                )

    def test_same_affix_guna_and_vriddhi_allow_vantadesha(self):
        for affix, expected, grade in (
            ("यत्", "लव्य", "7.3.84"),
            ("ण्यत्", "लाव्य", "7.2.115"),
        ):
            with self.subTest(affix=affix):
                result = derive(root_with_affix("लू", affix), krtya_rules("यत्"))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                change = next(s for s in result.steps if s.sutra == grade)
                vowel = next(v for v in change.after.varnas if v.ref in change.targets)
                self.assertEqual(vowel.grade_affix, change.after.attachments[0].affix)
                vant = next(s for s in result.steps if s.sutra == "6.1.80")
                self.assertIn("6.1.79", vant.supporting_sutras)
                self.assertNotIn("6.1.79", [s.sutra for s in result.steps])
                self.assertEqual(vant.before, change.after)

    def test_nominal_bases_are_unrestricted(self):
        for form, expected in (("गो", "गव्य"), ("नौ", "नाव्य")):
            with self.subTest(form=form):
                state = DerivationState.from_forms(Pratipadika(form))
                state = state.attach_pratyaya(
                    state.groups[0], Pratyaya("य", "4.4.1", taddhita=True)
                )
                state = replace(
                    state,
                    designations=(
                        *state.designations,
                        Designation(state.groups[1].ref, "प्रत्यय", "3.1.1"),
                    ),
                )
                result = derive(state, (SUTRAS["6.1.79"], SUTRAS["6.1.80"]))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)

    def test_other_affix_cannot_supply_causation(self):
        state = root_with_affix("लो", "य")
        vowel = state.visible_varnas(state.groups[0])[-1]
        for cause in (None, ElementRef(999)):
            candidate = replace(
                state,
                varnas=tuple(
                    replace(v, grade_affix=cause) if v.ref == vowel.ref else v
                    for v in state.varnas
                ),
            )
            self.assertTrue(SUTRAS["6.1.80"].apply(candidate))

    def test_new_substitution_clears_grade_provenance(self):
        state = root_with_affix("लू")
        state = replace(
            state,
            designations=(
                *state.designations,
                Designation(state.groups[1].ref, "आर्धधातुक", "3.4.114"),
            ),
        )
        graded = SUTRAS["7.3.84"].apply(state)[0].after
        vowel = graded.visible_varnas(graded.groups[0])[-1]
        self.assertIsNotNone(vowel.grade_affix)
        changed = substitute_vowels(graded, (vowel.ref,), {"ओ": ("औ",)})
        self.assertIsNone(changed.visible_varnas(changed.groups[0])[-1].grade_affix)
        self.assertTrue(SUTRAS["6.1.80"].apply(changed))

    def test_block_is_local_to_one_junction(self):
        state = root_with_affix("ओ", "य")
        # A second nominal junction shares the state but not the restriction.
        other = DerivationState.from_forms(
            Pratipadika("नौ"), Pratyaya("य", "4.4.1", taddhita=True)
        )
        offset = 100

        def ref(r):
            return ElementRef(r.id + offset)

        state = replace(
            state,
            varnas=(*state.varnas, *(replace(v, ref=ref(v.ref)) for v in other.varnas)),
            groups=(
                *state.groups,
                *(
                    replace(g, ref=ref(g.ref), members=tuple(map(ref, g.members)))
                    for g in other.groups
                ),
            ),
            designations=(
                *state.designations,
                Designation(state.groups[1].ref, "प्रत्यय", "3.1.1"),
                *(replace(f, bearer=ref(f.bearer)) for f in other.designations),
            ),
        )
        result = derive(state, (SUTRAS["6.1.79"], SUTRAS["6.1.80"]))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "ओयनाव्य")

    def test_bhavya_uses_6180_after_guna(self):
        result = derive(
            verbal_derivation_state(find_dhatus("01.0001")[0]), krtya_rules("यत्")
        )
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "भव्य")
        steps = [s.sutra for s in result.steps]
        self.assertNotIn("6.1.79", steps)
        self.assertLess(steps.index("7.3.84"), steps.index("6.1.80"))
