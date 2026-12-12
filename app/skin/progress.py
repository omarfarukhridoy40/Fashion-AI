"""
DF-2: "My skin progress". The user's camera scans (DF-1) over time, per signal, in plain words and a small SVG chart.

Pure: no models. The view passes the rows of one query (newest first: measurement_version, bands, created_at).

- A trend only between scans of the same measurement_version, the latest one: numbers measured another way are not
  comparable. With fewer than two such scans and older ones present: "We changed how we measure; scan again to compare."
- The chart plots each scan's band (not seen / mild / marked) as a level. Not the raw signal values: their scales differ
  per signal and the band thresholds in skin.camera are PROVISIONAL, while the band is what the user was shown.
- Neutral words only ("a lower band", "a higher band", "the same band"): no better/worse, no medical claims (N-15).
"""

from zoneinfo import ZoneInfo

from django.utils import formats, translation
from django.utils.translation import gettext, gettext_noop

from .camera import BANDS

SIGNALS = ("oiliness", "redness", "dark_circles", "uneven_tone")
LEVEL = {band: n for n, band in enumerate(BANDS)}      # none 0, mild 1, marked 2
MAX_SCANS = 60
DHAKA = ZoneInfo("Asia/Dhaka")
_BANGLA_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")

SIGNAL_LABELS = {
    "oiliness": gettext_noop("T-zone shine"),
    "redness": gettext_noop("Redness"),
    "dark_circles": gettext_noop("Dark circles"),
    "uneven_tone": gettext_noop("Uneven tone"),
}
BAND_LABELS = {"none": gettext_noop("not seen"), "mild": gettext_noop("mild"), "marked": gettext_noop("marked")}

TEXTS = {
    "title": gettext_noop("My skin progress"),
    "intro": gettext_noop("What the camera check measured each time you scanned, in plain words. These are camera "
                          "measurements, not a medical assessment."),
    "light": gettext_noop("Light and the camera change the numbers. For a fair comparison, scan in the same place and "
                          "the same light, with the same phone."),
    "none": gettext_noop("No camera scans yet. When you use the camera check and tick the agreement at the end, its "
                         "numbers (not the photo) are kept here, so you can see changes over time."),
    "one": gettext_noop("One scan so far. After your next camera scan, you can see how each sign compares."),
    "changed": gettext_noop("We changed how we measure; scan again to compare."),
    "older_left_out": gettext_noop("Scans from before we changed how we measure are not part of this comparison."),
    "scan_link": gettext_noop("Do a camera scan"),
    "latest": gettext_noop("Your latest scan, %(date)s"),
    "trend_heading": gettext_noop("Since your first comparable scan"),
    "chart_heading": gettext_noop("Each scan, by sign"),
    "chart_title": gettext_noop("%(signal)s over %(count)s scans"),
    "chart_desc": gettext_noop("Each point is one scan, from %(first)s to %(last)s. Bottom line: not seen; middle: "
                               "mild; top: marked. The table below has the same scans."),
    "table_caption": gettext_noop("Each scan, by date"),
    "date": gettext_noop("Date"),
    "table_label": gettext_noop("Scans table"),
    "lower": gettext_noop("%(signal)s: %(first)s → %(last)s since %(date)s, a lower band."),
    "higher": gettext_noop("%(signal)s: %(first)s → %(last)s since %(date)s, a higher band."),
    "same": gettext_noop("%(signal)s: %(band)s, the same band as on %(date)s."),
    "band": gettext_noop("%(signal)s: %(band)s"),
    "back": gettext_noop("Back to your dashboard"),
}

# Chart geometry (viewBox units); the SVG scales to the card's width.
WIDTH, HEIGHT = 320, 120
PLOT_LEFT, PLOT_RIGHT = 84, 308
LEVEL_Y = {0: 88, 1: 54, 2: 20}


def digits(text):
    """Bangla digits when the language is Bangla."""
    text = str(text)
    return text.translate(_BANGLA_DIGITS) if translation.get_language() == "bn" else text


def local_date(moment):
    """A scan's date in Bangladesh time, e.g. "12 January 2026" (Bangla month and digits in Bangla)."""
    return digits(formats.date_format(moment.astimezone(DHAKA), "j F Y"))


