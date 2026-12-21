---
name: design-to-shopify
description: Use when turning an existing website, a Claude design or artifact, a Figma-to-HTML export or any HTML/CSS mockup into a Shopify theme or store, or when asked to make a Shopify site "exactly like" a reference URL. Also use for the parts of such a build - product catalogue import and metafields, collections and filters, Arabic or other RTL support, native translations, markets, shipping and tax setup, Admin API scripts - and when a converted store drifts from its reference, has empty collections, loses translations, or has edits that block theme updates.
---

# Design to Shopify

The source is a **visual specification and a content inventory, never code to port**. Read off what it shows, decide where each piece of information lives in Shopify, then rebuild it with Liquid, settings and the theme's own components. Pasted HTML looks finished and cannot be edited, translated, filtered or updated.

Match visually; improve structurally. Do not reproduce the source's defects (dead links, script-only content, text baked into images, contrast failures). List each deliberate difference for the owner.

## Before building: write the conversion brief

Produce this one-page brief first and fill every line. Mark unknowns `ASK` or `UNVERIFIED`; do not leave them out.

```
Primary reference:   exact URL + locale, or the exact design file, for EACH page type
Order of authority:  which source wins for layout / for content / for commerce UI
Source kind:         live site | Claude design or HTML | both
Rights:              who cleared the images, fonts, icons and copy
Theme + version:     e.g. Horizon x.y.z, pristine copy saved at ...
Prefix:              2-3 letters + hyphen for everything we add, e.g. ab-
Selling countries, currency, tax display, languages (RTL?):
Catalogue source:    file, row count, which products are really sold
Page types:          list, with one reference URL or file each
Client inputs due:   prices, stock, policies, delivery fee, payments, translations
API scopes:          needed now and later, granted or not
Where work happens:  unpublished theme id, or owner-approved published theme (pre-launch only)
```

**The first two lines matter most.** Brands often run different designs per country, and a design file usually disagrees with the live site. Building the wrong one costs a full page rebuild. If the user named only a domain, open its locale versions, show the differences and ask which to match. If nobody answers and work must start, use: design file for layout, live site for copy and specs, client sheet for commerce data. Write it down as an assumption.

## Workflow

| # | Step | Done when | Read |
|---|---|---|---|
| 1 | Brief | Every line filled or marked | [assets/intake-checklist.md](assets/intake-checklist.md) |
| 2 | Audit the source | Page types, components, states, tokens and measurements recorded | [references/source-audit.md](references/source-audit.md) |
| 3 | Map every element to a home | No element left as "in the HTML" | table below |
| 4 | Backend access and model | Scopes granted, definitions created | [references/backend.md](references/backend.md) |
| 5 | Load real data | 20-30 real products across all types render on an untouched theme | [references/catalog.md](references/catalog.md) |
| 6 | Foundation | Tokens, fonts, theme settings, edit log in place | [references/architecture.md](references/architecture.md) |
| 7 | Build: header/footer, home, collection, product, cart, content pages | Each component passes its gate (below) | [references/component-recipe.md](references/component-recipe.md), [references/storefront-patterns.md](references/storefront-patterns.md) |
| 8 | Languages and direction | Every published language checked on every template | [references/languages.md](references/languages.md), [references/rtl.md](references/rtl.md) |
| 9 | Compare, measure, launch | Gap list closed or accepted by the owner | [references/deploy-verify.md](references/deploy-verify.md), [references/performance.md](references/performance.md) |

Data comes before layout polish on purpose. Collection and product pages cannot be judged on dummy products: most late "design gaps" turn out to be missing metafields. RTL rules apply from the first line of CSS in step 6, not in step 8.

**Partial jobs:** read only the reference for that job. For a single section or page, do steps 2, 3, 7 and 9 for that piece, and still settle the primary reference first.

**In a hurry:** batch the visual polish and cut page types or extras (compare, wishlist, animations). Never cut: the reference decision, rights, real data before layout, one cart path, translations registered per template, read-back after push, and a test order.

