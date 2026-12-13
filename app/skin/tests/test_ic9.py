"""
IC-9 "Is this cream a steroid?" (owner rules a-f, 12 Dec 2026; N-15 awareness, not alarm; N-16 both sides).

Medicine entries from the verified MedEx list, found by the exact brand name or a steroid's generic name (a close spelling
gives "did you mean" only); brand names never count inside a pasted list; the medicine page says what the cream does fast
and what long use does; the optional red-flag check ends with "It's worth showing this to a doctor" and the booking link.
"""

import datetime
import importlib

from django.apps import apps as django_apps
from django.core.cache import cache
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import translation
from hypothesis import given, settings
from hypothesis import strategies as st

from doctor.tests.helpers import make_user
from metrics.models import DailyEventCount
from skin.ingredient_data.medicines import CURRENT, load_medicines, read_rows
from skin.ingredients import medicine
from skin.ingredients import service
from skin.models import MedicineProduct, SafetySubstance
from skin.rx_only import STEROID_BRAND_TERMS, rx_terms_in

from core.hypothesis_profiles import db_examples

from .helpers import SeededPropertyTestCase, SeededTestCase
from .test_ic8c import problems, visible_text

SIGNED_OUT = "private, max-age=300"


def entry(brand, form="Cream"):
    return MedicineProduct.objects.get(brand=brand, form=form)


def codes(found):
    return {f["code"] for f in found["safety"]["findings"]}


class SeedTest(SimpleTestCase):
    def test_the_seed_is_the_verified_list(self):
        rows = read_rows(CURRENT)
        self.assertEqual(len(rows), 379)
        keys = {(r["brand"], r["form"], r["strength"], r["company"]) for r in rows}
        self.assertEqual(len(keys), 379)                                # no duplicates
        for row in rows:
            self.assertTrue(row["source_url"].startswith("https://medex.com.bd/generics/"), row)
            self.assertEqual(row["checked_on"].isoformat(), "2026-12-12")
            steroids, others = medicine.split_generics(row["generics"])
            self.assertTrue(steroids, row)                              # every entry contains a steroid
            for name in others:
                self.assertIn(name, medicine.GENERIC_KINDS, row)        # each other ingredient has a plain word

    def test_elocon_in_bangladesh_is_econazole_and_triamcinolone(self):
        # Owner rule e: not mometasone (the international Elocon).
        elocon = [r for r in read_rows(CURRENT) if r["brand"] == "Elocon"]
        self.assertEqual(len(elocon), 1)
        self.assertEqual(elocon[0]["generics"], ["econazole nitrate", "triamcinolone acetonide"])
        self.assertEqual((elocon[0]["company"], elocon[0]["form"], elocon[0]["strength"]), ("Amico Laboratories Ltd.", "Cream", "1%+0.1%"))
        self.assertNotIn("mometasone", " ".join(elocon[0]["generics"]))

    def test_brand_key_folds_spaces_dashes_and_case(self):
        self.assertEqual(medicine.medicine_key("Bet-A"), medicine.medicine_key(" bet a "))
        self.assertNotEqual(medicine.medicine_key("Fusicort"), medicine.medicine_key("Fusicort Max"))

    def test_the_paste_scanner_reads_generic_names_only(self):
        self.assertEqual(rx_terms_in("Betnovate, Dermovate, Diprosone, Elocon", brands=False), [])
        self.assertEqual(rx_terms_in("Aqua, Clobetasol Propionate", brands=False), ["clobetasol"])
        self.assertTrue(rx_terms_in("Elocon cream"))        # a doctor's routine step that names a brand is still a prescription


