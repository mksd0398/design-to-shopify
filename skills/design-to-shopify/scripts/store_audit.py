"""Read-only store audit for a converted theme. Standard library only; it never writes to the store.

  python store_audit.py <theme-dir>      exit 1 when a problem is found
  python store_audit.py --selfcheck      offline test

Environment: SHOPIFY_STORE (name.myshopify.com), SHOPIFY_ACCESS_TOKEN, optional SHOPIFY_API_VERSION.
Scopes: read_products, and read_content for pages. The token is never printed.

It checks links, links inside rich text, and collection/product/page pickers in templates and section
groups (not menus; collection publication is not readable here, check it in admin): the collection exists and has an active,
published product; the product is active and published; the page is published. Then catalogue totals.
While the storefront password is on, Shopify can return no onlineStoreUrl for any product. When no active
product has one, publication is reported as unknown instead of as a failure.
"""
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

LINK = re.compile(r"""(?:^|href=["'])(?:shopify:/)?/(collections|products|pages)/([^/?#"'\s]+)""")
PICKERS = {"collection": "collections", "collection_list": "collections", "product": "products", "product_list": "products", "page": "pages"}
SCHEMA = re.compile(r"\{%-?\s*schema\s*-?%\}(.*?)\{%-?\s*endschema\s*-?%\}", re.S)
COLLECTION = """query($h:String!,$c:String){collectionByIdentifier(identifier:{handle:$h}){
  products(first:250,after:$c){pageInfo{hasNextPage endCursor} nodes{status onlineStoreUrl}}}}"""
PRODUCT = "query($h:String!){productByIdentifier(identifier:{handle:$h}){status onlineStoreUrl}}"
PAGE = "query($q:String!){pages(first:10,query:$q){nodes{handle isPublished}}}"
CATALOG = """query($c:String){products(first:100,after:$c){pageInfo{hasNextPage endCursor}
  nodes{handle status onlineStoreUrl featuredMedia{id} variants(first:100){nodes{sku price}}}}}"""


def gql(query, variables):
    url = "https://%s/admin/api/%s/graphql.json" % (os.environ["SHOPIFY_STORE"], os.environ.get("SHOPIFY_API_VERSION", "2026-10"))
    body = json.dumps({"query": query, "variables": variables}).encode()
    for attempt in range(6):
        req = urllib.request.Request(url, data=body, headers={
            "Content-Type": "application/json", "X-Shopify-Access-Token": os.environ["SHOPIFY_ACCESS_TOKEN"]})
        try:
            with urllib.request.urlopen(req, timeout=60) as res:
                data = json.load(res)
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                sys.exit(f"HTTP {e.code} from the Admin API: check store, token and API version")
            data = {"errors": f"HTTP {e.code}"}
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            data = {"errors": f"HTTP connection failed: {e}"}
        if not data.get("errors"):
            return data["data"]
        if "THROTTLED" not in json.dumps(data["errors"]) and "HTTP" not in json.dumps(data["errors"]):
            break
        time.sleep(2 * (attempt + 1))
    sys.exit("Admin API error: " + json.dumps(data["errors"])[:400])


def pickers(theme):
    """{setting id: kind} for ids that are a collection, product or page picker in every schema that uses them"""
    seen = {}
    def walk(node):
        if isinstance(node, dict):
            if "id" in node and "type" in node:
                seen.setdefault(node["id"], set()).add(PICKERS.get(node["type"]))
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    for path in [*Path(theme).glob("sections/*.liquid"), *Path(theme).glob("blocks/*.liquid")]:
        if m := SCHEMA.search(path.read_text(encoding="utf-8-sig")):
            walk(json.loads(m.group(1)))
    return {i: next(iter(kinds)) for i, kinds in seen.items() if len(kinds) == 1 and None not in kinds}


def links(theme):
    """{(kind, handle): first place it is used}"""
    found, picker = {}, pickers(theme)
    def add(kind, handle, where):
        handle = urllib.parse.unquote(handle)
        if handle and handle != "all" and "{" not in handle:
            found.setdefault((kind, handle), where)
    def walk(node, where, kind=None):
        if isinstance(node, dict):
            for k, v in node.items():
                if k in ("sections", "blocks") and isinstance(v, dict):
                    for key, child in v.items():
                        walk(child, f"{where} > {key}")
                else:
                    walk(v, where, picker.get(k))
        elif isinstance(node, list):
            for v in node:
                walk(v, where, kind)
        elif isinstance(node, str):
            hits = LINK.findall(node)
            for hit in hits:
                add(*hit, where)
            if kind and not hits:
                add(kind, node, where)
    for path in sorted([*Path(theme).glob("templates/**/*.json"), *Path(theme).glob("sections/*.json")]):
        walk(json.loads(re.sub(r"^\s*/\*.*?\*/", "", path.read_text(encoding="utf-8-sig"), count=1, flags=re.S)), path.name)
    return found


def link_problem(kind, handle, query=gql, published=True):
    """published=False skips the Online Store check (unknown behind a storefront password)."""
    if kind == "pages":
        hits = [p for p in query(PAGE, {"q": f"handle:{handle}"})["pages"]["nodes"] if p["handle"] == handle]
        return "missing" if not hits else None if hits[0]["isPublished"] else "not published"
    if kind == "products":
        p = query(PRODUCT, {"h": handle})["productByIdentifier"]
        return "missing" if not p else p["status"].lower() if p["status"] != "ACTIVE" else None if p["onlineStoreUrl"] or not published else "not on the Online Store"
    cursor, total = None, 0
    while True:
        c = query(COLLECTION, {"h": handle, "c": cursor})["collectionByIdentifier"]
        if not c:
            return "missing"
        page = c["products"]
        total += len(page["nodes"])
        if any(p["status"] == "ACTIVE" and (p["onlineStoreUrl"] or not published) for p in page["nodes"]):
            return None
        if not page["pageInfo"]["hasNextPage"]:
            return f"no active{', published' if published else ''} product ({total} in total)"
        cursor = page["pageInfo"]["endCursor"]


