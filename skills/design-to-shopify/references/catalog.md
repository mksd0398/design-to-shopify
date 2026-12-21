# Cataloguing patterns

## 1. Decide the shape first

| Question | Rule |
|---|---|
| Is a colour a variant or a product? | Separate products when each has its own model code, page, images or specs. Variants when the client buys, stocks and prices them as one item |
| Which code identifies a product? | The one the client's ERP uses. Store it as `sku`. Keep other codes in metafields for matching |
| Handle | Slug of the model code or title plus code. Stable, unique, never translated without a reason |
| Bundles and sets | Own product with a `bundle` tag and references to its parts. Decide who manages component stock |
| Accessories and consumables | Same model with a different type; most machine metafields stay empty by design |

Write one row per conflict ("sheet says X, site says Y, we use X") so the decision is not made again in every script.

## 2. Model the richest and the poorest product
Label every fact on the richest reference page: native field, metafield, shared record or computed. Check the poorest page to see what is optional.

| Page shows | Home | Type |
|---|---|---|
| Model code, barcode, weight, origin | Native variant fields | |
| Colour siblings | `custom.siblings` | `list.product_reference` |
| Swatch, one or two tones | `custom.swatch_colors` | `list.color` |
| Colour filter | Standard `shopify.color-pattern` | metaobject list; limited to certain product categories, so keep the custom one as fallback |
| Spec table | `custom.tech_specs` | `json`: groups → rows `{key, label, value}` |
| A fact shoppers filter by | One typed metafield each | text, list of text, number, boolean or metaobject reference |
| Feature, award, document, video | Metaobject + list reference | |
| Icon and label on the card | Metaobject (label, icon) + list reference, maximum 3 shown | |
| Breadcrumb parent | Collection metafield `custom.parent` | `collection_reference` |
| Badge | Text with fixed choices, or tags with a prefix | sale and sold out are computed, not stored |

**A JSON spec table cannot be filtered or compared by number.** Duplicate the few facts that must filter into typed metafields, written by the same import from the same source value.

Translation affects the type: text, rich text, JSON, link and file metafields translate; numbers, booleans, dates, measurements and references do not. Tags never translate, so never show a tag to shoppers.

## 3. Pipeline
Separate stages, each with a saved file, so any stage reruns without repeating the ones before.

```
fetch → raw/<id>.json        cached, never fetched twice
map   → sheet_map.json       sheet row ↔ source record ↔ store product
build → records.json         clean, Shopify-ready, no API calls, asserts inside
defs  → definitions          idempotent
load  → import_state.json    {key: {id, ok, error}}, resumable
enrich→ files, metaobjects, references (second pass, needs every product to exist)
verify→ counts + field-by-field read-back
```

**Small catalogue (about 100 rows), sheet only:** skip `fetch` and `map`. Keep build, a sample of 5, load, verify. Shopify's CSV import is enough when there are no metaobjects, references or repeated updates.

### Matching a client sheet to a catalogue
1. Normalise both sides: case, spaces, dots, slashes, packaging suffixes (`EX:1`), leading zeros lost by Excel, barcodes shown as `8.0E+12`.
2. Match in order: exact SKU, normalised model code, barcode. Never by title alone.
3. Report **matched / ambiguous / sheet only / store only**. Two rows sharing a barcode, or a model code that points to a different product, is a client question; leave it in draft.
4. Read the sheet for meaning, not only columns: merged cells, hidden rows, section headings used as categories, two prices without labels.

### Who wins per field

| Field | Source |
|---|---|
| Which products exist, price, compare-at, stock, barcode | Client sheet |
| Title | Client sheet, unless they approve the brand's display name |
| Specs, features, images, documents | Brand source, language-checked |
| Badges, promotions, warranty, legal | Client only |

### Cleaning rules
- Decode entities, trim, collapse repeated units (`50 / 60 HzHz`) and repeated values (`2.60000,2.6`).
- `"true"`/`"Yes"` → boolean; numeric text → number; keep model codes as text.
- Drop placeholders (`TEST`, `Unspecified`, `XX%`) and values in the wrong language.
- Resolve labels at import, so Liquid prints instead of translating keys.
- Remove links to the source domain from every rendered field.
- Video field: accept only a real video id. Source systems store internal codes there.

### Writing
- `productSet` upserts by handle in one call. It **replaces** lists it receives, media included, so do not resend media on an update.
- Batch 1: 5 products of different types, read back field by field. Batch 2: 20-30, reviewed on the storefront. Then all.
- Relations (siblings, accessories, complementary) go last, when all ids exist.
- Media from a URL is asynchronous. Poll the status, list `FAILED`, retry once, then report.
- Check limits before planning: file size for PDFs, files and metaobject counts, filter count.
- Save old values before any bulk change (price, stock, status) so it can be undone.
- **Archive, do not delete.** Products missing essentials stay draft with the reason written down.

### `ACTIVE` is not visible
A product also has to be published to the Online Store channel, and so do collections. Publishing needs its own scope. `onlineStoreUrl` shows it for products, with one trap seen in practice: behind the storefront password it can be empty for **every** product, including ones the storefront serves. If all are empty, open a product page or check the channel in admin before reporting anything as unpublished.

## 4. Collections and navigation
- Tag every product with its category **and all ancestors** (`cat:coffee`, `cat:coffee-machines`, `cat:automatic`), then make one automated collection per tag. Parents fill themselves and nothing is maintained by hand.
- Store the parent in a metafield and build breadcrumbs by climbing it, with a depth limit.
- Union pages (kettles and toasters) are a collection with OR rules.
- Small ranges and series are filters, not collections, unless marketing needs a page.
- Fix handles before building menus. If two spellings are in use, pick one and redirect the other.
- `productsCount` was seen to include draft and archived products: a collection can report 53 and show nothing. It can also lag after creation. Check the active members:

```graphql
query($h: String!) {
  collectionByIdentifier(identifier: { handle: $h }) {
    title
    productsCount { count }
    products(first: 250) { nodes { status onlineStoreUrl } }
  }
}
```

`scripts/store_audit.py` runs this for every collection linked from the theme. For zero active products, tell the owner and let them choose: hide the tile, retarget it, or keep it until stock arrives.

## 5. Filters, search, recommendations
- Filters are switched on in Search & Discovery; metafield definitions need storefront access. Each shows only in collections where products carry values. Limits when checked: 25 filters, and none in collections above 5,000 products.
- Clean the value list before enabling a filter: one spelling, one case, no junk.
- Related products are automatic. Complementary products are chosen, either in the app or by writing the `shopify--discovery--product_recommendation.complementary_products` metafield. Sold-out ones do not show, so set more than you need.

## 6. Verify and hand over

| Check | Look for |
|---|---|
| Totals by status against the sheet | Every sheet row accounted for |
| Fill rate per metafield **within the product type that should have it** | 46 of 50 machines, not 46 of 400 products |
| Duplicates | SKU, barcode, handle; titles shared by variants are fine |
| Gaps | No image, no description, zero price, no barcode |
| Media | None failed or still processing |
| Links | No source-site URL in descriptions, metafields or metaobjects |

Give the client an exception list with handle, problem and who must act. Mark test prices and stock so they can all be found and replaced before launch, and only add them with the owner's approval.
