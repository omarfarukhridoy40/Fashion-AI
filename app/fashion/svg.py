"""
FA-2: body-shape silhouettes for the picker and the result (RS-4a §4.1).
Plain SVG outlines: front view, no face, no skin tone, same height and line.
"""

# Width (out of 100) at the shoulder, bust or chest, waist and hip.
WIDTHS = {
    "w_hourglass": (40, 40, 26, 40),
    "w_triangle": (32, 32, 26, 46),
    "w_inverted_triangle": (46, 42, 32, 34),
    "w_rectangle": (38, 36, 34, 37),
    "w_oval": (36, 38, 42, 36),
    "m_trapezoid": (44, 42, 36, 36),
    "m_inverted_triangle": (50, 46, 32, 34),
    "m_rectangle": (40, 39, 38, 38),
    "m_triangle": (36, 36, 36, 44),
    "m_oval": (40, 42, 46, 40),
}
# Result shapes with no picker card are drawn as the nearest card.
NEAREST = {
    "w_diamond": "w_oval", "w_bottom_hourglass": "w_hourglass", "w_top_hourglass": "w_hourglass",
    "w_spoon": "w_triangle", "w_unclassified": "w_rectangle",
}
LEVELS = (24, 44, 70, 94)
HEM = 150


def outline(shape):
    """The polygon points of a silhouette, as an SVG points string."""
    widths = WIDTHS[NEAREST.get(shape, shape)]
    left = [(50 - w / 2, y) for w, y in zip(widths, LEVELS)]
    hip = widths[3] / 2
    points = [(45, 16)] + left + [(50 - hip + 4, HEM), (50 + hip - 4, HEM)] + [(100 - x, y) for x, y in reversed(left)] + [(55, 16)]
    return " ".join(f"{x:g},{y:g}" for x, y in points)
