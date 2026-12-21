"""Static preflight for a Shopify theme converted from a design or another site. Standard library only.

  python preflight.py <theme-dir> --prefix ab-        report problems (exit 1 on any ERROR)
  python preflight.py --selfcheck                     run the built-in test

It adds to `shopify theme check`; run both. It never contacts the store, so it cannot
tell whether a linked collection exists or has active products (see references/catalog.md and store_audit.py).
"""
import json
import re
import sys
import tempfile
from pathlib import Path

DATA_DIRS = ("templates", "sections", "config")
CODE_DIRS = ("sections", "blocks", "snippets", "assets", "layout")
PLAIN_LINK = re.compile(r"^/(collections|pages|products|blogs)/")
# Physical CSS that breaks right-to-left. Logical equivalents: margin-inline-start, inset-inline-end...
PHYSICAL = re.compile(r"(?<![\w-])((?:margin|padding|border)-(?:left|right)[\w-]*(?=\s*:)|border-(?:top|bottom)-(?:left|right)-radius(?=\s*:)|text-align\s*:\s*(?:left|right)\b|(?:left|right)(?=\s*:))")
SCHEMA = re.compile(r"\{%-?\s*schema\s*-?%\}(.*?)\{%-?\s*endschema\s*-?%\}", re.S)


def load(path):
    text = path.read_text(encoding="utf-8-sig")
    return json.loads(re.sub(r"^\s*/\*.*?\*/", "", text, count=1, flags=re.S))