class MedicineDataTest(SeededTestCase):
    def test_entries_are_loaded_and_reloading_adds_nothing(self):
        self.assertEqual(MedicineProduct.objects.filter(is_active=True).count(), 379)
        self.assertEqual(load_medicines(MedicineProduct), 0)
        elocon = entry("Elocon")
        self.assertEqual(elocon.generics, ["econazole nitrate", "triamcinolone acetonide"])
        self.assertEqual(elocon.company, "Amico Laboratories Ltd.")

    def test_an_admin_edit_is_kept(self):
        # architect, 12 Dec 2026: duplicate on reload is a bug. This test used to expect 2 Elocon rows (the seed row came
        # back next to the edited one, keyed by brand, form, strength and company); rows now match on their seed key.
        MedicineProduct.objects.filter(brand="Elocon").update(company="An admin's correction")
        self.assertEqual(load_medicines(MedicineProduct), 0)
        self.assertEqual(MedicineProduct.objects.filter(brand="Elocon").count(), 1)
        self.assertEqual(entry("Elocon").company, "An admin's correction")

    def test_editing_brand_form_or_strength_does_not_bring_the_seed_row_back(self):
        MedicineProduct.objects.filter(brand="Elocon").update(brand="Elocon (edited)", form="Ointment", strength="1%")
        self.assertEqual(load_medicines(MedicineProduct), 0)
        self.assertFalse(MedicineProduct.objects.filter(brand="Elocon").exists())
        self.assertEqual(MedicineProduct.objects.count(), 379)

    def test_every_seed_row_has_its_own_brand_page_as_seed_key(self):
        rows = read_rows(CURRENT)
        self.assertEqual(len({r["seed_key"] for r in rows}), 379)
        self.assertTrue(all(r["seed_key"].startswith("https://medex.com.bd/brands/") for r in rows))
        self.assertEqual(MedicineProduct.objects.filter(seed_key__startswith="https://medex.com.bd/brands/").count(), 379)
        self.assertEqual(entry("Elocon").seed_key, [r for r in rows if r["brand"] == "Elocon"][0]["seed_key"])

    def test_the_backfill_keeps_edited_rows_matched_and_keys_the_rest(self):
        migration = importlib.import_module("skin.migrations.0044_ic9_medicine_seed_key")
        elocon_key = entry("Elocon").seed_key
        fusicort = MedicineProduct.objects.filter(brand="Fusicort").first()
        fusicort_key = fusicort.seed_key
        MedicineProduct.objects.filter(brand="Elocon").update(company="An admin's correction")      # one field edited
        MedicineProduct.objects.filter(pk=fusicort.pk).update(brand="Fusi", company="Someone else")  # two fields edited
        added = MedicineProduct.objects.create(brand="Admin cream", generics=["clobetasol propionate"], form="Cream",
                                               strength="0.05%", company="A company", source_url="https://example.com/x",
                                               checked_on="2026-12-12")
        MedicineProduct.objects.update(seed_key=None)
        migration.forwards(django_apps, None)
        self.assertEqual(entry("Elocon").seed_key, elocon_key)
        fusi = MedicineProduct.objects.get(pk=fusicort.pk)
        self.assertEqual(fusi.seed_key, f"{fusi.source_url}#Fusi|{fusi.form}|{fusi.strength}")
        self.assertEqual(MedicineProduct.objects.get(pk=added.pk).seed_key, "https://example.com/x#Admin cream|Cream|0.05%")
        self.assertFalse(MedicineProduct.objects.filter(seed_key=None).exists())
        # The fallback-keyed Fusicort row was edited too far to match, so its seed row is created again; nothing else is.
        self.assertEqual(load_medicines(MedicineProduct), 1)
        self.assertEqual(MedicineProduct.objects.get(seed_key=fusicort_key).brand, "Fusicort")

    def test_the_fallback_key_is_made_unique(self):
        migration = importlib.import_module("skin.migrations.0044_ic9_medicine_seed_key")
        same = {"brand": "X", "form": "Cream", "strength": "1%", "source_url": "https://example.com/g"}
        keys = migration.plan_keys([{"id": 1, "company": "A", **same}, {"id": 2, "company": "B", **same}], [])
        self.assertEqual(keys, {1: "https://example.com/g#X|Cream|1%", 2: "https://example.com/g#X|Cream|1%|B"})

    def test_no_brand_word_is_a_restricted_term(self):
        terms = set(SafetySubstance.objects.values_list("term", flat=True))
        self.assertEqual(terms & STEROID_BRAND_TERMS, set())
        self.assertIn("clobetasol", terms)

    def test_the_migration_removes_brand_rows_loads_entries_and_reverses(self):
        migration = importlib.import_module("skin.migrations.0042_ic9_steroid_content")
        level, old, old_bn, new, new_bn = migration.SAFETY[0]
        SafetySubstance.objects.filter(level=level, term="clobetasol").update(reason=old, reason_bn=old_bn)
        SafetySubstance.objects.filter(term="tretinoin").update(reason="An admin's own text.")
        migration.backwards(django_apps, None)
        self.assertEqual(MedicineProduct.objects.count(), 0)
        self.assertEqual(set(SafetySubstance.objects.filter(term__in=migration.BRANDS).values_list("term", flat=True)), set(migration.BRANDS))
        migration.forwards(django_apps, None)
        self.assertEqual(MedicineProduct.objects.count(), 379)
        self.assertFalse(SafetySubstance.objects.filter(term__in=migration.BRANDS).exists())
        self.assertEqual(SafetySubstance.objects.filter(term="clobetasol").values_list("reason", "reason_bn").get(), (new, new_bn))
        self.assertEqual(SafetySubstance.objects.get(term="tretinoin").reason, "An admin's own text.")


