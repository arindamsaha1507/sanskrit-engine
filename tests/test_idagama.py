"""इट् insertion, its original-upadeśa prohibition, and affix scope."""

from dataclasses import replace
from unittest import TestCase

from derivation_options import tumun_rules
from dhatupatha import find_dhatus
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState, Designation
from sutras import SUTRAS
from sutras.adhyaya_07.pada_02.sutra_010 import ekach_anudatta


class IdagamaTest(TestCase):
    def test_grah_lengthens_existing_it_outside_lit(self):
        initial = DerivationState.from_forms(find_dhatus("09.0071")[0])
        result = derive(initial, tumun_rules())
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertEqual(render_varnas(result.state.visible_varnas()), "ग्रहीतुम्")
        (lengthening,) = [step for step in result.steps if step.sutra == "7.2.37"]
        (augment,) = lengthening.targets
        ordinary_it = Designation(augment, "इट्", "7.2.35")
        self.assertIn(ordinary_it, lengthening.before.designations)
        self.assertIn(ordinary_it, lengthening.after.designations)
        self.assertEqual(SUTRAS["7.2.37"].apply(result.state), ())

        affix = lengthening.before.attachments[-1].affix
        lit = replace(
            lengthening.before,
            designations=lengthening.before.designations
            + (Designation(affix, "लिट्", "3.2.115"),),
        )
        self.assertEqual(SUTRAS["7.2.37"].apply(lit), ())
        cinvad = replace(
            lengthening.before,
            designations=tuple(
                replace(fact, sutra="6.4.62") if fact == ordinary_it else fact
                for fact in lengthening.before.designations
            ),
        )
        self.assertEqual(SUTRAS["7.2.37"].apply(cinvad), ())

    def test_set_roots_get_one_augment_inside_the_affix(self):
        for root, expected in (("पठ्", "पठितुम्"), ("लिख्", "लेखितुम्"), ("तॄ", "तरितुम्")):
            with self.subTest(root=root):
                result = derive(
                    DerivationState.from_forms(find_dhatus(root)[0]), tumun_rules()
                )
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), expected)
                self.assertEqual([s.sutra for s in result.steps].count("7.2.35"), 1)
                affix = next(g for g in result.state.groups if g.original_form == "तुमुन्")
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(affix)), "इतुम्"
                )
                self.assertEqual(result.state.visible_varnas(affix)[0].sound, "इ")
                self.assertIn(
                    "इट्",
                    [
                        f.name
                        for f in result.state.designations_for(
                            result.state.visible_varnas(affix)[0].ref
                        )
                    ],
                )
                self.assertEqual(derive(result.state, tumun_rules()).steps, ())

    def test_anit_roots_block_insertion_even_after_guna(self):
        for root in ("08.0010", "पच्", "गम्"):
            with self.subTest(root=root):
                result = derive(
                    DerivationState.from_forms(find_dhatus(root)[0]), tumun_rules()
                )
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertNotIn("7.2.35", [s.sutra for s in result.steps])
                blocks = [b for round_ in result.rounds for b in round_.blocks]
                self.assertTrue(
                    any(
                        b.blocker.sutra == "7.2.10" and b.candidate.sutra == "7.2.35"
                        for b in blocks
                    )
                )
                self.assertTrue(ekach_anudatta(result.state, result.state.groups[0]))
        self.assertEqual(
            render_varnas(
                derive(
                    DerivationState.from_forms(find_dhatus("08.0010")[0]), tumun_rules()
                ).state.visible_varnas()
            ),
            "कर्तुम्",
        )

    def test_it_vowel_accent_does_not_make_the_root_anudatta(self):
        template = find_dhatus("पठ्")[0]
        for form, prohibited in (
            ("प॒ठँ", True),
            ("पठँ॒", False),
            ("प॒ठअ", False),
            ("प॑ठँ", False),
        ):
            with self.subTest(form=form):
                entry = replace(template, aupadeshika=form, base_index="test", tags=())
                result = derive(DerivationState.from_forms(entry), tumun_rules())
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(
                    "7.2.35" not in [s.sutra for s in result.steps], prohibited
                )

    def test_val_excludes_y_and_vowels_and_requires_ardhadhatuka(self):
        for sound, qualifies in (
            ("त", True),
            ("व", True),
            ("ह", True),
            ("य", False),
            ("अ", False),
        ):
            for ardhadhatuka in (True, False):
                with self.subTest(sound=sound, ardhadhatuka=ardhadhatuka):
                    state = DerivationState.from_forms("पठ्")
                    state = state.attach_pratyaya(
                        state.groups[0], Pratyaya(sound, "test")
                    )
                    affix = state.groups[-1]
                    state = replace(
                        state,
                        designations=(
                            Designation(affix.ref, "प्रत्यय", "test"),
                            Designation(
                                affix.ref,
                                "आर्धधातुक" if ardhadhatuka else "सार्वधातुक",
                                "test",
                            ),
                        ),
                    )
                    self.assertEqual(
                        bool(SUTRAS["7.2.35"].apply(state)), qualifies and ardhadhatuka
                    )

    def test_nyat_is_checked_after_marker_lopa(self):
        state = derive(DerivationState.from_forms(find_dhatus("पठ्")[0])).state
        state = state.attach_pratyaya(
            state.groups[0], Pratyaya("ण्यत्", "3.1.124", dhatoh=True, taddhita=False)
        )
        result = derive(state)
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertNotIn("7.2.35", [s.sutra for s in result.steps])

    def test_explicit_source_annotation_supplies_unwritten_accent(self):
        # Use the unaccented input spelling without Vidyut's accent reference.
        root = replace(find_dhatus("04.0079")[0], base_index="test")
        self.assertIn("अनुदात्तोपदेशः", root.tags)
        result = derive(DerivationState.from_forms(root), reversed(tumun_rules()))
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertNotIn("7.2.35", [s.sutra for s in result.steps])
        self.assertTrue(
            any(
                b.blocker.sutra == "7.2.10"
                for round_ in result.rounds
                for b in round_.blocks
            )
        )

    def test_sanadyanta_does_not_inherit_anit_prohibition(self):
        root = find_dhatus("10.0001")[0]
        root = replace(root, aupadeshika="चु॒रँ", base_index="test", tags=())
        result = derive(DerivationState.from_forms(root), tumun_rules())
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertIn("7.2.35", [s.sutra for s in result.steps])
        outer = next(g for g in result.state.groups if g.components)
        self.assertFalse(ekach_anudatta(result.state, outer))