def _band(row, signal):
    value = (row.get("bands") or {}).get(signal)
    return value if value in LEVEL else None


def band_lines(row):
    """ "T-zone shine: marked" for each known band of one scan."""
    return [gettext(TEXTS["band"]) % {"signal": gettext(SIGNAL_LABELS[s]), "band": gettext(BAND_LABELS[_band(row, s)])}
            for s in SIGNALS if _band(row, s)]


def trend_line(signal, series):
    """Plain words for one signal over (date, band) pairs, oldest first; None with fewer than two."""
    if len(series) < 2:
        return None
    (first_date, first), (_, last) = series[0], series[-1]
    words = {"signal": gettext(SIGNAL_LABELS[signal]), "date": local_date(first_date)}
    if first == last:
        return gettext(TEXTS["same"]) % dict(words, band=gettext(BAND_LABELS[last]))
    key = "lower" if LEVEL[last] < LEVEL[first] else "higher"
    return gettext(TEXTS[key]) % dict(words, first=gettext(BAND_LABELS[first]), last=gettext(BAND_LABELS[last]))


def chart(signal, rows):
    """One signal's SVG data over the scans (oldest first): points by band level, evenly spaced by scan."""
    count = len(rows)
    step = (PLOT_RIGHT - PLOT_LEFT) / (count - 1) if count > 1 else 0
    points = []
    for n, row in enumerate(rows):
        band = _band(row, signal)
        if band is not None:
            x = PLOT_LEFT + step * n if count > 1 else (PLOT_LEFT + PLOT_RIGHT) / 2
            points.append((round(x, 1), LEVEL_Y[LEVEL[band]]))
    first, last = local_date(rows[0]["created_at"]), local_date(rows[-1]["created_at"])
    label = gettext(SIGNAL_LABELS[signal])
    return {
        "key": signal,
        "label": label,
        "title": gettext(TEXTS["chart_title"]) % {"signal": label, "count": digits(len(points))},
        "desc": gettext(TEXTS["chart_desc"]) % {"first": first, "last": last},
        "points": " ".join(f"{x},{y}" for x, y in points),
        "dots": [{"x": x, "y": y} for x, y in points],
        "first": first,
        "last": last,
    }


def summarise(rows):
    """
    rows: the user's scans, newest first. Returns {"state": none | one | changed | trend, ...} with translated texts.
    """
    rows = list(rows)[:MAX_SCANS]
    summary = {"state": "none", "lines": [], "charts": [], "table": [], "latest": None, "older_left_out": False}
    if not rows:
        return summary
    latest = rows[0]
    summary["latest"] = {"heading": gettext(TEXTS["latest"]) % {"date": local_date(latest["created_at"])}, "lines": band_lines(latest)}
    comparable = [row for row in rows if row["measurement_version"] == latest["measurement_version"]]
    if len(comparable) < 2:
        summary["state"] = "one" if len(rows) == 1 else "changed"
        return summary
    summary["state"] = "trend"
    summary["older_left_out"] = len(comparable) < len(rows)
    oldest_first = list(reversed(comparable))
    for signal in SIGNALS:
        series = [(row["created_at"], _band(row, signal)) for row in oldest_first if _band(row, signal)]
        line = trend_line(signal, series)
        if line:
            summary["lines"].append(line)
        elif series:
            summary["lines"].append(gettext(TEXTS["band"]) % {"signal": gettext(SIGNAL_LABELS[signal]),
                                                              "band": gettext(BAND_LABELS[series[0][1]])})
        if series:
            summary["charts"].append(chart(signal, oldest_first))
    summary["table"] = [{"date": local_date(row["created_at"]),
                         "bands": [gettext(BAND_LABELS[_band(row, s)]) if _band(row, s) else "–" for s in SIGNALS]}
                        for row in comparable]
    return summary


def signal_names():
    """The signal labels, translated, in table order."""
    return [gettext(SIGNAL_LABELS[signal]) for signal in SIGNALS]


def band_names():
    """The band words, translated, by level (not seen, mild, marked)."""
    return [gettext(BAND_LABELS[band]) for band in BANDS]


def texts():
    """The page's fixed texts, translated."""
    return {key: gettext(value) for key, value in TEXTS.items()}
