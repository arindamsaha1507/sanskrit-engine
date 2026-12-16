"""Obligatory सन् and the resulting अभ्यास and तुमुन् forms."""

from unittest import TestCase

from audit_registry import run_audit
from cards import state_cards
from dhatupatha import find_dhatus, load_dhatupatha
from pratyaya import Pratyaya
from render import render_varnas
from resolver import StopReason, derive
from step import DerivationState


class SanReduplicationTest(TestCase):
    def test_3_1_6_introduces_san_and_lengthens_the_copy_before_tumun(self):
        forms = {
            "01.1127": ("मी", "मीमांसितुम्"),
            "01.1128": ("बी", "बीभत्सितुम्"),
            "01.1149": ("दी", "दीदांसितुम्"),
            "01.1150": ("शी", "शीशांसितुम्"),
        }
        entries = [find_dhatus(index)[0] for index in forms]
        for entry, row in zip(entries, run_audit("tumun", entries).rows, strict=True):
            with self.subTest(index=entry.base_index):
                copy, expected = forms[entry.base_index]
                self.assertEqual((row.actual, row.status), (expected, "Matching"))
                relevant = {"3.1.6", "3.1.32", "6.1.9", "7.4.79", "3.3.10"}
                self.assertEqual(
                    [rule for rule in row.rules if rule in relevant],
                    ["3.1.6", "3.1.32", "6.1.9", "7.4.79", "3.1.6", "3.3.10"],
                )
                result = derive(DerivationState.from_forms(entry))
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                lengthening = [s for s in result.steps if s.sutra == "3.1.6"][-1]
                copies = [
                    g
                    for g in lengthening.after.groups
                    if any(
                        f.name == "अभ्यास"
                        for f in lengthening.after.designations_for(g.ref)
                    )
                ]
                self.assertEqual(
                    [
                        render_varnas(lengthening.after.visible_varnas(g))
                        for g in copies
                    ],
                    [copy],
                )
                self.assertFalse(derive(result.state).steps)

    def test_3_1_6_leaves_other_lexical_entries_outside_its_scope(self):
        for index in ("10.0381", "10.0020"):
            with self.subTest(index=index):
                result = derive(DerivationState.from_forms(find_dhatus(index)[0]))
                self.assertNotIn("3.1.6", [step.sutra for step in result.steps])

    def test_san_applies_automatically_to_the_three_entries(self):
        for index, final, copy in (
            ("01.1125", "जुगुप्स", "जु"),
            ("01.1126", "तितिक्ष", "ति"),
            ("01.1148", "चिकित्स", "चि"),
        ):
            with self.subTest(index=index):
                root = find_dhatus(index)[0]
                initial = DerivationState.from_forms(root)
                result = derive(initial)
                self.assertIs(result.stop_reason, StopReason.SETTLED)
                self.assertEqual(render_varnas(result.state.visible_varnas()), final)
                rules = [s.sutra for s in result.steps]
                ordered = ["3.1.5", "6.1.9", "7.4.60"]
                if index != "01.1126":
                    ordered.append("7.4.62")
                self.assertEqual([rule for rule in rules if rule in ordered], ordered)
                abhyasa = next(
                    g
                    for g in result.state.groups
                    if any(
                        f.name == "अभ्यास" for f in result.state.designations_for(g.ref)
                    )
                )
                self.assertEqual(
                    render_varnas(result.state.visible_varnas(abhyasa)), copy
                )
                parent = next(g for g in result.state.groups if g.components)
                self.assertEqual(parent.components[0], abhyasa.ref)
                self.assertIn(">अभ्यास</a>", state_cards(result.state))
                self.assertFalse(derive(result.state).steps)

    def test_san_does_not_apply_to_homographic_entries(self):
        root = find_dhatus("01.0461")[0]
        result = derive(DerivationState.from_forms(root))
        self.assertNotIn("3.1.5", [step.sutra for step in result.steps])

    def test_tumun_audit_applies_san_before_tumun(self):
        forms = {
            "01.1125": "जुगुप्सितुम्",
            "01.1126": "तितिक्षितुम्",
            "01.1148": "चिकित्सितुम्",
        }
        result = run_audit("tumun", [find_dhatus(index)[0] for index in forms])
        for row in result.rows:
            with self.subTest(index=row.entry.base_index):
                self.assertEqual(row.actual, forms[row.entry.base_index])
                self.assertEqual(row.status, "Matching")
                stages = ["3.1.5", "3.1.32", "6.1.9", "3.3.10"]
                self.assertEqual([rule for rule in row.rules if rule in stages], stages)

    def test_6_1_9_also_accepts_an_attached_yang(self):
        initial = DerivationState.from_forms(find_dhatus("01.1151")[0])
        result = derive(
            initial.attach_pratyaya(initial.groups[0], Pratyaya("यङ्", "3.1.22"))
        )
        self.assertIs(result.stop_reason, StopReason.SETTLED)
        self.assertIn("6.1.9", [s.sutra for s in result.steps])
        self.assertIn("7.4.60", [s.sutra for s in result.steps])

    def test_app_derives_san_with_or_without_tumun_selection(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file("../app.py").run(timeout=60)
        index = next(
            i
            for i, root in enumerate(load_dhatupatha())
            if root.base_index == "01.1125"
        )
        app.selectbox[0].select_index(index).run()
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertIn("जुगुप्स", [item.value for item in app.markdown])
        app.selectbox(key="pratyaya_choice").select("तुमुन्")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertIn("जुगुप्सितुम्", [item.value for item in app.markdown])
