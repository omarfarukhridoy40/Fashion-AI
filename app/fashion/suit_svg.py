"""
FA-10: the 2D suit picture as SVG layers. Pure (no Django, no models).

Every variant is drawn once with a data-when rule such as
"breasting=single;buttons=two,three"; static/fashion/suit.js shows the layers
whose rules match the form, so clicking an option changes the picture. The
server marks the same layers visible for the saved or suggested design, so the
picture is right without JavaScript too. Only numbers and fixed strings go
into the markup; colours are checked against a #RRGGBB pattern.
"""

import re

HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
FALLBACK_HEX = "#1F2A44"
LINE = "#00000040"
SHIRT, TIE, BUTTON, BUTTON_EDGE = "#F4F1EA", "#6D2431", "#3A2E26", "#E9E2D6"
CUTS = {   # shoulder tip, shoulder drop, waist x, hem y, hem x, open quarters
    "british": {"sx": 40, "sy": 40, "drop": 10, "wx": 52, "hem": 204, "hx": 48, "quarter": 0},
    "roman": {"sx": 42, "sy": 43, "drop": 9, "wx": 54, "hem": 196, "hx": 50, "quarter": 6},
    "neapolitan": {"sx": 45, "sy": 48, "drop": 7, "wx": 55, "hem": 188, "hx": 52, "quarter": 14},
}
STANCE = {"one": 132, "two": 118, "three": 98, "three_roll_two": 108}     # V depth (y) by button count
DOUBLE_STANCE = 112
BUTTON_Y = {"one": [132], "two": [118, 146], "three": [98, 120, 142], "three_roll_two": [106, 124, 146]}
LAPEL_X = {"slim": 80, "medium": 75, "wide": 70}
BREAK_HEM = {"none": 252, "quarter": 254, "half": 256}


def safe_hex(value):
    return value if isinstance(value, str) and HEX.match(value) else FALLBACK_HEX


def shade(value, factor=0.82):
    """A darker tone of a #RRGGBB colour, for lapels and sleeves."""
    value = safe_hex(value)
    channels = [int(value[index:index + 2], 16) for index in (1, 3, 5)]
    return "#" + "".join(f"{max(0, min(255, round(channel * factor))):02X}" for channel in channels)


def _pts(points):
    return " ".join(f"{x:g},{y:g}" for x, y in points)


def _mirror(points):
    return [(200 - x, y) for x, y in points]


def _poly(points, role=None, fill=None, stroke=None):
    attrs = f'points="{_pts(points)}"'
    return _shape("polygon", attrs, role, fill, stroke)


def _path(d, role=None, fill="none", stroke=None, width=1):
    return _shape("path", f'd="{d}"', role, fill, stroke, width)


def _shape(tag, attrs, role, fill, stroke, width=0.8):
    parts = [f"<{tag} {attrs}"]
    if role:
        parts.append(f'data-role="{role}"')
    if fill:
        parts.append(f'fill="{fill}"')
    if stroke:
        parts.append(f'stroke="{stroke}" stroke-width="{width:g}"')
    return " ".join(parts) + "/>"


def _circle(x, y, r=2.6, fill=BUTTON):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" stroke="{BUTTON_EDGE}" stroke-width="0.7"/>'


def _layer(when, items):
    return {"when": when, "items": items}


def _stances():
    """(when, V depth) for every front: single by button count, and double."""
    for buttons, depth in STANCE.items():
        yield {"breasting": ["single"], "buttons": [buttons]}, depth
    yield {"breasting": ["double_6x2"]}, DOUBLE_STANCE


