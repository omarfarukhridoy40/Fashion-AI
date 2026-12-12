"""F1: the pure My Shelf rules (shelf.rules): clashes by slot, the suggested order, "if you want fewer actives". Written first."""

import ast
from pathlib import Path

from django.test import SimpleTestCase

from shelf import rules

RULES = [
    {"code": "acids_routine", "group_a": "exfoliating_acid", "group_b": "", "min_products": 2, "when": "same_routine"},
    {"code": "bp_retinoid_routine", "group_a": "benzoyl_peroxide", "group_b": "retinoid", "min_products": 2, "when": "same_routine"},
    {"code": "retinoid_acid_evening", "group_a": "retinoid", "group_b": "exfoliating_acid", "min_products": 2, "when": "same_evening"},
    {"code": "strong_actives_routine", "group_a": "strong_active", "group_b": "", "min_products": 3, "when": "same_routine"},
]


def item(pk, routine, *groups, step="serum"):
    return {"id": pk, "routine": routine, "groups": list(groups), "step": step}


def codes(notes):
    return [(n["code"], n["slots"], n["item_ids"]) for n in notes]


class ClashTest(SimpleTestCase):
    def test_retinoid_and_acid_on_the_same_evening(self):
        notes = rules.clash_notes([item(1, "pm", "retinoid"), item(2, "both", "exfoliating_acid")], RULES)
        self.assertEqual(codes(notes), [("retinoid_acid_evening", ["night"], [1, 2])])

    def test_morning_acid_and_night_retinoid_do_not_clash(self):
        self.assertEqual(rules.clash_notes([item(1, "pm", "retinoid"), item(2, "am", "exfoliating_acid")], RULES), [])

    def test_one_product_with_both_groups_is_not_a_clash_with_itself(self):
        self.assertEqual(rules.clash_notes([item(1, "pm", "retinoid", "exfoliating_acid")], RULES), [])

    def test_not_in_use_products_are_left_out(self):
        self.assertEqual(rules.clash_notes([item(1, "none", "retinoid"), item(2, "pm", "exfoliating_acid")], RULES), [])

    def test_same_routine_names_each_slot_once(self):
        notes = rules.clash_notes([item(1, "both", "benzoyl_peroxide"), item(2, "both", "retinoid")], RULES)
        self.assertEqual(codes(notes), [("bp_retinoid_routine", ["morning", "night"], [1, 2])])
        notes = rules.clash_notes([item(1, "am", "benzoyl_peroxide"), item(2, "both", "retinoid")], RULES)
        self.assertEqual(codes(notes), [("bp_retinoid_routine", ["morning"], [1, 2])])

    def test_count_rules(self):
        two_acids = [item(1, "am", "exfoliating_acid"), item(2, "am", "exfoliating_acid"), item(3, "pm", "exfoliating_acid")]
        self.assertEqual(codes(rules.clash_notes(two_acids, RULES)), [("acids_routine", ["morning"], [1, 2])])
        strong = [item(i, "pm", "strong_active") for i in (1, 2)]
        self.assertEqual(rules.clash_notes(strong, RULES), [])                       # two is not "more than two"
        strong.append(item(3, "both", "strong_active"))
        self.assertEqual(codes(rules.clash_notes(strong, RULES)), [("strong_actives_routine", ["night"], [1, 2, 3])])

    def test_a_pair_rule_names_only_the_products_that_pair(self):
        shelf = [item(1, "pm", "retinoid"), item(2, "pm", "exfoliating_acid"), item(3, "pm", "exfoliating_acid"), item(4, "pm")]
        notes = {n["code"]: n["item_ids"] for n in rules.clash_notes(shelf, RULES)}
        self.assertEqual(notes, {"retinoid_acid_evening": [1, 2, 3], "acids_routine": [2, 3]})

    def test_an_anywhere_rule_and_an_unknown_when(self):
        anywhere = [{"code": "x", "group_a": "retinoid", "group_b": "", "min_products": 2, "when": "any"}]
        self.assertEqual(codes(rules.clash_notes([item(1, "am", "retinoid"), item(2, "pm", "retinoid")], anywhere)),
                         [("x", [], [1, 2])])
        self.assertEqual(rules.clash_notes([item(1, "am", "retinoid"), item(2, "am", "retinoid")],
                                           [dict(anywhere[0], when="tomorrow")]), [])


class FewerActivesTest(SimpleTestCase):
    def test_the_product_in_most_notes(self):
        shelf = [item(1, "pm", "retinoid", "strong_active"), item(2, "pm", "exfoliating_acid", "strong_active"),
                 item(3, "pm", "exfoliating_acid", "strong_active")]
        notes = rules.clash_notes(shelf, RULES)
        self.assertEqual(rules.fewer_actives(notes), {"item_ids": [2, 3], "count": 3})

    def test_one_product_in_most_notes(self):
        notes = [{"code": "a", "slots": [], "item_ids": [1, 2]}, {"code": "b", "slots": [], "item_ids": [2, 3]}]
        self.assertEqual(rules.fewer_actives(notes), {"item_ids": [2], "count": 2})

    def test_nothing_when_one_note_names_two_products_equally(self):
        self.assertIsNone(rules.fewer_actives([{"code": "a", "slots": [], "item_ids": [1, 2]}]))
        self.assertIsNone(rules.fewer_actives([]))


class OrderTest(SimpleTestCase):
    def test_thinnest_to_thickest_and_sunscreen_last_in_the_morning_only(self):
        shelf = [item(1, "both", step="moisturiser"), item(2, "am", step="sunscreen"), item(3, "both", step="cleanser"),
                 item(4, "pm", step="treatment"), item(5, "both", step="serum"), item(6, "both", step="toner"),
                 item(7, "both", step="oil"), item(8, "none", step="serum"), item(9, "both", step="other"),
                 item(10, "both", step="sunscreen")]
        order = rules.suggested_order(shelf)
        # Written reason (healthcare review M7): "other" has no sourced place, so item 9 is listed apart, never placed.
        self.assertEqual(order["morning"], [3, 6, 5, 7, 1, 2, 10])
        self.assertEqual(order["night"], [3, 6, 5, 4, 7, 1])         # no sunscreen at night
        self.assertEqual(order["unplaced"], [9])
        self.assertTrue(rules.ORDER_SOURCE["url"].startswith("https://"))

    def test_same_step_keeps_the_shelf_order(self):
        self.assertEqual(rules.suggested_order([item(5, "am", step="serum"), item(2, "am", step="serum")])["morning"], [5, 2])


class PureTest(SimpleTestCase):
    def test_rules_imports_no_models_or_django_db(self):
        tree = ast.parse(Path(rules.__file__).read_text(encoding="utf-8"))
        imported = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
        imported += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
        self.assertFalse([m for m in imported if "models" in m or m.startswith("django")], imported)
