"""Builds the Piper J-3 Cub as a low-poly, game-ready .glb from sourced dimensions. No Blender, no AI, no third-party mesh.

    python3 tools/build_cub.py [out.glb]          (default: dist/cub_candidate/plane_cub.glb)

Every figure comes from docs/CUB_SOURCE_DATA.md (Piper J3C-65 owner's manual, J3 Cub Trainer service manual, the Piper
J3-50 skeleton drawing, FAA TCDS A-691, Continental C85 overhaul manual, USA-35B airfoil). Outlines the manuals do not
give as numbers (cowl, fuselage stations) were traced from the J3-50 drawing at its stated scale and are marked
APPROX below. Contract with the game: docs/CUB_REPLACEMENT_SPEC.md.

Frame: X forward is negative (nose -X), Y up, wings along Z (left wing +Z), wing leading edge is x = 0 (the TCDS datum),
the airplane is level, tyre bottoms at GY. The game centers the bounding box and scales the span to 10.65 m.
Fabric surfaces (wing, fuselage, tail) use a woven cotton texture; metal parts use brushed aluminum, dark steel or
painted sheet metal. Set PAINTED_METAL = False for bare aluminum cowl, struts and gear instead of yellow paint.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import cub_geo as g

PAINTED_METAL = True
SPAN_GAME = 10.65                    # the game scales the longest axis to this; baking it in means no hidden rescale
SCALE = SPAN_GAME / (2 * 211.25 * 0.0254)

# ---- sourced dimensions (metres; inches in comments) ----
IN = 0.0254
SPAN_HALF = 211.25 * IN              # 211-1/4 in semispan (J3-50 drawing); 35 ft 2-1/2 in span
CHORD = 63 * IN                      # 5 ft 3 in, constant chord
INCID = math.radians(2.0)            # root incidence, J3C-65 owner's manual
DIH_F = math.tan(math.radians(0.75))  # 45 minutes front spar
DIH_R = math.tan(math.radians(1.0))   # 1 degree rear spar (washout built in)
AXLE_X = 2.5 * IN                    # axle 2-1/2 in behind the leading edge
TREAD = 71 * IN                      # 71 in
GY = -1.857                          # ground (tyre bottoms); axle at GY + tyre radius
TYRE_R = 0.25                        # 8.00 x 4
AXLE_Y = GY + TYRE_R
TAIL_POST_X = AXLE_X + 15 * 12 * IN + 7.5 * IN   # axle to tail post 15 ft 7-1/2 in
WING_Y0 = 0.05                       # leading edge height at the root
AIL_CHORD = 13.25 * IN
AIL_Z0, AIL_Z1 = 2.12, 2.12 + 102.125 * IN
STAB_HALF = 57 * IN
STAB_CHORD, ELEV_CHORD = 26.8125 * IN, 18.625 * IN   # J3-50 drawing plan dimensions
CRANK_Y = -0.657                     # prop axis in glb space (game places the prop at plane y 1.2)
FIREWALL_X = -0.65

# ---- USA-35B ordinates (UIUC), fractions of chord ----
_X = np.array([0, .0125, .025, .05, .075, .1, .15, .2, .3, .4, .5, .6, .7, .8, .9, .95, 1.0])
_U = np.array([0, .0239, .0335, .0476, .0589, .0669, .078, .0852, .09, .0866, .0757, .0605, .0432, .0226, -.0004, -.0126, -.0251])
_L = np.array([0, -.0173, -.0213, -.0248, -.0262, -.0269, -.0276, -.027, -.0261, -.025, -.0237, -.0231, -.0234, -.0241, -.0256, -.0264, -.0276])
_te = (_U[-1] + _L[-1]) / 2
_U[-1] = _L[-1] = _te


def af_ring(a=0.0, b=1.0):
    """Closed airfoil outline for chord fraction a..b, TE upper -> LE -> lower. Returns list of (xf, yf)."""
    xs = [x for x in [0, .0125, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1.0] if a < x < b]
    xs = sorted(set([a] + xs + [b]))
    up = [(x, float(np.interp(x, _X, _U))) for x in xs]
    lo = [(x, float(np.interp(x, _X, _L))) for x in xs]
    ring = up[::-1] + lo[1:]
    if b >= 1.0:
        ring = ring[:-1] if abs(ring[-1][1] - ring[0][1]) < 1e-9 else ring
    return ring


def wing_pt(xf, yf, c, x_le, z):
    """Airfoil point in model space: incidence about the root leading edge, then dihedral/washout by span."""
    X, Y = x_le + xf * c, yf * c
    x2 = X * math.cos(INCID) + Y * math.sin(INCID)
    y2 = Y * math.cos(INCID) - X * math.sin(INCID)
    zz = abs(z)
    y2 += WING_Y0 + zz * DIH_F + zz * (DIH_R - DIH_F) * min(max(xf, 0), 1)
    return [x2, y2, z]


def chord_at(z):
    zt = SPAN_HALF - 0.56
    zz = abs(z)
    if zz <= zt:
        return CHORD
    return CHORD * math.sqrt(max(1e-4, 1 - ((zz - zt) / (SPAN_HALF - zt)) ** 2))


def wing_rings(zs, a=0.0, b=1.0, scale=1.0):
    rings = []
    for z in zs:
        c = chord_at(z)
        x_le = 0.5 * (CHORD - c)          # tips round about the mid-chord line
        pts = [wing_pt(xf, yf * scale, c, x_le, z) for xf, yf in af_ring(a, b)]
        rings.append(pts)
    return np.array(rings)


# ---- model + materials ----
M = g.Model()
YEL = (229, 169, 26)
M.material("fabric_yellow", (1, 1, 1), g.tex_fabric(YEL), 0.0, 0.50, double=True, uvs=9.0)
M.material("fabric_dark", (1, 1, 1), g.tex_fabric((58, 54, 50)), 0.0, 0.85, double=True, uvs=9.0)
M.material("paint_yellow", (1, 1, 1), g.tex_paint(YEL), 0.0, 0.50, double=True, uvs=1.0)
M.material("aluminum", (1, 1, 1), g.tex_metal((204, 207, 212)), 0.55, 0.40, double=True, uvs=3.0)
M.material("steel_dark", (1, 1, 1), g.tex_metal((66, 68, 72)), 0.6, 0.5, uvs=3.0)
M.material("black_paint", (1, 1, 1), g.tex_paint((26, 26, 28)), 0.25, 0.5, uvs=1.0)
M.material("rubber", (1, 1, 1), g.tex_paint((26, 26, 27)), 0.0, 0.80, uvs=1.0)
M.material("glass", (0.8, 0.9, 0.92), None, 0.0, 0.05, alpha=0.28, double=True)
M.material("fabric_seam", (1, 1, 1), g.tex_fabric((170, 122, 20)), 0.0, 0.55, double=True, uvs=9.0)
M.material("paint_red", (1, 1, 1), g.tex_paint((176, 38, 32)), 0.1, 0.4, uvs=1.0)
M.material("gauge_face", (0.04, 0.04, 0.045), None, 0.0, 0.4)
METAL_BODY = "paint_yellow" if PAINTED_METAL else "aluminum"
FAB = "fabric_yellow"


def S(a):
    return np.asarray(a, float)


# ============================================================== WING (fabric, USA-35B) + aluminum leading edge
ZC = 0.33   # center section half-width (cabin)
tipz = lambda n: SPAN_HALF
zs_in = np.linspace(ZC, AIL_Z0, 4)
zs_mid = np.linspace(AIL_Z0, AIL_Z1, 5)
zs_out = np.concatenate([np.linspace(AIL_Z1, SPAN_HALF - 0.56, 2), SPAN_HALF - 0.56 + 0.56 * (1 - np.cos(np.linspace(0, math.pi / 2, 12)))[1:]])
cut = 1 - AIL_CHORD / CHORD


def wing_side(sign):
    k = sign
    inb = g.loft(wing_rings(zs_in * k), True, True, 1.0)
    mid = g.loft(wing_rings(zs_mid * k, 0.0, cut), True, True, 1.0)
    out = g.loft(wing_rings(zs_out * k), True, True, 1.0)
    return g.merge(inb, mid, out, weld=True)


wing_cm = g.loft(wing_rings(np.linspace(-ZC, ZC, 3)), True, True)
wing_m = {1: wing_side(1), -1: wing_side(-1)}
M.part("wing_center", (FAB, wing_cm))
M.part("wing_l", (FAB, wing_m[1]))
M.part("wing_r", (FAB, wing_m[-1]))


def le_cover(sign):
    zs = np.concatenate([np.linspace(ZC, AIL_Z1, 6), np.linspace(AIL_Z1, SPAN_HALF - 0.56, 2)[1:], SPAN_HALF - 0.56 + 0.56 * (1 - np.cos(np.linspace(0, math.pi / 2, 12)))[1:]]) * sign
    rings = []
    for z in zs:
        c = chord_at(z)
        pts = [wing_pt(xf, yf * (1 + 0.01 * c / CHORD), c, 0.5 * (CHORD - c), z) for xf, yf in af_ring(0.0, 0.27)]   # offset fades to nothing round the tip: no ridge
        rings.append(pts)
    return g.loft(np.array(rings), True, True)


M.part("wing_leading_edge_l", (METAL_BODY, le_cover(1)))
M.part("wing_leading_edge_r", (METAL_BODY, le_cover(-1)))


def aileron(sign):
    zs = np.linspace(AIL_Z0, AIL_Z1, 3) * sign
    rings = np.array([[wing_pt(xf, yf, CHORD, 0.0, z) for xf, yf in af_ring(cut, 1.0)] for z in zs])
    return g.loft(rings, True, True)


M.part("aileron_l", (FAB, aileron(1)))
M.part("aileron_r", (FAB, aileron(-1)))
hinge = []
for s in (1, -1):
    for z in np.linspace(AIL_Z0 + 0.25, AIL_Z1 - 0.25, 3):
        p = wing_pt(cut, 0.0, CHORD, 0.0, z * s)
        hinge.append(g.box(p, (0.03, 0.025, 0.06)))
M.part("aileron_hinges", ("aluminum", g.merge(*hinge)))


M.material("fabric_tape", (1, 1, 1), g.tex_fabric((232, 177, 38)), 0.0, 0.78, double=True, uvs=9.0)


def tape_strip(z, a, b, upper, sign, off=1.003):
    xs = [x for x in [a, .1, .2, .3, .4, .5, .6, .7, .8, .9, b] if a <= x <= b]
    c = chord_at(z)
    x_le = 0.5 * (CHORD - c)
    rows = []
    for xf in xs:
        yf = float(np.interp(xf, _X, _U if upper else _L)) * off + (0.0004 if upper else -0.0004)
        left = wing_pt(xf, yf, c, x_le, z - 0.013)
        right = wing_pt(xf, yf, c, x_le, z + 0.013)
        rows.append([left, right])
    return g.loft(np.array(rows), False, False, wrap=False)


tapes = []
for sign in (1, -1):
    for z in np.arange(ZC + 0.12, AIL_Z1 + 0.05, 0.30):
        for up in (True, False):
            tapes.append(tape_strip(z * sign, 0.04 if up else 0.10, 1.0 if z < AIL_Z0 - 0.05 else cut, up, sign))
    for z in np.arange(AIL_Z0 + 0.12, AIL_Z1 - 0.05, 0.30):
        for up in (True, False):
            tapes.append(tape_strip(z * sign, cut, 1.0, up, sign, 1.005))
    for z in np.arange(AIL_Z1 + 0.1, SPAN_HALF - 0.85, 0.30):
        for up in (True, False):
            tapes.append(tape_strip(z * sign, 0.04, 1.0, up, sign))
M.part("rib_tapes", ("fabric_tape", g.merge(*tapes)))


# ============================================================== FUSELAGE (fabric over the tube frame)
def ring(xc, top, bot, hw, n=14, p=3.2):
    """Rounded-rectangle ring (superellipse) in the YZ plane at x = xc."""
    cy, hh = (top + bot) / 2, (top - bot) / 2
    ang = np.arange(n) * 2 * math.pi / n
    c, s = np.cos(ang), np.sin(ang)
    y = cy + hh * np.sign(s) * np.abs(s) ** (2 / p)
    z = hw * np.sign(c) * np.abs(c) ** (2 / p)
    return np.stack([np.full(n, xc), y, z], 1)


def U_ring(xc, top, bot, hw, n=11, p=3.2):
    """Open channel (no top) for the cabin: from the left sidewall top, down round the belly, up the right side."""
    cy, hh = (top + bot) / 2, (top - bot) / 2
    ang = np.linspace(math.pi, 2 * math.pi, n)  # bottom half only
    c, s = np.cos(ang), np.sin(ang)
    y = cy + hh * np.sign(s) * np.abs(s) ** (2 / p)
    z = hw * np.sign(c) * np.abs(c) ** (2 / p)
    pts = np.stack([np.full(n, xc), y, z], 1)
    left_top = np.array([[xc, top, -hw]]) * 1.0
    # the half circle runs from z=-hw (angle pi) to z=+hw (2pi) through the bottom; sidewalls rise to `top`
    side_l = np.array([[xc, top, -hw], [xc, (top + cy) / 2, -hw]])
    side_r = np.array([[xc, (top + cy) / 2, hw], [xc, top, hw]])
    return np.vstack([side_l, pts, side_r])


# station data: x, top, bottom, half-width.  APPROX: traced from the J3-50 side and plan views, scaled to 22 ft 4-1/2 in.
X_TAIL = TAIL_POST_X
cab_top = -0.49
cab_x0, cab_x1 = -0.19, 1.15
front = [(FIREWALL_X, -0.255, -1.00, 0.30), (-0.42, -0.255, -1.03, 0.30), (cab_x0, -0.255, -1.06, 0.345)]
cabin = [(cab_x0, cab_top, -1.06, 0.345), (0.3, cab_top, -1.12, 0.35), (0.7, cab_top, -1.125, 0.35), (cab_x1, cab_top, -1.12, 0.345)]
rear = [(cab_x1, 0.075, -1.12, 0.345), (1.7, 0.06, -1.05, 0.33), (2.3, 0.02, -0.85, 0.28), (3.1, -0.03, -0.62, 0.21),
        (4.0, -0.07, -0.46, 0.13), (4.6, -0.09, -0.46, 0.065), (X_TAIL, -0.10, -0.47, 0.03)]
ff_mesh = g.loft(np.array([ring(*s, n=32) for s in front]), False, True)   # n=32: lower half meets the cabin channel; end cap = bulkhead (the panel sits behind it)   # n=16 like the cowl: its first ring is the cowl's last
M.part("fuselage_front", (FAB, ff_mesh))
cab_mesh = g.loft(np.array([U_ring(*s, n=17) for s in cabin]), False, False, wrap=False)
M.part("fuselage_cabin", (FAB, cab_mesh))
rear_mesh = g.loft(np.array([ring(*s, n=32) for s in rear]), True, True)   # n=20: same 18 degree steps as the cabin channel, so the joint has no sliver
M.part("fuselage_rear", (FAB, rear_mesh))
_rr = [ring(*s_, n=32) for s_ in rear]
_rx = [s_[0] for s_ in rear]
def skin_z(x, y, sign):
    """z of the loft's actual (polygon) skin at station x, height y, on the +z (sign=1) or -z side."""
    i = max(0, min(len(_rx) - 2, int(np.searchsorted(_rx, x) - 1)))
    t = (x - _rx[i]) / (_rx[i + 1] - _rx[i])
    R = _rr[i] * (1 - t) + _rr[i + 1] * t
    best = None
    for a_, b_ in zip(R, np.roll(R, -1, 0)):
        if (a_[1] - y) * (b_[1] - y) <= 0 and a_[1] != b_[1]:
            u = (y - a_[1]) / (b_[1] - a_[1])
            z = a_[2] + u * (b_[2] - a_[2])
            if z * sign > 0 and (best is None or abs(z) > abs(best)):
                best = z
    return best
