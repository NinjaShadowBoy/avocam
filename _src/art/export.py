"""Turn the Blender PNGs into the site's WebP files: python3 _src/art/export.py DIR (needs Pillow)."""
import sys, os, re
from PIL import Image, ImageChops, ImageFilter
src = sys.argv[1]; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/images'); os.makedirs(out+'/croissance', exist_ok=True)
FRUIT = {'fuerte': 'avocat-fuerte', 'elite': 'avocat-elite-locale', 'orange': 'orange', 'citron': 'citron', 'mangue': 'mangue', 'pomme': 'pomme', 'corossol': 'corossol', 'sapotille': 'sapotille', 'banane': 'banane', 'plantain': 'banane-plantain'}
def load(n):
    p = os.path.join(src, n+'.png'); return Image.open(p).convert('RGBA') if os.path.exists(p) else None
def save(i, n, w=None, q=84):
    if w and w < i.width: i = i.resize((w, round(i.height*w/i.width)), Image.LANCZOS)
    f = f'{out}/{n}.webp'; i.save(f, quality=q, method=6, alpha_quality=88); print(n, i.size, os.path.getsize(f)//1024, 'KB')
def soften(i, k=.62, tint=(38, 26, 8)):
    """Lighter, warmer cast shadows that fade out before the lower edge. The fruit itself is untouched."""
    r, g, b, a = i.split(); lum = ImageChops.lighter(ImageChops.lighter(r, g), b); sh = lum.point(lambda v: 255 if v < 14 else max(0, 255-(v-14)*20)); sh = ImageChops.multiply(sh, a.point(lambda v: 255 if v < 246 else 0)).filter(ImageFilter.GaussianBlur(.6))
    fade = Image.linear_gradient('L').resize(i.size).point(lambda v: int(255*k*min(1, max(0, (255-v)/52)))); soft = ImageChops.multiply(a, fade); t = Image.new('RGB', i.size, tint)
    rgb = Image.composite(t, i.convert('RGB'), sh); rgb.putalpha(Image.composite(soft, a, sh)); return rgb
def box(i): return i.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
for k, n in FRUIT.items():
    if i := load(k): save(soften(i), n+'-560', 560)
for p in sorted(os.listdir(src)):
    if re.fullmatch(r't\d+\.png', p): save(soften(load(p[:-4]), .8), 'croissance/avocatier-'+p[1:-4]+'-mois', 720, 80)
h, p = load('hero-half'), load('hero-pit')
if h and p:
    b = box(h); b = (b[0]-6, b[1]-6, b[2]+6, b[3]+6); c = box(p); h = h.crop(b); W, H = h.size; save(h, 'avocat-hass-coupe-520', 520); save(h, 'avocat-hass-coupe-860', 860, 86); save(p.crop(c), 'noyau-avocat', 380, 86)
    print('pit: left %.2f%% top %.2f%% width %.2f%%; ratio %d/%d' % (100*(c[0]-b[0])/W, 100*(c[1]-b[1])/H, 100*(c[2]-c[0])/W, W, H))
if i := load('hills'):
    save(i, 'collines-verger-avocatiers-2200', 2200, 80); save(i, 'collines-verger-avocatiers-1300', 1300, 80); save(i.crop((i.width*55//200, 0, i.width*55//200+int(i.height*1.45), i.height)), 'collines-verger-avocatiers-mobile', 900, 78)
if i := load('scene'):
    save(i, 'paysage-verger', 1000, 80)
if i := load('sapling'): save(i.crop(box(i)), 'jeune-avocatier', 260, 82)
if i := load('top'): save(i.crop(box(i)), 'avocatier-vu-du-ciel', 200, 80)
if i := load('soil'): save(i.convert('RGB'), 'terre-rouge', 1000, 70)