class R93PropertyTest(SeededPropertyTestCase):
    """QA-3, ledger R-93 (priority): any admin edit to any medicine row, or an added row, survives load_medicines (nothing created)."""

    # A reload reads every seed row (about 1.5 s): no per-example deadline.
    @settings(max_examples=db_examples(), deadline=None)
    @given(st.integers(min_value=0), st.sampled_from(["brand", "form", "strength", "company"]),
           st.text(alphabet="abcdefghij klmn", min_size=1, max_size=40), st.booleans())
    def test_r93_any_admin_edit_survives_a_reload(self, index, field, text, add_row):
        rows = list(MedicineProduct.objects.order_by("pk"))
        row = rows[index % len(rows)]
        value = f"Admin {text}".strip()
        MedicineProduct.objects.filter(pk=row.pk).update(**{field: value})
        if add_row:
            MedicineProduct.objects.create(brand=f"Zq Admin {text}".strip(), generics=["betamethasone valerate"], form="Cream",
                                           strength="0.1%", company="Admin Co.", source_url="https://example.com/medicine",
                                           checked_on=datetime.date(2026, 12, 12))
        count = MedicineProduct.objects.count()
        self.assertEqual(load_medicines(MedicineProduct), 0)
        self.assertEqual(MedicineProduct.objects.count(), count)
        self.assertEqual(getattr(MedicineProduct.objects.get(pk=row.pk), field), value)


