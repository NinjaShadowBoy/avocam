"""Shared modelling, material and render helpers for the Avocam illustrations (Blender 4.5, Cycles)."""
import bpy, numpy as np, math, os, sys
from mathutils import Matrix, Vector, Euler

ARGS = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OPT = dict(a.split('=', 1) for a in ARGS if '=' in a)
OUT = OPT.get('out', '/tmp')
Q = float(OPT.get('q', 1))          # 0.5 = quick half-size draft

# ---------- colour and noise ----------
def lin(h):
    c = np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)])
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(a, b, t):
    return a+(b-a)*np.asarray(t)[..., None]
def ramp(x, stops):
    x = np.asarray(x, float); ps = [s[0] for s in stops]; cs = np.array([lin(s[1]) for s in stops])
    return np.stack([np.interp(x, ps, cs[:, i]) for i in range(3)], -1)
def _h(i, s):
    n = (i[..., 0]*374761393+i[..., 1]*668265263+i[..., 2]*2147483647+s*974711).astype(np.int64)
    n = (n ^ (n >> 13))*1274126177 & 0xffffffff
    n = (n ^ (n >> 16)) & 0xffffffff
    return (n % 1000003)/1000003
def noise(P, f=1, seed=0):
    P = np.asarray(P, float)*f+seed*7.31; i = np.floor(P).astype(np.int64); u = P-i; u = u*u*(3-2*u); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (u[..., 0] if a else 1-u[..., 0])*(u[..., 1] if b else 1-u[..., 1])*(u[..., 2] if c else 1-u[..., 2])
                r = r+w*_h(i+np.array([a, b, c]), seed)
    return r*2-1
def fbm(P, f=1, o=4, seed=0):
    return sum(noise(P, f*2**k, seed+k)*.5**k for k in range(o))
def cells(P, f=1, seed=0):
    """Worley noise: distance to nearest and second nearest point, plus a random id."""
    P = np.asarray(P, float)*f; i = np.floor(P).astype(np.int64)
    d1 = np.full(P.shape[:-1], 9.); d2 = d1.copy(); idn = np.zeros(P.shape[:-1])
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                j = i+np.array([a, b, c]); q = j+np.stack([_h(j, seed+k) for k in (1, 2, 3)], -1)
                d = np.linalg.norm(P-q, axis=-1); near = d < d1
                d2 = np.where(near, d1, np.minimum(d2, d)); idn = np.where(near, _h(j, seed+9), idn); d1 = np.where(near, d, d1)
    return d1, d2, idn

# ---------- geometry ----------
def grid(name, P, col, mat, wrap=False, rough=None, loc=None, parent=None):
    """Smooth quad mesh from an (m,n,3) array, with a colour per vertex. wrap closes the second axis."""
    m, n = P.shape[:2]; idx = np.arange(m*n).reshape(m, n)
    b = np.roll(idx, -1, 1) if wrap else idx[:, 1:]; a = idx if wrap else idx[:, :-1]
    F = np.stack([a[:-1], b[:-1], b[1:], a[1:]], -1).reshape(-1, 4)
    return mesh(name, P.reshape(-1, 3), F, np.broadcast_to(col, P.shape).reshape(-1, 3), mat, None if rough is None else np.broadcast_to(rough, (m, n)).reshape(-1))
def mesh(name, V, F, col, mat, rough=None):
    me = bpy.data.meshes.new(name); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
    A = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(V), 4), np.float32); c[:, :3] = np.clip(col, 0, 1); A.data.foreach_set('color', c.ravel())
    if rough is not None:
        R = me.attributes.new('Rough', 'FLOAT', 'POINT'); R.data.foreach_set('value', np.asarray(rough, np.float32))
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def normals(P, wrap):
    du = np.gradient(P, axis=0)
    dv = (np.roll(P, -1, 1)-np.roll(P, 1, 1)) if wrap else np.gradient(P, axis=1)
    N = np.cross(du, dv); return N/np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
def bez(p, n=60):
    """Poly-bezier: start point, then triples of control points."""
    out = []
    for i in range(0, len(p)-1, 3):
        a, b, c, d = (np.array(q, float) for q in p[i:i+4]); t = np.linspace(0, 1, n)[:, None]
        out.append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)
    return np.concatenate([o if i == 0 else o[1:] for i, o in enumerate(out)])
