# Avocam

A single-page static website I built for Avocam, a nursery in Dschang, Cameroon selling grafted fruit seedlings (Hass avocado, citrus, and others) and orchard management advice.

It was previously hosted at `avocam.cm` (the domain doesn't resolve at the moment). The page covers their plant catalog, services, common planting mistakes, an FAQ, and a WhatsApp contact link, along with basic schema.org markup and SEO meta tags.

## Stack

One `index.html` with inline CSS and a small inline script, plus Google Fonts and Font Awesome from CDNs. No framework or build step.

## Run it locally

```bash
git clone https://github.com/NinjaShadowBoy/avocam.git
cd avocam
python3 -m http.server 8000      # visit http://localhost:8000
```

Any static host can deploy it directly as-is.

## Files

- `index.html`: the entire site
- `assets/images/`: logo and hero image
- `googled360c42a59a356ae.html`: Google Search Console verification file (keep it if redeploying)