class SearchTest(SeededTestCase):
    def setUp(self):
        cache.clear()

    def brands(self, q):
        return {m["brand"] for m in service.search_products(q)["medicines"]}

    def test_an_exact_brand_finds_only_that_brand(self):
        self.assertEqual(self.brands("Fusicort"), {"Fusicort"})
        self.assertEqual(self.brands("fusicort max"), {"Fusicort Max"})
        self.assertEqual(self.brands("Aristocort"), {"Aristocort"})
        self.assertEqual(self.brands("ARISTOCORT PLUS"), {"Aristocort Plus"})
        self.assertEqual(self.brands("bet a"), {"Bet-A"})
        self.assertEqual(self.brands("Elocon"), {"Elocon"})
        found = service.search_products("Aristocort")["medicines"]
        self.assertEqual({m["form"] for m in found}, {"Cream", "Ointment"})
        self.assertEqual(found[0]["kind_label"], "steroid medicine")
        self.assertEqual(found[0]["company"], "Aristopharma Ltd.")

    def test_a_look_alike_or_part_of_a_brand_is_not_a_steroid_result(self):
        for q in ("Fusicortt", "Aristocrt", "Fusicort Maxx", "fusi", "Elocon Plus"):
            self.assertEqual(self.brands(q), set(), q)

    def test_a_close_spelling_gives_only_did_you_mean(self):
        found = service.search_products("Fusicortt")
        self.assertEqual(found["medicines"], [])
        self.assertIn("Fusicort", found["did_you_mean"])
        self.assertEqual(service.search_products("Fusicort")["did_you_mean"], [])
        page = self.client.get(reverse("ingredient_search"), {"q": "Aristocrt"})
        self.assertContains(page, 'data-testid="ic-did-you-mean"')
        self.assertContains(page, "?q=Aristocort")
        self.assertNotContains(page, "steroid medicine")
        self.assertNotContains(page, 'data-testid="ic-medicines"')

    def test_a_generic_name_finds_the_entries(self):
        found = service.search_products("clobetasol")
        self.assertEqual(found["medicine_total"], 114)
        self.assertEqual(len(found["medicines"]), medicine.MEDICINE_LIMIT)
        self.assertTrue(all("clobetasol propionate" in m["generics"] for m in found["medicines"]))
        # 49 entries name "triamcinolone acetonide"; 5 more name "triamcinolone" alone (its name inside the query, whole words).
        self.assertEqual(service.search_products("triamcinolone acetonide")["medicine_total"], 54)
        self.assertIn("Elocon", self.brands("econazole nitrate triamcinolone acetonide") | self.brands("triamcinolone"))
        for q in ("propionate", "salicylic acid", "neomycin", "steroid"):      # not a steroid's name
            self.assertEqual(self.brands(q), set(), q)

    def test_the_search_page_lists_medicines_without_badges(self):
        page = self.client.get(reverse("ingredient_search"), {"q": "Elocon"})
        html = page.content.decode()
        self.assertIn('data-testid="ic-medicines"', html)
        self.assertIn(reverse("medicine_check", args=[entry("Elocon").pk]), html)
        self.assertIn("Cream · steroid medicine · Amico Laboratories Ltd.", html)
        self.assertNotIn("ic-level", html)
        self.assertNotIn("Caution", html)
        self.assertNotIn('data-testid="ic-not-found"', html)
        self.assertEqual(problems(visible_text(html)), [])
        more = self.client.get(reverse("ingredient_search"), {"q": "clobetasol"})
        self.assertContains(more, "Showing 40 of 114 medicines.")

    def test_the_api_search_has_the_medicines(self):
        body = self.client.get(reverse("api_product_search"), {"q": "Fusicort Max"}).json()
        self.assertEqual([m["brand"] for m in body["medicines"]], ["Fusicort Max"])
        self.assertEqual(body["medicines"][0]["generics"], ["fusidic acid", "betamethasone"])
        self.assertEqual(body["did_you_mean"], [])


class PasteTest(SeededTestCase):
    def setUp(self):
        cache.clear()

    def check(self, text):
        return service.check(service.profile_for_text(text), None)

    def test_a_brand_word_in_a_paste_is_not_a_steroid_finding(self):
        for text in ("Aqua, Betnovate, Glycerin", "Elocon, Aqua, Cetyl Alcohol", "Dermovate, Diprosone, Aqua"):
            found = self.check(text)
            self.assertNotIn(found["safety"]["level"], ("restricted", "banned"), text)
            self.assertFalse(codes(found) & {"restricted_rx", "restricted", "name_mentions"}, text)

    def test_a_generic_steroid_in_a_paste_is_a_steroid_finding(self):
        found = self.check("Aqua, Clobetasol Propionate, Glycerin")
        self.assertEqual(found["safety"]["level"], "restricted")
        self.assertIn("restricted_rx", codes(found))
        self.assertEqual(found["safety"]["level_label"], "Caution: medicine")
        text = " ".join(f["text"] for f in found["safety"]["findings"])
        self.assertIn("it calms itch and redness, usually within days", text)       # N-16: what it does fast
        self.assertIn("use it the way, and for as long as, they advised", text)

    def test_the_web_paste_page_agrees(self):
        page = self.client.post(reverse("ingredient_paste"), {"inci": "Aqua, Betnovate, Glycerin"}).content.decode()
        self.assertNotIn('data-code="restricted_rx"', page)
        page = self.client.post(reverse("ingredient_paste"), {"inci": "Aqua, Clobetasol Propionate, Glycerin"}).content.decode()
        self.assertIn('data-code="restricted_rx"', page)


