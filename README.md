# Avocam

A single-page static website I built for Avocam, a nursery in Dschang, Cameroon selling grafted fruit seedlings (Hass avocado, citrus, and others) and orchard management advice.

Live at https://avocam.alexabena.space (GitHub Pages, `main` branch).

The page is in French and English. It covers their plant catalog, a grafted-tree growth slider, an orchard calculator that prepares a WhatsApp message, services, common planting mistakes and videos, along with basic schema.org markup and SEO meta tags.

## Stack

Plain HTML with inline CSS and a small script. The illustrations are 3D models written in Python and rendered with Blender. Fonts are self-hosted. A small Node script with no dependencies builds the French and English pages from one source.

## Edit the site

Edit the files in `_src/`, never `index.html` or `en/index.html`, then rebuild:

```bash
node _src/build.mjs
```

- `_src/page.html`: layout, styles, script and French text, with English in `data-en`
- `_src/plants.mjs`: plant catalog
- `_src/build.mjs`: titles, descriptions, FAQ, structured data and sitemap

## Redraw the illustrations

Only needed to change a picture. Requires Blender 4.5 and Python with Pillow.

```bash
export PYTHONPATH=_src/art
blender -b --python-use-system-env -P _src/art/fruits.py -- out=/tmp/art only=orange q=.65 spp=56
python3 _src/art/export.py /tmp/art
```

- `fruits.py`: catalog fruits (`only=` takes the names listed in `export.py`)
- `hero.py`: large avocado (`part=half`, then `part=pit`)
- `orchard.py`: growing tree, hills, field
- `q` scales the size and `spp` the quality; low values give quick drafts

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
