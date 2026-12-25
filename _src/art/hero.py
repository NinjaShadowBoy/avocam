from avocado import *
reset(); which = OPT.get('part', 'half')
objs = half('hass')
objs += [stem([(.0, .12, 4.55), (.02, .1, 4.9), (-.12, .05, 5.25), (-.42, .0, 5.55), (-.72, .02, 5.72)], [.12, .095, .085, .09, .13], '#5d6b2c', '#7a4a22')]
objs += [leaf((.02, .1, 5.02), (1, -.12, .42), up=(-.3, -1, .45), roll=-.25, s=1, L=2.0, W=.46, fold=.3, curl=.32, seed=1, nu=300, nv=141, base='#0d6a30'),
         leaf((.03, .12, 4.93), (1, -.25, -.22), up=(.1, -1, .55), roll=.2, s=1, L=1.15, W=.3, fold=.35, curl=.35, seed=4, nu=240, nv=121, base='#33803a')]
p = pit(loc=(0, -.10, PITZ)); objs.append(p)
g = group(objs, rot=(4, 0, 14))
if which == 'half': p.hide_render = True
if which == 'pit':
    for o in objs[:-1]:
        for q in [o, *o.children]: q.hide_render = True
studio((0, 0, 2.6), 1.15)
cam = camera((0, -17, 3.6), (.05, 0, 2.93), 85, (1000, 1360)); cam.data.shift_x = 0
shoot('hero-'+which)
