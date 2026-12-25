# Avocam

A single-page static website I built for Avocam, a nursery in Dschang, Cameroon selling grafted fruit seedlings (Hass avocado, citrus, and others) and orchard management advice.

It was previously hosted at `avocam.cm` (the domain doesn't resolve at the moment). The page is in French and English. It covers their plant catalog, a grafted-tree growth slider, an orchard calculator that prepares a WhatsApp message, services, common planting mistakes and videos, along with basic schema.org markup and SEO meta tags.

## Stack

One `index.html` with inline CSS, inline SVG illustrations and a small inline script, plus Google Fonts. No framework or build step.

## Run it locally

```bash
git clone https://github.com/NinjaShadowBoy/avocam.git
cd avocam
python3 -m http.server 8000      # visit http://localhost:8000
```

Any static host can deploy it directly as-is.

## Files

- `index.html`: the entire site
- `assets/images/`: logo, brand banner, nursery photos and video thumbnails
- `googled360c42a59a356ae.html`: Google Search Console verification file (keep it if redeploying)
