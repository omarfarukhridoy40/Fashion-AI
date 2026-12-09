# RS-4d: Seasonal capsules for the Needs Planner

Research task RS-4d, input to the Fashion v1 "Needs Planner" (motto: buy less, buy right).
Written 10 December 2026. Research only: no code was changed.

**How to read the confidence labels.** High = a primary source states it directly, or I read the number on the shop's own live site. Medium = a secondary summary, news report or third-party listing states it. Low = a single non-authoritative source or my own inference. **PROVISIONAL** = no source found; the value is my estimate and must be checked before launch.

**Price snapshot.** Live prices were read on 10 December 2026 from the shops' own search pages or search APIs (Yellow and Bata via their Shopify search, Easy, Richman and Kay Kraft via their WooCommerce search pages, Daraz via its catalogue search JSON). Prices change with sales and Eid. Treat every range as a band, not a quote.

---

## 1. Summary

- Use **three app seasons**: winter (Nov–Feb), summer (Mar–May), monsoon (Jun–Oct). This matches Dhaka's climate data and how people actually shop. November goes into winter so the planner suggests warm wear *before* the cold arrives (🟨 owner decision).
- **Seven personas** cover the market: student, office (men), office (women), creative/casual, modest/hijab wearer, homemaker, frequent traveller. Gender presentation is a separate filter (men, women, any).
- The capsule list has **52 items**. Each item has a quantity, a life in years and wears per year, so cost per wear (CPW) is a pure calculation: `CPW = price / (life_years × wears_per_year)`.
- Budget prices come from Daraz and market reports; mid prices from Yellow, Easy, Richman, Kay Kraft and Bata; premium from Aarong, Yellow's top line, Richman blazers and Bata's premium lines. About half the rows have a live price source; the rest are PROVISIONAL.
- **Cost per wear works as a nudge.** A 2025 study (six online experiments) found CPW labels shift people toward better-quality clothes, most of all for everyday wear. WRAP estimates that 9 extra months of active use cuts a garment's carbon, water and waste footprints by 20–30%.
- **Eleven shop search URL patterns were verified** to return product results for a query on 10 December 2026. Three more are listed as unverified. All links are *search* links, never product claims.

---

## 2. Bangladesh seasons for clothing

### 2.1 Evidence

