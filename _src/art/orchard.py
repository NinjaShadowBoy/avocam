"""Growing tree (one frame per age), hills for the hero, sapling, field seen from above.
blender -b -P orchard.py -- out=DIR only=t0,t36,scene,hills,sapling,top,soil"""
from avocado import *
rs0 = np.random.default_rng(11); NT = 330
Zd = rs0.uniform(-.75, 1, NT); Az = np.arange(NT)*2.399963+rs0.normal(0, .25, NT); Rad = rs0.uniform(.45, 1, NT)**.5
DIR = np.stack([np.sqrt(1-Zd**2)*np.cos(Az), np.sqrt(1-Zd**2)*np.sin(Az), Zd], -1)
def place(P, M): return P@np.array(M.to_3x3()).T+np.array(M.translation)
def leaves(items, nu=13, nv=5):
    """items: (pos, direction, size, tint, seed) merged into one mesh."""
    V, F, C, k = [], [], [], 0; idx = np.arange(nu*nv).reshape(nu, nv); f0 = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    bank = [leaf_arrays(L=1, W=.21, fold=.35, curl=.35+.12*j, wave=.03, seed=j, nu=nu, nv=nv, base=b) for j, b in enumerate(['#1d5f2a', '#2a7434', '#357f33', '#236a35'])]
    for p, d, s, tint, sd in items:
        P, c = bank[sd % 4]; V.append(place(P.reshape(-1, 3), basis(p, d, (.05, -.12, 1), (sd % 7-3)*.14, s))); F.append(f0+k); k += nu*nv; C.append(c.reshape(-1, 3)*(1-tint[3])+np.array(tint[:3])*tint[3])
    return mesh('leaves', np.concatenate(V), np.concatenate(F), np.concatenate(C), leafmat())