class MedicinePageTest(SeededTestCase):
    def setUp(self):
        cache.clear()

    def page(self, brand, form="Cream", **extra):
        return self.client.get(reverse("medicine_check", args=[entry(brand, form).pk]), **extra)

    def test_the_page_says_what_it_is_both_sides_and_the_facts(self):
        page = self.page("Elocon")
        html = page.content.decode()
        self.assertEqual(page.status_code, 200)
        self.assertIn('data-testid="ic-level">Caution: medicine<', html)
        self.assertIn('ic-safety--restricted', html)
        for text in ("This is a steroid medicine. If a doctor prescribed it, use it the way, and for as long as, they advised.",
                     "It calms itch and redness, usually within days.",
                     # IC-9 healthcare review H4 and L8 (12 Dec 2026): texts changed by review.
                     "Used for a long time on the face, or to lighten skin, it can thin the skin (with stretch marks and visible blood "
                     "vessels) and cause acne, a red bumpy rash on the cheeks or around the mouth, and lighter or darker patches. Near "
                     "the eyes, long use can raise eye pressure.",
                     "On an itchy ring-shaped rash it can hide a fungal infection and let it spread. A doctor can check what the rash is.",
                     "Stopping suddenly after long use can cause a flare; a doctor can advise how to stop slowly.",
                     "Antifungal (against fungal infections): econazole nitrate",
                     "econazole nitrate + triamcinolone acetonide", "Amico Laboratories Ltd.", "1%+0.1%", "checked 2026-12-12",
                     "https://medex.com.bd/generics/403/econazole-nitrate-triamcinolone-acetonide/brand-names"):
            self.assertIn(text, html, text)
        self.assertNotIn("Not suggested in pregnancy", html)
        self.assertIn('data-testid="ic-red-flag"', html)
        self.assertEqual(problems(visible_text(html)), [])

    def test_a_triple_cream_names_its_other_ingredients_and_pregnancy(self):
        brand = MedicineProduct.objects.filter(generics__contains=["tretinoin"]).first()
        html = self.client.get(reverse("medicine_check", args=[brand.pk])).content.decode()
        self.assertIn("Skin-lightening medicine: hydroquinone", html)
        self.assertIn("Retinoid (a vitamin A medicine): tretinoin", html)
        # IC-9 healthcare review H5 (12 Dec 2026): text changed by review.
        self.assertIn("Not suggested in pregnancy. If you are pregnant, could become pregnant or are breastfeeding, the doctor who "
                      "prescribed it can advise.", html)

    def test_bangla(self):
        with translation.override("bn"):
            about = medicine.describe(["econazole nitrate", "triamcinolone acetonide"])
            for key in ("headline", "may_do", "level_label", "kind_label"):
                self.assertRegex(about[key], r"[ঀ-৿]", key)
            for line in about["to_know"] + [o["label"] for o in about["others"]]:
                self.assertRegex(line, r"[ঀ-৿]", line)
            for _key, text in medicine.RF_QUESTIONS:
                self.assertNotEqual(translation.gettext(text), text)
            for text in (medicine.RF_SEE_DOCTOR, medicine.RF_CLEAR, medicine.RF_TITLE, medicine.RF_INTRO):
                self.assertNotEqual(translation.gettext(text), text)
        page = self.page("Elocon", HTTP_ACCEPT_LANGUAGE="bn")
        html = page.content.decode()
        self.assertEqual(page.status_code, 200)
        self.assertIn("১%+০.১%", html)                                   # Bangla digits in Bangla
        self.assertIn("২০২৬-১২-১২", html)
        self.assertIn("স্টেরয়েড", html)

    def test_cache_headers(self):
        self.assertEqual(self.page("Elocon")["Cache-Control"], SIGNED_OUT)
        api = self.client.get(reverse("api_medicine_check", args=[entry("Elocon").pk]))
        self.assertEqual(api["Cache-Control"], SIGNED_OUT)
        self.client.force_login(make_user(901))
        self.assertEqual(self.page("Elocon")["Cache-Control"], "no-store")
        self.assertEqual(self.client.get(reverse("api_medicine_check", args=[entry("Elocon").pk]))["Cache-Control"], "no-store")

    def test_the_api_twin(self):
        body = self.client.get(reverse("api_medicine_check", args=[entry("Fusicort").pk])).json()
        self.assertEqual(body["medicine"]["brand"], "Fusicort")
        self.assertEqual(body["medicine"]["generics"], ["fusidic acid", "hydrocortisone"])
        self.assertEqual(body["safety"]["level"], "restricted")
        self.assertEqual(body["safety"]["level_label"], "Caution: medicine")
        self.assertEqual(body["safety"]["others"], [{"kind": "antibiotic", "label": "Antibiotic (against bacteria)", "name": "fusidic acid"}])
        # IC-9 healthcare review H1 (12 Dec 2026): a fourth question.
        self.assertEqual([q["key"] for q in body["red_flag_check"]["questions"]], ["ring", "spreading", "came_back", "face_or_child"])
        for text in [body["safety"]["headline"], body["safety"]["may_do"], *body["safety"]["to_know"]]:
            self.assertEqual(problems(text), [], text)
        self.assertEqual(self.client.get(reverse("api_medicine_check", args=[999999])).status_code, 404)
        self.assertEqual(self.client.get(reverse("medicine_check", args=[999999])).status_code, 404)

    def test_an_inactive_entry_is_not_shown(self):
        elocon = entry("Elocon")
        MedicineProduct.objects.filter(pk=elocon.pk).update(is_active=False)
        self.assertEqual(self.client.get(reverse("medicine_check", args=[elocon.pk])).status_code, 404)


