# Performance

Build it in; do not bolt it on. And never claim it without numbers.

## Build rules
1. Liquid renders everything visible at load. No client templating above the fold.
2. **One** high-priority image per template: the LCP element, `loading: 'eager'`, `fetchpriority: 'high'`, never faded in, never a CSS background, never waiting for a slider script. All others lazy.
3. `image_tag` with `widths` and a `sizes` that matches the real slot at 390 and 1440. A wrong `sizes` wastes more than a missing format.
4. Reserve space: `aspect-ratio` on media, fixed-height announcement bar, minimum height for late widgets and app blocks.
5. Fonts from the theme's pickers, at most two preloads, `font-display: swap`, only the weights in use, extra scripts only for their language.
6. Video: poster first, source attached after load and only when visible; skip on reduced motion and data saver. YouTube as a click-to-load facade.
7. JavaScript only where the page needs it. Popups (compare, quiz, size guide) import on first click.
8. Loops always have `limit` or `paginate`; read metafields once outside loops; no nested collection loops. Defer secondary rows with Section Rendering.
9. Third-party tags are often the largest INP cost after launch. Agree the list, test before and after each one.

Suggested budgets, to adapt per project: added blocking CSS 10 KB, our JS before interaction 3 KB on home and 8 KB on product, 2 font preloads, 0 new third-party origins.

## Measuring honestly
- Baseline the untouched theme on the same host the same day; compare with the median of at least 3 mobile runs. Lab results before launch are relative, not a pass certificate.
- **Read `finalDisplayedUrl` in each report.** A password-protected store sends Lighthouse to `/password`, which scores well and means nothing.
- For protected stores, use a dedicated Chrome profile that the owner unlocked. Never type, store or ask for the password. Unlocks expire: if runs land on `/password`, ask the owner to unlock again and report "not measured" until then.
- Test empty-cache and with real data volume: 3 dummy products hide a slow collection page.
- Core Web Vitals pass or fail in field data (75th percentile over 28 days), so confirm about four weeks after launch.
