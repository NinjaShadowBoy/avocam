"""Avocados. Outline taken from the pear path used on the site, itself drawn from the logo."""
from lib import *
OUTL = bez([(200, 548), (288, 548), (360, 486), (354, 388), (348, 292), (279, 252), (270, 188), (262, 128), (250, 74), (200, 74)], 80)
LOGO = np.stack([(OUTL[:, 0]-200)/100, (548-OUTL[:, 1])/100], -1)
PITZ, PITR = 1.5, .77
def shape(sx=1, sz=1, neck=1):
    p = LOGO.copy(); t = p[:, 1]/4.74; p[:, 0] *= sx*(1+(neck-1)*smooth(.45, .8, t)); p[:, 1] *= sz; return p
SKIN = {  # base, light speck, dark, pebble height, roughness
 'hass': ('#2a4a22', '#6f8f3c', '#14240f', .034, .5), 'fuerte': ('#3f7d2c', '#a8cc5a', '#2c6322', .004, .3), 'elite': ('#5b8f30', '#cbd98a', '#3f7728', .008, .34)}
def skin(P, wrap, kind):
    base, speck, dark, h, _ = SKIN[kind]; N = normals(P, wrap)
    if N[len(N)//2, 0] @ (P[len(P)//2, 0]-P.mean((0, 1))) < 0: N = -N
    f = {'hass': 7.5}.get(kind, 9); d1, d2, i = cells(P+.05*fbm(P, 5, 2)[..., None], f, 3); peb = 1-np.clip(d1*1.25, 0, 1)**1.6
    D = P+N*(h*(peb-.5)+.03*fbm(P, .9, 2, 5))[..., None]
    n = fbm(P, 1.6, 4, 2)*.5+.5; c = mix(lin(dark), lin(base), np.clip(.25+.9*n, 0, 1))
    if kind == 'hass': c = mix(c*.55, c*1.35, peb)
    if kind == 'elite': c = mix(c, lin('#5a2636'), .85*smooth(.15, 1.05, .62-.24*P[..., 2]+.22*P[..., 0]+.35*fbm(P, 1.3, 4, 13)))
    s1, _, k = cells(P, 11 if kind == 'hass' else 16, 8); c = mix(c, lin(speck), .75*(1-smooth(.10, .2, s1))*(k > .35))
    return D, c
def smat(kind): return mat('skin_'+kind, rough=SKIN[kind][4], coat=.3 if kind == 'hass' else .5, coatr=.28 if kind == 'hass' else .14, bump=.22 if kind == 'hass' else .08, bscale=26)
def whole(kind='hass', prof=None, res=(520, 420)):
    P, _ = lathe(LOGO if prof is None else prof, *res); P, c = skin(P, True, kind); return grid('avo', P, c, smat(kind), wrap=True)
FLESH = [(0, '#22391c'), (.035, '#2c4f20'), (.05, '#5f9a2e'), (.12, '#8fc044'), (.24, '#bdd45c'), (.45, '#e3df7c'), (.75, '#f1e78f'), (1.2, '#f5ea9c')]
def half(kind='hass', prof=None, pitz=PITZ, pitr=PITR, flesh=FLESH, cut=True):
    pr = LOGO if prof is None else prof; objs = []
    p = resample(pr, 360); th = np.linspace(0, np.pi, 260)
    B = np.stack([p[:, :1]*np.cos(th), p[:, :1]*np.sin(th)*.96, np.repeat(p[:, 1:], 260, 1)], -1); S, c = skin(B, False, kind)
    w = smooth(0, .09, th)*smooth(0, .09, np.pi-th); S = B+(S-B)*w[None, :, None]; objs.append(grid('half', S, c, smat(kind)))
    b = resample(np.concatenate([pr, np.stack([-pr[::-1, 0], pr[::-1, 1]], -1)[1:]]), 900)[:-1]; C = np.array([0, pitz])
    q = np.linspace(0, 1, 380)[:, None, None]; q = 1-(1-q)**1.25; X = C+(b-C)*q; d = np.full(X.shape[:2], 9.)
    for k in range(0, 900, 3): d = np.minimum(d, np.linalg.norm(X-b[min(k, 898)], axis=-1))
    r = np.linalg.norm(X-C, axis=-1); P = np.stack([X[..., 0], np.zeros_like(d), X[..., 1]], -1)
    n = fbm(P, 3, 4, 1); dd = np.clip(d+.03*n*smooth(.03, .2, d), 0, 2)
    y = .05*np.exp(-d/.03)+.012*fbm(P, 2.2, 3, 4)*smooth(.02, .2, d)
    R = pitr*1.035; y = y+np.sqrt(np.clip(R*R-r*r, 0, None))*.93-.02*np.exp(-((r-R)/.05)**2); P[..., 1] = y
    c = ramp(dd, flesh); c = c*(1+.05*fbm(P*np.array([1, 1, .3]), 12, 3, 2))[..., None]
    c = mix(c, lin('#d9b95a'), .55*np.exp(-((r-R*.97)/.05)**2)); c = mix(c, lin('#e2cf77'), .8*smooth(R, R*.9, r))
    objs.append(grid('face', P, c, mat('flesh', rough=.42, sss=.35, sr=(.5, .42, .12), sscale=.22, coat=.22, coatr=.3, bump=.10, bscale=22), wrap=True))
    return objs
def pit(r=PITR, loc=(0, .06, PITZ)):
    t = np.concatenate([np.linspace(-np.pi/2, np.pi/2, 260)]); prof = np.stack([r*np.cos(t), r*np.sin(t)*1.03], -1); P, th = lathe(prof, 420, 260)
    n = fbm(P, 1.3, 4, 6); st = fbm(P*np.array([1, 1, .22]), 7, 4, 2); N = P/np.linalg.norm(P, axis=-1, keepdims=True)
    P = P+N*(.022*n+.009*st)[..., None]; c = ramp(np.clip(.5+.55*n+.5*st, 0, 1), [(0, '#4f240e'), (.35, '#713814'), (.65, '#8a4a1e'), (1, '#a86632')])
    o = grid('pit', P, c, mat('pit', rough=.36, sss=.08, sr=(.4, .15, .05), sscale=.1, coat=.45, coatr=.16, bump=.18, bscale=14), wrap=True); o.location = loc; o.rotation_euler = (.25, .35, .2); return o