class RedFlagTest(SeededTestCase):
    def setUp(self):
        cache.clear()
        self.url = reverse("medicine_check", args=[entry("Elocon").pk])
        self.api = reverse("api_medicine_red_flags", args=[entry("Elocon").pk])

    def test_any_yes_reads_worth_showing_a_doctor_with_the_booking_link(self):
        page = self.client.post(self.url, {"ring": "no", "spreading": "yes", "came_back": "no", "face_or_child": "no"})
        html = page.content.decode()
        self.assertIn('data-outcome="see_doctor"', html)
        self.assertIn("It&#x27;s worth showing this to a doctor.", html)
        self.assertIn(f'href="{reverse("book_dermatologist")}"', html)
        self.assertEqual(page["Cache-Control"], "no-store")
        self.assertEqual(problems(visible_text(html)), [])
        self.assertIn('value="yes" data-testid="rf-spreading-yes" checked', html)        # the form keeps the answers
        booking = self.client.get(reverse("book_dermatologist"), follow=True)
        self.assertEqual(booking.status_code, 200)

    def test_all_no_reads_a_calm_neutral_line(self):
        # IC-9 healthcare review H1 (12 Dec 2026): four questions, and the all-no text changed by review.
        html = self.client.post(self.url, {"ring": "no", "spreading": "no", "came_back": "no", "face_or_child": "no"}).content.decode()
        self.assertIn('data-outcome="clear"', html)
        self.assertIn("None of these four signs came up.", html)
        self.assertNotIn('data-testid="rf-book"', html)

    def test_unanswered_asks_for_all_four(self):
        html = self.client.post(self.url, {"ring": "no"}).content.decode()
        self.assertIn("Answer all four questions to see what it means.", html)       # H1: text changed by review
        self.assertNotIn('data-testid="rf-book"', html)

    def test_the_api(self):
        yes = self.client.post(self.api, {"ring": True, "spreading": False, "came_back": False}, content_type="application/json")
        self.assertEqual(yes.json()["outcome"], "see_doctor")
        self.assertTrue(yes.json()["booking_url"].endswith(reverse("book_dermatologist")))
        self.assertEqual(yes["Cache-Control"], "no-store")
        no = self.client.post(self.api, {"ring": False, "spreading": False, "came_back": False, "face_or_child": False},
                              content_type="application/json")
        self.assertEqual((no.json()["outcome"], no.json()["booking_url"]), ("clear", None))
        three = self.client.post(self.api, {"ring": False, "spreading": False, "came_back": False}, content_type="application/json")
        self.assertEqual(three.status_code, 400)                    # H1: the fourth question must be answered too
        bad = self.client.post(self.api, {"ring": "maybe", "spreading": False}, content_type="application/json")
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(self.client.post(reverse("api_medicine_red_flags", args=[999999]), {}, content_type="application/json").status_code, 404)

    def test_only_a_count_is_kept(self):
        self.client.post(self.url, {"ring": "yes", "spreading": "yes", "came_back": "yes"})
        self.client.post(self.api, {"ring": False, "spreading": False, "came_back": False, "face_or_child": False},
                         content_type="application/json")
        self.client.post(self.url, {"ring": "no"})                  # not answered: not counted
        self.assertEqual(sum(DailyEventCount.objects.filter(name="ic_red_flag").values_list("count", flat=True)), 2)