def catalogue(query=gql):
    status, gaps, skus, cursor = {}, {}, {}, None
    while True:
        page = query(CATALOG, {"c": cursor})["products"]
        for p in page["nodes"]:
            status[p["status"]] = status.get(p["status"], 0) + 1
            if p["status"] != "ACTIVE":
                continue
            variants = p["variants"]["nodes"]
            for problem, hit in (("not on the Online Store", not p["onlineStoreUrl"]), ("no image", not p["featuredMedia"]),
                                 ("zero price", any(float(v["price"]) == 0 for v in variants)), ("no SKU", any(not v["sku"] for v in variants))):
                if hit:
                    gaps.setdefault(problem, []).append(p["handle"])
            for v in variants:
                if v["sku"]:
                    skus.setdefault(v["sku"], []).append(p["handle"])
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    duplicates = [f"{sku} ({', '.join(h)})" for sku, h in skus.items() if len(h) > 1]
    if duplicates:
        gaps["duplicate SKU"] = duplicates
    known = len(gaps.get("not on the Online Store", [])) < status.get("ACTIVE", 0)
    if not known:
        gaps.pop("not on the Online Store", None)
    return status, gaps, known


def selfcheck():
    page = lambda nodes: {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": nodes}
    live, draft = {"status": "ACTIVE", "onlineStoreUrl": "x"}, {"status": "DRAFT", "onlineStoreUrl": None}
    fake = lambda nodes: lambda q, v: {"collectionByIdentifier": nodes is not None and {"products": page(nodes)}}
    assert link_problem("collections", "a", fake([draft, live])) is None
    assert "no active" in link_problem("collections", "a", fake([draft]))
    assert link_problem("collections", "a", fake(None)) == "missing"
    item = lambda h, price: {**live, "handle": h, "featuredMedia": None, "variants": {"nodes": [{"sku": "S1", "price": price}]}}
    status, gaps, known = catalogue(lambda q, v: {"products": page([item("a", "0.00"), item("b", "5.00")])})
    assert known
    hidden = {**item("c", "5.00"), "onlineStoreUrl": None}
    assert catalogue(lambda q, v: {"products": page([hidden])})[2] is False
    assert catalogue(lambda q, v: {"products": page([hidden, item("a", "1.00")])})[1]["not on the Online Store"] == ["c"]
    behind_password = [{"status": "ACTIVE", "onlineStoreUrl": None}]
    assert link_problem("collections", "a", fake(behind_password), published=False) is None
    assert link_problem("collections", "a", fake(behind_password)) is not None
    assert status == {"ACTIVE": 2} and gaps["zero price"] == ["a"] and "duplicate SKU" in gaps and len(gaps["no image"]) == 2
    assert LINK.findall("shopify://pages/x") == LINK.findall("/pages/x?a=1#b") == [("pages", "x")]
    with tempfile.TemporaryDirectory() as tmp:
        for d in ("templates", "sections"):
            (Path(tmp) / d).mkdir()
        schema = {"settings": [{"type": "collection", "id": "collection"}, {"type": "product_list", "id": "picks"}]}
        (Path(tmp) / "sections/ab.liquid").write_text("{% schema %}" + json.dumps(schema) + "{% endschema %}", encoding="utf-8")
        (Path(tmp) / "templates/index.json").write_text(json.dumps({"sections": {"hero": {"type": "ab", "settings": {
            "collection": "c1", "picks": ["p1", "{{ closest.product }}"], "link": "shopify://collections/%D9%82",
            "text": '<p><a href="/pages/x">x</a></p>'}}}, "order": ["hero"]}), encoding="utf-8")
        assert links(tmp) == {(k, h): "index.json > hero" for k, h in (
            ("collections", "c1"), ("products", "p1"), ("collections", "\u0642"), ("pages", "x"))}, links(tmp)
    print("selfcheck ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selfcheck"]:
        selfcheck()
        sys.exit()
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit(__doc__)
    if not (os.environ.get("SHOPIFY_STORE") and os.environ.get("SHOPIFY_ACCESS_TOKEN")):
        sys.exit("Set SHOPIFY_STORE and SHOPIFY_ACCESS_TOKEN first")
    status, gaps, known = catalogue()
    bad = 0
    used = links(sys.argv[1])
    for (kind, handle), where in sorted(used.items()):
        problem = link_problem(kind, handle, published=known)
        if problem:
            bad += 1
            print(f"LINK  /{kind}/{handle}: {problem}  [{where}]")
    print(f"{len(used)} link targets checked, {bad} with problems")
    if not known:
        print("publication: unknown, no active product has an onlineStoreUrl (storefront password on, or nothing published)")
    print("products:", ", ".join(f"{n} {s.lower()}" for s, n in sorted(status.items())))
    for problem, handles in sorted(gaps.items()):
        print(f"ACTIVE, {problem}: {len(handles)}  e.g. {'; '.join(handles[:5])}")
    sys.exit(bool(bad or gaps))
