# Steroid brand list: check against raw MedEx HTML (2026-12-12)

Input: `steroid-brands.md` (379 rows, 32 MedEx generic "brand-names" pages).
Method: every page fetched directly with `curl -sL -A "Mozilla/5.0"` (HTTP 200, no captcha or block), saved in `medex-html/g<generic id>.html`, parsed by `gen/verify.py` (reads the `<tr class="brand-row">` table: brand, dosage form, strength, company; generic name from the page `<title>`). No summariser was used. No page was paginated (each page carries its full table; no pagination links found). CSV written by `gen/make_csv.py`.

Fields compared per row: brand spelling (exact, case-sensitive), generic name (vs page title), strength (spaces ignored), form (exact), manufacturer (exact).

## Sample

- Seed: `20261212` (Python `random.Random(20261212).sample` over the rows not forced in).
- Forced rows (25): every brand starting with Fung / F-Gurd / Mycofree, plus Fusicort, Fusicort Max, Aristocort, Aristocort Plus, Bet-A, Intasone, Momeson, Soneta, Elocon.
- Random rows (15) to reach 40.

Columns: md row no. | F=forced / R=random | brand | form | strength | manufacturer | generic | result

```
7 R Clobenate | Ointment | 0.05% | Jenphar Bangladesh Ltd. | Clobetasol Propionate | OK 
43 R Nyclobate | Shampoo | 0.05% | Incepta Pharmaceuticals Ltd. | Clobetasol Propionate | OK 
51 R Steclo | Cream | 0.05% | Navana Pharmaceuticals Ltd. | Clobetasol Propionate | OK 
67 R Aclobet-N | Ointment | 0.05%+0.5%+2% | ACME Laboratories Ltd. | Clobetasol Propionate + Neomycin Sulphate + Nystatin | OK 
81 R Dermex NN | Cream | 0.05%+0.5%+2% | Opsonin Pharma Ltd. | Clobetasol Propionate + Neomycin Sulphate + Nystatin | OK 
113 F Mycofree-OC | Cream | 0.05%+0.75%+2%+1% | Drug International Ltd. | Clobetasol Propionate + Ofloxacin + Ornidazole + Terbinafine | OK 
128 F Bet-A | Ointment | 0.1% | ACME Laboratories Ltd. | Betamethasone Valerate | OK 
129 F Bet-A | Cream | 0.1% | ACME Laboratories Ltd. | Betamethasone Valerate | OK 
142 R Betameson | Cream | 0.05% | Square Pharmaceuticals PLC. | Betamethasone Dipropionate | OK 
149 R Aristobet-N | Cream | 0.1%+0.5% | Aristopharma Ltd. | Betamethasone + Neomycin Sulphate (Topical) | OK 
159 R Betason N | Ointment | 0.1%+0.5% | Reman Drug Laboratories Ltd. | Betamethasone + Neomycin Sulphate (Topical) | OK 
191 F F-Gurd | Cream | 0.05%+1% | Ethical Drugs Limited | Betamethasone + Clotrimazole | OK 
192 F Fungin-B | Cream | 0.05%+1% | The IBN SINA Pharmaceutical PLC. | Betamethasone + Clotrimazole | OK 
193 R Stebet-CL | Cream | 0.05%+1% | Navana Pharmaceuticals Ltd. | Betamethasone + Clotrimazole | OK 
215 F Fusicort Max | Cream | 2%+0.1% | Opsonin Pharma Ltd. | Fusidic acid + Betamethasone | OK 
225 F Momeson | Cream | 0.1% | Incepta Pharmaceuticals Ltd. | Mometasone Furoate (Topical) | OK 
228 F Soneta | Cream | 0.1% | Aristopharma Ltd. | Mometasone Furoate (Topical) | OK 
229 F Soneta | Ointment | 0.1% | Aristopharma Ltd. | Mometasone Furoate (Topical) | OK 
232 F Fungakil | Cream | 0.025% | Ambee Pharmaceuticals PLC. | Fluocinolone Acetonide | OK 
233 F Fungakil | Ointment | 0.025% | Ambee Pharmaceuticals PLC. | Fluocinolone Acetonide | OK 
258 F Intasone | Cream | 1% | Incepta Pharmaceuticals Ltd. | Hydrocortisone Acetate | OK 
262 R Eczacort | Ointment | 0.1% | Ziska Pharmaceuticals Ltd. | Hydrocortisone Butyrate | OK 
266 F Fungi MH | Cream | 2%+1% | Edruc Limited | Miconazole Nitrate + Hydrocortisone | OK 
267 F Fungidal-HC | Cream | 2%+1% | Square Pharmaceuticals PLC. | Miconazole Nitrate + Hydrocortisone | OK 
268 F Fungitop HC | Cream | 2%+1% | Euro Pharma Ltd. | Miconazole Nitrate + Hydrocortisone | OK 
292 F Fusicort | Cream | 2%+1% | Opsonin Pharma Ltd. | Fusidic acid + Hydrocortisone | OK 
294 R Fusidin HC | Cream | 2%+1% | Gaco Pharmaceuticals Ltd. | Fusidic acid + Hydrocortisone | OK 
312 F Aristocort | Ointment | 0.1% | Aristopharma Ltd. | Triamcinolone Acetonide (Topical) | OK 
313 F Aristocort | Cream | 0.1% | Aristopharma Ltd. | Triamcinolone Acetonide (Topical) | OK 
318 F Fungistat | Cream | not shown | Drug International Ltd. | Triamcinolone + Neomycin + Nystatin + Gramicidin | WRONG strength: md 'not shown' vs page 'N/A'
319 F Fungistat | Ointment | not shown | Drug International Ltd. | Triamcinolone + Neomycin + Nystatin + Gramicidin | WRONG strength: md 'not shown' vs page 'N/A'
323 F Aristocort Plus | Cream | 1%+0.1% | Aristopharma Ltd. | Econazole Nitrate + Triamcinolone Acetonide | OK 
337 R Ecot | Cream | 1%+0.1% | Medicon Pharmaceuticals Ltd. | Econazole Nitrate + Triamcinolone Acetonide | OK 
341 F Elocon | Cream | 1%+0.1% | Amico Laboratories Ltd. | Econazole Nitrate + Triamcinolone Acetonide | OK 
346 F Fungicort | Cream | 1%+0.1% | The IBN SINA Pharmaceutical PLC. | Econazole Nitrate + Triamcinolone Acetonide | OK 
347 F Fungiseb | Cream | 1%+0.1% | Pharmik Laboratories Ltd. | Econazole Nitrate + Triamcinolone Acetonide | OK 
348 F Fungison | Cream | 1%+0.1% | Chemist Laboratories Ltd. | Econazole Nitrate + Triamcinolone Acetonide | OK 
352 R Peviderm | Cream | 1%+0.1% | Pharmasia Limited | Econazole Nitrate + Triamcinolone Acetonide | OK 
357 R Pevizen | Cream | 1%+0.1% | Zenith Pharmaceuticals Ltd. | Econazole Nitrate + Triamcinolone Acetonide | OK 
378 R Ulticort Plus | Lotion | 0.01%+0.045% | Incepta Pharmaceuticals Ltd. | Halobetasol Propionate + Tazarotene | OK 
```

