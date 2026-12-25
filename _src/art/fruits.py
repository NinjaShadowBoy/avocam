"""One tile illustration per plant: blender -b -P fruits.py -- out=DIR only=orange,mango"""
from avocado import *
import avocado as A
UP = (0, 0, 1)
def ellipsoid_mat(name, **k): return mat(name, **k)
def flip(N, P):
    return -N if N[len(N)//2, 0] @ (P[len(P)//2, 0]-P.mean((0, 1))) < 0 else N
def sit(objs, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    """Group, rotate, then drop onto the ground."""
    g = group(objs, loc, rot, s); bpy.context.view_layer.update(); z = 9
    for o in objs:
        co = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', co); m = np.array(o.matrix_world); z = min(z, (co.reshape(-1, 3)@m[2, :3]+m[2, 3]).min())
    g.location.z -= z-loc[2]; return g
def pair(kind, prof, flesh=FLESH, pz=PITZ, pr=PITR):
    w = [whole(kind, prof), stem([(0, 0, prof[-1, 1]-.12), (.02, 0, prof[-1, 1]+.12), (.10, 0, prof[-1, 1]+.34)], [.11, .09, .12], '#6b7030', '#7a5228', 30)]
    h = half(kind, prof, pz, pr, flesh)+[pit(pr, (0, .06, pz))]
    sit(w, (-.95, 1.15, 0), (0, -9, 30)); sit(h, (.85, -.75, 0), (-13, 6, 17))
def fuerte(): pair('fuerte', shape(.92, 1.04, .92), [(a, {'#22391c': '#3c6e25', '#2c4f20': '#4a8229'}.get(b, b)) for a, b in FLESH], 1.5, .7)
def elite():
    p = shape(1.06, .86, 1.45); pair('elite', p, [(a, {'#22391c': '#4a5a26', '#2c4f20': '#5a7d28'}.get(b, b)) for a, b in FLESH], 1.42, .8)

# ---------- citrus ----------
def citrus(kind):
    lemon = kind == 'citron'; base, hi, deep = ('#f3cf12', '#ffe640', '#c9b514') if lemon else ('#f08c00', '#f9a508', '#d87200')
    fl = [(0, '#f3c81c'), (.5, '#f7de55'), (1, '#fbf0a0')] if lemon else [(0, '#ea7800'), (.5, '#f99a00'), (1, '#ffc040')]
    if lemon: prof = spline([(0, -1.52), (.13, -1.5), (.22, -1.36), (.5, -1.12), (.92, -.55), (1.02, 0), (.9, .6), (.5, 1.12), (.2, 1.28), (0, 1.3)], 260)
    else: a = np.linspace(-np.pi/2, np.pi/2, 260); prof = np.stack([1.2*np.cos(a), 1.14*np.sin(a)-.10*np.exp(-(np.cos(a)/.16)**2)*np.sign(np.sin(a))*(np.sin(a) > 0)], -1)
    m = mat('peel'+kind, rough=.36, sss=.12, sr=(.5, .25, .05), sscale=.1, coat=.35, coatr=.22)
    def peel(P, wrap):
        N = flip(normals(P, wrap), P); d, _, _ = cells(P, 13, 2); d = d+.0; h = -.016*(1-smooth(.05, .42, d))+.02*fbm(P, 1.5, 3, 1)
        c = mix(lin(base), lin(hi), np.clip(.4+.6*fbm(P, 1.7, 3, 4), 0, 1)); c = mix(c, lin(deep), .5*(1-smooth(.05, .3, d)))
        if lemon: c = mix(c, lin('#9fb52a'), .5*smooth(1.0, 1.35, np.abs(P[..., 2]+.1)))
        else: c = mix(c, lin('#8a9a2a'), .6*smooth(.35, .05, np.hypot(P[..., 0], P[..., 1]))*(P[..., 2] > 0))
        return P+N*h[..., None], c
    P, _ = lathe(prof, 520, 420); P, c = peel(P, True); top = prof[-1, 1]
    w = [grid('w', P, c, m, wrap=True), stem([(0, 0, top-.08), (0, 0, top+.05), (.02, 0, top+.10)], [.12, .11, .07], '#6f7a34', '#8a6b3a', 16)]
    k = dict(L=1.55, W=.42, fold=.25, curl=.45, base='#1b7433'); w += [leaf((.03, 0, top+.03), (.9, -.35, .35), up=(-.2, -.5, 1), seed=2, **k)]
    if not lemon: w += [leaf((-.02, .02, top+.03), (-.6, -.35, .28), up=(.3, -.4, 1), seed=5, **{**k, 'L': 1.05, 'W': .32})]
    # half: equatorial cut, facing -Y
    R = 1.0 if lemon else 1.2; hp = prof[prof[:, 1] <= 0]; hp = np.vstack([hp, [R, 0]]); S, _ = lathe(hp, 520, 240); S, cs = peel(S, True)
    e = smooth(.0, .12, -S[..., 2]); L0 = lathe(hp, 520, 240)[0]; S = L0+(S-L0)*e[..., None]
    objs = [grid('h', S, cs, m, wrap=True)]
    q = np.linspace(0, 1, 420)[:, None]; th = np.linspace(0, 2*np.pi, 1100, endpoint=False)[None]*np.ones((420, 1)); r = q*R*np.ones_like(th)
    X = np.stack([r*np.cos(th), r*np.sin(th), np.zeros_like(r)], -1); n = 9 if lemon else 10; wob = .10*noise(np.stack([np.cos(th)*1.5, np.sin(th)*1.5, 0*th], -1), 1.4, 5)
    ph = (th/(2*np.pi)*n+wob*(1-q*.3)); f = np.abs(ph-np.round(ph))/n*2*np.pi*r   # distance to the nearest membrane
    rim = R*(.87 if lemon else .885); inner = R*.085; seg = np.minimum(np.minimum(f-.018*R, (rim-r)), r-inner); corner = smooth(0, .075*R, seg)
    seg = seg-.05*R*np.exp(-(f/(.06*R))**2)*smooth(rim-.16*R, rim, r); pulp = smooth(0, .02*R, seg)
    pol = np.stack([np.cos(th)*8, np.sin(th)*8, r*3.0/R], -1); d1, d2, idn = cells(pol*np.array([1.5, 1.5, 1]), 1, 7); ves = smooth(0, .30, d2-d1)
    cc = ramp(np.clip(.15+.5*ves*idn+.32*ves+.22*r/R, 0, 1), fl); pith = mix(lin('#fff6da'), lin(base), .75*smooth(R*.955, R*.99, r)); c = mix(pith, cc, pulp)
    c = mix(c, lin('#fff4d2'), .55*smooth(.03, 0, f)*smooth(rim, rim-.03, r)*(1-pulp))
    z = -.035*smooth(R*.96, R, r)+pulp*(.022*ves*corner-.012+.03*corner)-.02*np.exp(-(r/(inner*.8))**2); X[..., 2] = z
    objs.append(grid('f', X, c, mat('pulp'+kind, rough=.2, sss=.4, sr=(.5, .38, .08), sscale=.16, coat=.55, coatr=.08), wrap=True))
    if lemon: sit(w, (-.85, .85, 0), (0, 74, -28)); sit(objs, (.95, -.65, 0), (74, 0, 22), 1.08)
    else: sit(w, (-.95, .8, 0), (8, -6, 0)); sit(objs, (.98, -.65, 0), (72, 0, 20))
def orange(): citrus('orange')
def citron(): citrus('citron')

# ---------- mango ----------
def mango_body(nt=520, nz=420):
    a = np.linspace(-np.pi/2, np.pi/2, nz)[:, None]; th = np.linspace(0, 2*np.pi, nt, endpoint=False)[None]; z = 1.55*np.sin(a); r = np.cos(a)**.94
    x = r*np.cos(th)*1.18; y = r*np.sin(th)*.92; x = x+.20*np.sin(a*1.1)*1.0-.16*np.cos(a*2); x = x*(1-.10*np.sin(a)); P = np.stack([x, y, z*np.ones_like(th)], -1); return P
def mangue():
    P = mango_body(); N = flip(normals(P, True), P); D = P+N*(.05*fbm(P, .9, 2, 3)+.006*fbm(P, 6, 3))[..., None]
    t = P[..., 2]/1.55; red = smooth(-.55, .75, .75*t-.55*P[..., 0]+.35*fbm(P, 1.1, 4, 7)); c = mix(lin('#f7ac14'), lin('#f0701a'), smooth(0, .6, red)); c = mix(c, lin('#c62a22'), smooth(.45, 1, red))
    c = mix(c, lin('#8fae33'), .75*smooth(.1, .9, .5*t+.75*P[..., 0]-.1+.25*fbm(P, 1.4, 3, 9))); d, _, k = cells(P, 11, 5); c = mix(c, lin('#ffe39a'), .7*(1-smooth(.07, .16, d))*(k > .3))
    m = mat('mango', rough=.33, sss=.12, sr=(.5, .25, .05), sscale=.12, coat=.4, coatr=.2, bump=.05, bscale=20)
    top = P[-1, 0]; w = [grid('m', D, c, m, wrap=True), stem([top+(0, 0, -.1), top+(.03, 0, .16), top+(.14, 0, .42)], [.10, .065, .07], '#7d7a35', '#6b4a25', 30)]
    k = dict(W=.30, fold=.3, curl=.5, pairs=13); w += [leaf(top+np.array([.05, 0, .2]), (1, -.3, .15), up=(-.1, -.6, 1), L=2.1, seed=3, base='#1a6f33', **k), leaf(top+np.array([.05, 0, .26]), (-.7, -.35, .5), up=(.4, -.6, 1), L=1.35, seed=8, base='#3c8a35', **k)]
    # cheek, flesh side showing, scored into cubes
    n = 460; g = np.linspace(-1, 1, n); u, v = np.meshgrid(g, g); rr = np.sqrt(u*u+v*v-u*u*v*v); k = np.where(np.hypot(u, v) > 0, rr/np.maximum(np.hypot(u, v), 1e-6), 1); s = np.hypot(u, v)*k
    ux = u*np.sqrt(1-v*v/2); vy = v*np.sqrt(1-u*u/2); rad = np.hypot(ux, vy); X = ux*1.02; Z = vy*1.42; y = .42*rad**2-.42
    ca, sa = math.cos(.62), math.sin(.62); a, b = (X*ca+Z*sa)/.33, (-X*sa+Z*ca)/.33; cut = np.minimum(np.abs(a-np.round(a)), np.abs(b-np.round(b)))*.33
    ins = smooth(1, .93, rad); gro = np.exp(-(cut/.032)**2)*ins; y = y+gro*.17-.05*smooth(.02, .14, cut)*ins; F = np.stack([X, y, Z], -1)
    cf = mix(lin('#f79a0c'), lin('#ffc02e'), np.clip(.5+.6*fbm(F, 2.5, 3), 0, 1)); cf = mix(cf, lin('#f08a10'), .6*gro); cf = mix(cf, lin('#dc5a1c'), smooth(.965, .99, rad))
    B = np.stack([X*1.0, .42*rad**2-.42+.62*np.sqrt(np.clip(1-rad**2, 0, 1))+.004, Z], -1); cb = mix(lin('#f0701a'), lin('#c62a22'), np.clip(.5+.4*Z+.4*fbm(B, 1.2, 3), 0, 1))
    h = [grid('hf', F, cf, mat('mangof', rough=.28, sss=.4, sr=(.6, .35, .08), sscale=.18, coat=.45, coatr=.15)), grid('hb', B, cb, m)]
    sit(w, (-.8, .9, 0), (0, 14, 6)); sit(h, (1.0, -.7, 0), (-24, 8, 16), .98)

# ---------- apple ----------
def pomme():
    side = spline([(0, -.80), (.22, -.98), (.5, -1.08), (.86, -.78), (1.16, -.1), (1.18, .42), (.88, .86), (.5, .92), (.2, .72), (0, .46)], 300)
    def ap(P, th, wrap):
        k = np.cos(5*th)*.035*smooth(.2, -1, P[..., 2]); P = P*np.stack([1+k, 1+k, np.ones_like(k)], -1); a = np.arctan2(P[..., 1], P[..., 0]); q = np.stack([np.cos(a)*5, np.sin(a)*5, P[..., 2]*.6], -1)
        st = fbm(q, 2.2, 4, 3); c = mix(lin('#a5141c'), lin('#d4302a'), np.clip(.5+st, 0, 1)); yl = smooth(.05, .8, .55*fbm(P, .8, 3, 6)+.55*st+.25-.2*P[..., 2]+.9*smooth(.45, .1, np.hypot(P[..., 0], P[..., 1]))); c = mix(c, lin('#ecc04c'), .75*yl)
        d, _, kk = cells(P, 9, 5); return P, mix(c, lin('#f4d9a0'), .6*(1-smooth(.05, .12, d))*(kk > .3))
    m = mat('apple', rough=.3, sss=.06, sr=(.4, .15, .05), sscale=.1, coat=.55, coatr=.1); P, th = lathe(side, 480, 360); P, c = ap(P, th[None]*np.ones((360, 1)), True)
    w = [grid('a', P, c, m, wrap=True), stem([(0, 0, .42), (.02, 0, .85), (.13, 0, 1.28)], [.05, .042, .065], '#6b4a25', '#54361b', 40), leaf((.04, 0, .95), (1, -.4, .42), up=(-.2, -.6, 1), L=1.2, W=.36, fold=.35, curl=.5, seed=2, base='#2c8038')]
    p = resample(side, 360); t = np.linspace(0, np.pi, 260); S = np.stack([p[:, :1]*np.cos(t), p[:, :1]*np.sin(t), np.repeat(p[:, 1:], 260, 1)], -1); S, cs = ap(S, t[None]*np.ones((360, 1)), False)
    b = resample(np.concatenate([side, np.stack([-side[::-1, 0], side[::-1, 1]], -1)[1:]]), 900)[:-1]; C = np.array([0, -.12]); q = np.linspace(0, 1, 340)[:, None, None]; X = C+(b-C)*q; d = np.full(X.shape[:2], 9.)
    for k in range(0, 899, 3): d = np.minimum(d, np.linalg.norm(X-b[k], axis=-1))
    x, z = X[..., 0], X[..., 1]-C[1]; F = np.stack([x, .03*np.exp(-d/.03), X[..., 1]], -1); core = (np.abs(x)/.46)**2+((z-.02-.12*np.abs(x))/.50)**2; line = np.exp(-((np.sqrt(core)-1)/.045)**2)
    c = ramp(d+.01*fbm(F, 4, 3), [(0, '#a5141c'), (.018, '#c8352c'), (.035, '#eadb9a'), (.12, '#f7ecc0'), (.5, '#fcf3d3')]); c = mix(c, lin('#d5cf86'), .6*line); c = mix(c, lin('#f3e3ad'), .5*smooth(1, .6, core))
    pod = (np.abs(np.abs(x)-.17)/.105)**2+((z)/.25)**2; F[..., 1] += .10*np.sqrt(np.clip(1-pod, 0, 1)); c = mix(c, lin('#c79a4e'), .75*smooth(1.1, .7, pod)); c = mix(c, lin('#b99c5a'), .5*np.exp(-(x/.018)**2)*smooth(.2, .4, np.abs(z)))
    h = [grid('hs', S, cs, m), grid('hf', F, c, mat('applef', rough=.34, sss=.3, sr=(.5, .42, .25), sscale=.15, coat=.3, coatr=.2, bump=.08, bscale=25), wrap=True), stem([(0, .03, .42), (-.02, .03, .8), (-.10, .03, 1.15)], [.045, .04, .06], '#6b4a25', '#54361b', 40)]
    for s in (-1, 1):
        a = np.linspace(-np.pi/2, np.pi/2, 60); sp = np.stack([.075*np.cos(a)*(1-.35*np.sin(a)), .19*np.sin(a)], -1); Q_, _ = lathe(sp, 60, 60); o = grid('seed', Q_, lin('#4a200d')*np.ones(3), mat('seed', rough=.25, coat=.6, coatr=.1), wrap=True); o.location = (s*.17, .045, -.13); o.rotation_euler = (0, -s*.12, 0); h.append(o)
    sit(w, (-.85, .85, 0), (0, 5, 12)); sit(h, (.95, -.7, 0), (-15, 7, 16))

# ---------- soursop ----------
def corossol():
    side = spline([(0, -1.72), (.32, -1.62), (.78, -1.18), (1.14, -.45), (1.26, .25), (1.08, .92), (.66, 1.28), (.25, 1.30), (0, 1.2)], 300); green = ('#2f6d2c', '#578f34', '#9dbd58')
    def body(P): x = P[..., 0]; z = P[..., 2]; return P+np.stack([.16*np.sin(z*1.3+.4)+0*x, 0*x, .10*x*(z > 9)], -1)
    def bodyskin(P, wrap):
        N = flip(normals(P, wrap), P); D = P+N*(.05*fbm(P, 1.3, 3, 2))[..., None]; return D, mix(lin(green[0]), lin(green[1]), np.clip(.45+.8*fbm(P, 1.8, 4, 1), 0, 1))
    m = mat('sour', rough=.5, coat=.15, bump=.2, bscale=20, sss=.05, sr=(.2, .3, .1), sscale=.1)
    def spines(n, keep=lambda p: True):
        V = []; F = []; C = []; k = 0; rs = np.random.default_rng(4); pr = resample(side, 400)
        for i in range(n):
            f = (i+.5)/n; # area-weighted placement
            ar = np.cumsum(pr[:, 0]); j = np.searchsorted(ar, f*ar[-1]); j = min(max(j, 2), 397); a = i*2.399963+rs.normal()*.12; T = pr[j+2]-pr[j-2]; nn = np.array([T[1]*math.cos(a), T[1]*math.sin(a), -T[0]]); nn /= np.linalg.norm(nn)
            p = body(np.array([pr[j, 0]*math.cos(a), pr[j, 0]*math.sin(a), pr[j, 1]])); 
            if not keep(p): continue
            h = .19*rs.uniform(.8, 1.15); dn = np.array([0, 0, -1.])-nn*(-nn[2]); q = np.linspace(0, 1, 9)[:, None]; ax = p+nn*(q*h-.03)+dn*(.55*h*q**2); T_ = tube(ax, .072*(1-q[:, 0])**1.05+.007, 10); m0 = np.arange(90).reshape(9, 10); b = np.roll(m0, -1, 1)
            V.append(T_.reshape(-1, 3)); F.append(np.stack([m0[:-1], b[:-1], b[1:], m0[1:]], -1).reshape(-1, 4)+k); k += 90; C.append((mix(lin(green[1]), lin(green[2]), q[:, 0]*.6)[:, None]*np.ones((1, 10, 1))).reshape(-1, 3)); C[-1][-10:] = lin('#5a4a22')
        return mesh('sp', np.concatenate(V), np.concatenate(F), np.concatenate(C), m)
    P, th = lathe(side, 420, 320); D, c = bodyskin(body(P), True); t = body(np.array([[0, 0, 1.2]]))[0]
    w = [grid('s', D, c, m, wrap=True), spines(300), stem([t+(0, 0, -.1), t+(.02, 0, .25), t+(-.12, 0, .6)], [.13, .10, .13], '#6e6a35', '#6b4a25', 40)]
    w += [leaf(t+np.array([0, 0, .32]), (1, -.35, .25), up=(-.2, -.6, 1), L=1.7, W=.42, fold=.25, curl=.5, seed=2, base='#14652e'), leaf(t+np.array([-.05, 0, .42]), (-.8, -.4, .35), up=(.3, -.6, 1), L=1.2, W=.34, fold=.25, curl=.5, seed=6, base='#2f8038')]
    # half
    p = resample(side, 300); a = np.linspace(0, np.pi, 220); S = body(np.stack([p[:, :1]*np.cos(a), p[:, :1]*np.sin(a), np.repeat(p[:, 1:], 220, 1)], -1)); S2, cs = bodyskin(S, False); e = smooth(0, .1, a)*smooth(0, .1, np.pi-a); S2 = S+(S2-S)*e[None, :, None]
    b = body(np.concatenate([side, np.stack([-side[::-1, 0], side[::-1, 1]], -1)[1:]])[:, [0, 0, 1]]*np.array([1, 0, 1]))[:, [0, 2]]; b = resample(b, 900)[:-1]; C = np.array([.08, -.1]); q = np.linspace(0, 1, 360)[:, None, None]; X = C+(b-C)*q; d = np.full(X.shape[:2], 9.)
    for k in range(0, 899, 3): d = np.minimum(d, np.linalg.norm(X-b[k], axis=-1))
    ang = np.arctan2(X[..., 1]-C[1], X[..., 0]-C[0]); rr = np.linalg.norm(X-C, axis=-1); F = np.stack([X[..., 0], 0*d, X[..., 1]], -1); ax = np.clip(X[..., 1], -1.1, .85); dx = X[..., 0]-.08; dz = X[..., 1]-ax*.85; A2 = np.arctan2(dz, dx); fib = fbm(np.stack([np.cos(A2)*6+X[..., 1]*2.2, np.sin(A2)*6, np.hypot(dx, dz)*1.1], -1), 1.6, 4, 3)
    lob = fbm(F, 3.2, 3, 8); c = ramp(d+.012*lob, [(0, '#2b6b2b'), (.03, '#5f9a35'), (.06, '#cfdc97'), (.12, '#f4f1d6'), (.4, '#fffbee')]); c = c*(1+.13*np.clip(fib, -1, .5))[..., None]; c = mix(c, lin('#eadfb0'), .55*np.exp(-(dx/.07)**2)*smooth(1.25, .8, np.abs(X[..., 1])))
    F[..., 1] = .04*np.exp(-d/.03)-smooth(.05, .25, d)*(.035*fib+.05*lob); h = [grid('hs', S2, cs, m), grid('hf', F, c, mat('sourf', rough=.3, sss=.35, sr=(.5, .5, .4), sscale=.15, coat=.5, coatr=.14), wrap=True), spines(300, lambda p: p[1] > .1)]
    for x, z, r in [(-.52, .55, 40), (.62, .60, -35), (-.62, -.12, 75), (.72, -.05, -70), (-.48, -.72, 110), (.55, -.68, -115), (-.12, 1.0, 10), (.18, -1.18, 170)]:
        an = np.linspace(-np.pi/2, np.pi/2, 60); sp = np.stack([.10*np.cos(an)*(1-.3*np.sin(an)), .19*np.sin(an)], -1); Q_, _ = lathe(sp, 60, 60); Q_[..., 1] *= .7; o = grid('seed', Q_, lin('#1c0f0a')*np.ones(3), mat('seedb', rough=.2, coat=.8, coatr=.07), wrap=True); o.location = (x, -.045, z); o.rotation_euler = (0, math.radians(-r+180), 0); h.append(o)
    sit(w, (-.95, 1.0, 0), (0, 6, 0)); sit(h, (1.0, -.8, 0), (-15, 6, 14), .95)

# ---------- sapodilla ----------
def sapotille():
    a = np.linspace(-np.pi/2, np.pi/2, 300); side = np.stack([1.14*np.cos(a), 1.10*np.sin(a)-.06*np.exp(-(np.cos(a)/.12)**2)*(np.sin(a) > 0)], -1); m = mat('sapo', rough=.72, bump=.55, bscale=30, detail=8, spec=.35)
    def sk(P, wrap):
        N = flip(normals(P, wrap), P); n = fbm(P, 11, 4, 2); D = P+N*(.035*fbm(P, 1.1, 3, 4)+.006*n)[..., None]; c = ramp(np.clip(.5+.5*n+.16*fbm(P, 1.4, 3, 7), 0, 1), [(0, '#774a28'), (.5, '#9a693c'), (1, '#bd8d56')]); return D, c
    P, _ = lathe(side, 460, 340); D, c = sk(P, True)
    w = [grid('s', D, c, m, wrap=True), stem([(0, 0, 1.0), (.01, 0, 1.2), (.09, 0, 1.5)], [.07, .055, .07], '#7a5a35', '#5b3d22', 30), leaf((.03, 0, 1.22), (1, -.4, .35), up=(-.2, -.6, 1), L=1.5, W=.38, fold=.25, curl=.45, seed=3, base='#176a31'), leaf((.02, 0, 1.28), (-.7, -.4, .5), up=(.3, -.6, 1), L=1.0, W=.28, fold=.25, curl=.45, seed=7, base='#3a8a3a')]
    for k in range(5): # sepals
        t = k*2*np.pi/5; o = leaf((0, 0, 1.03), (math.cos(t), math.sin(t), .12), L=.3, W=.10, curl=.6, seed=k, nu=20, nv=9, base='#7a5a35', vein='#8a6a45'); w.append(o)
    hp = side[side[:, 1] <= 0]; hp = np.vstack([hp, [1.14, 0]]); S, _ = lathe(hp, 460, 200); S2, cs = sk(S, True); S2 = S+(S2-S)*smooth(0, .12, -S[..., 2])[..., None]; h = [grid('h', S2, cs, m, wrap=True)]
    q = np.linspace(0, 1, 360)[:, None]; th = np.linspace(0, 2*np.pi, 900, endpoint=False)[None]*np.ones((360, 1)); r = q*1.14*np.ones_like(th); X = np.stack([r*np.cos(th), r*np.sin(th), 0*r], -1); f = fbm(np.stack([np.cos(th)*5, np.sin(th)*5, r*2], -1), 2, 4, 3); g = fbm(X, 7, 3, 5)
    c = ramp(np.clip(r/1.14+.02*g, 0, 1), [(0, '#efcf96'), (.2, '#dfab62'), (.55, '#cc8a3e'), (.85, '#bd7a32'), (.955, '#a5652b'), (.985, '#7d4c26')]); c = c*(1+.16*f+.10*g)[..., None]; n = 5; sg = np.abs(((th/(2*np.pi)*n) % 1)-.5)*2; c = mix(c, lin('#fbe3b4'), .5*np.exp(-((1-sg)/.05)**2)*smooth(.6, .15, r)*smooth(.02, .1, r))
    z = -.03*smooth(1.09, 1.14, r)+.012*g+.012*f; pods = 9*np.ones_like(r)
    for k in range(5):
        t = (k+.5)*2*np.pi/5+np.pi/2-np.pi/5; px, py = .47*math.cos(t), .47*math.sin(t); dx, dy = X[..., 0]-px, X[..., 1]-py; al = dx*math.cos(t)+dy*math.sin(t); ac = -dx*math.sin(t)+dy*math.cos(t); pods = np.minimum(pods, (al/.29)**2+(ac/.115)**2)
        an = np.linspace(-np.pi/2, np.pi/2, 80); sp = np.stack([.098*np.cos(an)*(1-.12*np.sin(an)), .265*np.sin(an)], -1); Q_, _ = lathe(sp, 80, 80); Q_[..., 1] *= .8; cq = mix(lin('#170d08'), lin('#d9c3a0'), smooth(.02, .0, np.abs(Q_[..., 0]-.075))*0); o = grid('seed', Q_, cq, mat('seeds', rough=.16, coat=1, coatr=.05), wrap=True); o.location = (px, py, .0); o.rotation_euler = (math.pi/2, 0, t-math.pi/2+math.pi); o.rotation_euler = Euler((-math.pi/2, 0, t-math.pi/2)); h.append(o)
    z -= .09*np.sqrt(np.clip(1.15-pods, 0, 1)); c = mix(c, lin('#a8672c'), .5*np.exp(-((pods-1.15)/.35)**2)); X[..., 2] = z; h.append(grid('f', X, c, mat('sapof', rough=.3, sss=.4, sr=(.6, .35, .12), sscale=.17, coat=.5, coatr=.16), wrap=True))
    sit(w, (-.9, .8, 0), (4, -5, 0)); sit(h, (.95, -.65, 0), (72, 0, 18))

# ---------- bananas ----------
def hand(kind):
    pl = kind == 'plantain'; n = 5; objs = []; cr = np.array([0, 0, 3.0]); L = 3.5 if pl else 3.0; rad = .37 if pl else .36; bend = 1.0 if pl else 1.45
    base, edge, tipc, neck = ('#7da32f', '#5f8a24', '#35301a', '#8fae48') if pl else ('#f7cb06', '#dca800', '#4a3316', '#a9b53a')
    m = mat('ban'+kind, rough=.42, sss=.10, sr=(.4, .38, .05), sscale=.08, coat=.25, coatr=.3, bump=.08, bscale=18)
    for i in range(n):
        f = i-(n-1)/2; t = np.linspace(0, 1, 150); ph = (.12 if pl else .02)+f*(.17 if pl else .19)+bend*t**1.15      # heading, from straight down towards the right
        xz = np.cumsum(np.stack([np.sin(ph), -np.cos(ph)], -1), 0)*L*(1-.03*abs(f))/150
        pts = cr+np.stack([f*.13+xz[:, 0], f*.24+f*.16*np.sin(t*2.2), f*.05+xz[:, 1]], -1)
        w = smooth(0, .20, t)*(1-smooth(.80, 1, t)**1.4*.78); R = rad*(.30+.70*w)*np.where(t < .16, .72+.28*smooth(.05, .16, t), 1); R[-1] = R[-2]*.8; na = 60; P = tube(pts, R, na, 5, .06 if pl else .045); th = np.linspace(0, 2*np.pi, na, endpoint=False)
        T = np.tile(t[:, None], (1, na)); q = P*1.; no = fbm(q, 1.6, 4, i); c = mix(lin(base), lin(base)*np.array([1.12, 1.12, 1.1]), np.clip(.5+no, 0, 1)); rid = np.exp(-((1-np.cos(5*th))/.12)**2)[None]*np.ones_like(T); c = mix(c, lin(edge), .55*rid*(.6+.4*no)); c = mix(c, lin(neck), .85*smooth(.24, .04, T)); c = mix(c, lin('#a4b83c' if not pl else '#6b9428'), .5*smooth(.80, .95, T))
        d, _, kk = cells(q*np.array([1, 1, .6]), 5, 3+i); c = mix(c, lin('#7a4d14' if not pl else '#4a5a1e'), (.65 if not pl else .4)*(1-smooth(.05, .15+.12*kk, d+.12*fbm(q, 9, 3)))*(kk > .52)); c = mix(c, lin(tipc), smooth(.965, .985, T+.012*fbm(q, 8, 2)))
        o = grid('b', P, c, m, wrap=True); e = grid('e', np.stack([P[-1], P[-1].mean(0)+(P[-1]-P[-1].mean(0))*.02+(pts[-1]-pts[-2])*2]), lin('#2a1d0f')*np.ones(3), m, wrap=True); objs += [o, e]
    a, b_ = ('#8c8f3a', '#6b5426') if not pl else ('#7d8f3a', '#5d6b2c')
    objs.append(stem([cr+(-.36, -.60, -.08), cr+(-.2, -.32, .10), cr+(-.04, 0, .16), cr+(.16, .32, .18), cr+(.34, .60, .10)], [.16, .25, .29, .25, .16], a, a, 50, knob=.05)); objs.append(stem([cr+(-.04, 0, .1), cr+(-.16, 0, .45), cr+(-.42, 0, .86)], [.25, .17, .20], a, b_, 40)); return objs
def banane(): sit(hand('banane'), (-1.0, .2, 0), (4, 0, -14), 1)
def plantain(): sit(hand('plantain'), (-1.0, .2, 0), (4, 0, -14), .95)

VIEW = {'fuerte': ((0, -17, 5.6), (-.05, 0, 2.62), 6.3, (900, 900)), 'elite': ((0, -17, 5.6), (-.05, 0, 2.25), 5.9, (900, 900)), 'corossol': ((0, -17, 5.8), (.05, 0, 1.95), 6.3, (900, 720)), 'orange': ((0, -17, 6), (.05, 0, 1.35), 5.3, (900, 720)),
        'banane': ((0, -17, 5.0), (.0, 0, 1.75), 5.9, (900, 720)), 'plantain': ((0, -17, 5.0), (.0, 0, 1.75), 5.9, (900, 720)), 'mangue': ((0, -17, 5.8), (.05, 0, 1.75), 5.9, (900, 720)), 'sapotille': ((0, -17, 6), (.05, 0, 1.4), 5.3, (900, 720))}
for name in OPT.get('only', 'fuerte,elite,orange,citron,mangue,pomme,corossol,sapotille,banane,plantain').split(','):
    reset(); globals()[name](); floor(); l, t, o, r = VIEW.get(name, ((0, -17, 6.0), (.05, 0, 1.2), 5.2, (900, 720))); studio((0, 0, 1.2), 1); camera(l, t, res=r, ortho=o); shoot(name)
