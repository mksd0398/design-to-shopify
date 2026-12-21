# Update-safe theme architecture

Details below were checked on Horizon 4.5.0. Class names, variables and events change between versions: grep the installed theme before relying on one. If the theme has an `AGENTS.md`, read it first.

## Rules
1. Save an untouched copy of the exact theme version beside the project. A recursive diff against it should show only prefixed files, theme data, and logged core edits.
2. Everything added carries the prefix: `sections/ab-hero.liquid`, `blocks/_ab-tile.liquid` (private block), `snippets/ab-icon.liquid`, `assets/ab-overrides.css`, `<ab-load-more>`, `.ab-hero__title`, `--ab-color-text`, event `ab:compare:open`.
3. Leave theme schemas, `config/settings_schema.json` and `locales/*.json` alone. `settings_data.json`, `templates/*.json` and `*-group.json` are data, so editing them is fine.
4. Keep `CUSTOMIZATIONS.md` beside the theme, not inside it: core edits, clones with their origin and version, theme selectors and variables we target, JS contracts we rely on.

## CSS in three layers

| Layer | Where | Holds |
|---|---|---|
| Tokens | `snippets/ab-head.liquid`, rendered by one line in `layout/theme.liquid` after the theme's own variables | Values that need Liquid, fonts, theme variables re-pointed at our tokens |
| Components | `{% stylesheet %}` in each prefixed file | `.ab-*` rules only |
| Overrides | `assets/ab-overrides.css` | Static tokens and restyling of theme selectors, each listed in the log |

Re-pointing a theme variable beats overriding a selector: it reaches every place the theme uses it.

```css
:root { --font-size--h2: var(--ab-text-h2-size); --color-border: var(--ab-color-border); }
```

- Set theme settings first (palette, type, buttons, radius, page width, cart type). Many "custom" looks are only settings.
- `{% stylesheet %}` is not processed as Liquid. Pass values through inline custom properties: `style="--ab-pt: {{ section.settings.pt }}px"`.
- Know the load order. Theme rules that come from a `{% stylesheet %}` tag load after your overrides file: re-point their variable, or raise specificity by one scoped class.
- Shopify may deliver only the compiled CSS for files a page renders. If you reproduce a theme snippet's markup without rendering the snippet, check on the storefront that its CSS still arrives.
- Use logical properties ([rtl.md](rtl.md)) and the theme's breakpoints. Avoid `!important`.

## Clone or override?

| Situation | Do |
|---|---|
| Look differs, markup is fine | Override |
| One child block type or a few lines differ | Clone, mark each edit, keep the markup contract (ids, refs, wrapper classes, scripts) |
| Different structure and behaviour | New file that reuses theme snippets (`slideshow`, `price`, `localization-form`) |
| A bug in a theme file with no hook around it | Core edit: marked comment, logged, owner told |

When a clone replaces a section, switch it in the JSON template or section group and leave the original untouched.

## JavaScript

Order of preference: none (`details`, `dialog`, `popover`, scroll-snap, `:has()`) → the theme's element with our markup → listening to the theme's events → a small custom element of our own.

- Load as `type="module"` only from the file that needs it. No libraries, no document-wide listeners.
- HTML works first: real links for pagination, real forms for the cart, server-rendered panels.
- **One cart path.** Card, product page, sticky bar and popup all use the theme's product form component and cart events, so the cart count, drawer and errors stay right everywhere. A private `fetch('/cart/add.js')` per component is how one button becomes slow or silent.
- Give immediate feedback on tap, then do the work.
- Clean up in `disconnectedCallback`; the theme editor re-renders sections constantly.
- URLs in JavaScript start from `Shopify.routes.root`, or visitors fall back to the default language.
- Horizon scrolls a wrapper on desktop, not always `window`. Use its scroll helper or `IntersectionObserver`.

## Working in parallel
When several people or agents build at once: one owner per file, marked regions in the shared overrides file, re-read right before each edit, one shared `BUILD-RULES.md` with the hard rules, and an integration check at the end that diffs local against remote.

## Theme updates
Keep a git branch of pristine releases. On update: apply to a draft copy, diff core edits and clones against their origins, walk the selector list, retest 390 and 1440, publish on the owner's OK.
