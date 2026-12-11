# Vendored fonts (GR-1 share cards)

| File | Font | Licence | Source |
|---|---|---|---|
| NotoSansBengali-Variable.ttf | Noto Sans Bengali (variable: wdth, wght) | SIL Open Font License 1.1, OFL-NotoSansBengali.txt | github.com/google/fonts, ofl/notosansbengali |
| NotoSans-Variable.ttf | Noto Sans (variable: wdth, wght) | SIL Open Font License 1.1, OFL-NotoSans.txt | github.com/google/fonts, ofl/notosans |

Fetched on 10 December 2026, unmodified. Bangla needs complex shaping: Pillow uses libraqm, which loads the
system fribidi library (installed in the Dockerfile and in CI). Without it, cards fall back to English text.
