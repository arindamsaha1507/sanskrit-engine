"""Check how the Dhātupāṭha supplies inputs for 1.3.1."""

from unittest import TestCase

from dhatupatha import find_dhatus
from step import DerivationState, Designation
from sutras import SUTRAS


class BhuvadayoDhatavahTest(TestCase):
    def test_designates_catalogued_groups_in_multiple_ganas(self) -> None:
        (bhu,) = find_dhatus("01.0001")
        (ad,) = find_dhatus("02.0001")
        state = DerivationState.from_forms(bhu, ad, bhu.aupadeshika)
        bhu_group, ad_group, same_spelling = state.groups
        rule = SUTRAS["1.3.1"]

        steps = rule.apply(state)
        self.assertEqual(rule.text, "भूवादयो धातवः")
        self.assertEqual(
            [step.targets for step in steps], [(bhu_group.ref,), (ad_group.ref,)]
        )
        for step, group, entry in zip(
            steps, (bhu_group, ad_group), (bhu, ad), strict=True
        ):
            self.assertEqual(step.after.visible_varnas(), state.visible_varnas())
            self.assertIn(entry.base_index, step.reason)
            self.assertIn(entry.artha, step.reason)
            self.assertIn(
                Designation(group.ref, "धातु", "1.3.1"),
                step.after.designations_for(group.ref),
            )
            self.assertEqual(step.after.designations_for(same_spelling.ref), ())
            self.assertTrue(
                all(not step.after.designations_for(ref) for ref in group.members)
            )
            self.assertNotIn(
                step.targets, [other.targets for other in rule.apply(step.after)]
            )

    def test_catalogued_upadesha_is_available_to_1_3_2(self) -> None:
        (edh,) = find_dhatus("01.0002")
        state = DerivationState.from_forms(edh)
        (group,) = state.groups
        (dhatu_step,) = SUTRAS["1.3.1"].apply(state)
        (it_step,) = SUTRAS["1.3.2"].apply(dhatu_step.after)

        self.assertIn(Designation(group.ref, "उपदेश", "0.0.0"), state.designations)
        self.assertEqual(it_step.targets, (group.members[-1],))
        self.assertEqual(
            it_step.after.designations_for(group.members[-1]),
            (Designation(group.members[-1], "इत्", "1.3.2"),),
        )