| Finding | Source | Confidence |
|---|---|---|
| Dhaka has a tropical wet and dry climate driven by the monsoon. About 80% of the 1,854 mm yearly rain falls May–September. | [Climate of Dhaka (Wikipedia, BMD normals)](https://en.wikipedia.org/wiki/Climate_of_Dhaka) | Medium |
| Dhaka average highs run from about 26 °C in January to about 36 °C in April. Average lows run from about 15 °C in January to about 27 °C in June. | [Weather Atlas: Dhaka](https://www.weather-atlas.com/en/bangladesh/dhaka-climate) | Medium |
| Relative humidity in Dhaka averages about 62–83%, highest July–September. | [Climate of Dhaka (Wikipedia)](https://en.wikipedia.org/wiki/Climate_of_Dhaka), [Weather Atlas](https://www.weather-atlas.com/en/bangladesh/dhaka-climate) | Medium |
| Rain is rare October/November to April. June and July are the wettest months. | [Weather2Travel: Dhaka](https://www.weather2travel.com/bangladesh/dhaka/climate) | Medium |
| The north is much colder than Dhaka. Tetulia (Panchagarh) holds the national record low of 2.6 °C (8 Jan 2018). Season lows of 4.5–8 °C are reported most winters. Cold peaks in January. | [Daily Star: Tetulia lowest](https://www.thedailystar.net/environment/weather/news/tetulia-records-seasons-lowest-temperature-84-degrees-celsius-3775271), [TBS: Panchagarh 6.8 °C](https://www.tbsnews.net/bangladesh/panchagarh-shivers-seasons-lowest-68degc-1329956), [Financial Express: 7.3 °C Tentulia](https://today.thefinancialexpress.com.bd/print/temp-drops-to-seasons-low-at-73c-in-tentulia-1736532106) | Medium |
| Cold-wave bands (mild 8–10 °C, moderate 6–8 °C, severe below 6 °C) are reported in news; sources disagree on the cut-offs. | [Daily Star: cold wave](https://www.thedailystar.net/environment/weather/news/biting-cold-wave-sweeps-northern-and-coastal-regions-mercury-drops-4075246) | Low |
| Warm-clothes markets start selling in November, before the cold. | [Dhaka Courier: warm clothes sales rise](https://dhakacourier.com.bd/news/Business/Sale-of-warm-clothes-on-rise-in-Dhaka’s-makeshift-shops-as-winter-arrives/7692) | Medium |
| I found no BMD page I could read that defines the official four-season calendar. | none | UNVERIFIED |

### 2.2 `seasons` table (recommended)

| season_key | months (numbers) | dhaka_climate | clothing_focus |
|---|---|---|---|
| winter | 11, 12, 1, 2 | Dry. Highs 26–29 °C, lows 13–19 °C; mornings and nights cool. North can drop to 3–8 °C in cold waves. Low humidity. | Layers over normal clothes: sweater or cardigan, light jacket, shawl or chador, muffler. Closed shoes. Heavier fabrics like denim are fine. |
| summer | 3, 4, 5 | Very hot. Highs 33–36 °C, lows 21–26 °C. Humid, pre-monsoon storms from April. | Light, loose, breathable cotton and lawn. Light colours. Sandals. Sun cover (umbrella, cap). Enough pieces to change after sweating. |
| monsoon | 6, 7, 8, 9, 10 | Hot and very humid (around 80%). Heavy rain June–September, waterlogged streets. Highs 31–32 °C. October drier. | Quick-dry fabrics, dark colours that hide splashes, rain-safe footwear, umbrella, raincoat for rickshaw and bike users. Avoid leather and heavy denim on rain days. |

**Rule for code:** `season_for(month)` is a lookup on this table. Every month 1–12 belongs to exactly one season. A user in the north (Rangpur, Rajshahi divisions) can get a "cold north" flag that raises the priority of warm layers; that flag is optional and PROVISIONAL.

---

## 3. Personas

There are no market studies that segment Bangladeshi clothing buyers this way; the personas below are my proposal, based on the garments sold by the shops in §5 and everyday dress codes (Low).

### 3.1 `personas` table

| persona_key | label | gender_presentation (men, women, any) | description |
|---|---|---|---|
| student | Student | any | University or college student. Small budget, campus and coaching, many washes. Casual western wear plus kurti or three-piece. |
| office_men | Office worker (men) | men | Desk job with a smart-casual or formal dress code. Formal shirts, trousers, leather shoes; panjabi on Fridays and events. |
| office_women | Office worker (women) | women | Desk job. Three-piece or kurti with trousers; some wear saree. Needs neat, washable, repeatable outfits. |
| creative | Creative / casual | any | Freelancer, startup or media worker with a relaxed dress code. Casual shirts, fatua, T-shirts, kurti, jeans. |
| modest | Modest / hijab wearer | women | Wears hijab and loose, long clothes; often an abaya or borka outside. Can be student or working. |
| homemaker | Homemaker | women | Mostly at home and local errands. Comfortable home wear, three-piece or saree outside, a few festive pieces. |
| traveller | Frequent traveller | any | Travels between districts or abroad for work. Needs packable, quick-dry, wrinkle-tolerant pieces and one warm layer. |

**Rule for code:** a user picks one persona and one gender presentation. An item matches when its `personas` contains the persona (or is `all`) and its `gender_presentation` is `any` or equals the user's. Men and women personas filter themselves; `any` personas use the user's gender choice.

---

## 4. Capsule items

### 4.1 Column meanings

- `qty_needed`: how many a person needs for that season to rotate comfortably. Owning fewer is a gap.
- `life_years`: typical life with normal use and machine or hand wash (PROVISIONAL for every row: no wear-life study for Bangladesh was found; see §6).
- `wears_per_year`: wears of **one piece** per year, counting only its seasons, assuming the user owns `qty_needed`.
- Prices are BDT per piece (per pair for footwear). `budget` = Daraz, New Market, Bangabazar, footpath. `mid` = Yellow, Easy, Richman, Kay Kraft, Bata standard lines. `premium` = Aarong, Yellow formal lines, Le Reve, Bata premium (Hush Puppies, Comfit). Where §4.3 gives no source for a row, its prices are PROVISIONAL.
- `modest_friendly` = yes when the item covers arms and legs, is loose, and suits the modest persona as worn. Saree is "no" because the strict modest persona usually avoids it.
- `priority`: 1 = core (recommend first), 2 = useful, 3 = nice to have.
- Seasons use `winter`, `summer`, `monsoon`. `all` in personas means every persona that matches the gender presentation.

### 4.2 `capsule_items` table

| item_key | label | category | gender_presentation | seasons | personas | qty_needed | life_years | wears_per_year | budget_bdt | mid_bdt | premium_bdt | modest_friendly | priority | search_terms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tshirt_cotton | Cotton T-shirt | top | any | winter,summer,monsoon | student,creative,traveller | 4 | 1.5 | 50 | 150-450 | 1100-1600 | 1800-3000 | no | 1 | cotton t-shirt |
| polo_shirt | Polo shirt | top | men | winter,summer,monsoon | student,office_men,creative,traveller | 3 | 2 | 40 | 250-750 | 1550-2100 | 2500-3500 | no | 2 | polo shirt men |
| formal_shirt | Formal shirt, full sleeve | top | men | winter,summer,monsoon | office_men | 5 | 2 | 40 | 430-750 | 1250-2200 | 2500-3500 | yes | 1 | formal shirt men full sleeve |
| casual_shirt | Casual shirt (check or solid) | top | men | winter,summer,monsoon | student,creative,traveller | 3 | 2 | 35 | 430-750 | 1700-2200 | 2500-3200 | yes | 2 | casual shirt men cotton |
| vest_genji | Cotton vest (genji) | top | men | summer,monsoon | all | 4 | 1 | 50 | 100-250 | 300-600 | 600-900 | yes | 2 | gents cotton vest genji |
| thermal_inner | Thermal inner / warm vest | top | any | winter | all | 1 | 3 | 30 | 300-700 | 800-1500 | 1500-2500 | yes | 3 | thermal inner wear |
| long_dress | Long dress (western) | top | women | summer,monsoon | student,creative | 1 | 2 | 25 | 600-1200 | 2700-4000 | 4000-6000 | yes | 3 | long dress women |
| house_maxi | House dress / maxi (home) | top | women | winter,summer,monsoon | all | 3 | 1.5 | 90 | 300-600 | 800-1500 | 1500-2500 | yes | 1 | cotton maxi house dress |
| kurti | Kurti / tunic | top | women | winter,summer,monsoon | student,office_women,creative,traveller,modest | 3 | 2 | 40 | 300-450 | 1200-2500 | 2500-3500 | yes | 1 | kurti cotton |
| chinos | Chinos / gabardine trousers | bottom | men | winter,summer,monsoon | student,office_men,creative,traveller | 3 | 2.5 | 50 | 550-600 | 1450-2500 | 2800-4200 | yes | 1 | gabardine chinos pant men |
| formal_trouser | Formal trousers | bottom | men | winter,summer,monsoon | office_men | 2 | 3 | 50 | 550-900 | 1800-3200 | 3200-4500 | yes | 2 | formal trouser men |
| jeans | Jeans | bottom | any | winter,summer | student,creative,traveller | 2 | 3 | 50 | 350-750 | 1400-2900 | 2900-4400 | yes | 2 | jeans pant |
| quick_dry_trouser | Quick-dry trousers | bottom | any | summer,monsoon | student,creative,traveller | 1 | 2 | 50 | 400-800 | 1500-2500 | 2500-3500 | yes | 3 | quick dry trouser |
| ethnic_trouser | Salwar / palazzo / ethnic pants | bottom | women | winter,summer,monsoon | student,office_women,creative,modest,traveller | 3 | 2 | 50 | 300-600 | 1200-1900 | 1900-3000 | yes | 1 | palazzo salwar pant women |
| leggings | Leggings | bottom | women | winter,summer,monsoon | student,creative,modest | 2 | 1 | 60 | 150-400 | 600-1000 | 1000-1500 | yes | 3 | leggings women cotton |
| sweater | Sweater / cardigan | outer | any | winter | all | 2 | 4 | 30 | 550-1500 | 1500-2500 | 2500-4500 | yes | 1 | sweater cardigan |
| jacket_light | Light jacket (quilted, bomber or denim) | outer | any | winter | student,office_men,creative,traveller | 1 | 4 | 50 | 700-1600 | 2700-4500 | 4500-8000 | yes | 1 | winter jacket |
| hoodie | Hoodie / sweatshirt | outer | any | winter | student,creative,traveller | 1 | 3 | 35 | 500-1000 | 2200-3500 | 3500-5000 | yes | 2 | hoodie sweatshirt |
| blazer | Blazer | outer | men | winter | office_men | 1 | 5 | 25 | 2000-2500 | 2900-3500 | 5800-7500 | yes | 3 | blazer men |
| shawl_chador | Shawl / chador (warm) | outer | any | winter | all | 1 | 5 | 50 | 250-900 | 1500-1900 | 2500-6000 | yes | 1 | shawl chador winter |
| women_cardigan_long | Long cardigan / shrug | outer | women | winter | office_women,modest,student | 1 | 3 | 40 | 500-1000 | 1500-2200 | 2500-3500 | yes | 2 | long cardigan women |
| abaya | Abaya / borka | outer | women | winter,summer,monsoon | modest | 2 | 3 | 100 | 670-1550 | 1600-3000 | 3000-6000 | yes | 1 | abaya borka |
| panjabi_cotton | Cotton panjabi (everyday, Friday) | traditional | men | winter,summer,monsoon | all | 3 | 2 | 30 | 280-750 | 1000-3300 | 2400-5500 | yes | 1 | cotton panjabi men |
| panjabi_festive | Festive panjabi (Eid, wedding) | traditional | men | winter,summer,monsoon | all | 1 | 3 | 6 | 800-1500 | 3000-5500 | 5500-9000 | yes | 2 | embroidered panjabi eid |
| pajama_panjabi | Pajama for panjabi | traditional | men | winter,summer,monsoon | all | 2 | 2 | 30 | 250-500 | 800-1500 | 1500-2500 | yes | 2 | panjabi pajama men |
| fatua | Fatua | traditional | men | summer,monsoon | student,creative,traveller | 2 | 2 | 35 | 300-550 | 1700-2300 | 2300-3500 | no | 2 | fatua men |
| lungi | Lungi (home) | traditional | men | winter,summer,monsoon | all | 3 | 1.5 | 100 | 160-380 | 400-800 | 900-1500 | yes | 1 | lungi cotton |
| koti | Koti (vest over panjabi) | traditional | men | winter | all | 1 | 4 | 20 | 500-900 | 1500-2500 | 2500-4500 | yes | 3 | koti panjabi vest |
| three_piece_daily | Three-piece / salwar kameez, daily (cotton or lawn) | traditional | women | winter,summer,monsoon | student,office_women,creative,modest,homemaker | 4 | 2 | 30 | 690-1100 | 2100-4000 | 5000-9600 | yes | 1 | cotton three piece salwar kameez |
| three_piece_festive | Three-piece, festive | traditional | women | winter,summer,monsoon | all | 1 | 3 | 5 | 1100-2500 | 4000-8000 | 8000-11100 | yes | 2 | embroidered three piece eid |
| saree_cotton | Cotton saree (daily, office) | traditional | women | winter,summer,monsoon | office_women,homemaker,creative | 2 | 4 | 12 | 850-1350 | 2400-4800 | 5000-15000 | no | 2 | cotton saree tangail |
| saree_festive | Festive saree (jamdani, silk) | traditional | women | winter,summer,monsoon | office_women,homemaker,creative | 1 | 8 | 3 | 1500-3000 | 5000-10000 | 10000-50000 | no | 3 | jamdani silk saree |
| blouse_petticoat | Saree blouse + petticoat | traditional | women | winter,summer,monsoon | office_women,homemaker,creative | 2 | 2 | 25 | 300-700 | 800-1500 | 1500-3000 | no | 2 | readymade blouse petticoat |
| winter_three_piece | Winter three-piece (khaddar, linen or wool blend) | traditional | women | winter | student,office_women,modest,homemaker | 2 | 3 | 25 | 900-1800 | 2500-4500 | 5000-8000 | yes | 2 | winter three piece khaddar |
| orna | Orna / dupatta | accessory | women | winter,summer,monsoon | all | 3 | 2 | 40 | 110-380 | 600-1500 | 2000-4500 | yes | 1 | orna dupatta |
| hijab | Hijab / scarf | accessory | women | winter,summer,monsoon | modest | 5 | 1.5 | 50 | 150-700 | 700-1200 | 1200-2500 | yes | 1 | hijab scarf |
| hijab_cap | Hijab under-cap | accessory | women | winter,summer,monsoon | modest | 3 | 1 | 90 | 80-200 | 200-400 | 400-700 | yes | 2 | hijab inner cap |
| niqab_gloves | Niqab / hand gloves / socks set | accessory | women | winter,summer,monsoon | modest | 2 | 1.5 | 80 | 150-400 | 400-800 | 800-1500 | yes | 3 | niqab hand gloves set |
| muffler_cap | Muffler and knit cap | accessory | any | winter | all | 1 | 4 | 40 | 100-300 | 600-1200 | 1200-2500 | yes | 3 | muffler winter cap |
| belt | Leather belt | accessory | men | winter,summer,monsoon | student,office_men,creative | 1 | 3 | 200 | 200-500 | 800-1500 | 1500-3000 | yes | 2 | leather belt men |
| socks | Socks (per pair) | accessory | any | winter,summer,monsoon | student,office_men,office_women,traveller | 5 | 1 | 50 | 50-120 | 150-300 | 300-600 | yes | 2 | cotton socks |
| sun_cap | Sun cap / hat | accessory | any | summer | student,traveller,creative | 1 | 2 | 60 | 150-400 | 500-900 | 900-1500 | yes | 3 | cap hat |
| sandal_everyday | Everyday sandal / chappal | footwear | any | winter,summer,monsoon | all | 1 | 1.5 | 200 | 300-800 | 1000-2000 | 2300-4500 | yes | 1 | sandal |
| slippers_home | Rubber slippers (home, bathroom) | footwear | any | winter,summer,monsoon | all | 1 | 1 | 300 | 100-300 | 400-800 | 800-1100 | yes | 1 | rubber slipper |
| formal_shoe_men | Formal leather shoes | footwear | men | winter,summer,monsoon | office_men | 1 | 3 | 180 | 1000-1500 | 2000-3500 | 5000-9000 | yes | 1 | formal leather shoe men |
| loafers | Casual loafers | footwear | men | winter,summer | office_men,creative | 1 | 2 | 120 | 600-1200 | 1500-2500 | 3500-8000 | yes | 3 | loafer men |
| sneakers | Sneakers | footwear | any | winter,summer | student,creative,traveller | 1 | 2 | 150 | 600-1200 | 1300-2000 | 3000-4500 | yes | 1 | sneakers |
| women_flats | Women's closed flats / pumps | footwear | women | winter,summer,monsoon | office_women,student,modest | 1 | 1.5 | 180 | 500-900 | 1300-2300 | 3000-4500 | yes | 1 | women flat shoe pump |
| rain_footwear | Rain-safe sandal or clogs (PVC, EVA) | rain | any | monsoon | all | 1 | 2 | 100 | 180-650 | 600-900 | 2000-2700 | yes | 1 | rain sandal clogs waterproof |
| umbrella | Folding umbrella | rain | any | summer,monsoon | all | 1 | 2 | 80 | 170-580 | 600-1000 | 1000-1500 | yes | 1 | folding umbrella |
| raincoat | Raincoat (two-piece or long) | rain | any | monsoon | student,office_men,office_women,traveller,creative | 1 | 2 | 40 | 200-800 | 1700-2500 | 2500-4000 | yes | 2 | raincoat |
| bag_rain_cover | Backpack rain cover | rain | any | monsoon | student,traveller | 1 | 2 | 40 | 120-300 | 300-600 | 600-1000 | yes | 3 | backpack rain cover |

52 rows. Rows with a live or reported price in §4.3 are marked there; every other price cell is PROVISIONAL.

### 4.3 Price evidence (what the table is based on)

| Item group | Observed prices (BDT) | Source | Confidence |
|---|---|---|---|
| Panjabi, budget | Daraz search: 195–750, middle half 279–459. Footpath Eid stalls 300–1,500, embroidered 800–1,500. | [Daraz search](https://www.daraz.com.bd/catalog/?q=panjabi) (read 10 Dec 2026), [Dhaka Tribune: Baitul Mukarram footpath](https://www.dhakatribune.com/bangladesh/dhaka/377000/bustling-shopping-on-baitul-mukarram-s-footpaths) | High (live) / Medium |
| Panjabi, mid | Yellow 1,795–3,295 (formal 5,495). Kay Kraft 995–1,895. Easy 2,250–3,250. Blucheez 948–5,795. | Shop search pages, 10 Dec 2026 | High |
| Panjabi, premium | Aarong about 2,400–8,650 (scraped listing, date unknown). Upscale houses 4,500 to far above 50,000. | [Hugging Face product dataset (Aarong listings)](https://huggingface.co/datasets/Melikshah/products), [Prothom Alo: panjabis up to Tk 500,000](https://en.prothomalo.com/bangladesh/50k92vkawt) | Medium / Low |
| Shirts, polo, T-shirts | Daraz gents shirt 149–2,292 (middle half 429–750); polo 150–2,173. Yellow shirt 1,695–2,195, polo 1,695–2,495, T-shirt 1,095–1,595. Richman shirt 790–3,250, polo 1,550–3,450. Easy shirt 1,490–2,490. | Daraz, Yellow, Richman, Easy search, 10 Dec 2026 | High |
| Trousers and jeans | Daraz gabardine 360–1,098 (middle half 549–599); jeans 240–2,031. Yellow chinos 2,195–2,595, jeans 2,495–4,395, formal trouser 3,195. Richman chinos 1,074–4,190, jeans 920–3,791. | Same, 10 Dec 2026 | High |
| Fatua | Daraz 299–1,399 (middle half 499–550). Yellow 1,695–2,295. | Same | High |
| Lungi | Daraz 162–1,350 (middle half 220–375). Mid and premium bands PROVISIONAL. | Daraz, 10 Dec 2026 | High (budget only) |
| Sweaters | Daraz 252–2,734. Yellow 1,795–2,195. Easy 1,490–2,480. New local sweaters 1,000–1,500; used imported 300–600 (Jan 2025). | Shop search; [Financial Express: warm attire sales](https://today.thefinancialexpress.com.bd/print/warm-attire-sales-peak-this-winter-1735926715) | High / Medium |
| Jackets and blazers | Yellow jackets 3,395–5,295, hoodies 2,295–3,495. Easy 3,480–3,860. Richman jacket 690–4,791, blazer 2,550–7,450. Blucheez jacket 1,298–7,990. Local blazer 2,000–2,500 (Jan 2025). New Market Chinese jacket 1,600 (older report). | Shop search; [Financial Express](https://today.thefinancialexpress.com.bd/print/warm-attire-sales-peak-this-winter-1735926715); [Daily Star: warm clothes market](https://www.thedailystar.net/city/news/warm-clothes-market-heats-mercury-drops-1845334) | High / Medium |
| Shawl | Daraz 248–2,199 (middle half 356–896). Yellow acrylic shawl 1,495–1,895. | Daraz, Yellow, 10 Dec 2026 | High |
| Three-piece | Daraz 359–1,088 (most about 690). Yellow lawn 4,995–9,595, formal 11,095, two-piece 3,495–3,795. Kay Kraft salwar sets 2,115–3,795. Guide: casual 1,500–4,000. | Daraz, Yellow, Kay Kraft; [ULA buying guide](https://www.ula.com.bd/category/home-and-lifestyle-womens-and-girls-fashion) | High / Low |
| Kurti | Daraz 250–1,250 (middle half 299–450). Kay Kraft 1,195–2,395. Yellow 2,195–2,795. | Same, 10 Dec 2026 | High |
| Ethnic pants | Yellow ethnic pants 1,895. Other bands PROVISIONAL. | Yellow | High (one point) |
| Saree | Daraz 423–2,772 (middle half 849–1,350). Kay Kraft 2,395–4,995. Yellow printed cotton 4,795. Old Dhaka 500–10,000. Silk, muslin, jamdani 5,000 to over 50,000. | Daraz, Kay Kraft, Yellow; [Dhaka Tribune: Eid shopping](https://www.dhakatribune.com/bangladesh/dhaka/375791/eid-shopping-in-dhaka-rising-prices-reshape); [ULA guide](https://www.ula.com.bd/category/home-and-lifestyle-womens-and-girls-fashion) | High / Medium / Low |
| Orna, hijab, abaya | Daraz orna 109–1,999 (middle half 249–375); hijab 149–1,784 (middle half 332–686); abaya 670–2,990 (middle half 1,149–1,550). Mid and premium PROVISIONAL. | Daraz, 10 Dec 2026 | High (budget only) |
| Footwear | Bata sandals 999–2,699; women's chappals 599–2,499; Floatz rain clogs and thongs 699–799; Scholl rain sandal 2,699; sneakers 1,299–4,499; formal shoes 1,350–8,999; loafers 599–14,999; Comfit 3,499–4,499; Hush Puppies flip-flop 1,099. Daraz sandal median 1,932; "rain boot" 178–2,719. | [Bata search](https://www.batabd.com/search?q=sandal), Daraz, 10 Dec 2026 | High |
| Rain gear | Daraz umbrella 169–1,535 (middle half 289–579); raincoat 39–798 (many sub-100 items are disposable ponchos, excluded). Bata raincoat 1,699–2,499. | Daraz, Bata, 10 Dec 2026 | High |

Note on price spread: the same garment can cost 10× more at a premium house than on Daraz. Fabric and stitching quality vary as widely. The planner should show the tier the user chose, not the cheapest number.

---

## 5. Shop search links

### 5.1 How they were checked

On 10 December 2026 I requested each pattern with a test query (panjabi, saree or sandal) and a browser User-Agent. **verified = yes** means the page returned HTTP 200 and listed products matching the query in the HTML or in the shop's search JSON. Path-style templates need the query encoded as one path segment (`urllib.parse.quote(q, safe="")`); query-string templates use `quote_plus`. Yellow and Bata return 403 to clients without a browser User-Agent; real browsers are fine.

### 5.2 `shops` table

| shop_key | name | search_url_template | verified (yes/no) | categories |
|---|---|---|---|---|
| daraz | Daraz | `https://www.daraz.com.bd/catalog/?q={q}` | yes | all; budget tier; footwear; rain gear |
| yellow | Yellow | `https://www.yellowclothing.net/search?q={q}` | yes | men, women, ethnic, winter, mid–premium |
| bata | Bata Bangladesh | `https://www.batabd.com/search?q={q}` | yes | footwear, rain footwear, raincoat |
| apex | Apex Footwear | `https://apex4u.com/search/{q}` | yes | footwear |
| lereve | Le Reve | `https://www.lerevecraze.com/search/{q}` | yes | men, women, ethnic, mid–premium |
| richman | Richman | `https://richmanbd.com/?s={q}&post_type=product` | yes | men: shirts, chinos, jeans, blazers, jackets |
| easy | Easy Fashion | `https://easyfashion.com.bd/?s={q}&post_type=product` | yes | men: shirts, polo, panjabi, jeans, winter |
| kaykraft | Kay Kraft | `https://www.kaykraft.com/?s={q}&post_type=product` | yes | ethnic: saree, three-piece, kurti, panjabi |
| sailor | Sailor | `https://sailor.clothing/shop?search={q}` | yes | men, women, ethnic |
| blucheez | Blucheez | `https://blucheez.fashion/search?q={q}` | yes | men: jeans, shirts, polo, panjabi, jackets |
| othoba | Othoba | `https://othoba.com/ts/search/{q}?t=t&q={q}` | yes | marketplace: all |
| aarong | Aarong | `https://www.aarong.com/bgd/search?q={q}` | no | ethnic, saree, panjabi, shawl, premium |
| ecstasy | Ecstasy | `https://ecstasybd.com/?page=search&q={q}` | no | men, women, premium casual |
| infinity | Infinity Mega Mall | `https://infinitymegamall.com/` (search pattern not found) | no | men, women, ethnic |

Notes:
- **Aarong**: the route loads (HTTP 200) but results render in the browser, so I could not confirm products from the HTML. Check it by hand in a browser before enabling.
- **Ecstasy**: the site's search form posts to `?page=search`. The GET pattern above loads but did not show matching products. Unverified.
- **Infinity**: `/search?q=`, `/search?keyword=` and `/search/{q}` all returned 404. Link to the home page or leave it out.
- **New Market, Bangabazar, Bashundhara City**: physical markets with no search. Show them as "also try in person" text with no link.

**Rule for code:** the app builds a link from `search_terms` and a shop template only. It never claims a product, price or stock. Store `verified` and a `last_checked` date in the DB; a management command can re-check templates monthly (HTTP 200 and the query word in the body).

---

## 6. Cost per wear and "buy less, buy right"

### 6.1 Evidence

| Finding | Source | Confidence |
|---|---|---|
| Showing cost per wear made shoppers prefer higher-quality clothing even at a higher upfront price. The effect was strongest for everyday wear and when CPW could be compared across items or against a category average. Six online experiments; Psychology & Marketing, 2025. | [University of Bath press release](https://www.bath.ac.uk/announcements/labelling-clothes-with-cost-per-wear-could-curb-fast-fashion-shows-research/) | Medium (press release; full paper not read) |
| The same study warns that many people still choose cheaper items because they cannot afford the upfront cost, and that CPW measures durability only, not ethics or fibre. | Same | Medium |
| Extending a garment's active life by 9 months cuts its carbon, water and waste footprints by about 20–30% each (WRAP, UK, 2013 data). A scenario where only half of clothes get the extension gives 4–10%. | [WRAP: clothing design for longevity](https://wrap.org.uk/content/clothing-design-for-longevity), [Havering council Love Your Clothes leaflet](https://www.havering.gov.uk/downloads/file/71/love-your-clothes-leaflet), [letsrecycle: WRAP durability](https://letsrecycle.com/news/wrap-promotes-clothing-durability-actions) | Medium |
| Clothing utilisation (average wears before disposal) fell 36% worldwide in about 15 years to 2016, while clothing production roughly doubled. | [Ellen MacArthur Foundation, A New Textiles Economy (2017)](https://www.ellenmacarthurfoundation.org/a-new-textiles-economy), via [Just Style](https://www.just-style.com/news/systemic-change-needed-to-tackle-wasteful-fashion/) | Medium |
| A UK survey of 2,000 women found an item is worn about 7 times on average. | [World Economic Forum (2016)](https://www.weforum.org/stories/industries-in-depth/ken-the-barbie-versus-fast-fashion) | Low (survey reported second-hand) |
| Proposed minimum wear targets: shirts and blouses 40, T-shirts 45, trousers and dresses 70, jumpers and hoodies 85, jackets and coats 100. Attributed to the EU; I could not find the EU source. | [Outlook India / PTI (2026)](https://www.outlookindia.com/international/how-much-clothing-is-too-much-the-maths-behind-having-a-sustainable-wardrobe-2) | Low |
| No study of garment life or wear frequency in Bangladesh was found. | none | UNVERIFIED |

**Sanity check of the table:** with `life_years × wears_per_year`, a formal shirt gets 80 lifetime wears, a T-shirt 75, chinos 125, a sweater 120 and a light jacket 200. All are above the proposed minimums above, so the targets are reachable, not padded. The life and wear numbers are still PROVISIONAL.

### 6.2 Principles to put in the product

1. **Fill gaps before adding variety.** Recommend only items where `owned < qty_needed` for the current or next season.
2. **Core first.** Priority 1 items before 2 before 3.
3. **Versatile first.** Prefer items that cover more seasons and more of the user's occasions (an item in three seasons beats an item in one).
4. **Show CPW, not just price.** Show CPW in the user's tier and, where it helps, the tier above, e.g. "Tk 2,400 ÷ 100 wears = Tk 24 per wear".
5. **Fit the climate.** Cotton, lawn and linen for summer; quick-dry and dark colours for monsoon; no leather or heavy denim on rain days (Low: own inference, consistent with §2).
6. **Never push above budget.** Stay inside the chosen tier. Mention the next tier only when its CPW is clearly lower.
7. **Care extends life.** Short care tips (wash cold, dry in shade, store woollens dry) support WRAP's "longer use" finding.

### 6.3 Suggested pure-Python rule (sketch)

```
gap        = max(0, qty_needed - owned)          # 0 means skip the item
season_fit = 1.0 if current season in seasons else 0.6 if next season in seasons else 0
cpw        = mid_of(tier_range) / (life_years * wears_per_year)
score      = (4 - priority) * (gap / qty_needed) * season_fit * (1 + 0.1 * len(seasons))
next_item  = highest score; ties broken by lower cpw
```

All inputs come from DB rows (`capsule_items`, `seasons`, `personas`, `shops`); the function takes plain dicts and imports no models, like `skin/logic.py`. The weights are PROVISIONAL and should be tuned with a small test corpus.

---

## 7. Open questions

1. Should November map to winter (buy ahead) or stay a separate transition month? 🟨
2. Should northern districts get a "cold north" flag that raises warm-layer priority? Needs a district or division field. 🟨
3. Is a strict modest persona enough, or do we also need "modest but wears saree"? Saree is marked not modest-friendly.
4. Should budget-tier links point only to Daraz, or also to Othoba, given seller quality varies on marketplaces?
5. Do we show premium-tier CPW to budget users, or only their own tier?
6. Which shops need a written OK before we link to them (brand use, affiliate terms)?
7. Kids, school uniforms and wedding outfits are out of scope here. Confirm that.
8. Aarong is the best-known premium brand, but its search link is unverified. Check by hand, or leave it out at launch?

## 8. PROVISIONAL list

- Every `life_years` and `wears_per_year` value (no Bangladesh wear-life data).
- The November → winter mapping and the "cold north" flag.
- The persona set (my proposal, no segmentation study).
- Prices with no live source in §4.3: vest_genji, thermal_inner, long_dress (budget, premium), house_maxi, quick_dry_trouser, leggings, women_cardigan_long, koti, pajama_panjabi, winter_three_piece, blouse_petticoat, saree_festive (budget), hijab_cap, niqab_gloves, muffler_cap, belt, socks, sun_cap, bag_rain_cover, slippers_home (budget), formal_shoe_men (budget), loafers (budget), sneakers (budget), women_flats (budget), formal_trouser (budget, premium), sweater, jacket_light, hoodie and shawl premium bands, abaya, hijab, orna and lungi mid and premium bands, ethnic_trouser budget and premium, fatua premium, T-shirt premium, polo, shirt and chinos premium bands.
- Aarong premium bands (from a third-party scrape of unknown date).
- The scoring weights in §6.3.
- The modest_friendly yes/no calls for men's items (the concept mainly serves the women's modest persona).

## 9. Sources

Climate and seasons
- Climate of Dhaka (Wikipedia, BMD normals): https://en.wikipedia.org/wiki/Climate_of_Dhaka
- Weather Atlas, Dhaka: https://www.weather-atlas.com/en/bangladesh/dhaka-climate
- Weather2Travel, Dhaka: https://www.weather2travel.com/bangladesh/dhaka/climate
- Daily Star, Tetulia season's lowest: https://www.thedailystar.net/environment/weather/news/tetulia-records-seasons-lowest-temperature-84-degrees-celsius-3775271
- Daily Star, cold wave north and coast: https://www.thedailystar.net/environment/weather/news/biting-cold-wave-sweeps-northern-and-coastal-regions-mercury-drops-4075246
- TBS, Panchagarh 6.8 °C: https://www.tbsnews.net/bangladesh/panchagarh-shivers-seasons-lowest-68degc-1329956
- Financial Express, Tentulia 7.3 °C: https://today.thefinancialexpress.com.bd/print/temp-drops-to-seasons-low-at-73c-in-tentulia-1736532106
- Dhaka Courier, warm clothes sales: https://dhakacourier.com.bd/news/Business/Sale-of-warm-clothes-on-rise-in-Dhaka’s-makeshift-shops-as-winter-arrives/7692

Prices
- Daraz catalogue search (read 10 Dec 2026): https://www.daraz.com.bd/catalog/?q=panjabi (and the same pattern for the other items)
- Yellow search (read 10 Dec 2026): https://www.yellowclothing.net/search?q=panjabi
- Bata search (read 10 Dec 2026): https://www.batabd.com/search?q=sandal
- Richman search (read 10 Dec 2026): https://richmanbd.com/?s=chinos&post_type=product
- Easy Fashion search (read 10 Dec 2026): https://easyfashion.com.bd/?s=panjabi&post_type=product
- Kay Kraft search (read 10 Dec 2026): https://www.kaykraft.com/?s=saree&post_type=product
- Blucheez search (read 10 Dec 2026): https://blucheez.fashion/search?q=jeans
- Aarong listings in a public product dataset: https://huggingface.co/datasets/Melikshah/products
- Financial Express, warm attire sales (Jan 2025): https://today.thefinancialexpress.com.bd/print/warm-attire-sales-peak-this-winter-1735926715
- Daily Star, warm clothes market: https://www.thedailystar.net/city/news/warm-clothes-market-heats-mercury-drops-1845334
- Dhaka Tribune, Eid shopping prices: https://www.dhakatribune.com/bangladesh/dhaka/375791/eid-shopping-in-dhaka-rising-prices-reshape
- Dhaka Tribune, Baitul Mukarram footpath: https://www.dhakatribune.com/bangladesh/dhaka/377000/bustling-shopping-on-baitul-mukarram-s-footpaths
- Prothom Alo, panjabis up to Tk 500,000: https://en.prothomalo.com/bangladesh/50k92vkawt
- ULA women's fashion guide: https://www.ula.com.bd/category/home-and-lifestyle-womens-and-girls-fashion

Shop search patterns (all checked 10 Dec 2026)
- https://www.daraz.com.bd/catalog/?q=panjabi
- https://www.yellowclothing.net/search?q=panjabi
- https://www.batabd.com/search?q=sandal
- https://apex4u.com/search/sandal
- https://www.lerevecraze.com/search/panjabi
- https://richmanbd.com/?s=panjabi&post_type=product
- https://easyfashion.com.bd/?s=panjabi&post_type=product
- https://www.kaykraft.com/?s=saree&post_type=product
- https://sailor.clothing/shop?search=panjabi
- https://blucheez.fashion/search?q=jeans
- https://othoba.com/ts/search/panjabi?t=t&q=panjabi
- https://www.aarong.com/bgd/search?q=panjabi (unverified)
- https://ecstasybd.com/?page=search&q=panjabi (unverified)
- https://infinitymegamall.com/ (no search pattern found)

Cost per wear and sustainability
- University of Bath, cost-per-wear labelling study (2025): https://www.bath.ac.uk/announcements/labelling-clothes-with-cost-per-wear-could-curb-fast-fashion-shows-research/
- WRAP, clothing design for longevity: https://wrap.org.uk/content/clothing-design-for-longevity
- Havering council, Love Your Clothes leaflet (WRAP figures): https://www.havering.gov.uk/downloads/file/71/love-your-clothes-leaflet
- letsrecycle, WRAP promotes clothing durability: https://letsrecycle.com/news/wrap-promotes-clothing-durability-actions
- Ellen MacArthur Foundation, A New Textiles Economy: https://www.ellenmacarthurfoundation.org/a-new-textiles-economy
- Just Style, systemic change needed (EMF figures): https://www.just-style.com/news/systemic-change-needed-to-tackle-wasteful-fashion/
- World Economic Forum, Ken the Barbie versus fast fashion: https://www.weforum.org/stories/industries-in-depth/ken-the-barbie-versus-fast-fashion
- Outlook India / PTI, maths of a sustainable wardrobe: https://www.outlookindia.com/international/how-much-clothing-is-too-much-the-maths-behind-having-a-sustainable-wardrobe-2
