# Avocam

A single-page static website I built for Avocam, a nursery in Dschang, Cameroon selling grafted fruit seedlings (Hass avocado, citrus, and others) and orchard management advice.

Live at https://avocam.alexabena.space (GitHub Pages, `main` branch).

The page is in French and English. It covers their plant catalog, a grafted-tree growth slider, an orchard calculator that prepares a WhatsApp message, services, common planting mistakes and videos, along with basic schema.org markup and SEO meta tags.

## Stack

Plain HTML with inline CSS, SVG illustrations and a small script. Fonts are self-hosted. A small Node script with no dependencies builds the French and English pages from one source.

## Edit the site

Edit the files in `_src/`, never `index.html` or `en/index.html`, then rebuild:

```bash
node _src/build.mjs
```

- `_src/page.html`: layout, styles, script and French text, with English in `data-en`
- `_src/plants.mjs`: plant catalog and drawings
- `_src/build.mjs`: titles, descriptions, FAQ, structured data and sitemap

## Run it locally

```bash
git clone https://github.com/NinjaShadowBoy/avocam.git
cd avocam
python3 -m http.server 8000      # visit http://localhost:8000
```

Any static host can deploy it directly as-is.

## Files

- `index.html`, `en/index.html`, `sitemap.xml`: generated
- `assets/`: images and fonts
- `robots.txt`, `404.html`, `_config.yml`: search and GitHub Pages setup
- `googled360c42a59a356ae.html`: Google Search Console verification (keep it)
- the `.txt` file with a long hexadecimal name: IndexNow key, used to notify Bing and others (keep it)
