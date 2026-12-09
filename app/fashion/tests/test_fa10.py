"""FA-10: Suit Studio (rules, picture, content, form, web, tailor sheet and API)."""

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import connection
from django.test import SimpleTestCase, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from fashion import db_access, labels, suit, suit_svg
from skin.content_cache import clear_local_content
from fashion.migrations import _content_fa10
from fashion.models import FashionProfile, SuitColour, SuitDesign, SuitOption

RULES = {
    "shape": {
        "m_oval": {"suggest": {"breasting": "single", "buttons": "one"}, "avoid": {"breasting": ["double_6x2"]}},
        "m_trapezoid": {"suggest": {}, "avoid": {}},
    },
    "height": {"short": {"suggest": {"trouser_break": "none"}, "avoid": {"pieces": ["three"]}}, "tall": {"suggest": {}, "avoid": {}}},
    "occasion": {
        "groom_reception": {"suggest": {"lapel": "shawl", "pieces": "three"}, "colours": ["black", "navy"]},
        "office": {"suggest": {"pockets": "flap"}, "colours": ["charcoal", "navy"]},
        "wedding_guest": {"suggest": {"breasting": "double_6x2", "lapel": "peak"}, "colours": ["navy"]},
    },
    "colour": {"deep:warm": {"colours": ["navy", "olive"], "avoid": {"colour": ["black", "beige"]}}},
}
FABRICS = [{"key": "tr", "tier": "budget"}, {"key": "tropical_wool", "tier": "mid"}]


class RecommendTest(SimpleTestCase):
    """RS-4c §3-6."""

    def test_house_default_without_a_profile(self):
        design, notes = suit.recommend(RULES)
        self.assertEqual({group: design[group] for group in suit.GROUPS}, suit.HOUSE_DEFAULT)
        self.assertEqual((design["colour"], notes), (suit.HOUSE_COLOUR, []))

    def test_shape_row_applies_and_its_avoid_list_wins_over_the_occasion(self):
        design, notes = suit.recommend(RULES, shape="m_oval", occasion="wedding_guest")
        self.assertEqual(design["breasting"], "single")
        self.assertEqual(design["buttons"], "one")
        self.assertEqual(notes, [("shape", "m_oval"), ("occasion", "wedding_guest")])

    def test_short_men_skip_the_waistcoat_and_the_break(self):
        design, _notes = suit.recommend(RULES, height_cm=160, occasion="groom_reception")
        self.assertEqual((design["pieces"], design["trouser_break"]), ("two", "none"))

    def test_height_bands(self):
        self.assertEqual([suit.height_band(value) for value in (None, 162.9, 163, 179.9, 180)], [None, "short", None, None, "tall"])

    def test_shawl_collar_only_for_the_groom(self):
        self.assertEqual(suit.recommend(RULES, occasion="groom_reception")[0]["lapel"], "shawl")
        self.assertEqual(suit.fix_constraints({"lapel": "shawl", "breasting": "single"}, "office")["lapel"], "notch")
        self.assertEqual(suit.fix_constraints({"lapel": "shawl", "breasting": "double_6x2"}, None)["lapel"], "peak")

    def test_double_breasted_needs_peak(self):
        self.assertEqual(suit.fix_constraints({"breasting": "double_6x2", "lapel": "notch"})["lapel"], "peak")
        self.assertEqual(suit.constraint_errors({"breasting": "double_6x2", "lapel": "notch"}), {"lapel": "double_needs_peak"})
        self.assertEqual(suit.constraint_errors({"breasting": "double_6x2", "lapel": "peak"}), {})

    def test_colour_flatters_the_skin_within_the_occasion(self):
        self.assertEqual(suit.recommend(RULES, occasion="groom_reception", depth="deep", undertone="warm")[0]["colour"], "navy")
        self.assertEqual(suit.pick_colour(RULES["occasion"]["office"], None), "charcoal")
        self.assertEqual(suit.pick_colour(None, RULES["colour"]["deep:warm"]), "navy")

    def test_fabric_from_the_budget_tier(self):
        self.assertEqual(suit.recommend(RULES, budget="mid", fabrics=FABRICS)[0]["fabric"], "tropical_wool")
        self.assertEqual(suit.recommend(RULES, budget="premium", fabrics=FABRICS)[0]["fabric"], "tr")

    def test_warnings_are_advice(self):
        found = suit.warnings({"breasting": "double_6x2", "lapel": "shawl", "colour": "black"}, RULES, shape="m_oval",
                              occasion="office", depth="deep", undertone="warm")
        self.assertEqual(found, [("shape", "m_oval", "breasting"), ("occasion", "office", "lapel"), ("colour", "deep:warm", "colour")])

    def test_colour_fit(self):
        self.assertEqual([suit.colour_fit(colour, RULES, "deep", "warm") for colour in ("olive", "black", "grey")], ["best", "avoid", "ok"])
        self.assertEqual(suit.colour_fit("black", RULES), "ok")


