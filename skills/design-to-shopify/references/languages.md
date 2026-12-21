# Language patterns

Use Shopify's native translations for all content. No language conditionals with copy inside Liquid, no duplicate sections per language.

## 1. What translates and where it lives

| Content | Translate through |
|---|---|
| Product, collection, page, article, menu and link titles, SEO fields | The resource itself |
| Text, rich text, JSON, link and file metafields | The owner resource; the definition must be publicly readable |
| Metaobject text fields | Each metaobject |
| Section and block settings in a template | `ONLINE_STORE_THEME_JSON_TEMPLATE`, one resource **per template** |
| Header and footer settings | `ONLINE_STORE_THEME_SECTION_GROUP` |
| Theme interface words | Shipped in the theme's locale files; correct a word in admin, not in the file |
| Delivery rate names, notifications, policies, image alt text | Their own resource types |
| Images with text inside | Avoid: live text over a clean image. Otherwise a file per language in the editor |

**Does not translate:** tags, product images, numbers, measurements, booleans, references, most third-party app content. Plan for these: units from locale strings, app settings. Shopify Forms has its own translations inside the app, but not for every language: when checked, Arabic was not on its list, so build a second form for it.

Filter labels and Forms are easy to miss because everything around them is translated.

## 2. Keys and digests
A template text key looks like `section.<template>.json.<section key>.<block key>.<setting>:<hash>`.

- Duplicating, renaming or swapping a template, or renaming a section or block key, orphans its translations.
- Every registration needs the current `digest` of the source. Re-export right before importing; changing English afterwards marks the translation outdated.

```graphql
query($id: ID!, $locale: String!) {
  translatableResource(resourceId: $id) {
    translatableContent { key value digest }
    translations(locale: $locale) { key value outdated }
  }
}
mutation($id: ID!, $t: [TranslationInput!]!) {
  translationsRegister(resourceId: $id, translations: $t) { userErrors { field message } }
}
```

Template id: `gid://shopify/OnlineStoreThemeJsonTemplate/<template>?theme_id=<id>`.

**Already pushed and the text is gone?** The old translations still sit on the resource that kept its name: the alternate template you copied to, or the same template in a backup or duplicate theme. Export from there with that theme id, then register as below.

**Moving translations when templates are swapped:** export the old ones *before* the push, compare keys without the template name and hash, register against the new key and digest, assert that the counts match.

```python
short = lambda key: key.split(".json.", 1)[1].split(":")[0]     # hero_main.title
old = {short(t["key"]): t["value"] for t in exported_translations}
new = [{"locale": "ar", "key": c["key"], "value": old[short(c["key"])], "translatableContentDigest": c["digest"]}
       for c in content if short(c["key"]) in old]
assert len(new) == len(old)
```

## 3. Bulk translation pipeline
1. Enable the locale **unpublished** (`shopLocaleEnable`, needs the locale write scope, which is separate from the translation scope).
2. Export per resource type to JSONL: `resourceId, key, digest, value`.
3. Deduplicate: "Discover more" is translated once and used forty times.
4. Skip handles, model codes, URLs, file names, numbers and brand names.
5. Translate in chunks with a glossary: brand and range names stay Latin; one agreed word per category, the same in menu, collection title, card and filter.
6. Check each chunk by script: same ids, same HTML tags, same Liquid and placeholders, target script present, nothing empty.
7. Translate strings inside JSON metafields by walking the leaves, then rebuild the exact structure.
8. Import with retry, count registered and failed, print distinct errors.
9. Report total / translated / outdated per resource type.

Mechanical translation suits a small, cheap model with this checking. Headlines, legal text and offers need a native reader before launch: say plainly which text no human has read.

## 4. Links and routes
Settings store `shopify://collections/x`, `shopify://pages/x`, `shopify://products/x`; Liquid uses `routes.*` and `object.url`; JavaScript starts from `Shopify.routes.root`. A typed `/pages/x` can send an Arabic visitor to the English page.

For links with a query or anchor, build the URL in Liquid: `{{ pages['register'].url }}?type=grill#form`.

Test: open `/<locale>`, list every `href` in header, main and footer, and look for paths without the locale.

## 5. Publishing
- Publish when content is complete. An empty locale shows English, in Arabic also mirrored. Unpublishing later turns its URLs into 404s.
- Each language is published per market web presence. Check that it appears in the switcher of the intended market only.
- Language switch: native `localization` form, languages shown by their own name, no flags, keeps the current page.
- Shopify outputs hreflang, canonical and per-language sitemaps. Do not write them by hand.
- If the client plans to install a translation app, warn them that translations are already live, so auto-translate does not overwrite them.

## 6. Check per language
- [ ] Home, a collection with filters open, the richest and poorest product, cart, search with no result, a content page, 404, a form
- [ ] Longest words fit buttons and cards; two-line titles do not break the grid
- [ ] Fonts contain the script, including the display font
- [ ] Price format, dates and digits as the client wants them
- [ ] Checkout, delivery names, order email, invoice
- [ ] Status per resource type at 100%, or gaps listed