def tree(m, bag=False, fruits=None, flowers=None, tie=True, lod=1, seed=0):
    rs = np.random.default_rng(5+seed); g = m/36; objs = []; H = .95+2.75*g**.9; z0 = .62 if bag else 0; R = .24+1.42*g**1.1; nt = int((7+275*g**1.4)*lod); cz = z0+H*(.70-.07*g); Rz = H*.40*(1-.25*(1-g))
    wig = lambda t: np.stack([.07*np.sin(t*4+1)*(.5+g), .05*np.sin(t*3)*(.5+g), 0*t], -1)*np.minimum(t*3, 1)[..., None]; t = np.linspace(0, 1, 60); top = cz+Rz*.55
    trunk = wig(t)+np.stack([0*t, 0*t, z0-.05+t*(top-z0)], -1); r0 = .028+.10*g; objs.append(stem(list(trunk[::6]), [r0*1.35, r0, r0*.9, r0*.7, r0*.45, r0*.2], '#6b4a30', '#75803c' if m < 14 else '#6b5030', 70))
    tips = []
    for i in range(nt):
        d = DIR[i]; tip = np.array([0, 0, cz])+d*np.array([R, R, Rz])*Rad[i]*(1+.12*rs.normal()); s = float(np.clip((tip[2]-z0-.30*np.hypot(*tip[:2]))/(top-z0)*.82, .24, .97)); b = np.array([np.interp(s, t, trunk[:, j]) for j in range(3)])
        if np.linalg.norm(tip-b) > .1 and i < 80:
            mid = b+(tip-b)*.5+np.array([0, 0, -.10*np.linalg.norm(tip-b)]); objs.append(grid('br', tube(spline([b, mid, tip], 10), np.linspace(r0*.27+.004, .009, 10), 7), lin('#6f7438' if m < 14 else '#665032')*np.ones(3), mat('stem', rough=.75), wrap=True))
        tips.append((tip, d))
    it = []; Ls = .46-.10*g
    for i, (p, d) in enumerate(tips):
        for j in range(9 if m > 8 else 5):
            a = j*2.4+i; o = np.array([math.cos(a), math.sin(a), .15+.5*rs.random()]); q = d*np.array([.9, .9, .6])+o*.95+(0, 0, -.12); young = (.16, .34, .05, .45) if rs.random() < .16 else (.03, .10, .02, .0); s = Ls*rs.uniform(.7, 1.15); it.append((p-d*.05*j/9, q, s, young, int(rs.integers(1000))))
    if m < 12:
        for j in range(5+m//2): a = j*2.4+.6; z = z0+H*(.42+.45*j/(5+m//2)); it.append((np.array([np.interp((z-z0)/(top-z0), t, trunk[:, k]) for k in range(3)]), np.array([math.cos(a), math.sin(a), .25]), .42, (.03, .1, .02, 0), j))
    objs.append(leaves(it)); order = sorted(range(len(tips)), key=lambda i: tips[i][0][1]+.35*tips[i][0][2]+.2*(i % 5))
    if flowers:
        V, F, C, k = [], [], [], 0; sp, _ = lathe(np.stack([np.cos(np.linspace(-1.57, 1.57, 6)), np.sin(np.linspace(-1.57, 1.57, 6))], -1), 7, 6); ix = np.arange(42).reshape(6, 7); bb = np.roll(ix, -1, 1); f0 = np.stack([ix[:-1], bb[:-1], bb[1:], ix[1:]], -1).reshape(-1, 4)
        for i in order[:int(len(tips)*flowers)]:
            p, d = tips[i]; ax = d*np.array([1, 1, .5])+(0, -.35, .75); ax /= np.linalg.norm(ax)
            for j in range(26): q = j/26; V.append(sp.reshape(-1, 3)*.021*rs.uniform(.7, 1.3)+p+ax*(.08+.27*q)+rs.normal(size=3)*.055*(1.15-q)); F.append(f0+k); k += 42; C.append(np.ones((42, 3))*mix(lin('#dfe07a'), lin('#fbf2a8'), rs.random()))
        objs.append(mesh('fl', np.concatenate(V), np.concatenate(F), np.concatenate(C), mat('flower', rough=.6, sss=.2)))
    if fruits:
        n = 0; used = []; base = None
        for i in order:
            p, d = tips[i]
            if any(np.hypot(p[0]-u[0], p[2]-u[2]) < .50 for u in used) or p[1] > .1: continue
            used.append(p); q = p*np.array([1.02, 1, 1])+np.array([0, -.16, -.10]); s = .088*rs.uniform(.88, 1.1)*fruits[1]
            if base is None: P, _ = lathe(LOGO, 110, 90); P, c = skin(P, True, 'hass'); P[..., 2] -= 4.74; o = grid('fr', P, c*1.5, smat('hass'), wrap=True); base = o.data
            else: o = bpy.data.objects.new('fr', base); bpy.context.collection.objects.link(o)
            o.location = q+(0, 0, -.12); o.scale = (s,)*3; o.rotation_euler = (rs.normal()*.10, rs.normal()*.12, rs.random()*6); objs += [o, stem([p, (p+q)/2+(0, -.05, .06), q+(0, 0, -.14)], [.011, .010, .014], '#7f8c3a', n=10)]; n += 1
            if n >= fruits[0]: break
    if tie: z = z0+.20+.05*g; c = np.array([np.interp((z-z0+.05)/(top-z0), t, trunk[:, k]) for k in range(3)]); c[2] = z; objs.append(grid('tie', tube([c+(0, 0, -.055), c+(0, 0, -.02), c+(0, 0, .02), c+(0, 0, .055)], [r0*1.18+.006, r0*1.22+.012, r0*1.2+.012, r0*1.12+.006], 24), lin('#f3e7a8')*np.ones(3), mat('tape', rough=.4, coat=.3), wrap=True))
    if bag:
        a = np.linspace(0, 2*np.pi, 160, endpoint=False)[None]; z = np.linspace(0, 1, 90)[:, None]; r = .27*(1-.10*(1-z)**6-.0*z)*(1+.02*np.sin(a*9+z*7)); P = np.stack([r*np.cos(a), r*np.sin(a), z*.64*np.ones_like(a)], -1); N = np.stack([np.cos(a)*np.ones_like(z), np.sin(a)*np.ones_like(z), 0*a*z], -1); P = P+N*(.022*fbm(P*np.array([1, 1, 2.2]), 5, 4, 3))[..., None]
        objs.append(grid('bag', P, lin('#23251f')*np.ones(3), mat('bag', rough=.32, coat=.4, coatr=.2, bump=.15, bscale=12), wrap=True)); objs.append(ground_disc(.262, .60, .03))
    return objs
def soilcol(P, f=1): n = fbm(P, 3*f, 5, 1); return ramp(np.clip(.5+.5*n, 0, 1), [(0, '#5a3016'), (.5, '#7e441d'), (1, '#96592f')])
def ground_disc(R, z, h, seed=2, n=110):
    r = np.linspace(0.001, 1, n)[:, None]; a = np.linspace(0, 2*np.pi, 260, endpoint=False)[None]; P = np.stack([R*r*np.cos(a), R*r*np.sin(a), z+h*(1-r**2)*np.ones_like(a)], -1); d, _, i = cells(P, 9/max(R, .35)**.6, seed); P[..., 2] += (1-smooth(.1, .75, d))*.10*h/.03*.12*(1-r**4)+.25*h*fbm(P, 6, 4, seed)*(1-r**6); return grid('soil', P, soilcol(P, 2)*(.8+.4*i)[..., None], mat('soil', rough=.95, bump=.6, bscale=25, spec=.2), wrap=True)
AGES = {0: {}, 4: {}, 8: {}, 12: {}, 15: {}, 18: dict(flowers=.35), 21: dict(flowers=.6), 24: dict(fruits=(2, .75)), 28: dict(fruits=(6, .95)), 32: dict(fruits=(10, 1)), 36: dict(fruits=(15, 1.05))}
def tcam(): camera((0, -20, 3.2), (0, 0, 2.12), res=(840, 780), ortho=5.4)
def grass(terr, n, box, size=.2, seed=3, cols=('#4a7f30', '#86ad48')):
    rs = np.random.default_rng(seed); x = rs.uniform(box[0], box[1], n); y = rs.uniform(box[2], box[3], n); z = terr(x, y); h = size*rs.uniform(.5, 1.3, n); a = rs.uniform(0, 6.28, n); l = rs.normal(0, .35, (n, 2)); w = size*.07
    p = np.stack([x, y, z], -1); s = np.stack([np.cos(a)*w, np.sin(a)*w, 0*a], -1); top = p+np.stack([l[:, 0]*h, l[:, 1]*h, h], -1); mid = p+np.stack([l[:, 0]*h*.35, l[:, 1]*h*.35, h*.6], -1)
    V = np.stack([p-s, p+s, mid+s*.7, mid-s*.7, top+s*.1, top-s*.1], 1).reshape(-1, 3); k = np.arange(n)[:, None]*6; F = np.concatenate([k+[0, 1, 2, 3], k+[3, 2, 4, 5]]); c = mix(lin(cols[0]), lin(cols[1]), rs.random(n)); C = np.repeat(c[:, None], 6, 1)*np.array([.6, .6, 1, 1, 1.25, 1.25])[None, :, None]; return mesh('grass', V, F, C.reshape(-1, 3), mat('grass', rough=.6, transl=.3))
def haze(col, near, far, k=.9):
    """Aerial perspective: blend every material towards the sky colour with distance."""
    for m in list(_mats_all()):
        N = m.node_tree.nodes; L = m.node_tree.links; out = N['Material Output']; src = out.inputs[0].links[0].from_socket; cd = N.new('ShaderNodeCameraData'); mp = N.new('ShaderNodeMapRange'); mp.inputs[1].default_value = near; mp.inputs[2].default_value = far; mp.inputs[4].default_value = k
        e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(col), 1); x = N.new('ShaderNodeMixShader'); L.new(cd.outputs['View Distance'], mp.inputs[0]); L.new(mp.outputs[0], x.inputs[0]); L.new(src, x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], out.inputs[0])