def orient(mesh, d):
    """Flip winding so the surface faces direction d (one-sided paint must face out or it vanishes)."""
    v, t = mesh["v"], mesh["t"]
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    if n.sum(0) @ np.asarray(d, float) < 0:
        mesh["t"] = t[:, ::-1].copy()
    return mesh


BOLT_X0, BOLT_X1 = 1.32, 4.30
def rear_tb(x):
    return float(np.interp(x, _rx, [q[1] for q in rear])), float(np.interp(x, _rx, [q[2] for q in rear]))
_bx = np.linspace(BOLT_X0 - 0.2, BOLT_X1 + 0.1, 40)
_bt = np.polyval(np.polyfit(_bx, [rear_tb(x)[0] for x in _bx], 4), _bx)
_bb = np.polyval(np.polyfit(_bx, [rear_tb(x)[1] for x in _bx], 4), _bx)
def rear_tb_smooth(x):
    return float(np.interp(x, _bx, _bt)), float(np.interp(x, _bx, _bb))
bolt = []
for sg in (1, -1):
    rows = []
    for x in np.linspace(BOLT_X0, BOLT_X1, 56):
        u = (x - BOLT_X0) / (BOLT_X1 - BOLT_X0)
        top, bot = rear_tb_smooth(x)
        yc = top - 0.40 * (top - bot) - 0.10 * 0.5 * (1 + math.tanh((u - 0.40) / 0.10))   # one sweeping step down, then straight
        w = 0.115 * (1 - u) ** 1.15 + 0.004                                                # tapers to a point at the tailcone
        rows.append([[x, yy, skin_z(x, yy, sg) + sg * 0.0015] for yy in np.linspace(yc + w / 2, yc - w / 2, 5)])   # 5 across: follows the skin polygon
    bolt.append(orient(g.loft(np.array(rows), False, False, wrap=False), (0, 0, sg)))
