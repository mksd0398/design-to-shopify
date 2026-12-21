# RTL patterns (Arabic, Hebrew, Urdu, Persian)

Build direction-neutral from the first component. Retrofitting means touching every file.

## 1. Foundation
- Direction comes from the server: `<html lang="{{ request.locale.iso_code }}" dir="{{ request.locale.direction | default: 'ltr' }}">`. Current Horizon does this. Never set it with script.
- Write logical CSS and most of the page mirrors by itself:

| Physical | Logical |
|---|---|
| `margin-left`, `padding-right` | `margin-inline-start`, `padding-inline-end` |
| `left: 0` | `inset-inline-start: 0` |
| `text-align: left` | `text-align: start` |
| `border-top-left-radius` | `border-start-start-radius` |
| `width`, `height` | `inline-size`, `block-size` (optional) |
| `float: left` | flex or grid with `gap` |

Physical is right for true centring (`left: 50%` with `translateX(-50%)`) and for points on an image, such as hotspots.

## 2. What must be flipped by hand

```css
/* Direction arrows and chevrons */
[dir='rtl'] .ab-arrow svg { scale: -1 1; }

/* Movement along x: a sign variable, set once per direction */
.ab-panel { --ab-dir: 1; transform: translateX(calc(100% * var(--ab-dir))); }
[dir='rtl'] .ab-panel { --ab-dir: -1; }

/* Progress bars grow from the start edge */
.ab-progress { transform-origin: 0 50%; }
[dir='rtl'] .ab-progress { transform-origin: 100% 50%; }

/* Horizontal shade behind text: the angle is the variable */
.ab-shade { --ab-angle: 90deg; background: linear-gradient(var(--ab-angle), rgb(0 0 0 / 0.5), transparent); }
[dir='rtl'] .ab-shade { --ab-angle: 270deg; }
```

| Flip | Do not flip |
|---|---|
| Back, next and submenu arrows; breadcrumb separators | Logo, brand marks, product photos |
| Drawer and toast slide direction | Play, pause, search, cart, tick, heart |
| Marquee direction | Clocks, circular loaders |
| Slider progress, step indicators | Charts whose axis has meaning, phone numbers |
| Reveal animations along x | Video |

## 3. Text over photos
The photo does not mirror, so mirrored text can land on the product or on a face. Give the hero a setting:
- **Fixed side on**: text keeps the same *physical* side in both directions, still reading right to left.
- **Fixed side off**: text mirrors, for flat or symmetrical art.

The `fixed_side` setting in [example-hero.liquid](../assets/example-hero.liquid) shows it. Check both the desktop and the mobile crop.

## 4. Mixed Latin and Arabic
- Wrap model codes, SKUs, prices with codes, phone numbers and units in `<bdi>`: without it `AB 450.86` can be reordered.
- Latin brand names inside Arabic sentences are fine, but a full stop next to one may jump to the wrong side. A heading ending in a Latin word is the usual case: check it on screen, and move the word or add `<bdi>`.
- A conjunction joined to a Latin word (`وCold Brew`) wraps badly. Rephrase or keep them together.
- Inputs for email, phone and URL: `dir="ltr"` with `text-align: start` on the page side, or `dir="auto"` for free text.

## 5. Typography
- Check that body **and** display fonts contain the script. A Latin serif has no Arabic letters, so headings silently use a system font.
- Load an Arabic face only for that language:

```liquid
{%- if request.locale.iso_code == 'ar' -%}
  {%- assign ar_font = section.settings.arabic_font -%} {%- comment -%} font_picker set to a family with Arabic {%- endcomment -%}
  {% style %}
    {{ ar_font | font_face: font_display: 'swap' }}
    :root { --ab-font-heading: {{ ar_font.family }}, {{ ar_font.fallback_families }}; }
  {% endstyle %}
{%- endif -%}
```

- Remove `letter-spacing` and `text-transform: uppercase` for Arabic: spacing breaks the joined letters.
- Arabic needs more line height than a tight Latin display size: start around 1.4 for headings and 1.7 for text, then look.
- No faux italic. Emphasise with weight.

```css
:lang(ar) { letter-spacing: 0; text-transform: none; font-style: normal; }
```

## 6. JavaScript
- `scrollLeft` is zero or negative in RTL. Use `Math.abs`, `scrollIntoView`, or the theme's helper (Horizon has `isRTL()` and a direction multiplier).
- "Next" goes to the inline end; arrow keys follow the visual direction.
- Drag distance is multiplied by the direction.
- Popovers positioned from `getBoundingClientRect().left` need a start/end version.

## 7. Audit
1. Scan the CSS: `python scripts/preflight.py <theme> --prefix ab-` lists physical properties in our files.
2. In the theme itself, search for `translateX`, `rotate(`, `left:`, `right:` without a nearby `[dir='rtl']`. Fix them in our overrides file, not in the theme's.
3. Open `/ar` at 390 and 1440 px: header, open drawer at every level, search, filters drawer, slider arrows, product gallery, accordions, cart, toast, footer.
4. `document.documentElement.scrollWidth > innerWidth` means something is pushed off screen, usually a leftover `translateX`.
5. Compare with the LTR page: a mirror image, except for the "do not flip" list.
6. Third-party widgets (forms, chat, reviews) in RTL: they often ignore `dir`.
