# design-to-shopify

An agent skill for rebuilding a live website, a Claude design or an HTML mockup as a real Shopify store: editable in the theme editor, translatable, and safe to update.

## Install

As a Claude Code plugin:

```
/plugin marketplace add mksd0398/design-to-shopify
/plugin install design-to-shopify@design-to-shopify
```

Or copy `skills/design-to-shopify` into `~/.claude/skills/`.

## Use

Ask for the job in plain words ("build this design as a Shopify store", "make our store match this URL"), or name the skill.

## Contents

| File | For |
|---|---|
| `SKILL.md` | Brief, workflow, mapping table, component gate |
| `references/source-audit.md` | Reading a live site or a design |
| `references/architecture.md` | Prefixes, CSS layers, clones, JavaScript |
| `references/component-recipe.md` | HTML to section, step by step |
| `references/storefront-patterns.md` | Header, home, collection, product, cart, forms, SEO, tracking |
| `references/catalog.md` | Product model, import pipeline, collections, filters |
| `references/languages.md` | Translations, keys and digests, bulk pipeline |
| `references/rtl.md` | Arabic and other right-to-left languages |
| `references/backend.md` | Admin API, scopes, markets, tax, delivery, integrations |
| `references/performance.md` | Build rules and honest measurement |
| `references/deploy-verify.md` | Push loop, comparison, launch |
| `assets/` | Client intake, edit log template, example section |
| `scripts/preflight.py` | Offline theme checks that add to `shopify theme check` |
| `scripts/store_audit.py` | Read-only store checks: dead or empty links, catalogue gaps |

## Scripts

Python 3.9 or later, no packages.

```
python skills/design-to-shopify/scripts/preflight.py <theme-dir> --prefix ab-
python skills/design-to-shopify/scripts/store_audit.py <theme-dir>
```

Both accept `--selfcheck`. `store_audit.py` reads `SHOPIFY_STORE` and `SHOPIFY_ACCESS_TOKEN` from the environment and never writes to the store.

Theme internals were checked on Horizon 4.5.0. Check names again on other versions.