## Error rate

- Sample, strict (any text that differs from the page): 2 / 40 = 5.0%. Both are Fungistat (cream, ointment): the md says strength "not shown", the page prints "N/A".
- Sample, substantive (wrong brand, generic, strength value, form or company): 0 / 40 = 0%.
- Strict rate is over 2%, so a full check was done.

## Full check (all 379 rows, all 32 pages)

- Done: yes. Every distinct generic page was fetched (32 pages, all HTTP 200) and every md row compared.
- 372 rows match the page exactly. 7 rows differ only in wording or letter case:
  - Strength "not shown" vs page "N/A" (5 rows, Triamcinolone + Neomycin + Nystatin + Gramicidin, generic 558): Fungistat Cream, Fungistat Ointment, Monacom Cream, Tetracomb Cream, Tetracomb Ointment. CSV now says `N/A` as the page does.
  - Company "Physic Pharmaceuticals Ltd." vs page "Physic pharmaceuticals ltd." (2 rows): Triamsic Ointment (generic 1103), Pevisic Cream (generic 403). CSV uses the page's text.
- No wrong brand spelling, generic, strength value, form or manufacturer found anywhere.
- Completeness: the 32 pages carry 385 rows. 379 are in the md; the other 6 are the non-skin rows the md says it skipped: Trialon and Trimcort Oral Paste (1103), and 4 Ear Drops on 520 (Genmax HC, Gentabac HC, Gento-HC, Gisin-H). No skin-applied row on those pages is missing from the md.
- Rows dropped: 0. Every md row is a skin-applied form. Duplicates: none.
- Forms in the CSV (rows): Cream 241, Ointment 116, Lotion 5, Scalp Lotion 5, Scalp Solution 4, Topical Spray 3, Scalp Ointment 2, Shampoo 1, Topical Suspension 1, Gel 1. Gel is Desotop (desonide); Topical Suspension is Dyvon Plus (betamethasone + calcipotriol); Shampoo is Nyclobate (clobetasol).

## Caveat claims in the md, checked

- Bet-A: the plain Betamethasone page (generic 1617, fetched as `medex-html/x1617.html`) lists Bet-A 0.5 mg Tablet. Confirmed.
- Intasone: the plain Hydrocortisone page (generic 575, `medex-html/x575.html`) lists Intasone as Tablet and IM/IV Injection. Confirmed.
- Momeson / Soneta nasal spray: not checked (the nasal mometasone page was not fetched). The cream/ointment rows are correct.
- Note: on MedEx "Elocon" is econazole nitrate + triamcinolone acetonide cream (Amico Laboratories), not mometasone (the international Elocon brand). Confirmed from page 403.

## Output

- `steroid-brands-verified.csv`: 379 rows. Columns: brand, generics, form, strength, company, source_url, checked_on (2026-12-12).
- `generics`: the page's generic name, lower case, split on "+", joined with ";". The MedEx route label "(Topical)" is removed (e.g. "Mometasone Furoate (Topical)" becomes `mometasone furoate`). Salt names stay as the page prints them (e.g. `neomycin sulphate`, and `neomycin sulfate` on page 479).
- Pages that could not be fetched: none.