def _mats_all(): return [m for m in bpy.data.materials if m.use_nodes]
def sun(rot, power, ang=4, col=(1, .93, .78)):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.angle = math.radians(ang); l.color = col; o = bpy.data.objects.new('sun', l); bpy.context.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
def terrain(fn, colfn, xs, ys, m):
    X, Y = np.meshgrid(xs, ys); Z = fn(X, Y); P = np.stack([X, Y, Z], -1); return grid('land', P, colfn(P), m)
def scatter(src, pts, rs, s=(.8, 1.2)):
    for p in pts:
        k = rs.uniform(*s); a = rs.uniform(0, 6.28); M = Matrix.Translation(Vector(p)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(k, 4)
        for o in src: q = bpy.data.objects.new('i', o.data); q.matrix_world = M @ o.matrix_world; bpy.context.collection.objects.link(q)
def proto(m, **k):
    """A tree merged into one mesh, to be instanced."""
    objs = tree(m, tie=False, **k); objs = [o for o in objs if o.type == 'MESH']; allo = objs+[c for o in objs for c in o.children]; bpy.context.view_layer.update()
    for o in allo: o.data = o.data.copy()
    with bpy.context.temp_override(active_object=allo[0], object=allo[0], selected_objects=allo, selected_editable_objects=allo): bpy.ops.object.join()
    o = allo[0]; o.hide_render = True; return o
def field(P, seed=0):
    d, d2, i = cells(P*np.array([1, .55, 0]), .11, 21+seed); c = ramp(i, [(0, '#5f9a34'), (.3, '#86b83f'), (.55, '#a9c94c'), (.8, '#6ea63a'), (1, '#c3cf5d')]); c = c*(1+.18*fbm(P, .8, 4, 2))[..., None]; return mix(c, lin('#4d7f2b'), .6*(1-smooth(.0, .06, d2-d)))
for name in OPT.get('only', 'scene,hills,sapling,top,soil,'+','.join('t%d' % a for a in AGES)).split(','):
    reset(); rs = np.random.default_rng(3)
    if name[0] == 't' and name[1:].isdigit():
        a = int(name[1:]); tree(a, bag=a < 4, **AGES[a]); 
        if a >= 4: ground_disc(.55+.35*a/36, -.02, .11)
        floor(); studio((0, 0, 2.2), 1.05); tcam()
    elif name == 'sapling':
        tree(5, tie=False); ground_disc(.36, -.03, .10); studio((0, 0, .8), .8); camera((0, -20, 2.6), (0, 0, .80), res=(420, 460), ortho=2.25)
    elif name == 'top':
        tree(36, tie=False); sun((38, 32, 0), 3.2, 6); camera((0, 0, 30), (0, 0, 0), res=(420, 420), ortho=4.7); bpy.context.scene.camera.rotation_euler = (0, 0, 0)
    elif name == 'soil':
        xs = np.linspace(-6.2, 6.2, 760); ys = np.linspace(-3.6, 3.6, 440); fn = lambda x, y: (lambda q: .035*fbm(q, 2.2, 6, 3)+sum(a*np.sqrt(np.clip(1-(cells(q+.12*fbm(q, 4, 2, 5)[..., None], f, 4)[0]/.62)**2, 0, 1))*(cells(q, f, 4)[2] > .45) for a, f in ((.07, 5), (.035, 11))))(np.stack([x, y, 0*x], -1))
        terrain(fn, lambda P: mix(soilcol(P, 1.2), lin('#8a4d24'), .55), xs, ys, mat('soil', rough=.95, bump=.6, bscale=25, spec=.2)); sun((38, 30, 0), 3.4, 5); camera((0, 0, 30), (0, 0, 0), res=(1200, 680), ortho=12); bpy.context.scene.camera.rotation_euler = (0, 0, 0)
    else:
        hero = name == 'hills'; W = 62 if hero else 40
        def h(x, y):
            q = np.stack([x, y, 0*x], -1); near = smooth(2, 14, y)
            return (1-smooth(1.4, 2, y))*(.10*fbm(q, 2.6, 5, 7)+.07*np.abs(noise(q, 6, 4)))+near*(2.0*noise(q, .075, 5)+1.0*noise(q, .16, 8)+.05*(y-8))+smooth(34, 95, y)*(9+7*noise(q, .035, 12)+2.4*fbm(q, .09, 4, 3))+.03*fbm(q, 2.2, 3, 4)
        def col(P):
            c = field(P); y = P[..., 1]+.7*fbm(P, .35, 3, 6); c = mix(soilcol(P, .6), c, smooth(1.6, 2.2, y)); return mix(c, lin('#4f8a4a'), .75*smooth(40, 70, y))
        ys = np.concatenate([np.linspace(-6, 4, 150), np.linspace(4.05, 40, 260), np.linspace(40.3, 110, 130)]); terrain(h, col, np.linspace(-W, W, 680), ys, mat('land', rough=.9, bump=.4, bscale=12, spec=.15))
        big = [proto(30, lod=.85, seed=i, fruits=None) for i in range(2)]; pts = [[], []]
        for r_ in range(15):
            y0 = 8.5+r_*2.7
            for c_ in range(int(-W*.9/2.3), int(W*.9/2.3)):
                x = c_*2.3+rs.normal()*.12+(r_ % 2)*.6; y = y0+1.4*math.sin(x*.13+r_*.12)+rs.normal()*.12
                pts[rs.integers(2)].append((x, y))
        for i in range(260): pts[i % 2].append((rs.uniform(-W, W), rs.uniform(48, 84)))
        for i in (0, 1):
            p = np.array(pts[i]); q = np.c_[p, 0*p[:, 0]]; keep = (noise(q, .06, 31) > (-.12 if hero else -.02)) | (p[:, 1] > 48); p = p[keep]; pts[i] = np.c_[p, h(p[:, 0], p[:, 1])-.05]
        for b, p in zip(big, pts): scatter([b], p, rs, (.50, .70))
        n = 60000 if hero else 45000; grass(h, n, (-W*.42, W*.42, 1.9, 9), .20 if hero else .16)
        haze('#eee9a0' if hero else '#d6e6cf', 24, 118, .86); sun((52, -8, -38), 3.9, 3); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .75; bpy.context.scene.cycles.max_bounces = 4
        if hero: camera((0, -17, 4.6), (0, 14, 3.55), 30, (2200, 720))
        else: camera((0, -13, 4.0), (0, 14, 3.2), 40, (1000, 930))
    print('built', name, flush=True); shoot(name)