def spline(p, n=80):
    p = np.array(p, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(1, len(q)-2):
        t = np.linspace(0, 1, max(4, n//(len(p)-1)))[:, None]; a, b, c, d = q[i-1:i+3]
        out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return resample(np.concatenate(out), n)
def resample(p, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; keep = np.r_[True, np.diff(s) > 1e-9]
    u = np.linspace(0, s[-1], n); return np.stack([np.interp(u, s[keep], p[keep, i]) for i in range(p.shape[1])], -1)
def lathe(prof, nt=420, nz=320):
    """Revolve an (r,z) profile listed from bottom to top."""
    pr = resample(np.asarray(prof, float), nz); th = np.linspace(0, 2*np.pi, nt, endpoint=False)
    P = np.stack([pr[:, :1]*np.cos(th), pr[:, :1]*np.sin(th), np.repeat(pr[:, 1:], nt, 1)], -1); return P, th
def tube(pts, rad, n=24, sides=0, sharp=0):
    """Sweep a circle (or a softened polygon) along pts."""
    pts = np.asarray(pts, float); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([0, 0, 1.]) if abs(T[0, 2]) < .9 else np.array([1., 0, 0]); N = []
    v = np.cross(T[0], up); v /= np.linalg.norm(v)
    for t in T:
        v = v-t*np.dot(v, t); v /= np.linalg.norm(v); N.append(v)
    N = np.array(N); B = np.cross(T, N); a = np.linspace(0, 2*np.pi, n, endpoint=False)
    k = 1+sharp*np.cos(sides*a) if sides else np.ones(n)
    R = np.asarray(rad, float)*np.ones(len(pts))
    return pts[:, None]+R[:, None, None]*(k*np.cos(a))[None, :, None]*N[:, None]+R[:, None, None]*(k*np.sin(a))[None, :, None]*B[:, None]

# ---------- materials ----------
_mats = {}
def mat(name, rough=.45, sss=0, sr=(.4, .3, .1), sscale=.15, coat=0, coatr=.12, bump=0, bscale=60, detail=4, transl=0, roughattr=False, spec=.5):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']; L = nt.links
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; L.new(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if roughattr:
        r = N.new('ShaderNodeAttribute'); r.attribute_name = 'Rough'; L.new(r.outputs['Fac'], b.inputs['Roughness'])
    if sss:
        b.subsurface_method = 'RANDOM_WALK'; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = sr; b.inputs['Subsurface Scale'].default_value = sscale
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = coatr
    if bump:
        c = N.new('ShaderNodeTexCoord'); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bscale; t.inputs['Detail'].default_value = detail
        u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .02
        L.new(c.outputs['Object'], t.inputs['Vector']); L.new(t.outputs['Fac'], u.inputs['Height']); L.new(u.outputs['Normal'], b.inputs['Normal'])
    if transl:
        t = N.new('ShaderNodeBsdfTranslucent'); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = transl
        g = N.new('ShaderNodeHueSaturation'); g.inputs['Value'].default_value = 1.7; g.inputs['Saturation'].default_value = 1.1; g.inputs['Hue'].default_value = .485
        L.new(a.outputs['Color'], g.inputs['Color']); L.new(g.outputs[0], t.inputs['Color'])
        L.new(b.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], N['Material Output'].inputs[0])
    _mats[name] = m; return m

# ---------- shared parts ----------
def leaf_arrays(L=1., W=.3, fold=.35, curl=.3, wave=.03, seed=0, nu=90, nv=41, base='#1f7a35', vein='#a9cf73', pairs=9, tip=1.35):
    u = np.linspace(0, 1, nu)[:, None]; v = np.linspace(-1, 1, nv)[None]
    w = W*np.sin(np.pi*np.clip(u, 0, 1)**.82)**(.85)*(1-smooth(.72, 1, u)*(1-1/tip)); w = np.maximum(w, .002)
    x = v*w; av = np.abs(v)
    ph = u*pairs-av*1.5*(1-.25*av); ph = ph+np.where(v > 0, .35, 0); d = np.abs(ph-np.round(ph))
    side = np.exp(-(d/.085)**2)*(1-av**3)*smooth(.02, .12, u)*(1-smooth(.9, 1, u)); mid = np.exp(-(x/(.022*W/.3*(1.15-u)))**2)
    side *= smooth(0, .1, av)
    X = np.broadcast_to(x, (nu, nv)); Y = np.broadcast_to(u*L, (nu, nv))
    q = np.stack([X, Y, np.zeros_like(X)+seed], -1)
    z = fold*np.abs(x)*(1-.5*av)-curl*u**2*L*.5+wave*np.sin(u*13+seed+(v > 0)*1.3)*av**2+.03*noise(q, 5, seed)*av
    z = z-.012*side-.02*mid+.010*(1-d*2)*av*(W/.3)*0
    P = np.stack([X, Y, z], -1)
    c = mix(lin(base), lin(base)*np.array([1.7, 1.45, .9]), .5+.5*fbm(q, 4, 3, seed)); c = mix(c, lin(vein), np.clip(.45*side+.95*mid, 0, 1))
    c = mix(c, lin('#8db850'), .35*smooth(.93, 1, av)); return P, c
def basis(pos, direc, up=(0, 0, 1), roll=0, s=1):
    y = Vector(direc).normalized(); z = Vector(up)-y*Vector(up).dot(y); z.normalize(); x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Rotation(roll, 4, 'Y') @ Matrix.Scale(s, 4); M.translation = Vector(pos); return M
def leafmat(): return mat('leaf', rough=.38, coat=.25, coatr=.25, transl=.28, bump=.12, bscale=40)
def leaf(pos, direc, up=(0, 0, 1), roll=0, s=1, petiole=.12, **k):
    P, c = leaf_arrays(**k); o = grid('leaf', P, c, leafmat()); o.matrix_world = basis(pos, direc, up, roll, s); return o
def stem(pts, r, col='#6b4a25', col2=None, n=60, rough=.75, knob=.12):
    p = spline(pts, n) if len(pts) > 2 else np.linspace(pts[0], pts[1], n); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r)
    P = tube(p, R, 28); P = P+normals(P, True)*(fbm(P*np.array([1, 1, .35]), 14, 3)*R[:, None]*knob)[..., None]
    t = np.linspace(0, 1, n)[:, None]*np.ones(28); c = mix(lin(col), lin(col2 or col), t); c = c*(1+.35*fbm(P, 16, 3))[..., None]
    o = grid('stem', P, c, mat('stem', rough=rough, bump=.4, bscale=45), wrap=True); cap(P[-1], c[-1]).parent = o; return o
def cap(ring, c):
    m = ring.mean(0); P = np.stack([ring, m+(ring-m)*.6, m+(ring-m)*.02])
    return grid('cap', P, np.stack([c, c*1.3, c*1.4]), _mats['stem'], wrap=True)
def group(objs, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    e = bpy.data.objects.new('g', None); bpy.context.collection.objects.link(e)
    for o in objs: o.parent = e
    e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; e.scale = (s,)*3; return e
def new_objects(fn, *a, **k):
    before = set(bpy.data.objects); fn(*a, **k); return [o for o in bpy.data.objects if o not in before]

# ---------- scene ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mats.clear()
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = int(OPT.get('spp', 96)); c.use_denoising = True
    c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.max_bounces = 6; c.diffuse_bounces = 4; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False
    s.render.film_transparent = True; s.render.threads_mode = 'FIXED'; s.render.threads = int(OPT.get('threads', 7))
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, .97, .88, 1); bg.inputs[1].default_value = .55
def area(loc, target, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def studio(t=(0, 0, 2), s=1.):
    t = np.array(t, float)
    area(t+np.array([-5, -6, 7])*s, t, 4*s, 1150*s*s, (1, .955, .87)); area(t+np.array([7, -4, 2])*s, t, 6*s, 260*s*s, (.93, 1, .92)); area(t+np.array([3, 7, 6])*s, t, 4*s, 900*s*s, (1, .98, .85))
def camera(loc, target, lens=85, res=(900, 900), ortho=None):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = loc; c.lens = lens
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s = bpy.context.scene; s.camera = o
    s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = int(100*Q); return o
def floor(size=40, z=0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z)); o = bpy.context.object; o.is_shadow_catcher = True; return o
def shoot(name):
    s = bpy.context.scene; s.render.filepath = os.path.join(OUT, name+'.png'); bpy.ops.render.render(write_still=True); print('RENDERED', name, flush=True)
