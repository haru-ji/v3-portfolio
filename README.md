# Rizalyn Garcia — Portfolio v3

A hand-coded one-page portfolio with an editorial print-studio visual language: newsprint paper, black ink, one vermilion accent, halftone textures, and cut-out stickers. No framework, no build step — just HTML, CSS, and a small progressive-enhancement script.

Live site: <https://haru-ji.github.io/v3-portfolio/>
Repository: <https://github.com/haru-ji/v3-portfolio>

## Preview locally

From this folder:

```powershell
python -m http.server 8777
```

Then open <http://127.0.0.1:8777/>. Opening `index.html` directly also works, but a local server gives you the correct fonts, clipboard permissions, and relative paths.

## Files

```text
kidsite/
├─ index.html          Page content and structure
├─ styles.css          Design tokens, layout, components, responsive + print styles
├─ script.js           Year, copy-email, mobile menu state, active nav
├─ assets/             Generated WebP stickers, portrait, and og.jpg
├─ images/             Original sticker JPGs (source files — keep these)
└─ tools/
   ├─ prepare_assets.py  Rebuilds assets/ from images/
   └─ og-card.html       1200×630 social card source
```

## Editing content

- **`index.html`** — all copy lives in the five main sections: `#top` (hero), `#work`, `#process`, `#about`, and `#contact`. Project write-ups are native `<details>` elements, so they work without JavaScript.
- **Email** — update it in the header call-to-action, the mobile menu, the contact link, the copy button's `data-copy`, and the footer if you add one there.
- **LinkedIn** — the URL is in the contact section.
- **Year** — the footer year updates automatically; the markup falls back to 2026.
- **Project years** — three academic projects intentionally read “Coursework” rather than guessed dates. Add exact years if you want them.
- **Case notes** — each `<details class="case">` has a short narrative and a three-row definition list (role, stack, status). Keep the summaries short; the open state is styled automatically.

## Design system

`styles.css` is organised in cascade layers:

```css
@layer reset, tokens, base, layout, components, sections, utilities;
```

- **Tokens** — colors, type, shell width, gutters, section padding, and shadows are at the top in `@layer tokens`.
- **Palette** — paper is a warm off-white, ink is near-black, and the single accent is vermilion. Change `--accent`, `--accent-deep`, and `--accent-light` in one place to retint the whole site. Colors use `oklch()` and `color-mix()`.
- **Type** — Anton for display, Instrument Serif italic for emphasis, Space Grotesk for body, Space Mono for labels. Fonts load from Google Fonts in the `<head>`.
- **Components** — hard offset shadows, 1.5px ink rules, taped “print” cards, stickers with cut-out shadows, halftone dot fields, and a rotating contact stamp.
- **Breakpoints** — 1120px, 1000px, 900px, 780px, 620px, and 430px. The layout is fluid below each one; there is no separate mobile stylesheet.

## Rebuilding the sticker assets

The source images in `images/` have baked-in checkerboard, white, or gray backgrounds. `tools/prepare_assets.py` keys those backgrounds out, trims each subject, downscales it, and writes a transparent WebP to `assets/`.

```powershell
python -m pip install pillow
python tools/prepare_assets.py
```

The script also generates `portrait-halftone.webp` from `../images/frontpic.png` using a dot grid, and copies a small colour `portrait.webp` for the about section.

A few implementation notes:

- Keying modes (`dark`, `white`, `silhouette`, `dark-heart`) are defined in the `JOBS` map at the top of the script.
- The heart-hands scan has a checkerboard inside the hand heart; the script paints that enclosed area white so it reads as sticker backing instead of fake transparency.
- Keep the `width`/`height` attributes in `index.html` in sync if you replace an asset, so the layout does not shift while loading.

## Social card

`assets/og.jpg` is a 1200×630 card rendered from `tools/og-card.html` using the same fonts and stickers as the site. `index.html` references it at its absolute Pages URL so social previews work without a redirect.

To regenerate it, start the local server, screenshot the card at 1200×630, and save it as a JPEG:

```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --virtual-time-budget=7000 --window-size=1200,630 --screenshot=tools/og-card.png http://127.0.0.1:8777/tools/og-card.html

python -c "from PIL import Image; Image.open('tools/og-card.png').convert('RGB').save('assets/og.jpg', 'JPEG', quality=90, optimize=True, progressive=True)"
```

If you deploy to a subfolder or a custom domain, update the social metadata to absolute URLs (for example `https://yourdomain.com/assets/og.jpg`) so previews work everywhere.

## Behaviour and accessibility

- Skip link, visible focus rings, semantic landmarks, and a logical heading order.
- The mobile menu uses the native `popover` attribute; `script.js` only keeps `aria-expanded` in sync and closes it after a link is chosen.
- Scroll-driven reveals and the reading-progress bar are wrapped in `@supports (animation-timeline: ...)`, so unsupported browsers simply show the content.
- `prefers-reduced-motion` disables the marquee, stamp rotation, hero entrance, and view reveals.
- The copy-email button has a clipboard fallback and a live region for status messages.
- A print stylesheet strips the header, stickers, and shadows and switches to black on white.

## Deploying

This folder is the repository root for the live GitHub Pages site, published from `main` at `/`. There is no build step: `git push` to `main` and GitHub Pages updates automatically.

To deploy elsewhere, upload the contents of this folder to any static host — Netlify, Vercel, or a standard web host. Keep `assets/` beside `index.html`; all page paths are relative. If the domain or subpath changes, update the canonical, `og:url`, and `og:image` values in `index.html`.

## Credits

- Portrait and sticker source images: provided by Rizalyn Garcia.
- Typefaces: Anton, Instrument Serif, Space Grotesk, and Space Mono, served by Google Fonts under the SIL Open Font License.
- Design and front-end: built by hand for this portfolio, 2026.
