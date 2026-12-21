# Recipe: from mockup HTML to an editable section

[assets/example-hero.liquid](../assets/example-hero.liquid) is a complete section that follows it. Copy it, change the prefix, adapt.

## Input: what a mockup gives you

```html
<section class="hero" style="background-image:url(hero.jpg);padding-left:64px">
  <h1>Winter offers</h1>
  <p>Save on selected machines</p>
  <a class="btn" href="/offers.html">Shop now</a>
</section>
```

## Steps
1. **Name the band** as an editor would: "Hero", not "Winter offers".
2. **Separate** what a merchant changes (image, mobile image, text, link, tone, height) from design rules (type scale, spacing, radius). Merchant → settings. Rules → tokens.
3. **Repeated items → blocks** with `{{ block.shopify_attributes }}` (blocks only: there is no `section.shopify_attributes`). Fixed one-offs → settings.
4. **Background image → real image**: `image_url | image_tag` with `widths`, `sizes` and intrinsic dimensions, inside a box with `aspect-ratio`. Add a separate mobile image through `<picture>` when the crop differs.
5. **Heading level is a setting.** The same section will be first on one page and fifth on another.
6. **Priority follows position**: eager and high only when `section.index == 1`, otherwise lazy.
7. **Blank-safe**: each optional element is wrapped in `!= blank`, and a button needs both label and link.
8. **Links**: `url` setting, stored as `shopify://collections/<handle>` in JSON so it resolves per language.
9. **Preset** so it can be added in the editor; names at most 25 characters; ranges with 3 to 101 stops (`preflight.py` checks both).
10. Add it to `templates/<type>.json` under a stable readable key (`hero_main`, not `section_8fj2`). Translation keys contain that key, so renaming it later orphans the translations.

```json
{ "sections": { "hero_main": { "type": "ab-example-hero", "settings": {
      "title": "Winter offers", "heading_tag": "h1",
      "button_label": "Shop now", "button_link": "shopify://collections/offers" } } },
  "order": ["hero_main"] }
```

## Setting types

| Content | Type |
|---|---|
| Heading with emphasis | `inline_richtext` (output unescaped) |
| Plain label | `text` (output with `escape`) |
| Paragraphs | `richtext` |
| Link | `url` |
| Product or collection | `product`, `collection`, `product_list`, `collection_list` |
| Text that must be translated | any of the text types above; confirm `html` and `liquid` in the translation export before relying on them |

## Mapping common mockup parts

| Mockup | Shopify build |
|---|---|
| `<div class="card">` × 6 | One section, `card` blocks, scroll-snap row or grid |
| Tabs built with script | Section or product blocks; `details` where tabs are not essential |
| `<svg>` pasted everywhere | One icon snippet for interface icons; metaobject file for data icons |
| Star rating text | A reviews app's metafield, or nothing. Never static stars |
| "Only 3 left" | Inventory from the variant, or nothing |
| Newsletter `<form>` | Native customer form or Shopify Forms block |
| Map, video, chat iframe | Facade that loads on click |
| Sticky header offset in px | The theme's header-height variable |
