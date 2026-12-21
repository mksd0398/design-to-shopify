# Deploying, comparing and launching

## Where to work
Default: an unpublished copy. Building on the published theme is acceptable only before launch, behind the password, with the owner's explicit approval. Publishing always needs its own approval.

## Push loop

`<skill>` is this skill's own folder. First push of a new project: `shopify theme push --store $STORE --path ./theme --unpublished --theme "Build"`, then note the theme id.

```bash
# 1. Fresh copy of what is in the store now, into a scratch folder, never over the working copy
shopify theme pull --store $STORE --theme $THEME --path ./scratch/before --nodelete --only templates/index.json
# 2. Compare with the local file; merge editor changes if they differ
# 3. Local checks
shopify theme check --path ./theme
python <skill>/scripts/preflight.py ./theme --prefix ab-
# 4. Only the changed files (add --allow-live only for an approved published theme)
shopify theme push --store $STORE --theme $THEME --path ./theme --nodelete --only sections/ab-hero.liquid --only templates/index.json
# 5. Pull again and compare: "pushed with errors" means some files were applied and others rejected
shopify theme pull --store $STORE --theme $THEME --path ./scratch/after --nodelete --only templates/index.json
```

- After "pushed with errors": read the error for each rejected file, fix it, push only those files, and pull again. Do not push everything a second time.
- Push code before the JSON that refers to it.
- Shopify adds a comment header to JSON files: strip it and compare parsed JSON, not text.
- Windows PowerShell can write a UTF-8 BOM that Shopify rejects. Write files as UTF-8 without BOM.
- Do not edit JSON templates while someone is in the theme editor.
- Before replacing a page, keep the old version as an alternate template (`index.previous.json`, seen at `/?view=previous`; `?view=` does not open contextual templates) and move its translations too.

## Seeing the page
- The owner types the storefront password. Agents never do, and never try to get around it.
- 390 px: use device emulation. A desktop browser window may refuse to go that narrow, so **check the actual inner width** before calling a view "mobile".
- Without access to the storefront, a static harness proves the CSS, not the Liquid. Say so.
- Load the page after each push, in each language, and read the rendered headings, links and section ids, not only the screenshot.

## Comparing with the reference
Go component by component through the inventory, not by overall impression. For each: present? same order? same content source? size within about 4 px? all states? Compare a rich and a poor sample of each page type.

Sort every gap by cause, because the fixes differ:

| Cause | Example | Fix |
|---|---|---|
| Missing data | No spec icons, filter absent | Import metafields |
| Missing component | No gallery tabs, no compare | Build or agree to skip |
| Styling | Spacing, weight | CSS or token |
| Setting or app | No related products | Configure Search & Discovery |
| Client input | Policy placeholder | Client list |
| Deliberate | Better contrast | Listed difference |

## Launch checklist
- [ ] `scripts/store_audit.py` clean: every link opens; no collection empty without the owner's knowledge; products published to the Online Store
- [ ] No test prices, stock, products or placeholder text
- [ ] Add to cart from card, product, sticky bar and popup; edit; remove; checkout. A test order in each language
- [ ] Payments, delivery rates and names, tax rate and display, invoice details, order emails
- [ ] Policies approved by the client; contact details real; consent banner
- [ ] Only the agreed countries and languages active
- [ ] Seasonal content has an owner and an end date
- [ ] Titles, descriptions, share image, one Product and one Organization structured-data block; redirects from old URLs
- [ ] Analytics and consent verified with real events
- [ ] Rollback theme named; temporary copies removed
- [ ] Password removal and publishing approved by the owner
- [ ] Field Core Web Vitals check booked for four weeks later
