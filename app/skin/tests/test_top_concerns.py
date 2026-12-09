"""
E-7: D-5 (a Dehydrated state keeps `dehydration` in the top 3) and Q3 (ties go to
concerns the user selected, then concerns linked to a detected state, then a
fixed order written in code and in brief §7).
"""

from django.test import SimpleTestCase

from skin.logic import CONCERN_TIE_ORDER, get_top_concerns, run_skin_engine

from .helpers import SeededTestCase, qd


class TieBreakTest(SimpleTestCase):
    def test_higher_score_wins_regardless_of_selection(self):
        scores = {"acne": 5, "dryness": 3, "dullness": 4}
        self.assertEqual(get_top_concerns(scores, selected=["dryness"], state_names=[]), ["acne", "dullness", "dryness"])

    def test_selected_concern_wins_a_tie(self):
        scores = {"oiliness": 4, "dullness": 4, "aging": 4, "acne": 4}
        top = get_top_concerns(scores, selected=["aging"], state_names=[])
        self.assertEqual(top[0], "aging")

    def test_state_linked_concern_beats_unselected_on_a_tie(self):
        scores = {"oiliness": 4, "comedones": 4, "dullness": 4, "aging": 4}
        top = get_top_concerns(scores, selected=[], state_names=["Congested"])
        self.assertEqual(top[0], "comedones")

    def test_selected_beats_state_linked_on_a_tie(self):
        scores = {"comedones": 4, "dullness": 4}
        self.assertEqual(get_top_concerns(scores, selected=["dullness"], state_names=["Congested"]), ["dullness", "comedones"])

    def test_fixed_order_breaks_remaining_ties(self):
        scores = {name: 4 for name in reversed(CONCERN_TIE_ORDER)}
        self.assertEqual(get_top_concerns(scores, selected=[], state_names=[]), ["sensitivity", "barrier_damage_acne", "dehydration"])
        self.assertEqual(CONCERN_TIE_ORDER, (
            "sensitivity", "barrier_damage_acne", "dehydration", "acne", "dryness", "pigmentation",
            "comedones", "oiliness", "dullness", "aging", "dark_circles",
        ))

    def test_result_does_not_depend_on_dict_order(self):
        a = {"dullness": 3, "oiliness": 3, "acne": 3, "dryness": 3}
        b = dict(reversed(list(a.items())))
        self.assertEqual(get_top_concerns(a, [], []), get_top_concerns(b, [], []))

    def test_threshold_still_applies(self):
        self.assertEqual(get_top_concerns({"acne": 1, "dryness": 2}, [], []), ["dryness"])


class DehydratedGuaranteeTest(SimpleTestCase):
    def test_dehydrated_keeps_dehydration_in_top_three(self):
        scores = {"dullness": 4, "dryness": 4, "comedones": 4, "dehydration": 3}
        top = get_top_concerns(scores, selected=["dullness", "dryness"], state_names=["Dehydrated"])
        # Both selected and tied, so the fixed order decides: dryness before dullness.
        self.assertEqual(top, ["dryness", "dullness", "dehydration"])

    def test_guarantee_even_below_threshold(self):
        top = get_top_concerns({"acne": 5, "dehydration": 1}, selected=[], state_names=["Dehydrated"])
        self.assertEqual(top, ["acne", "dehydration"])

    def test_guarantee_never_displaces_sensitivity(self):
        scores = {"pigmentation": 6, "dullness": 4, "sensitivity": 4, "dehydration": 3}
        top = get_top_concerns(scores, selected=[], state_names=["Dehydrated"])
        self.assertEqual(top, ["pigmentation", "sensitivity", "dehydration"])

    def test_no_state_no_guarantee(self):
        scores = {"dullness": 4, "dryness": 4, "comedones": 4, "dehydration": 3}
        self.assertNotIn("dehydration", get_top_concerns(scores, selected=[], state_names=[]))

    def test_already_in_top_three_is_unchanged(self):
        scores = {"dehydration": 6, "acne": 4}
        self.assertEqual(get_top_concerns(scores, [], ["Dehydrated"]), ["dehydration", "acne"])


class SelectedWiringTest(SeededTestCase):
    """The engine passes form selections as score keys (excess_oil -> oiliness)."""

    def test_selected_excess_oil_wins_its_tie(self):
        from unittest import mock
        seen = {}
        real = get_top_concerns

        def spy(scores, selected=(), state_names=()):
            seen["selected"] = list(selected)
            return real(scores, selected, state_names)

        with mock.patch("skin.logic.get_top_concerns", spy):
            run_skin_engine(qd(after_wash="normal", after_hours="oily_tzone", pores="visible", flaky="no",
                               reaction="fine", age_group="adult_20_27", experience="basic", sleep="7-8",
                               concerns=["excess_oil", "none"]))
        self.assertEqual(seen["selected"], ["oiliness"])

    def test_both_protected_plus_another_drops_the_other(self):
        scores = {"sensitivity": 6, "barrier_damage_acne": 5, "acne": 4, "dehydration": 3}
        self.assertEqual(get_top_concerns(scores, [], ["Dehydrated"]), ["sensitivity", "barrier_damage_acne", "dehydration"])
