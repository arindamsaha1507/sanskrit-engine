"""Exercise the group-only reading of इँर इत्संज्ञा वाच्या."""

from dataclasses import replace
from unittest import TestCase

from dhatupatha import find_dhatus
from step import BlockedApplication, DerivationState, Designation
from sutras import SUTRAS, VARTTIKAS


class IrItVarttikaTest(TestCase):
    def test_end_of_drsh_receives_one_designation_and_two_blocks(self) -> None:
        (drsh,) = find_dhatus("01.1143")
        state = DerivationState.from_forms(drsh)
        (root,) = state.groups
        vowel, consonant = root.members[-2:]
        rule = VARTTIKAS["varttika.ir-it"]

        self.assertEqual(SUTRAS["1.3.2"].apply(state), ())
        self.assertEqual(SUTRAS["1.3.3"].apply(state), ())
        (step,) = rule.apply(state)
        marker = step.after.groups[-1]
        self.assertEqual(marker.members, (vowel, consonant))
        self.assertEqual(marker.original_form, "इँर्")
        self.assertEqual(
            step.after.designations_for(marker.ref),
            (Designation(marker.ref, "इत्", rule.sutra_id),),
        )
        self.assertEqual(step.after.designations_for(vowel), ())
        self.assertEqual(step.after.designations_for(consonant), ())
        self.assertEqual(
            step.blocked_applications,
            (
                BlockedApplication("1.3.2", (vowel,)),
                BlockedApplication("1.3.3", (consonant,)),
            ),
        )
        self.assertEqual(step.after.visible_varnas(), state.visible_varnas())
        self.assertEqual(rule.apply(step.after), ())
        self.assertEqual(SUTRAS["1.3.2"].apply(step.after), ())
        self.assertEqual(SUTRAS["1.3.3"].apply(step.after), ())

    def test_an_unrelated_nasalized_vowel_still_receives_it(self) -> None:
        (bund,) = find_dhatus("01.1017")
        state = DerivationState.from_forms(bund)
        (step,) = VARTTIKAS["varttika.ir-it"].apply(state)
        (initial_u,) = SUTRAS["1.3.2"].apply(step.after)
        self.assertEqual(initial_u.targets, (state.groups[0].members[0],))

    def test_oral_i_and_untaught_spellings_do_not_qualify(self) -> None:
        state = DerivationState.from_forms("इर्", "दृशिँर्")
        oral, _ = state.groups
        state = replace(
            state,
            designations=(
                Designation(oral.ref, "उपदेश", "0.0.0"),
                Designation(oral.ref, "धातु", "0.0.0"),
            ),
        )
        self.assertEqual(VARTTIKAS["varttika.ir-it"].apply(state), ())
        (final_r,) = SUTRAS["1.3.3"].apply(state)
        self.assertEqual(final_r.targets, (oral.members[-1],))
