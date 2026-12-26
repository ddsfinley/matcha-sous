# Matcha Sous — Shopify theme

An Online Store 2.0 theme carrying the current matchasous.com design: bone
ground, aubergine anchors, copper accents, Poiret One + Jost.

## Connect

1. Shopify admin → **Online Store** (that page is the theme list) →
   **Import → Connect from GitHub** → `ddsfinley` / `matcha-sous` / branch
   `shopify-live`, then **Publish** it.
2. From then on every push to `shopify-live` updates that theme. If it is the
   published theme, changes go live straight away.
3. No GitHub? Build a zip on demand and use **Import → Upload zip file**:
   `cd shopify-theme && zip -r ../matcha-sous-shopify-theme.zip . -x SHOPIFY-SETUP.md`

## First-run checklist

1. **Store name** — Settings → General → "Matcha Sous".
2. **Product** — "Matcha Sous", price $149, compare-at price $159 (shown
   crossed out, founder decision), photos with alt text, stock. The
   buy box uses the first product automatically.
3. **Pages** — create nine blank pages with exactly these titles. Their text
   comes from the theme, so leave the content empty: How it works, Our story,
   FAQ, Wholesale, Where to buy, Limited Warranty, Terms of sale, Privacy
   Policy, Accessibility.
4. **Menus** — nothing to do. The header and footer carry their own links
   unless you choose a menu in the theme editor.
5. **Cookie banner** — Settings → Customer privacy, on for every region sold
   to, including the US. The privacy policy promises it. Then load the store
   in a private window and check which cookies are set before consent.
6. **Test order** — confirm "Reserve your Sous" goes to checkout, the tax and
   shipping are right, and the emails arrive. Then remove the password page.

## Editing

- Inner pages and the stylesheet: edit `site/`, then run
  `python3 .github/scripts/sync_theme.py`. Do not edit `snippets/page-*.liquid`
  or `assets/base.css` by hand.
- Differences between the two versions (checkout wording, the wholesale form)
  are listed in that script.
- Never give a text setting an empty `"default": ""`. Shopify silently drops
  every template that uses the section.

## Structure

- `layout/theme.liquid` — head, fonts (served from theme assets), the
  autoplay-rescue script, and the three global sections.
- `sections/` — every homepage block is an editable section with presets, so
  the whole page can be reordered in the theme editor without code.
- `templates/*.json` — which sections each template renders.
- `assets/base.css` — generated from the site stylesheet.
- `snippets/page-*.liquid` — generated from the site pages.
- `assets/` — photography, the looping video, wordmarks, favicon, fonts.

## Notes

- The `.mp4` loop autoplays muted and inline; the script in `theme.liquid`
  retries playback if a browser blocks the first attempt.
- Prices come from the product record, so changing the price in Shopify
  changes it everywhere on the page.