When a client says "exactly the same", answer: "It will look the same and hold the same content. Underneath it is rebuilt so you can edit, translate and update it, and we list the few places where we deliberately differ."

If the project's own rules (`AGENTS.md`, `CLAUDE.md`, client agreement) are stricter than this skill, they win.

## Where each element lives

Take the first row that fits.

| The element... | Home in Shopify |
|---|---|
| is commerce data (price, stock, variant, title, image) | Native product / variant field |
| differs per product (specs, icons, badges, related parts) | Metafield; metaobject if several products share it |
| differs per collection (intro, banner, parent) | Collection field or metafield |
| is a navigation tree | Menu |
| changes per campaign or page (hero, cards, promo) | Section and block settings in a JSON template |
| is one shared phrase used by our own code | Existing theme locale key, else a setting |
| is shared markup (card, badge, icon, price row) | One snippet, one place |
| is a colour, size, radius, space or font | Token: theme setting first, then a CSS variable |
| is legal text | Shopify policy, from the client only |
| is a form, search, filter, review or translation feature | Native feature or Shopify's own app before custom code |

## Order of attack for each component

Stop at the first that gives the look: **theme setting → compose native blocks → CSS override → clone to a prefixed file → new prefixed file.** Edit an original theme file only when none of these can work, mark the edit, and log it in `CUSTOMIZATIONS.md` ([template](assets/customizations-template.md)).

## Gate for every component

Check each one before moving to the next; leaving these to the end is what makes the last week long.

- [ ] Side by side with the reference at 390 px and 1440 px, with real data
- [ ] Edge cases: long title, no image, sold out, on sale, 0 / 1 / many items, empty setting
- [ ] Every text, image and link is editable; none is hardcoded in Liquid or JS
- [ ] Every link resolves **and** its collection has at least one active, in-scope product
- [ ] RTL and each published language, including where the links lead
- [ ] Works before JavaScript loads; keyboard and focus work
- [ ] `shopify theme check` and `python scripts/preflight.py <theme> --prefix ab-` are clean, or each remaining warning is explained
- [ ] Pushed with `--only`, then **pulled back and compared**: one push can apply some files and reject others

## Scripts

Both live in this skill's `scripts/` folder and use only the Python standard library.

| Script | Does |
|---|---|
| `python scripts/preflight.py <theme-dir> --prefix ab-` | Offline checks that add to `shopify theme check`: BOM, language-dropping links, contextual template errors, block and preset names, physical CSS |
| `python scripts/store_audit.py <theme-dir>` | Read-only store checks: theme links and pickers whose target is missing, archived or has no active products; product status, price, image, publication gaps |

## Common mistakes

| Mistake | Instead |
|---|---|
| One section holding the whole page's HTML | One section per editor-meaningful band, blocks for repeated items |
| Copying the source's CSS classes, reset and script bundle | Measure computed values, rebuild on theme tokens |
| Hero with one image, a fixed `h1` and fixed `eager` | Mobile art, a heading-level setting, eager only when `section.index == 1` |
| A different add to cart on card, product page and popup | One shared path through the theme's own cart events |
| Editing `locales/*.json` or theme schemas for our strings | Existing keys, or settings (translatable, survive updates) |
| Importing the full brand catalogue, then pruning | Agree the sellable list first, import only that |
| Copying a template and assuming its translations follow | Translations belong to the template; register them again |
| Treating HTTP 200 or "ACTIVE" as done | Read back: `userErrors`, media status, sales channel publication |
| Inventing policy text, contact data, stock or offers to fill gaps | Leave a clear placeholder and put it on the client list |
| Quoting a speed score from a redirect to `/password` | Read the final URL in the report before quoting any number |

## Reporting

Say what was built, what was pushed, what was checked and how, what was not checked, and what the client still owes. "Harness only" or "not seen on the storefront" is a valid, required statement.