def front_layers():
    layers = []
    for brk, hem in BREAK_HEM.items():
        legs = [(64, 150), (99, 150), (97, hem), (70, hem)]
        items = [_poly(legs, "cloth"), _poly(_mirror(legs), "cloth")]
        if brk == "half":
            fold = f"M70,{hem - 5} Q83,{hem - 2} 97,{hem - 5}"
            items += [_path(fold, stroke=LINE), _path(f"M130,{hem - 5} Q117,{hem - 2} 103,{hem - 5}", stroke=LINE)]
        layers.append(_layer({"trouser_break": [brk]}, items))
    shoe = [(66, 255), (98, 255), (99, 262), (58, 262), (60, 257)]
    layers.append(_layer({}, [_poly(shoe, "shoe"), _poly(_mirror(shoe), "shoe")]))
    for cut, c in CUTS.items():
        body = [(86, 28), (c["sx"], c["sy"]), (c["sx"] - 2, c["sy"] + c["drop"]), (c["wx"], 120), (c["hx"], c["hem"])]
        sleeve = [(c["sx"], c["sy"]), (c["sx"] - 2, c["sy"] + c["drop"]), (c["sx"] - 8, c["hem"] - 14), (c["sx"] + 8, c["hem"] - 12),
                  (c["sx"] + 12, c["sy"] + 24)]
        outline = body + list(reversed(_mirror(body)))
        items = [_poly(outline, "cloth", stroke=LINE), _poly(sleeve, "shade", stroke=LINE), _poly(_mirror(sleeve), "shade", stroke=LINE)]
        layers.append(_layer({"cut": [cut]}, items))
    for when, depth in _stances():
        shirt = [_poly([(86, 28), (114, 28), (100, depth)], fill=SHIRT),
                 _poly([(97, 31), (103, 31), (104, depth - 6), (100, depth + 2), (96, depth - 6)], fill=TIE)]
        layers.append(_layer(when, shirt))
        waistcoat = [_poly([(86, 56), (114, 56), (100, depth)], "shade")]
        waistcoat += [_circle(100, y, 1.8) for y in (66, 78, 90) if y < depth - 4]
        layers.append(_layer(dict(when, pieces=["three"]), waistcoat))
        for width, ox in LAPEL_X.items():
            shapes = {
                "notch": [(86, 28), (82, 40), (78, 44), (81, 47), (ox - 3, 47), (ox, 62), (100, depth)],
                "peak": [(86, 28), (82, 40), (80, 43), (ox - 8, 40), (ox - 2, 50), (ox, 62), (100, depth)],
            }
            for lapel, points in shapes.items():
                layers.append(_layer(dict(when, lapel=[lapel], lapel_width=[width]),
                                     [_poly(points, "shade", stroke=LINE), _poly(_mirror(points), "shade", stroke=LINE)]))
            curve = f"M86,28 Q{ox - 4},38 {ox},62 Q{ox + 4},{(62 + depth) / 2:g} 100,{depth} Z"
            curve_r = f"M114,28 Q{204 - ox},38 {200 - ox},62 Q{196 - ox},{(62 + depth) / 2:g} 100,{depth} Z"
            layers.append(_layer(dict(when, lapel=["shawl"], lapel_width=[width]),
                                 [_path(curve, "shade", fill=None, stroke=LINE), _path(curve_r, "shade", fill=None, stroke=LINE)]))
    for cut, c in CUTS.items():
        hem, quarter = c["hem"], c["quarter"]
        for buttons, depth in STANCE.items():
            left = f"M100,{depth} L100,{hem - 18} Q100,{hem} {100 - quarter},{hem}"
            right = f"M100,{depth} L100,{hem - 18} Q100,{hem} {100 + quarter},{hem}"
            layers.append(_layer({"cut": [cut], "breasting": ["single"], "buttons": [buttons]},
                                 [_path(left, stroke=LINE, width=1.2), _path(right, stroke=LINE, width=1.2)]))
        layers.append(_layer({"cut": [cut], "breasting": ["double_6x2"]}, [_path(f"M114,{DOUBLE_STANCE} L114,{hem}", stroke=LINE, width=1.2)]))
    for buttons, ys in BUTTON_Y.items():
        circles = [_circle(100, y, 2.2 if (buttons == "three_roll_two" and index == 0) else 2.6) for index, y in enumerate(ys)]
        layers.append(_layer({"breasting": ["single"], "buttons": [buttons]}, circles))
    layers.append(_layer({"breasting": ["double_6x2"]}, [_circle(x, y) for y in (112, 134, 156) for x in (89, 111)]))
    flap = [(56, 150), (82, 150), (82, 158), (56, 158)]
    pockets = {
        "flap": [_poly(flap, "shade", stroke=LINE), _poly(_mirror(flap), "shade", stroke=LINE), _path("M120,80 L134,80", stroke=LINE, width=1.6)],
        "jetted": [_path("M57,153 L81,153", stroke=LINE, width=1.6), _path("M119,153 L143,153", stroke=LINE, width=1.6),
                   _path("M120,80 L134,80", stroke=LINE, width=1.6)],
        "patch": [_poly([(56, 146), (82, 146), (82, 170), (56, 170)], fill="none", stroke=LINE),
                  _poly([(118, 146), (144, 146), (144, 170), (118, 170)], fill="none", stroke=LINE),
                  _poly([(119, 72), (133, 72), (133, 88), (119, 88)], fill="none", stroke=LINE)],
    }
    for kind, items in pockets.items():
        layers.append(_layer({"pockets": [kind]}, items))
    return layers


def back_layers():
    """A small back view for the vents."""
    back = [(20, 8), (60, 8), (72, 16), (66, 92), (14, 92), (8, 16)]
    layers = [_layer({}, [_poly(back, "cloth", stroke=LINE)])]
    vents = {"double": [_path("M24,92 L24,74", stroke=LINE, width=1.4), _path("M56,92 L56,74", stroke=LINE, width=1.4)],
             "single": [_path("M40,92 L40,72", stroke=LINE, width=1.4)], "none": []}
    for vent, items in vents.items():
        layers.append(_layer({"vents": [vent]}, items))
    return layers


def visible(when, design):
    return all(design.get(group) in values for group, values in when.items())


def when_attr(when):
    return ";".join(f"{group}={','.join(values)}" for group, values in when.items())


def render(layers, design, cloth, shoe):
    """SVG inner markup: every layer, hidden unless it matches `design`; cloth and shoe colours filled in."""
    cloth, shoe = safe_hex(cloth), safe_hex(shoe)
    fills = {"cloth": cloth, "shade": shade(cloth), "shoe": shoe}
    out = []
    for layer in layers:
        markup = "".join(layer["items"])
        for role, colour in fills.items():
            markup = markup.replace(f'data-role="{role}"', f'data-role="{role}" fill="{colour}"')
        hidden = "" if visible(layer["when"], design) else ' display="none"'
        attr = f' data-when="{when_attr(layer["when"])}"' if layer["when"] else ""
        out.append(f"<g{attr}{hidden}>{markup}</g>")
    return "".join(out)