def strings(node, trail=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from strings(v, f"{trail}.{k}" if trail else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from strings(v, f"{trail}[{i}]")
    elif isinstance(node, str):
        yield trail, node


def names(node):
    """Schema names Shopify limits to 25 characters (sections, blocks, presets)."""
    for item in [node, *node.get("blocks", []), *node.get("presets", [])]:
        name = item.get("name")
        if isinstance(name, str) and not name.startswith("t:"):
            yield name


def ranges(node):
    for item in [node, *node.get("blocks", [])]:
        for s in item.get("settings", []):
            if s.get("type") == "range":
                yield s


def css_of(path, text):
    if path.suffix == ".css":
        return [(0, text)]
    return [(text[: m.start(1)].count("\n"), m.group(1))
            for m in re.finditer(r"\{%-?\s*(?:stylesheet|style)\s*-?%\}(.*?)\{%-?\s*end(?:stylesheet|style)", text, re.S)]


def check(theme, prefix):
    theme, out = Path(theme), []
    add = lambda level, path, msg: out.append((level, str(path.relative_to(theme)).replace("\\", "/"), msg))

    for d in DATA_DIRS:
        for path in sorted((theme / d).glob("**/*.json")):
            if path.read_bytes().startswith(b"\xef\xbb\xbf"):
                add("ERROR", path, "UTF-8 BOM: Shopify rejects it; save without BOM")
            try:
                data = load(path)
            except ValueError as e:
                add("ERROR", path, f"invalid JSON: {e}")
                continue
            if d == "config":
                continue
            for trail, value in strings(data):
                if PLAIN_LINK.match(value):
                    add("WARN", path, f"{trail} = {value}: plain path can drop the visitor's language; use shopify:/{value}")
            sections = data.get("sections") or {}
            parent = path.parent / str(data.get("parent"))
            base = (load(parent).get("sections") or {}) if data.get("parent") and parent.exists() else None
            for key in data.get("order") or []:
                if key not in sections and key not in (base or {}):
                    add("ERROR", path, f"order lists '{key}' but sections does not define it")
            for key, sec in sections.items():
                kind = sec.get("type") if isinstance(sec, dict) else None
                if kind and "/" not in kind and kind != "apps" and not (theme / "sections" / f"{kind}.liquid").exists():
                    add("ERROR", path, f"section '{key}' uses missing type '{kind}'")
            if base is not None:
                for key, sec in sections.items():
                    if key in base and "type" in sec:
                        add("ERROR", path, f"'{key}' exists in {parent.name}: a contextual template cannot repeat its type")
                    if key not in base and "type" not in sec:
                        add("ERROR", path, f"'{key}' overrides nothing: {parent.name} no longer has it")

    for d in CODE_DIRS:
        for path in sorted((theme / d).glob("*")):
            if not path.name.lstrip("_").startswith(prefix) or path.suffix not in (".liquid", ".css"):
                continue
            text = path.read_text(encoding="utf-8-sig")
            for offset, css in css_of(path, text):
                css = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group().count("\n"), css, flags=re.S)
                for i, line in enumerate(css.split("\n"), 1):
                    m = PHYSICAL.search(line)
                    if m:
                        add("WARN", path, f"line {offset + i}: physical '{m.group(1)}' will not flip for RTL")
            m = SCHEMA.search(text)
            if not m:
                continue
            try:
                schema = json.loads(m.group(1))
            except ValueError as e:
                add("ERROR", path, f"invalid schema: {e}")
                continue
            for name in names(schema):
                if len(name) > 25:
                    add("ERROR", path, f"name '{name}' is {len(name)} characters (maximum 25)")
            for s in ranges(schema):
                if "min" not in s or "max" not in s or not s.get("step", 1):
                    add("ERROR", path, f"range '{s.get('id')}' needs min, max and a step above 0")
                    continue
                stops = (s["max"] - s["min"]) / s.get("step", 1) + 1
                if stops < 3 or stops > 101:
                    add("ERROR", path, f"range '{s.get('id')}' has {stops:g} stops (allowed 3 to 101)")
    return out


def selfcheck():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for d in ("templates", "sections"):
            (root / d).mkdir()
        hero = {"name": "A name far longer than the limit", "settings": [{"type": "range", "id": "r", "min": 0, "max": 1, "step": 1},
                {"type": "range", "id": "z", "min": 0, "max": 1, "step": 0}]}
        (root / "sections/ab-hero.liquid").write_text(
            "{% stylesheet %}\n.ab { margin-left: 1px; }\n.b{text-align:left}\n.c { border-top-left-radius: 2px; }\n.ok { margin-inline-start: 1px; justify-content: left-ish; }\n{% endstylesheet %}\n"
            "{% schema %}" + json.dumps(hero) + "{% endschema %}", encoding="utf-8")
        (root / "templates/index.json").write_text(json.dumps(
            {"sections": {"hero": {"type": "ab-hero", "settings": {"link": "/pages/x"}}}, "order": ["hero", "gone"]}), encoding="utf-8")
        (root / "templates/index.context.eu.json").write_text(json.dumps(
            {"sections": {"hero": {"type": "ab-hero"}, "old": {"disabled": True}}, "order": ["hero", "old"], "parent": "index.json"}), encoding="utf-8")
        (root / "templates/page.json").write_text('{"sections":{},"order":[]}', encoding="utf-8-sig")
        text = "\n".join(m for _, _, m in check(root, "ab-"))
        for want in ("BOM", "shopify://pages/x", "lists 'gone'", "cannot repeat", "overrides nothing", "maximum 25", "2 stops", "step above 0", "margin-left"):
            assert want in text, f"missed: {want}\n{text}"
        assert text.count("will not flip") == 3 and text.count("order lists") == 1, text
    print("selfcheck ok")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--selfcheck"]:
        selfcheck()
    elif len(args) == 3 and args[1] == "--prefix" and Path(args[0]).is_dir():
        found = check(args[0], args[2])
        for level, path, msg in sorted(found):
            print(f"{level:5} {path}: {msg}")
        errors = sum(level == "ERROR" for level, _, _ in found)
        print(f"{errors} errors, {len(found) - errors} warnings")
        sys.exit(bool(errors))
    else:
        sys.exit(__doc__)
