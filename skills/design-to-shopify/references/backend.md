# Backend patterns: Admin API and store setup

API details change every quarter. Check field names against the current schema (introspection or the docs) before a mutation; the shapes below were used on 2026-10.

## 1. Access and secrets
- Ask for all scopes at the start. Each later addition needs a new app version and the owner's approval.

| Work | Scopes often forgotten |
|---|---|
| Showing products on the storefront | `write_publications` |
| Metaobjects | `write_metaobject_definitions`, `write_metaobjects` |
| Adding a language | `write_locales`, separate from `write_translations` |
| Reading or filling policies | `read_legal_policies`, `write_legal_policies` |
| Media and documents | `write_files` |
| Stock | `write_inventory` plus location read |
| Markets, delivery, menus, redirects | `write_markets`, `write_shipping`, `write_online_store_navigation` |

- Tokens stay in an ignored file or the environment. Scripts read them; nobody prints, logs or pastes them.
- Rotating refresh tokens: two scripts refreshing together invalidate each other. Refresh behind a lock file and re-check freshness after getting the lock.
- Payment keys, passwords and one-time codes are entered by the owner.

## 2. One small client
All scripts share one helper that holds the shop, the token, retries on 429, 5xx and `THROTTLED`, and returns the parsed result. Everything else is a short script on top.

Script rules:
- **Dry run first** (`--dry`): print the plan and counts.
- **Idempotent**: find by handle, SKU or key; create only what is missing. Prefer upserts (`productSet`, `metaobjectUpsert`, `metafieldsSet`).
- **Resumable**: write state per item, skip finished ones, `--retry` for failures.
- **Backed up**: save old values before changing them.
- **Checked twice**: `userErrors` on every mutation, then a read-back query. HTTP 200 proves nothing.
- A field that comes back `ACCESS_DENIED` is "not known", not "empty".

## 3. Common writes

| Task | Mutation | Watch for |
|---|---|---|
| Products | `productSet` | Replaces lists it receives |
| Metafields in bulk | `metafieldsSet` | 25 per call |
| Shared records | `metaobjectUpsert` by handle | Definition needs storefront read and translatable |
| Definitions | `metafieldDefinitionCreate`, `metaobjectDefinitionCreate` | Create before writing values; pin the ones merchants edit |
| Files from disk | `stagedUploadsCreate` → upload → `fileCreate` | File name is how settings refer to it |
| Files from a URL | `fileCreate` with `originalSource` | Asynchronous: check `fileStatus`; resolve redirects first so names are real |
| Collections | `collectionCreate` with rules | Parents before children |
| Menus | `menuCreate`, `menuUpdate` | Update replaces the whole tree |
| Stock | `inventoryActivate`, then `inventorySetQuantities` | Item must be active at the location |
| Redirects | `urlRedirectCreate` | Fires only when the path would be a 404 |
| Translations | `translationsRegister` | [languages.md](languages.md) |

Discuss before running: anything that archives, unpublishes, reprices or overwrites many records. State how many and which.

## 4. Markets
- Activate only the countries the client sells **and ships** to. A country in an active market without a delivery rate can browse but not check out.
- Check the current plan terms before activating extra markets: limits and fees have changed over time and differ by market type. Leave unused ones in draft and ask before activating.
- Check base currency and whether local currencies are on, per market.
- Editing is by conditions: add or remove countries with `conditions.conditionsToAdd` / `conditionsToDelete`.
- **Contextual templates** (`index.context.<market>.json`, `"parent": "index.json"`) hold only overrides. A section that exists in the parent must not repeat `type`; a section missing from the parent needs its `type`. After changing the parent's sections, recheck every context file.
- `?view=<suffix>` previews alternate templates (`index.<suffix>.json`), not contextual ones. To show a market's version, preview as that market or make a temporary alternate copy. Use the primary domain: a domain redirect can drop the query.

**One country, two languages** (the usual Gulf setup) is one market with one web presence: default language at `/`, second at `/ar`. Do not create a market per language.

## 5. Settings the design never shows
Walk through these with the client. Several can only be read or changed in admin.

| Area | Check |
|---|---|
| Tax | Country registered and collecting, the **rate itself**, prices include tax or not, tax on delivery, tax number |
| Delivery | Zones match markets, rates, free threshold, **rate names in the shop's language and translated**. Newer stores manage rates inside each market, and the older delivery profile API may refuse to edit them |
| Payments | Provider live, methods visible, cash on delivery decision, test order |
| Checkout | Phone required?, guest checkout, marketing consent, address fields for the country |
| Documents | Invoice or packing slip template: heading, tax number, logo |
| Notifications | Sender address and domain authentication, logo, language |
| Customer accounts | New or classic, links in header and footer |
| Policies | Approved text in every published language |
| Price format | Currency symbol and position |
| Domain | Primary domain and redirects, which affect preview links |
| Search & Discovery, Forms, translation app | Installed, configured, embeds switched on |

For Gulf stores also ask about: prices shown with tax included, cash on delivery and its fee, phone as a required field (couriers call), addresses without postcodes, Western or Arabic digits, and the tax number on invoices. Confirm rates and rules with the client's accountant, not from memory.

Defaults can come from the store's creation language: a delivery rate may be named in Arabic on an English store.

## 6. Orders and integrations
- Agree the handoff early: fulfilment service, webhook, scheduled export or a connector app. Ask for documentation, sandbox access and the partner's SKU list.
- Webhooks: verify the HMAC on the raw body, answer quickly, process afterwards, ignore duplicates by event id, and reconcile daily because a failing endpoint can lose its subscription.
- Map: order name, SKU, quantity, address with region codes, phone, amount due on delivery, delivery method. Tracking has to come back into Shopify.
- Stock has one owner. Two systems writing quantities will fight.

## 7. Records
Keep a list of everything written outside the theme (definitions, menus, files, filters, markets, settings), with the script or screen used. The theme folder does not show it, and the next person cannot guess it.
