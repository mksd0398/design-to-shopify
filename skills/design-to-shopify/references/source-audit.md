# Auditing the source

Goal: a written spec good enough that nobody needs to reopen the source to build a component.

## 1. Page types, not pages

Group URLs by template using the sitemap, navigation and footer. Hundreds of URLs normally reduce to: home, collection, product, search, cart, content page, support, campaign, article, legal, 404. Pick 2-3 samples per type: the richest, the poorest, and an odd one (a bundle, an accessory, a sold-out product).

Record for each type: reference URL, sections top to bottom, which data feeds each, and what changes between samples. **What changes between samples is data; what stays is template.**

## 2. What each kind of source gives you

| | Live website | Claude design / HTML mockup | Both |
|---|---|---|---|
| Trust it for | Real content, breakpoints, states, data shape | Layout, tokens, intent | Design for look, site for content |
| Missing | Clean structure; its framework and scripts are noise | Real data, edge cases, most states, often mobile and RTL | A rule for conflicts: write one in the brief |
| First trap | Different design per locale; content that loads by script | Everything looks finished because the data is perfect | Building half of each |

### Live website
- Compare locale versions first. A country site may be catalogue-only (no price or cart) while another has commerce UI. Name the reference per page type if they differ.
- Server HTML is not the whole page. Read it, then the rendered DOM, then the network responses. Product data often sits in an embedded JSON state or an API response, which is a better source of field names and types than scraped text.
- Request pages one at a time, about one second apart, only what you need, and cache what you fetched. Respect the site's terms and robots rules. Do not work around bot protection.
- A URL can answer 200 with no product on it. Check for the record, not the status.
- Never hotlink media. With rights cleared, upload to Shopify Files and reference `shopify://shop_images/<file>`.

### Claude design or exported HTML
Treat it as a high-fidelity picture with convenient CSS values:
1. Split the file into bands and list components; repeated markup is one component with N blocks.
2. Pull tokens from `:root` and count repeated literal values; near-duplicates (`#13183a` / `#14193b`) are one token.
3. List each hardcoded string, price, image and link, and give it a home from the SKILL.md table.
4. List what the design does **not** show and settle it before coding: mobile, tablet, hover, focus, loading, error, empty, sold out, sale price, long text, missing image, no reviews, many variants, cookie banner, logged-in state, RTL.
5. Note its scripts by behaviour ("carousel, 3 visible, snaps"), then discard the code.
6. Treat its copy, prices, ratings and claims as sample text until the client confirms them.

If the design is still being made, ask for those states in the prompt. It is far cheaper than discovering them in Liquid.

## 3. Measure; do not eyeball

At 390 and 1440 px, plus 768 / 1024 / 1280 for layout changes, record computed values: font family, size, line height, weight, letter spacing; colours; padding and gaps; radius; aspect ratio; container width; columns; sticky offsets; transition duration. Note the width at which each layout changes, then map it to the theme's own breakpoints and log the difference.

A console helper:

```js
const spec = (sel) => [...document.querySelectorAll(sel)].slice(0, 3).map((el) => {
  const s = getComputedStyle(el), r = el.getBoundingClientRect();
  return { text: el.textContent.trim().slice(0, 40), w: Math.round(r.width), h: Math.round(r.height),
    font: `${s.fontWeight} ${s.fontSize}/${s.lineHeight} ${s.fontFamily.split(',')[0]}`,
    color: s.color, bg: s.backgroundColor, pad: s.padding, gap: s.gap, radius: s.borderRadius };
});
```

## 4. Inventory row

One row per component; this table is the build backlog and later the comparison checklist.

| Component | Page types | Reference | Native candidate | Approach | Data source | States to cover | Status |
|---|---|---|---|---|---|---|---|
| Product card | collection, search, home | URL / file#line | theme product card | CSS override | product + `custom.card_features` | sale, sold out, no image, 2-line title | |

## 5. Rights and fonts

Fonts, icons, photos (above all people) and copy belong to someone. Record who cleared each. Brand fonts usually need a licence for the new domain. Otherwise pick the closest match in Shopify's font library: overlay the same words at the same size, compare width and weight, check that it covers every launch script, and record it as an agreed difference.

Google Fonts in a design: look for the same family in Shopify's font picker first and drop the `<link>` to Google. If the family has no glyphs for a launch language, pair it with one that does ([rtl.md](rtl.md), Typography).

## 6. Defects not to copy

Keep a list: dead links, empty categories, content only available through JavaScript, autoplay video without a pause or poster, low contrast, targets under 44 px, headings used for size. The owner should see it as "better than the reference", not "different".