M.part("livery_bolt", ("black_paint", g.merge(*bolt)))

# ============================================================== COWL + ENGINE (C85-12; overall 32 in, width 31-1/2 in)
SEAT = 0.002   # every surface-mounted part sinks this far into the skin it sits on (2 mm): no air gap, no z-fight


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def seat_ray(name, mesh, parent, origin, direction, from_outside=True, depth=SEAT, emit=True):
    """Ray-cast onto `mesh`; return (seated point, outward normal). The point is `depth` inside the surface. Emits the
    named socket there. Fails the build if the ray misses: a part that cannot find its parent must not be placed."""
    d = unit(direction)
    h = g.raycast(mesh, origin, d)
    assert h is not None, "socket %s: ray missed %s" % (name, parent)
    out = -d if from_outside else d
    pos = h[0] - out * depth
    if emit:
        M.socket(name, pos, "surface", parent, overlap_mm=depth * 1000)
    return pos, out


def bezier(p0, p1, p2, p3, n=9):
    t = np.linspace(0, 1, n)[:, None]
    return [tuple(q) for q in ((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3)]


cow = [(FIREWALL_X, -0.255, -1.00, 0.30), (-0.82, -0.28, -1.00, 0.36), (-1.05, -0.35, -0.95, 0.375), (-1.20, -0.38, -0.89, 0.34), (-1.27, -0.40, -0.84, 0.30)]
cowl_mesh = g.loft(np.array([ring(x, t, b, w, 32) for x, t, b, w in cow]), False, False)   # n=32 like the deck section: the joint has no sliver
M.part("cowl", (METAL_BODY, cowl_mesh))
face = [np.array([[-1.27, CRANK_Y + 0.19 * math.sin(a) + 0.0, 0.0 + 0.27 * math.cos(a)] for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]),
        ring(-1.27, -0.40, -0.84, 0.30, 16)]
M.part("cowl_nose", (METAL_BODY, g.loft(np.array(face), False, False)))
M.part("cowl_nose_collar", ("black_paint", g.loft(np.array([[[-1.27, CRANK_Y + 0.19 * math.sin(a), 0.27 * math.cos(a)] for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], [[-1.15, CRANK_Y + 0.19 * math.sin(a), 0.27 * math.cos(a)] for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]]), False, False)))
M.part("firewall", ("steel_dark", g.box((FIREWALL_X + 0.005, -0.64, 0), (0.01, 0.66, 0.46))))

# ---- crankcase and the four cylinders. Numbering (overhaul manual, Definitions): right side = 1 and 3, left side = 2 and 4.
# Which of 1/3 is forward is not stated in the text I hold: rear = 1 and 2 (accessory end) is UNVERIFIED.
CYL_X = (-0.94, -0.76)    # centred on the flat of the side cowl and on the crankcase
CYL_NUM = {(-1, CYL_X[1]): 1, (1, CYL_X[1]): 2, (-1, CYL_X[0]): 3, (1, CYL_X[0]): 4}
HEAD_Z = 0.42             # |z| where each head starts (outside the 0.375 cowl half-width: the head stands in the slipstream)
crankcase_mesh = g.lathe([(0.0, 0.0), (0.0, 0.13), (0.30, 0.15), (0.50, 0.15), (0.50, 0.0)], (-1.22, CRANK_Y, 0), (1, 0, 0), 12)
M.part("crankcase", ("aluminum", crankcase_mesh))
M.part("crank_flange", ("steel_dark", g.lathe([(0.0, 0.0), (0.0, 0.07), (0.04, 0.07), (0.04, 0.0)], (-1.27, CRANK_Y, 0), (-1, 0, 0), 12)))
cyl_barrel, cyl_head, fins, rockers, plugs = [], [], [], [], []
head_mesh, port_pos, joint_pos = {}, {}, {}
for s in (1, -1):
    for cx in CYL_X:
        n = CYL_NUM[(s, cx)]
        ax = np.array([0, 0, s])
        # barrel root: ray from the crank axis outwards onto the crankcase skin, seated 2 mm in
        base, _ = seat_ray("socket_cyl_%d" % n, crankcase_mesh, "crankcase", (cx, CRANK_Y, 0), ax, from_outside=False)
        hb = np.array([cx, CRANK_Y, s * HEAD_Z])
        L = abs(hb[2] - base[2])
        cyl_barrel.append(g.lathe([(0.0, 0.052), (L, 0.052)], base, ax, 10))
        for h in (0.03, 0.07, 0.11, 0.15, 0.19, 0.23, 0.27):
            fins.append(g.lathe([(0.0, 0.068), (0.012, 0.068)], base + ax * (h * L / 0.30), ax, 10))
        hp = [g.lathe([(-SEAT, 0.052), (0.075, 0.052)], hb, ax, 10)]
        for h in (0.004, 0.022, 0.040, 0.058):
            r_ = 0.078 - 0.003 * (h > 0.05)
            hp.append(g.lathe([(0.0, r_), (0.010, r_)], hb + ax * h, ax, 10))
        head_mesh[(s, cx)] = g.merge(*hp)
        cyl_head.append(head_mesh[(s, cx)])
        rockers.append(g.box(hb + ax * 0.045, (0.07, 0.10, 0.05)))
        for sy in (1, -1):   # upper and lower plug boss on every head: 8 on the engine
            top, _ = seat_ray("socket_plug_%d%s" % (n, "u" if sy > 0 else "l"), head_mesh[(s, cx)], "cylinder_heads", hb + ax * 0.03, (0, sy, 0), from_outside=False)
            plugs.append(g.tube(top, top + np.array([0, sy * 0.055, 0]), 0.010, 0.010, 6))
            plugs.append(g.tube(top + np.array([0, sy * 0.055, 0]), top + np.array([0, sy * 0.075, 0]), 0.0065, 0.0065, 6))
        # exhaust port: bottom of the head, ray down from the head axis
        port_pos[(s, cx)], _ = seat_ray("socket_exhaust_port_%d" % n, head_mesh[(s, cx)], "cylinder_heads", hb + ax * 0.027, (0, -1, 0), from_outside=False)
M.part("spark_plugs", ("steel_dark", g.merge(*plugs)))
M.part("magnetos", ("black_paint", g.merge(*[g.box((-0.685, CRANK_Y + 0.12, sg * 0.11), (0.07, 0.10, 0.11)) for sg in (1, -1)])))
M.part("cylinders", ("black_paint", g.merge(*cyl_barrel, *fins)))
M.part("cylinder_heads", ("aluminum", g.merge(*cyl_head, *rockers)))
M.part("oil_sump", ("aluminum", g.box((-0.97, CRANK_Y - 0.18, 0), (0.40, 0.10, 0.22))))
mount = []
for yy in (-0.40, -0.90):
    for zz in (-0.22, 0.22):
        mount.append(g.tube((FIREWALL_X, yy, zz), (-0.88, CRANK_Y + (0.11 if yy > -0.6 else -0.11), zz * 0.35), 0.014, 0.014, 6))
M.part("engine_mount", ("steel_dark", g.merge(*mount)))

# ---- exhaust: every stack is a Bezier from its head's port socket to the collector socket (no guessed mid-points)
exh = []
for s_ in (1, -1):
    sd = "l" if s_ > 0 else "r"
    joints = []
    for cx in CYL_X:
        P0 = port_pos[(s_, cx)]
        J = np.array([cx, CRANK_Y - 0.37, s_ * 0.26])
        M.socket("socket_exhaust_joint_%d" % CYL_NUM[(s_, cx)], J, "anchor", "exhaust", radius=0.020)
        exh.append(g.polytube(bezier(P0, P0 + np.array([0, -0.12, 0]), J + np.array([0, 0.10, s_ * 0.08]), J), 0.020, 8))
        joints.append(J)
    T = np.array([-0.22, CRANK_Y - 0.45, s_ * 0.18])    # APPROX: where the pipe leaves under the firewall
    M.socket("socket_exhaust_collector_" + sd, joints[1], "anchor", "exhaust", radius=0.026)
    M.socket("socket_exhaust_tailpipe_" + sd, T, "anchor", "exhaust", radius=0.026)
    exh.append(g.polytube([tuple(joints[0])] + bezier(joints[1], joints[1] + np.array([0.15, 0, 0]), T - np.array([0.15, 0.02, 0]), T), 0.026, 8))
M.part("exhaust", ("steel_dark", g.merge(*exh)))

# ---- cowl: seam, camlocks, cut-out rims and eyebrow lip, all ray-cast onto the cowl skin and seated 2 mm in
seam, locks, rims = [], [], []
for s_ in (1, -1):
    sd = "l" if s_ > 0 else "r"
    pts = []
    for x in np.linspace(FIREWALL_X - 0.02, -1.24, 8):
        pos, _ = seat_ray("s", cowl_mesh, "cowl", (x, CRANK_Y + 0.04, s_ * 1.0), (0, 0, -s_), emit=False)
        pts.append(tuple(pos))
    seam.append(g.polytube(pts, 0.004, 5))
    M.socket("socket_cowl_seam_" + sd, pts[3], "surface", "cowl", overlap_mm=SEAT * 1000)
    for i, x in enumerate((-1.09, -1.16, -1.23)):
        pos, _ = seat_ray("socket_cowl_lock_%s%d" % (sd, i), cowl_mesh, "cowl", (x, CRANK_Y + 0.04, s_ * 1.0), (0, 0, -s_))
        locks.append(g.sphere(tuple(pos), 0.010, 3, 6))
    for cx in CYL_X:   # dark baffle plate round each cylinder where it leaves the cowl: solid, no void
        n = CYL_NUM[(s_, cx)]
        pos, out = seat_ray("socket_cowl_rim_%d" % n, cowl_mesh, "cowl", (cx, CRANK_Y, s_ * 1.0), (0, 0, -s_))
        rows_ = []
        for yy in np.linspace(-0.085, 0.085, 7):
            row_ = []
            for xx in np.linspace(-0.09, 0.09, 7):
                q, o = seat_ray("p", cowl_mesh, "cowl", (cx + xx, CRANK_Y + yy, s_ * 1.0), (0, 0, -s_), emit=False)
                row_.append(q + o * (SEAT + 0.001))      # 1 mm proud, on the skin everywhere
            rows_.append(row_)
        rims.append(orient(g.loft(np.array(rows_), False, False, wrap=False), (0, 0, s_)))
eb_rows = []
for z in np.linspace(-0.17, 0.17, 13):
    half = 0.014 * max(1 - (abs(z) / 0.17) ** 3, 0.04)
    ra = seat_ray("socket_cowl_eyebrow" if abs(z) < 1e-9 else "e", cowl_mesh, "cowl", (-1.22 - half, 0.0, z), (0, -1, 0), emit=abs(z) < 1e-9)
    rb = seat_ray("e", cowl_mesh, "cowl", (-1.22 + half, 0.0, z), (0, -1, 0), emit=False)
    eb_rows.append([ra[0] + ra[1] * (SEAT + 0.001), rb[0] + rb[1] * (SEAT + 0.001)])   # 1 mm proud, flat on the skin
eyebrow = orient(g.loft(np.array(eb_rows), False, False, wrap=False), (0, 1, 0))
M.part("cowl_seam", ("black_paint", g.merge(*seam, *rims, eyebrow)))
M.part("cowl_fasteners", ("aluminum", g.merge(*locks)))
# fuel cap on the fuselage deck behind the engine (A2A: tank behind the engine, in front of the windshield)
cap, up = seat_ray("socket_fuel_cap", ff_mesh, "fuselage_front", (-0.36, 0.5, 0.0), (0, -1, 0))
M.part("fuel_cap", ("paint_red", g.lathe([(0.0, 0.0), (0.0, 0.035), (0.02, 0.04), (0.02, 0.0)], tuple(cap), (0, 1, 0), 10)))
M.part("fuel_gauge_rod", ("steel_dark", g.merge(g.tube(tuple(cap + up * 0.012), tuple(cap + up * 0.19), 0.004, 0.004, 5), g.sphere(tuple(cap + up * 0.196), 0.011, 3, 6))))

# ============================================================== CABIN: windows, pillars, door, interior
glass, posts = [], []
for s in (1, -1):
    z = s * 0.352
    glass.append(g.box((0.42, -0.235, z), (1.20, 0.50, 0.004)))          # side window, sidewall top to wing
    posts.append(g.tube((-0.19, cab_top, z), (-0.05, 0.04, s * 0.32), 0.013, 0.013, 6))
    posts.append(g.tube((0.62, cab_top, z), (0.62, 0.0, s * 0.33), 0.012, 0.012, 6))
    posts.append(g.tube((1.15, cab_top, z), (1.02, 0.0, s * 0.33), 0.013, 0.013, 6))
    posts.append(g.tube((-0.19, cab_top, z), (1.15, cab_top, z), 0.012, 0.012, 6))
glass.append(g.box((-0.10, -0.18, 0.0), (0.012, 0.42, 0.62)))
wind = g.merge(*glass)
M.part("windows", ("glass", wind))
# windshield: slopes from the cowl deck up to the wing leading edge
ws = g.loft(np.array([[[-0.20, -0.255, -0.33], [-0.20, -0.255, 0.33]], [[0.02, 0.035, -0.31], [0.02, 0.035, 0.31]]]), False, False, wrap=False)
M.part("windshield", ("glass", ws))
M.part("windshield_retainer", ("aluminum", g.merge(g.tube((0.02, 0.040, -0.315), (0.02, 0.040, 0.315), 0.008, 0.008, 6), g.tube((-0.20, -0.25, -0.335), (0.02, 0.04, -0.315), 0.007, 0.007, 6), g.tube((-0.20, -0.25, 0.335), (0.02, 0.04, 0.315), 0.007, 0.007, 6))))
M.part("window_frames", ("steel_dark", g.merge(*posts)))
# right-hand door: lower panel proud of the sidewall with a handle
def on_cab(x, y, up):
    """Point on the right-hand cabin skin at (x, y), `up` metres outside the 2 mm seat."""
    pos, out = seat_ray("d", cab_mesh, "fuselage_cabin", (x, y, -1.0), (0, 0, 1), emit=False)
    return tuple(pos + out * up)
M.socket("socket_door_centre", seat_ray("d", cab_mesh, "fuselage_cabin", (0.45, -0.66, -1.0), (0, 0, 1), emit=False)[0], "surface", "fuselage_cabin", overlap_mm=SEAT * 1000)
M.part("door", (FAB, g.box(on_cab(0.45, -0.66, 0.003), (1.00, 0.30, 0.006))))                     # 4 mm proud
M.part("door_frame", ("fabric_seam", g.merge(
    g.box(on_cab(0.45, -0.50, 0.006), (1.00, 0.016, 0.006)), g.box(on_cab(0.45, -0.80, 0.006), (1.00, 0.016, 0.006)),
    g.box(on_cab(0.0, -0.66, 0.006), (0.016, 0.30, 0.006)), g.box(on_cab(0.95, -0.66, 0.006), (0.016, 0.30, 0.006)))))   # 7 mm proud, over the door
M.part("door_handle", ("aluminum", g.box(on_cab(0.5, -0.62, 0.010), (0.12, 0.025, 0.012))))
# interior
M.part("floor", ("fabric_dark", g.box((0.45, -0.95, 0.0), (1.55, 0.02, 0.50))))
M.part("cabin_lining", ("fabric_dark", g.merge(g.box((0.5, -0.75, 0.27), (1.4, 0.46, 0.008)), g.box((0.5, -0.75, -0.27), (1.4, 0.46, 0.008)))))
seat = lambda x0, x1, top_y, back_y, w: g.merge(g.box(((x0 + x1) / 2, top_y - 0.07, 0), (x1 - x0, 0.12, w)), g.box((x1 - 0.03, (top_y + back_y) / 2, 0), (0.06, back_y - top_y + 0.1, w)))
M.part("seat_front", ("fabric_dark", seat(0.07, 0.54, -0.78, -0.47, 0.36)))
M.part("seat_rear", ("fabric_dark", seat(0.72, 1.13, -0.80, -0.53, 0.52)))
sticks = []
for x in (0.08, 0.75):
    sticks.append(g.tube((x, -1.0, 0), (x, -0.44, 0), 0.012, 0.012, 6))
    sticks.append(g.sphere((x, -0.43, 0), 0.025, 3, 6))
M.part("stick_front", ("steel_dark", g.merge(*sticks[:2])))
M.part("stick_rear", ("steel_dark", g.merge(*sticks[2:])))
ped = []
for x in (-0.36, 0.22):
    for s in (1, -1):
        ped.append(g.box((x, -0.95, s * 0.13), (0.03, 0.12, 0.10)))
M.part("rudder_pedals", ("aluminum", g.merge(*ped)))
panel = [g.box((-0.175, -0.40, 0.0), (0.02, 0.26, 0.66))]
for zz in (-0.2, 0.0, 0.2):
    panel.append(g.lathe([(0.0, 0.0), (0.0, 0.04), (0.012, 0.04), (0.012, 0.0)], (-0.165, -0.36, zz), (1, 0, 0), 10))
M.part("panel", ("black_paint", panel[0]))
M.part("panel_gauges", ("gauge_face", g.merge(*panel[1:])))
tru = []
for s_ in (1, -1):
    zz = s_ * 0.26
    for (xa, ya, xb, yb) in ((-0.15, -0.52, 0.62, -0.95), (0.62, -0.52, -0.15, -0.95), (0.62, -0.52, 1.12, -0.95), (1.12, -0.52, 0.62, -0.95)):
        tru.append(g.tube((xa, ya, zz), (xb, yb, zz), 0.011, 0.011, 6))
for x0, x1 in ((0.07, 0.54), (0.72, 1.13)):
    for s_ in (1, -1):
        tru.append(g.tube((x0, -0.86, s_ * 0.27), (x1, -0.86, s_ * 0.27), 0.011, 0.011, 6))
        tru.append(g.tube((x1, -0.86, s_ * 0.27), (x1 - 0.03, -0.50, s_ * 0.26), 0.011, 0.011, 6))
M.part("fuselage_truss", ("steel_dark", g.merge(*tru)))
M.part("throttle", ("steel_dark", g.merge(g.box((0.20, -0.80, 0.32), (0.10, 0.02, 0.02)), g.box((0.80, -0.80, 0.32), (0.10, 0.02, 0.02)))))

# ============================================================== STRUTS (lift, jury) and cabane
xf_front, xf_rear = 0.20, 0.60
Z_ATT = 3.45
def under(xf, z):
    c = chord_at(z)
    p = wing_pt(xf, float(np.interp(xf, _X, _L)), c, 0.5 * (CHORD - c), z)
    return np.array(p)
def wing_socket(name, mesh, parent, xf, z, emit=True):
    """Seat a point on the wing underside: ray up from below the lower surface at (xf, z), 2 mm into the skin."""
    q = under(xf, z)
    return seat_ray(name, mesh, parent, q + np.array([0, -0.4, 0]), (0, 1, 0), emit=emit)[0]
struts_a, struts_b, jury, tie = [], [], [], []
for s in (1, -1):
    sd = "l" if s > 0 else "r"
    lo, _ = (lambda q: (q[0] - q[1] * SEAT, q[1]))(g.closest_point(cab_mesh, np.array([0.64, -1.12, s * 0.36])))
    M.socket("socket_strut_root_" + sd, lo, "surface", "fuselage_cabin", overlap_mm=SEAT * 1000)
    for xf, store, nm in ((xf_front, struts_a, "front"), (xf_rear, struts_b, "rear")):
        top = wing_socket("socket_strut_wing_%s_%s" % (nm, sd), wing_m[s], "wing_" + sd, xf, s * Z_ATT)
        store.append(g.streamline(lo, top, 0.085, 0.032, (1, 0, 0), 10))
        t = (2.08 - 0.36) / (Z_ATT - 0.36)
        mid = lo + (top - lo) * t
        wtop = wing_socket("socket_jury_wing_%s_%s" % (nm, sd), wing_m[s], "wing_" + sd, xf, s * 2.08)
        jury.append(g.streamline(mid, wtop, 0.06, 0.026, (1, 0, 0), 8))
        tie.append((mid, xf))
    tie_mesh = g.streamline(tie[-2][0], tie[-1][0], 0.05, 0.022, (0, 1, 0), 8)
    jury.append(tie_mesh)
# pitot: mast seated 2 mm into the left wing underside, head pointing forward
pm, pdn = seat_ray("socket_pitot_mount", wing_m[1], "wing_l", under(0.10, 2.6) + np.array([0, -0.4, 0]), (0, 1, 0))
pe = pm + pdn * 0.06
M.part("pitot_tube", ("steel_dark", g.merge(g.tube(tuple(pm), tuple(pe), 0.006, 0.006, 5), g.tube(tuple(pe + np.array([0.10, 0, 0])), tuple(pe + np.array([-0.12, 0, 0])), 0.007, 0.007, 6))))
M.part("strut_front", (METAL_BODY, g.merge(*struts_a)))
M.part("strut_rear", (METAL_BODY, g.merge(*struts_b)))
M.part("strut_jury", (METAL_BODY, g.merge(*jury)))
cab = []
for s in (1, -1):
    sd = "l" if s > 0 else "r"
    for xf in (0.24, 0.86):
        x = xf * CHORD
        top = seat_ray("socket_cabane_wing_%s%d" % (sd, int(xf > 0.5)), wing_cm, "wing_center", (x, -0.5, s * 0.30), (0, 1, 0))[0]
        q = g.closest_point(cab_mesh, np.array([x, cab_top, s * 0.34]))
        low = q[0] - q[1] * SEAT
        M.socket("socket_cabane_root_%s%d" % (sd, int(xf > 0.5)), low, "surface", "fuselage_cabin", overlap_mm=SEAT * 1000)
        cab.append(g.tube(tuple(low), tuple(top), 0.016, 0.016, 6))
M.part("cabane", (METAL_BODY, g.merge(*cab)))

# ============================================================== LANDING GEAR, WHEELS, TAILWHEEL
gearleg, wheels_l, wheels_r = [], None, None
def wheel(sign):
    z = sign * TREAD / 2
    c = np.array([AXLE_X, AXLE_Y, z])
    tprof = [(-0.095, 0.12)] + [(0.105 * math.cos(t), 0.185 + 0.065 * math.sin(t)) for t in np.linspace(math.pi, 0, 15)] + [(0.095, 0.12)]   # round shoulder
    tyre = g.lathe(tprof, c, (0, 0, 1), 48)
    hub = g.lathe([(-0.07, 0.0), (-0.07, 0.125), (0.07, 0.125), (0.07, 0.0)], c, (0, 0, 1), 32)
    cap = g.lathe([(0.0, 0.0), (0.0, 0.085), (0.012, 0.075), (0.02, 0.05), (0.02, 0.0)], c + np.array([0, 0, sign * 0.07]), (0, 0, sign), 32)
    drum = g.lathe([(0.0, 0.0), (0.0, 0.11), (0.03, 0.11), (0.03, 0.0)], c - np.array([0, 0, sign * 0.07]), (0, 0, -sign), 32)
    return tyre, hub, cap, drum
for s, nm in ((1, "l"), (-1, "r")):
    tyre, hub, cap, drum = wheel(s)
    M.part("tyre_" + nm, ("rubber", tyre))
    M.part("wheel_hub_" + nm, ("aluminum", hub))
    M.part("wheel_cap_" + nm, (METAL_BODY, cap))
    M.part("brake_drum_" + nm, ("steel_dark", drum))
legs = []
for s in (1, -1):
    ax = np.array([AXLE_X, AXLE_Y, s * (TREAD / 2 - 0.13)])
    legs.append(g.streamline(np.array([0.05, -1.12, s * 0.30]), ax, 0.10, 0.055, (1, 0, 0), 8))    # V leg out to the axle
    legs.append(g.streamline(np.array([0.62, -1.12, s * 0.33]), ax, 0.09, 0.045, (1, 0, 0), 8))     # drag strut
    legs.append(g.merge(g.tube(ax, np.array([AXLE_X, AXLE_Y, s * (TREAD / 2 - 0.07)]), 0.02, 0.02, 8), g.sphere(tuple(ax), 0.04, 4, 8)))   # welded axle fitting
M.part("landing_gear", (METAL_BODY, g.merge(*legs[0::3], *legs[1::3])))
fair = []
for s in (1, -1):
    p0 = np.array([0.05, -1.12, s * 0.30]); p1 = np.array([AXLE_X, AXLE_Y, s * (TREAD / 2 - 0.13)])
    fair.append(g.streamline(p0 + (p1 - p0) * 0.02, p0 + (p1 - p0) * 0.36, 0.12, 0.068, (1, 0, 0), 10))
M.part("gear_fairing", (METAL_BODY, g.merge(*fair)))
M.part("axles", ("steel_dark", g.merge(*legs[2::3])))
bungee = [g.polytube([(0.04, -1.20, s * 0.36), (0.04, -1.32, s * 0.55), (0.05, -1.45, s * 0.74)], 0.022, 6) for s in (1, -1)]
M.part("shock_cord", ("rubber", g.merge(*bungee)))
TW_X, TW_Y = 5.20, GY + 1.04 + 0.076
M.part("tail_wheel", ("rubber", g.lathe([(-0.025, 0.06), (-0.015, 0.076), (0.015, 0.076), (0.025, 0.06)], (TW_X, TW_Y, 0), (0, 0, 1), 10)))
M.part("tail_wheel_fork", ("steel_dark", g.merge(g.tube((TW_X, TW_Y, 0.035), (TW_X - 0.02, TW_Y + 0.10, 0.03), 0.01, 0.01, 6), g.tube((TW_X, TW_Y, -0.035), (TW_X - 0.02, TW_Y + 0.10, -0.03), 0.01, 0.01, 6),
                                      g.tube((TW_X - 0.02, TW_Y + 0.10, 0.03), (TW_X - 0.02, TW_Y + 0.10, -0.03), 0.012, 0.012, 6), g.tube((TX := TAIL_POST_X, -0.47, 0), (TW_X - 0.02, TW_Y + 0.10, 0), 0.016, 0.012, 6))))
M.part("tail_spring", ("steel_dark", g.merge(g.tube((TAIL_POST_X - 0.02, -0.47, 0.03), (TW_X - 0.02, TW_Y + 0.10, 0.03), 0.012, 0.01, 6), g.tube((TAIL_POST_X - 0.02, -0.47, -0.03), (TW_X - 0.02, TW_Y + 0.10, -0.03), 0.012, 0.01, 6))))

# ============================================================== EMPENNAGE (fabric on tube frames)
HX = TAIL_POST_X
def tail_edge_le(z):
    return (HX - STAB_CHORD) + 0.25 * (abs(z) / STAB_HALF) ** 3
def tail_edge_te(z):
    return (HX + ELEV_CHORD) - 0.50 * (abs(z) / STAB_HALF) ** 2.5
TY = -0.10
zs_t = np.linspace(-STAB_HALF, STAB_HALF, 9) * 0.999
def stab_ring(z, front=True):
    xl, xt = tail_edge_le(z), tail_edge_te(z)
    th = 0.028
    if front:
        xr = min(HX, xt)
        return [[xl, TY, z], [xl + 0.08 * (xr - xl), TY + th, z], [xr, TY + th * 0.6, z], [xr, TY - th * 0.6, z], [xl + 0.08 * (xr - xl), TY - th, z]]
    xs = max(HX, xl)
    return [[xs, TY + th * 0.6, z], [xt, TY, z], [xs, TY - th * 0.6, z]]
stab_l = g.loft(np.array([stab_ring(z) for z in zs_t]), True, True)
# Elevator halves end on the arc the rudder sweeps (trailing edge cut by its swing at the game limit, 0.6 rad,
# main.gd _hinge), so the notch is only as big as the rudder needs.
RUD_LIMIT = 0.6
Z_IN = 0.09
def elev_ring(z):
    az = abs(z)
    xl = tail_edge_le(z)
    xt = min(tail_edge_te(z), HX + (az - 0.05) / math.tan(RUD_LIMIT))
    xs = max(HX, xl)
    return [[xs, TY + 0.0168, z], [xt, TY, z], [xs, TY - 0.0168, z]]
zs_h = np.linspace(Z_IN, STAB_HALF * 0.999, 8)
elev = g.merge(*[g.loft(np.array([elev_ring(sg * z) for z in zs_h]), True, True) for sg in (1, -1)])
M.part("stabilizer", (FAB, stab_l))
M.part("elevator", (FAB, elev))
def smooth_open(pts, n=7):
    """Catmull-Rom through the points (ends kept), n samples per span: a round outline, not a faceted one."""
    P = [np.array(p, float) for p in pts]
    Q = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    return [tuple(q) for q in out]


fin_poly = [(HX - 0.76, -0.07), (HX - 0.55, 0.22), (HX - 0.35, 0.58), (HX - 0.17, 0.82), (HX - 0.03, 0.90), (HX, 0.906)]
rud_poly = [(HX, 0.906), (HX + 0.25, 0.88), (HX + 0.52, 0.68), (HX + 0.60, 0.34), (HX + 0.52, 0.0), (HX + 0.30, -0.35), (HX + 0.06, -0.48), (HX, -0.48)]
fin_mesh = g.prism(smooth_open(fin_poly) + [(HX, -0.07)], 0.06, "xy", -0.03)
M.part("fin", (FAB, fin_mesh))
M.part("rudder", (FAB, g.prism([(x - 0.006, y) for x, y in smooth_open(rud_poly)], 0.05, "xy", -0.025)))   # 6 mm into the fin: overlapping solids, no parallel faces
hing = [g.box((HX, y, 0), (0.022, 0.035, 0.058)) for y in (-0.40, 0.0, 0.45, 0.85)]
horn = g.box((HX + 0.02, -0.30, 0.0), (0.04, 0.12, 0.14))
M.part("rudder_hinges", ("aluminum", g.merge(*hing, horn)))
wires = []
for s in (1, -1):
    sd = "l" if s > 0 else "r"
    # fin end points: ray at the fin's side face; post end point: the tail post; stabilizer end points: ray down onto the stabilizer
    ft = seat_ray("socket_tail_brace_fin_top_" + sd, fin_mesh, "fin", (HX - 0.20, 0.45, s * 1.0), (0, 0, -s))[0]
    pb = seat_ray("socket_tail_brace_post_" + sd, rear_mesh, "fuselage_rear", (HX - 0.05, -0.46, s * 1.0), (0, 0, -s))[0]
    sa = seat_ray("socket_tail_brace_stab_a_" + sd, stab_l, "stabilizer", (tail_edge_le(STAB_HALF * 0.9) + 0.3, 0.5, s * STAB_HALF * 0.9), (0, -1, 0))[0]
    sb = seat_ray("socket_tail_brace_stab_b_" + sd, stab_l, "stabilizer", (HX - 0.25, 0.5, s * STAB_HALF * 0.85), (0, -1, 0))[0]
    sc = seat_ray("socket_tail_brace_stab_c_" + sd, stab_l, "stabilizer", (HX - 0.60, 0.5, s * 0.3), (0, -1, 0))[0]
    wires += [g.tube(tuple(ft), tuple(sa), 0.003, 0.003, 4), g.tube(tuple(pb), tuple(sb), 0.003, 0.003, 4), g.tube(tuple(ft), tuple(sc), 0.003, 0.003, 4)]
M.part("tail_brace_wires", ("steel_dark", g.merge(*wires)))
cab_wires = []
for s in (1, -1):
    sd = "l" if s > 0 else "r"
    pedal = np.array([0.22, -0.95, s * 0.13])        # centre of the rear rudder pedal (rudder_pedals)
    horn = np.array([HX + 0.02, -0.30, s * 0.06])     # inside the rudder horn box (rudder_hinges)
    M.socket("socket_cable_pedal_" + sd, pedal, "anchor", "rudder_pedals")
    M.socket("socket_cable_horn_" + sd, horn, "anchor", "rudder_hinges")
    cab_wires.append(g.tube(tuple(pedal), tuple(horn), 0.003, 0.003, 4))
M.part("control_cables", ("steel_dark", g.merge(*cab_wires)))

# ============================================================== ANTENNA (hinge base at 0.44, 0.17, 0.38 for the broken-avionics pose)
AX = 0.44 / SCALE   # base lands at (0.44, 0.17, 0.38) after the final scale, where _part_visual pivots it
M.part("antenna_elt", ("aluminum", g.merge(g.tube((AX, 0.17 / SCALE, 0.38 / SCALE), (AX + 0.03, 0.50 / SCALE, 0.38 / SCALE), 0.006, 0.003, 5), g.box((AX, 0.17 / SCALE, 0.38 / SCALE), (0.04, 0.012, 0.04)))))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist/cub_candidate/plane_cub.glb"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    M.write(out, SCALE, {"generator": "tools/build_cub.py", "license": "original procedural geometry, no third-party mesh", "source": "docs/CUB_SOURCE_DATA.md",
                     "engine": "Continental C85-12 (starter + generator)", "cylinders": len(cyl_barrel), "firing_order": "1-3-2-4",
                     "cyl_right": [1, 3], "cyl_left": [2, 4], "spark_plugs_manual": 8, "spark_plugs_modeled": len(plugs) // 2,
                     "magnetos_manual": 2, "magnetos_modeled": 2, "span_m": 10.65, "rudder_limit_rad": RUD_LIMIT, "rudder_hinge_x": round(TAIL_POST_X * SCALE, 3), "tyre": "8.00-4 (TCDS A-691 item 102, optional equipment)"})
    lo, hi = M.bounds()
    lo, hi = lo * SCALE, hi * SCALE
    print("wrote", out, "%d tris, %d nodes, %.0f KB" % (M.tris(), len(M.nodes), os.path.getsize(out) / 1024))
    print("bounds", np.round(lo, 3), np.round(hi, 3), "size", np.round(hi - lo, 3), "center", np.round((lo + hi) / 2, 3))
    print("rudder hinge x after scale: %.3f" % (TAIL_POST_X * SCALE))
