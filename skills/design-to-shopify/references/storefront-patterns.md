# Storefront patterns by page

## Header, menu, footer
- Links come from menus. Promo tiles inside a mega menu are blocks, so they carry images and translate.
- Server-render the panels and toggle `hidden` and `aria-expanded`. Support Escape, focus return and outside click.
- Choose desktop menu or drawer **by viewport width**, not by touch support: tablets and touch laptops break the other rule.
- Two menu links that differ only slightly (`automatic-makers` / `automatic-machines`) are a handle drift bug. Pick one handle, redirect the other.
- Check the mobile drawer on a real 390 px view at every depth, with its close button, in RTL.
- Show language and country controls only when there is more than one choice.

## Home and campaign pages
- First band: image with separate mobile art, live text on top, one main action.
- Carousels: scroll-snap first, the theme's slideshow component for arrows and autoplay. Autoplay needs a pause control and must stop on reduced motion.
- Give campaign sections an end date and an owner. Seasonal heroes get forgotten.
- Keep old versions as alternate templates and preview them with `?view=<suffix>`.

## Product card
- One snippet for collection, search, recommendations, home and wishlist. Pass differences as parameters.
- Order of content is fixed; missing data leaves reserved space, so rows stay aligned.
- Price through the theme's price snippet. Hide a zero price.
- Title link covers the card with `::after`; buttons sit above it. No buttons inside links.
- Sibling colours as swatches, with "+N" when there are many.
- Feature icons come from product data (metafield → metaobject with icon and label), never from `if title contains`.

## Collection page
- Server-render breadcrumb, `h1`, intro, count, grid, active filters and a real next-page link; then enhance with Section Rendering.
- "Load more" is `<a href="?page=2">` enhanced by script: append items, update the URL, move focus to the first new item, fall back to navigation on error.
- Filters come from Search & Discovery. **A missing filter is a data problem first**: it appears only when products in that collection carry values.
- Quick filter chips are plain `url_to_add` links.
- Promo tile in the grid is a section setting with a position; it must not break the count or `ItemList`.
- Design the empty states: no products, and no products after filtering (keep the toolbar so filters can be cleared).

## Product page
- Configure the theme's product section with blocks before replacing it. Variant changes, media, sticky bar and accelerated checkout already work there.
- Every metafield block **disappears when empty**, including its heading. Test with the poorest product.
- Gallery groups (product, features, in the box, video) are easiest as product media in a fixed order plus a count per group.
- Specs: groups as `details` accordions, first open. Booleans render as an icon plus text.
- Documents: re-hosted files with language and type, not links to the source site.
- Bundles: exclude them from compare, from "similar" lists and from spec logic, usually by tag.
- "Newer version available", "complete the set" and "often bought with" are references between products, never typed links.
- Sold-out rule comes from the owner: hidden, visible and not orderable, or back in stock request. Each is different code.
- Sticky add to cart appears only when the main button is off screen and reuses the same form.

## Cart, search, 404
- Decide page or drawer early: it changes the feedback after adding to cart.
- Add to cart gives a visible state at once, then success or the real error message from Shopify ("only 2 left").
- Turn on SKU search in Search & Discovery when shoppers search by model code.
- Restrict search to products if pages and articles would pollute it, and make count, paging and grid agree.
- Search with no result, empty cart and 404 all offer real category links.

## Compare
- A dialog, loaded on first use, holding 2-4 products of the same type. Remember the choice in the browser only.
- Rows come from the same spec metafield as the product page, matched by key, with "-" for gaps.

## Wishlist, forms and lead capture
- A browser-only wishlist (`localStorage`) needs no account. Say that it does not sync between devices.
- Shopify Forms covers contact, registration and newsletter. It has an inline block with a form id; its popup cannot be opened by your own button, so place the inline form inside your own `dialog`.
- The Forms embed loads late. Reserve height and show a loader until it is ready, with a timeout.
- Never read or fill a third-party embed's internals for something essential; its markup can change.

## Content and legal pages
- A few page templates (standard, contact, support, legal, campaign) cover everything. Narrow text column, one `h1`.
- Legal text lives in Shopify policies, so checkout links to it. Until approved it is a visible placeholder, not invented text.

## SEO
- One Product and one Organization structured-data block. Themes often print their own: check before adding.
- No Offer with price 0. Breadcrumb data matches the visible breadcrumb.
- Titles and descriptions: product SEO field, then a short description, then the body.
- Search, cart and account pages are `noindex`. Leave canonical and hreflang to Shopify.
- Redirects: old URL → new URL per product by model code; redirects fire only when the path would be a 404.

## Tracking
- Shopify already sends the standard commerce events. Add only what it cannot know: which banner, card or menu item was used.
- Publish through `Shopify.analytics.publish(name, data)` with a frozen event list, and consume in a custom pixel.
- Never send personal data. Strip query strings and account paths from URLs.
- Avoid double counting: theme script or app or tag manager for each event, not two of them.