class ClothAndMeasurementTest(SimpleTestCase):
    def test_metres_and_yards(self):
        self.assertEqual(suit.fabric_metres("two"), (3.5, 4.0))
        self.assertEqual(suit.fabric_metres("three"), (4.5, 5.0))
        self.assertEqual(suit.fabric_metres("two", chest_cm=113), (4.0, 4.5))
        self.assertEqual(suit.fabric_metres("two", height_cm=186), (4.0, 4.5))

    def test_cloth_cost_is_rounded(self):
        self.assertEqual(suit.cloth_cost(3.5, [450, 900]), [1600, 3200])

    def test_measurements_in_inches_become_cm_and_weight_stays_kg(self):
        cleaned, problems = suit.clean_measurements({"chest": 40, "height": 68, "weight": 70, "neck": None}, "in",
                                                    ["chest", "height", "weight", "neck"])
        self.assertEqual((cleaned, problems), ({"chest": 101.6, "height": 172.7, "weight": 70.0}, {}))

    def test_out_of_range_is_reported(self):
        _cleaned, problems = suit.clean_measurements({"chest": 400, "height": 68, "weight": 5}, "cm", ["chest", "height", "weight"])
        self.assertEqual(problems, {"chest": "range", "height": "range", "weight": "range"})


class PictureTest(SimpleTestCase):
    """The 2D configurator: every variant is drawn, and exactly the chosen one shows."""

    def test_every_drawn_option_has_a_layer(self):
        drawn = {}
        for layer in suit_svg.front_layers() + suit_svg.back_layers():
            for group, values in layer["when"].items():
                drawn.setdefault(group, set()).update(values)
        for group in ("cut", "breasting", "buttons", "lapel", "lapel_width", "vents", "pockets", "trouser_break", "pieces"):
            with self.subTest(group=group):
                options = {row["key"] for row in _content_fa10.SUIT_OPTIONS if row["group"] == group}
                undrawn = {"two"} if group == "pieces" else set()   # a two-piece is drawn as no waistcoat
                self.assertEqual(options - drawn.get(group, set()), undrawn)

    def test_clicking_changes_the_picture(self):
        layers = suit_svg.front_layers()
        single = suit_svg.render(layers, dict(suit.HOUSE_DEFAULT), "#1F2A44", "#000000")
        double = suit_svg.render(layers, dict(suit.HOUSE_DEFAULT, breasting="double_6x2", lapel="peak"), "#1F2A44", "#000000")
        self.assertIn('display="none"', single)
        self.assertNotEqual(single, double)

    def test_one_lapel_shows(self):
        design = dict(suit.HOUSE_DEFAULT)
        shown = [layer["when"] for layer in suit_svg.front_layers() if layer["when"] and suit_svg.visible(layer["when"], design)]
        self.assertEqual(sum(1 for when in shown if "lapel" in when), 1)

    def test_colours_are_escaped(self):
        markup = suit_svg.render(suit_svg.back_layers(), {"vents": "double"}, '"><script>', "red")
        self.assertNotIn("<script", markup)
        self.assertIn(suit_svg.FALLBACK_HEX, markup)

    def test_when_attribute(self):
        self.assertEqual(suit_svg.when_attr({"breasting": ["single"], "buttons": ["two", "three"]}), "breasting=single;buttons=two,three")


