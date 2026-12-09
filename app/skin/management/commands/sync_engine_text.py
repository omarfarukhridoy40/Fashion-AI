"""
I18N-2: list every user-facing sentence the skin engine can produce, as translation msgids.

The engine (logic.py, routine.py, goals.py, masks.py) stays pure and English. This
command reads those files with `ast` and writes skin/engine_msgids.py:

- PHRASES: plain sentence literals (with a space, 6+ characters), marked with
  gettext_noop so makemessages extracts them;
- PATTERNS: f-strings and "{name}" .format templates, as a msgid with %(name)s
  placeholders plus a regex that matches the English output.

skin/localize.py uses both to render engine output in the user's language at the
view/API layer. A test fails when the generated file is out of date: run
`python manage.py sync_engine_text` after changing engine wording.
"""

import ast
import re
from pathlib import Path

from django.core.management.base import BaseCommand

SKIN_DIR = Path(__file__).resolve().parents[2]
ENGINE_FILES = ("logic.py", "routine.py", "goals.py", "masks.py")
OUTPUT = SKIN_DIR / "engine_msgids.py"
_LETTER = re.compile(r"[A-Za-z]")
_FORMAT_FIELD = re.compile(r"\{(\w+)\}")
# Strings that are code, not text shown to users.
_LEADING_PUNCTUATION = re.compile(r"^[\s.,;:]+")
_SKIP = re.compile(r"^(?:[\w./-]+|[\w\s]+=.*|\W.*\W)$")


def _clean(value):
    """The sentence inside a literal: adjacent literals like ". " "Each ..." start with punctuation."""
    return _LEADING_PUNCTUATION.sub("", value).strip()


def _is_text(value):
    stripped = _clean(value)
    return " " in stripped and len(stripped) >= 6 and len(_LETTER.findall(stripped)) >= 4 and not _SKIP.match(stripped)


def _skipped_nodes(tree):
    skip = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and body and isinstance(body[0], ast.Expr) \
                and isinstance(body[0].value, ast.Constant):
            skip.add(id(body[0].value))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("debug", "info", "warning", "error", "exception"):
            skip.update(id(child) for child in ast.walk(node))
        if isinstance(node, ast.JoinedStr):
            skip.update(id(child) for child in ast.walk(node) if child is not node)
        # Regexes and dict keys used as codes are not text.
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("compile", "match", "search", "sub", "split", "fullmatch"):
            skip.update(id(child) for child in ast.walk(node))
    return skip


def _pattern(parts):
    """parts: list of str (literal) or None (a value). Returns (msgid, regex) or None."""
    literal = "".join(p for p in parts if p is not None)
    if len(_LETTER.findall(literal)) < 4 or " " not in literal.strip():
        return None
    msgid, regex, n = [], [], 0
    for part in parts:
        if part is None:
            n += 1
            msgid.append(f"%(p{n})s")
            regex.append(f"(?P<p{n}>.+?)")
        else:
            msgid.append(part.replace("%", "%%"))
            regex.append(re.escape(part))
    return "".join(msgid), "".join(regex)


def _format_pattern(value):
    parts, last = [], 0
    names = []
    for match in _FORMAT_FIELD.finditer(value):
        parts.append(value[last:match.start()])
        parts.append(None)  # _pattern escapes a literal % in the text parts
        names.append(match.group(1))
        last = match.end()
    parts.append(value[last:])
    built = _pattern(parts)
    if not built:
        return None
    msgid, regex = built
    for i, name in enumerate(names, 1):
        msgid = msgid.replace(f"%(p{i})s", f"%({name})s", 1)
        regex = regex.replace(f"(?P<p{i}>", f"(?P<{name}>", 1)
    return msgid, regex


def build_engine_text():
    phrases, patterns = set(), {}
    for name in ENGINE_FILES:
        tree = ast.parse((SKIN_DIR / name).read_text(encoding="utf-8"))
        skip = _skipped_nodes(tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr) and id(node) not in skip:
                parts = []
                for value in node.values:
                    if isinstance(value, ast.Constant):
                        parts.append(value.value)
                    elif not parts or parts[-1] is not None:
                        parts.append(None)
                built = _pattern(parts)
                if built:
                    patterns.setdefault(built[0], built[1])
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip and _is_text(node.value):
                if _FORMAT_FIELD.search(node.value):
                    built = _format_pattern(node.value)
                    if built:
                        patterns.setdefault(built[0], built[1])
                else:
                    phrases.add(_clean(node.value))
    return sorted(phrases), sorted(patterns.items())


def render_module(phrases, patterns):
    lines = [
        '"""Generated by `python manage.py sync_engine_text` (I18N-2). Do not edit by hand."""',
        "",
        "from django.utils.translation import gettext_noop",
        "",
        "PHRASES = (",
    ]
    lines += [f"    gettext_noop({phrase!r})," for phrase in phrases]
    lines += [")", "", "PATTERNS = ("]
    lines += [f"    (gettext_noop({msgid!r}), {regex!r})," for msgid, regex in patterns]
    lines += [")", ""]
    return "\n".join(lines)


class Command(BaseCommand):
    help = "Regenerate skin/engine_msgids.py from the engine's sentences (I18N-2)."

    def handle(self, *args, **options):
        phrases, patterns = build_engine_text()
        OUTPUT.write_text(render_module(phrases, patterns), encoding="utf-8", newline="\n")
        self.stdout.write(f"{len(phrases)} phrases, {len(patterns)} patterns -> {OUTPUT.name}")