class ContentTest(TestCase):
    """RS-4c content tables, loaded by data migration 0008."""

    def test_tables_loaded_with_bangla(self):
        content = db_access.get_suit_content()
        self.assertEqual(sum(len(rows) for rows in content["options"].values()), len(_content_fa10.SUIT_OPTIONS))
        self.assertEqual(len(content["colours"]), len(_content_fa10.SUIT_COLOURS))
        self.assertEqual(len(content["measurements"]), len(_content_fa10.TAILOR_MEASUREMENTS))
        for row in content["colours"] + content["fabrics"] + content["measurements"]:
            with self.subTest(key=row["key"]):
                self.assertTrue(row["label_bn"])

    def test_rules_name_real_options_colours_and_shoes(self):
        content = db_access.get_suit_content()
        options = {group: {row["key"] for row in rows} for group, rows in content["options"].items()}
        colours = {row["key"] for row in content["colours"]}
        for kind, rows in content["rules"].items():
            for key, rule in rows.items():
                with self.subTest(kind=kind, key=key):
                    for group, value in rule["suggest"].items():
                        self.assertIn(value, options[group])
                    for group, values in rule["avoid"].items():
                        self.assertTrue(set(values) <= (colours if group == "colour" else options[group]))
                    self.assertTrue(set(rule["colours"]) <= colours)
        for row in content["colours"]:
            self.assertTrue(set(row["shoes"]) <= set(labels.SHOE_COLOUR))
            self.assertTrue(set(row["shoe_styles"]) <= set(labels.SHOE_STYLE))
            self.assertRegex(row["hex"], r"^#[0-9A-Fa-f]{6}$")

    def test_every_profile_gets_a_valid_suggestion(self):
        content = db_access.get_suit_content()
        options = {group: {row["key"] for row in rows} for group, rows in content["options"].items()}
        for shape in list(content["rules"]["shape"]) + [None]:
            for occasion in list(content["rules"]["occasion"]) + [None]:
                for height in (155, 170, 190):
                    with self.subTest(shape=shape, occasion=occasion, height=height):
                        design, _notes = suit.recommend(content["rules"], shape, height, occasion, "medium", "warm", "mid", content["fabrics"])
                        for group in suit.GROUPS:
                            self.assertIn(design[group], options[group])
                        self.assertEqual(suit.constraint_errors(design), {})


def _user(email="fa10@example.com", phone="01700001010"):
    return get_user_model().objects.create_user(first_name="F", last_name="T", email=email, username=email.split("@")[0],
                                                phone_number=phone, password="pw-test-12345")


def _profile(user, **extra):
    data = {"gender": "men", "persona": "office_men", "occasions": ["office"], "budget": "mid", "modesty": "regular", "city": "dhaka",
            "measure_unit": "in", "measurements": {"chest": 40, "waist": 34}, "body_shape": "m_oval", "shape_source": "measured",
            "skin_depth": "deep", "depth_source": "picked", "cloth_test": "warm", "metal_test": "warm", "undertone": "warm",
            "consent_at": timezone.now()}
    data.update(extra)
    return FashionProfile.objects.create(user=user, **data)


def _post(**extra):
    data = dict(suit.HOUSE_DEFAULT, colour="navy", fabric="tropical_wool", occasion="office", measure_unit="in", m_chest="40",
                m_height="68", m_weight="72", m_waistcoat_length="25")
    data.update(extra)
    return data


class SuitWebTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)

    def test_login_required(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("fashion_suit")).status_code, 302)
        self.assertEqual(self.client.get(reverse("fashion_suit_sheet")).status_code, 302)

    def test_studio_without_a_profile(self):
        response = self.client.get(reverse("fashion_suit"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-when=")
        self.assertContains(response, reverse("fashion_profile"))
        self.assertContains(response, "fashion/suit.js")

    def test_sheet_without_a_design_goes_to_the_studio(self):
        self.assertRedirects(self.client.get(reverse("fashion_suit_sheet")), reverse("fashion_suit"))

    def test_suggestion_from_the_profile(self):
        _profile(self.user)
        response = self.client.get(reverse("fashion_suit"))
        self.assertEqual(response.context["form"].initial["breasting"], "single")
        self.assertEqual(response.context["form"].initial["m_chest"], 40.0)   # FA-2 inches, prefilled
        self.assertContains(response, 'data-testid="suit-guidance"')

    def test_occasion_suggestion_and_bad_occasion(self):
        response = self.client.get(reverse("fashion_suit"), {"occasion": "groom_reception"})
        self.assertEqual((response.context["form"].initial["lapel"], response.context["form"].initial["pieces"]), ("peak", "three"))
        self.assertEqual(self.client.get(reverse("fashion_suit"), {"occasion": "nope"}).status_code, 200)

    def test_women_see_the_mens_suit_note(self):
        _profile(self.user, gender="women", persona="office_women", body_shape="hourglass")
        self.assertContains(self.client.get(reverse("fashion_suit")), 'data-testid="women-note"')

    def test_save_then_print_the_sheet(self):
        response = self.client.post(reverse("fashion_suit"), _post())
        self.assertRedirects(response, reverse("fashion_suit_sheet"))
        design = SuitDesign.objects.get(user=self.user)
        self.assertEqual(design.measurements, {"chest": 101.6, "height": 172.7, "weight": 72.0})   # waistcoat dropped: two-piece
        sheet = self.client.get(reverse("fashion_suit_sheet"))
        self.assertContains(sheet, "Tailor sheet")
        self.assertContains(sheet, "দর্জির শিট")
        self.assertContains(sheet, "101.6")
        self.assertContains(sheet, "3.5 m")
        self.assertContains(sheet, "fashion/print.js")

    def test_three_piece_keeps_the_waistcoat(self):
        self.client.post(reverse("fashion_suit"), _post(pieces="three"))
        self.assertIn("waistcoat_length", SuitDesign.objects.get(user=self.user).measurements)

    def test_double_breasted_notch_is_refused(self):
        response = self.client.post(reverse("fashion_suit"), _post(breasting="double_6x2", lapel="notch"))
        self.assertContains(response, "Choose peak", status_code=400)
        self.assertFalse(SuitDesign.objects.exists())

    def test_out_of_range_measurement_and_unknown_option(self):
        self.assertEqual(self.client.post(reverse("fashion_suit"), _post(m_chest="400")).status_code, 400)
        self.assertEqual(self.client.post(reverse("fashion_suit"), _post(cut="zoot")).status_code, 400)
        self.assertFalse(SuitDesign.objects.exists())

    def test_one_design_per_user_and_saved_design_reloads(self):
        self.client.post(reverse("fashion_suit"), _post())
        self.client.post(reverse("fashion_suit"), _post(cut="british"))
        self.assertEqual(SuitDesign.objects.filter(user=self.user).count(), 1)
        self.assertEqual(self.client.get(reverse("fashion_suit")).context["form"].initial["cut"], "british")

    def test_bangla_page(self):
        response = self.client.get(reverse("fashion_suit"), HTTP_ACCEPT_LANGUAGE="bn")
        self.assertContains(response, _content_fa10.SUIT_OPTIONS[0]["label_bn"])
        self.assertContains(response, "স্যুট স্টুডিও")

    def test_design_is_deleted_with_the_account(self):
        self.client.post(reverse("fashion_suit"), _post())
        self.user.delete()
        self.assertFalse(SuitDesign.objects.exists())


class SuitApiTest(TestCase):
    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)

    def test_auth_required(self):
        self.client.logout()
        self.assertIn(self.client.get(reverse("api_fashion_suit")).status_code, (401, 403))
        self.assertIn(self.client.get(reverse("api_fashion_suit_sheet")).status_code, (401, 403))

    def test_get_options_and_suggestion(self):
        _profile(self.user)
        body = self.client.get(reverse("api_fashion_suit"), {"occasion": "office"}).json()
        self.assertEqual(set(body["options"]), set(suit.GROUPS))
        self.assertEqual(body["suggestion"]["occasion"], "office")
        self.assertIsNone(body["saved"])
        self.assertTrue(any(colour["fit"] == "best" for colour in body["colours"]))

    def test_put_then_sheet(self):
        self.assertEqual(self.client.get(reverse("api_fashion_suit_sheet")).status_code, 404)
        response = self.client.put(reverse("api_fashion_suit"), _post(pieces="three"), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        sheet = response.json()["tailor_sheet"]
        self.assertEqual((sheet["metres"], sheet["yards"]), (4.5, 5.0))
        self.assertEqual(sheet["text"]["title"], {"en": "Tailor sheet", "bn": "দর্জির শিট"})
        self.assertTrue(all(row["label"]["bn"] for row in sheet["measurements"]))
        self.assertEqual(self.client.get(reverse("api_fashion_suit_sheet")).json()["design"]["pieces"], "three")

    def test_put_errors(self):
        response = self.client.put(reverse("api_fashion_suit"), _post(breasting="double_6x2", lapel="notch"), content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("lapel", response.json()["errors"])
        self.assertEqual(self.client.put(reverse("api_fashion_suit"), [1, 2], content_type="application/json").status_code, 400)
        self.assertFalse(SuitDesign.objects.exists())

    def test_users_only_see_their_own_design(self):
        self.client.put(reverse("api_fashion_suit"), _post(), content_type="application/json")
        other = _user("other10@example.com", "01700001011")
        self.client.force_login(other)
        self.assertEqual(self.client.get(reverse("api_fashion_suit_sheet")).status_code, 404)
        self.assertIsNone(self.client.get(reverse("api_fashion_suit")).json()["saved"])


class ReviewFollowUpTest(TestCase):
    """FA-10 review follow-up (django M1-M4, L1, L2; JS H1): each test failed before its fix."""

    def setUp(self):
        self.user = _user()
        self.client.force_login(self.user)

    def test_two_piece_ignores_a_bad_hidden_waistcoat_value(self):
        # JS H1: the waistcoat fields are hidden for a two-piece; a stale value there must not block the save.
        response = self.client.post(reverse("fashion_suit"), _post(m_waistcoat_length="600"))
        self.assertRedirects(response, reverse("fashion_suit_sheet"))

    def test_suggestion_uses_the_saved_height(self):
        # django M1: the height row reached the guidance text but never the suggested design.
        _profile(self.user)
        self.client.put(reverse("api_fashion_suit"), _post(m_height="62"), content_type="application/json")   # 157.5 cm
        content = db_access.get_suit_content()
        expected, _notes = suit.recommend(content["rules"], "m_oval", 157.5, "office", "deep", "warm", "mid", content["fabrics"])
        body = self.client.get(reverse("api_fashion_suit"), {"occasion": "office"}).json()
        self.assertEqual(body["suggestion"], expected)
        self.assertIn("height", [note["kind"] for note in body["guidance"]])
        web = self.client.get(reverse("fashion_suit"), {"occasion": "office"}).context["form"].initial
        self.assertEqual({group: web[group] for group in suit.GROUPS}, {group: expected[group] for group in suit.GROUPS})

    def test_huge_json_number_is_a_400(self):
        # django M2: float(int) overflows for a ~400-digit integer.
        response = self.client.put(reverse("api_fashion_suit"), _post(m_chest=10 ** 400), content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("m_chest", response.json()["errors"])

    def test_bool_measurement_is_refused(self):
        response = self.client.put(reverse("api_fashion_suit"), _post(m_chest=True), content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_pages_survive_thin_content(self):
        # django M3: an admin edit can leave a colour with no shoes, or no colours at all.
        self.addCleanup(clear_local_content)   # the content caches outlive this test's rollback
        self.addCleanup(cache.clear)
        self.client.post(reverse("fashion_suit"), _post())
        SuitColour.objects.update(shoes=[], shoe_styles=["nonexistent"])
        SuitColour.objects.first().save()   # bumps the content version
        self.assertEqual(self.client.get(reverse("fashion_suit")).status_code, 200)
        self.assertEqual(self.client.get(reverse("fashion_suit_sheet")).status_code, 200)
        self.assertEqual(self.client.get(reverse("api_fashion_suit_sheet")).status_code, 200)
        SuitColour.objects.all().delete()
        SuitOption.objects.first().save()
        self.assertEqual(self.client.get(reverse("fashion_suit")).status_code, 200)
        self.assertEqual(self.client.get(reverse("api_fashion_suit")).status_code, 200)

    def test_colour_hex_is_validated(self):
        colour = SuitColour.objects.first()
        colour.hex = "red"
        with self.assertRaises(ValidationError):
            colour.full_clean()

    def test_put_without_a_unit_keeps_the_saved_unit(self):
        # django L1: a cm client re-sending without measure_unit had its numbers read as inches.
        self.client.put(reverse("api_fashion_suit"), _post(measure_unit="cm", m_chest="100", m_height="175"), content_type="application/json")
        data = _post(m_chest="102", m_height="175")
        del data["measure_unit"]
        self.client.put(reverse("api_fashion_suit"), data, content_type="application/json")
        design = SuitDesign.objects.get(user=self.user)
        self.assertEqual((design.measure_unit, design.measurements["chest"]), ("cm", 102.0))

    def test_profile_read_once(self):
        # django M4: the style profile was queried three times on one page.
        _profile(self.user)
        with CaptureQueriesContext(connection) as queries:
            self.client.get(reverse("fashion_suit"))
        profile_queries = [query for query in queries.captured_queries if 'FROM "fashion_fashionprofile"' in query["sql"]]
        self.assertEqual(len(profile_queries), 1)
