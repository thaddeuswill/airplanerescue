"""Mesh toolkit for tools/build_cub.py: numpy-only primitives, textures and a glTF 2.0 (.glb) writer.

No Blender needed. Every primitive returns (verts, uvs, tris) with UVs in metres times the material's tiles-per-metre,
so a tiling texture keeps one real-world scale everywhere. Normals are computed when a part is written: smooth where
vertices are shared (lofts, lathes), flat where a primitive builds its own faces (boxes).
"""
import io, json, math, struct
import numpy as np
from PIL import Image

# ---------------------------------------------------------------- materials and textures

def _noise(n, seed, octaves=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((n, n))
    for o in range(octaves):
        k = 4 * 2 ** o
        g = rng.random((k, k))
        big = np.kron(g, np.ones((n // k, n // k)))
        # cheap smoothing, wraps so the texture tiles
        for _ in range(2):
            big = (big + np.roll(big, 1, 0) + np.roll(big, -1, 0) + np.roll(big, 1, 1) + np.roll(big, -1, 1)) / 5
        out += big / 2 ** o
    return (out - out.min()) / (out.max() - out.min())


def tex_fabric(tint, n=256):
    """Plain-weave aircraft cotton/Dacron: crossing threads with slight slub and dye variation. Tiles."""
    y, x = np.mgrid[0:n, 0:n]
    period = n / 16.0
    warp = 0.5 + 0.5 * np.cos(2 * np.pi * x / period)
    weft = 0.5 + 0.5 * np.cos(2 * np.pi * y / period)
    over = (((x // (period / 2)).astype(int) + (y // (period / 2)).astype(int)) % 2)
    weave = np.where(over == 0, warp, weft)
    shade = 0.92 + 0.08 * weave + 0.07 * (_noise(n, 3) - 0.5)
    img = np.clip(np.array(tint)[None, None, :] * shade[:, :, None], 0, 255).astype(np.uint8)
    return img


def tex_metal(tint, n=256, brushed=True):
    """Brushed or sheet metal: fine streaks along one axis plus slow tonal drift. Tiles."""
    rng = np.random.default_rng(7)
    streak = rng.random((n, 1)) * np.ones((1, n))
    streak = (streak + np.roll(streak, 1, 0)) / 2 if brushed else streak * 0.0
    drift = _noise(n, 11, 3)
    shade = 0.9 + 0.07 * (streak - 0.5) * 2 + 0.1 * (drift - 0.5)
    return np.clip(np.array(tint)[None, None, :] * shade[:, :, None], 0, 255).astype(np.uint8)


def tex_paint(tint, n=128):
    """Gloss paint with very slight orange-peel variation. Tiles."""
    shade = 0.96 + 0.06 * (_noise(n, 5, 3) - 0.5)
    return np.clip(np.array(tint)[None, None, :] * shade[:, :, None], 0, 255).astype(np.uint8)


def png_bytes(arr):
    b = io.BytesIO()
    Image.fromarray(arr).save(b, "PNG", optimize=True)
    return b.getvalue()


# ---------------------------------------------------------------- vector helpers

def unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def frame(axis):
    """Two unit vectors perpendicular to axis (and each other)."""
    a = unit(axis)
    h = np.array([0.0, 1.0, 0.0]) if abs(a[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = unit(np.cross(a, h))
    v = unit(np.cross(a, u))
    return u, v


def rot_y(p, ang):
    c, s = math.cos(ang), math.sin(ang)
    p = np.asarray(p, float)
    return np.stack([c * p[..., 0] + s * p[..., 2], p[..., 1], -s * p[..., 0] + c * p[..., 2]], -1)


# ---------------------------------------------------------------- primitives: each returns dict(v, uv, t, smooth)

def loft(rings, cap_start=True, cap_end=True, uv_scale=1.0, wrap=True):
    """rings: [S, N, 3]. Quads between consecutive rings; ring points wrap round. UV = metres along ring / path."""
    R = np.asarray(rings, float)
    S, N, _ = R.shape
    # arc length along the ring (u) and path (v)
    seg = np.linalg.norm(np.roll(R, -1, 1) - R, axis=2) if wrap else np.linalg.norm(R[:, 1:] - R[:, :-1], axis=2)
    cu = np.concatenate([np.zeros((S, 1)), np.cumsum(seg, 1)], 1) if wrap else np.concatenate([np.zeros((S, 1)), np.cumsum(seg, 1)], 1)
    cen = R.mean(1)
    cv = np.concatenate([[0], np.cumsum(np.linalg.norm(cen[1:] - cen[:-1], axis=1))])
    M = N + 1 if wrap else N
    verts = np.zeros((S, M, 3))
    verts[:, :N] = R
    if wrap:
        verts[:, N] = R[:, 0]
    uv = np.stack([cu[:, :M] * uv_scale, np.repeat(cv[:, None], M, 1) * uv_scale], -1)
    idx = np.arange(S * M).reshape(S, M)
    tris = []
    for j in range(M - 1):
        a, b = idx[:-1, j], idx[:-1, j + 1]
        c, d = idx[1:, j], idx[1:, j + 1]
        tris += [np.stack([a, c, b], 1), np.stack([b, c, d], 1)]
    V = verts.reshape(-1, 3)
    UV = uv.reshape(-1, 2)
    T = np.concatenate(tris, 0)
    out = dict(v=V, uv=UV, t=T, smooth=True, grp=np.zeros(len(V), int))
    extra = []
    for ring, flip, go in ((R[0], False, cap_start), (R[-1], True, cap_end)):
        if not go:
            continue
        c = ring.mean(0)
        base = len(out["v"]) + sum(len(e[0]) for e in extra)
        pts = np.vstack([ring, c])
        uvs = np.stack([pts[:, 0], pts[:, 2]], 1) * uv_scale
        tt = [[base + i, base + (i + 1) % N, base + N] if not flip else [base + (i + 1) % N, base + i, base + N] for i in range(N)]
        extra.append((pts, uvs, np.array(tt)))
    for gi, (pts, uvs, tt) in enumerate(extra):
        out["grp"] = np.concatenate([out["grp"], np.full(len(pts), gi + 1)])
        out["v"] = np.vstack([out["v"], pts])
        out["uv"] = np.vstack([out["uv"], uvs])
        out["t"] = np.vstack([out["t"], tt])
    return out


def circle_ring(center, axis, r, sides, r2=None, phase=0.0):
    u, v = frame(axis)
    r2 = r if r2 is None else r2
    ang = phase + np.arange(sides) * 2 * np.pi / sides
    return np.asarray(center, float) + np.cos(ang)[:, None] * r * u + np.sin(ang)[:, None] * r2 * v


def tube(p0, p1, r0, r1=None, sides=6, caps=True, uvs=1.0):
    r1 = r0 if r1 is None else r1
    a = np.asarray(p1, float) - np.asarray(p0, float)
    rings = np.stack([circle_ring(p0, a, r0, sides), circle_ring(p1, a, r1, sides)])
    return loft(rings, caps, caps, uvs)


def polytube(points, r, sides=5, uvs=1.0):
    pts = [np.asarray(p, float) for p in points]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        rings.append(circle_ring(p, d, r, sides))
    return loft(np.stack(rings), True, True, uvs)


def streamline(p0, p1, chord, thick, chord_dir=(1, 0, 0), sides=10, uvs=1.0):
    """Streamlined strut tube: a teardrop section, chord kept along chord_dir (made perpendicular to the strut)."""
    a = unit(np.asarray(p1, float) - np.asarray(p0, float))
    cd = np.asarray(chord_dir, float)
    c = unit(cd - a * np.dot(cd, a))
    t = unit(np.cross(a, c))
    ang = np.arange(sides) * 2 * np.pi / sides
    # superellipse-ish teardrop: pointed trailing edge
    xs = np.cos(ang)
    ys = np.sin(ang)
    shape = np.stack([xs * 0.5 * chord - (xs < -0.0) * 0.0, ys * 0.5 * thick * (1 - 0.35 * np.clip(-xs, 0, 1) * 0 + 0.0)], 1)
    shape[:, 1] *= (0.55 + 0.45 * (xs * 0.5 + 0.5)) ** 1.0  # thinner toward the trailing edge (xs=-1 is aft: caller aims chord_dir forward)
    r0 = np.asarray(p0, float) + shape[:, 0:1] * c + shape[:, 1:2] * t
    r1 = np.asarray(p1, float) + shape[:, 0:1] * c + shape[:, 1:2] * t
    return loft(np.stack([r0, r1]), True, True, uvs)


def lathe(profile, center, axis, sides=10, uvs=1.0, phase=0.0, closed_ends=True):
    """profile: [(offset_along_axis, radius), ...]. Spun round axis."""
    a = unit(axis)
    rings = [circle_ring(np.asarray(center, float) + a * h, a, r, sides, phase=phase) for h, r in profile]
    return loft(np.stack(rings), closed_ends and profile[0][1] > 0, closed_ends and profile[-1][1] > 0, uvs)


def box(center, size, rot_y_ang=0.0, uvs=1.0):
    """Flat-shaded box. size = (x, y, z) full lengths."""
    sx, sy, sz = [s / 2 for s in size]
    c = np.asarray(center, float)
    faces = [  # (normal, u axis, v axis)
        ((1, 0, 0), (0, 0, 1), (0, 1, 0)), ((-1, 0, 0), (0, 0, -1), (0, 1, 0)),
        ((0, 1, 0), (1, 0, 0), (0, 0, 1)), ((0, -1, 0), (1, 0, 0), (0, 0, -1)),
        ((0, 0, 1), (-1, 0, 0), (0, 1, 0)), ((0, 0, -1), (1, 0, 0), (0, 1, 0))]
    ext = np.array([sx, sy, sz])
    V, UV, T = [], [], []
    for n, u, v in faces:
        n, u, v = np.array(n, float), np.array(u, float), np.array(v, float)
        base = len(V)
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = (n + su * u + sv * v) * ext
            if rot_y_ang:
                p = rot_y(p, rot_y_ang)
            V.append(c + p)
            UV.append((su * ext @ np.abs(u) * uvs, sv * ext @ np.abs(v) * uvs))
        T += [[base, base + 1, base + 2], [base, base + 2, base + 3]]
    return dict(v=np.array(V), uv=np.array(UV), t=np.array(T), smooth=False)


def sphere(center, r, rings=5, sides=8, squash=(1, 1, 1), uvs=1.0):
    prof = [(-r, 0.0)]
    for i in range(1, rings):
        ang = math.pi * i / rings
        prof.append((-r * math.cos(ang), r * math.sin(ang)))
    prof.append((r, 0.0))
    m = lathe(prof, (0, 0, 0), (0, 1, 0), sides, uvs)
    m["v"] = m["v"] * np.array(squash) + np.asarray(center, float)
    return m


def prism(poly, thickness, plane="xz", at=0.0, uvs=1.0):
    """Extrude a convex-ish 2D polygon (fan triangulated). plane xz: poly = (x,z), thickness along y from `at`."""
    P = np.asarray(poly, float)
    n = len(P)
    def lift(p, h):
        if plane == "xz":
            return [p[0], h, p[1]]
        if plane == "xy":
            return [p[0], p[1], h]
        return [h, p[0], p[1]]
    lo = np.array([lift(p, at) for p in P])
    hi = np.array([lift(p, at + thickness) for p in P])
    rings = np.stack([lo, hi])
    return loft(rings, True, True, uvs)


def merge(*parts, weld=False):
    """weld=True keeps the pieces in one smoothing group so normals blend across their joins (one skin, not stitched panels)."""
    V, UV, T, G = [], [], [], []
    off = 0
    for i, p in enumerate(parts):
        V.append(p["v"]); UV.append(p["uv"]); T.append(p["t"] + off)
        G.append(p.get("grp", np.zeros(len(p["v"]), int)) + (0 if weld else 10 * (i + 1)))
        off += len(p["v"])
    return dict(v=np.vstack(V), uv=np.vstack(UV), t=np.vstack(T), smooth=all(p["smooth"] for p in parts), grp=np.concatenate(G))


def transform(m, fn):
    return dict(m, v=fn(m["v"]))


def shift(m, d):
    return dict(m, v=m["v"] + np.asarray(d, float))


def mirror_z(m):
    v = m["v"] * np.array([1, 1, -1])
    t = m["t"][:, ::-1]
    return dict(m, v=v, t=t)


# ---------------------------------------------------------------- normals and glTF writer

def _tri(mesh):
    return mesh["v"][mesh["t"]]


def raycast(mesh, origin, direction):
    """Nearest hit of a ray on a mesh (Moller-Trumbore). Returns (point, unit normal facing the ray origin) or None."""
    T = _tri(mesh)
    o, d = np.asarray(origin, float), np.asarray(direction, float)
    d = d / np.linalg.norm(d)
    A, B, C = T[:, 0], T[:, 1], T[:, 2]
    e1, e2 = B - A, C - A
    h = np.cross(d, e2)
    a = (e1 * h).sum(1)
    ok = np.abs(a) > 1e-14
    f = np.where(ok, 1.0 / np.where(ok, a, 1), 0)
    sv = o - A
    u = f * (sv * h).sum(1)
    q = np.cross(sv, e1)
    v = f * (q * d).sum(1)
    t = f * (e2 * q).sum(1)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-9)
    if not hit.any():
        return None
    i = int(np.where(hit, t, 1e9).argmin())
    n = np.cross(e1[i], e2[i])
    n = n / (np.linalg.norm(n) or 1)
    if (n * d).sum() > 0:
        n = -n
    return o + d * t[i], n


def closest_point(mesh, p):
    """Closest point on a mesh surface to p (Ericson). Returns (point, unit normal facing p)."""
    T = _tri(mesh)
    p = np.asarray(p, float)
    A, B, C = T[:, 0], T[:, 1], T[:, 2]
    AB, AC = B - A, C - A
    d00, d01, d11 = (AB * AB).sum(1), (AB * AC).sum(1), (AC * AC).sum(1)
    den = d00 * d11 - d01 * d01
    den = np.where(np.abs(den) < 1e-18, 1e-18, den)
    AP = p - A
    d20, d21 = (AP * AB).sum(1), (AP * AC).sum(1)
    v = np.clip((d11 * d20 - d01 * d21) / den, 0, 1)
    w = np.clip((d00 * d21 - d01 * d20) / den, 0, 1)
    sc = np.maximum(v + w, 1)
    v, w = v / sc, w / sc
    Q = A + v[:, None] * AB + w[:, None] * AC
    i = int(((Q - p) ** 2).sum(1).argmin())
    n = np.cross(AB[i], AC[i])
    n = n / (np.linalg.norm(n) or 1)
    if (n * (p - Q[i])).sum() < 0:
        n = -n
    return Q[i], n


def vertex_normals(v, t, smooth, grp=None):
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    if smooth:
        n = np.zeros_like(v)
        for k in range(3):
            np.add.at(n, t[:, k], fn)
        # weld duplicate positions (loft seams) so shading has no crack
        key = np.round(v, 5)
        if grp is not None:
            key = np.hstack([key, grp[:, None]])
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        acc = np.zeros((inv.max() + 1, 3))
        np.add.at(acc, inv, n)
        n = acc[inv]
    else:
        n = np.zeros_like(v)
        for k in range(3):
            np.add.at(n, t[:, k], fn)
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    ln[ln < 1e-12] = 1
    return n / ln


class Model:
    def __init__(self):
        self.mats = []        # dicts
        self.mat_idx = {}
        self.images = []      # png bytes
        self.nodes = []       # (name, [(mat_name, mesh)])

    def material(self, name, color, tex=None, metallic=0.0, rough=0.8, alpha=1.0, double=False, uvs=1.0):
        self.mat_idx[name] = len(self.mats)
        m = {"name": name, "pbrMetallicRoughness": {"baseColorFactor": [*color, alpha], "metallicFactor": metallic, "roughnessFactor": rough}}
        if tex is not None:
            self.images.append(png_bytes(tex))
            m["_img"] = len(self.images) - 1
        if alpha < 1.0:
            m["alphaMode"] = "BLEND"
        if double:
            m["doubleSided"] = True
        m["_uvs"] = uvs
        self.mats.append(m)

    def part(self, name, *items):
        """items: (material_name, mesh) pairs; a part is one node, one glTF mesh, one primitive per material."""
        self.nodes.append((name, list(items)))

    def socket(self, name, pos, kind="surface", parent=None, **extra):
        """Named empty at pos (model units, before the final scale). kind='surface': sits on parent's skin, seated
        overlap_mm inside it. kind='anchor': a free coordinate that a sweep (stack, cable, strut) is driven from."""
        if not hasattr(self, "sockets"):
            self.sockets = []
        self.sockets.append((name, np.asarray(pos, float), dict(kind=kind, parent=parent, **extra)))

    def tris(self):
        return sum(len(m["t"]) for _, items in self.nodes for _, m in items)

    def bounds(self):
        allv = np.vstack([m["v"] for _, items in self.nodes for _, m in items])
        return allv.min(0), allv.max(0)

    def write(self, path, scale=1.0, extras=None):
        buf = bytearray()
        views, accs, meshes, nodes, tex_views = [], [], [], [], []

        def add_view(data, target=None):
            while len(buf) % 4:
                buf.append(0)
            views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(data), **({"target": target} if target else {})})
            buf.extend(data)
            return len(views) - 1

        def add_acc(arr, ctype, typ, target, minmax=False):
            vi = add_view(arr.tobytes(), target)
            a = {"bufferView": vi, "componentType": ctype, "count": int(len(arr)), "type": typ}
            if minmax:
                a["min"] = [float(x) for x in arr.min(0)]
                a["max"] = [float(x) for x in arr.max(0)]
            accs.append(a)
            return len(accs) - 1

        for i, png in enumerate(self.images):
            tex_views.append(add_view(png))
        gl_images = [{"bufferView": v, "mimeType": "image/png"} for v in tex_views]
        gl_tex = [{"source": i, "sampler": 0} for i in range(len(gl_images))]
        mats = []
        for m in self.mats:
            g = {k: v for k, v in m.items() if not k.startswith("_")}
            if "_img" in m:
                g["pbrMetallicRoughness"] = dict(g["pbrMetallicRoughness"], baseColorTexture={"index": m["_img"]})
            mats.append(g)
        for name, items in self.nodes:
            prims = []
            for mname, m in items:
                v = (m["v"] * scale).astype(np.float32)
                t = m["t"].astype(np.uint32)
                n = vertex_normals(v, t, m["smooth"], m.get("grp")).astype(np.float32)
                uv = (m["uv"] * self.mats[self.mat_idx[mname]]["_uvs"]).astype(np.float32)
                prims.append({"attributes": {"POSITION": add_acc(v, 5126, "VEC3", 34962, True), "NORMAL": add_acc(n, 5126, "VEC3", 34962),
                                              "TEXCOORD_0": add_acc(uv, 5126, "VEC2", 34962)},
                              "indices": add_acc(t.reshape(-1), 5125, "SCALAR", 34963), "material": self.mat_idx[mname]})
            meshes.append({"name": name, "primitives": prims})
            nodes.append({"name": name, "mesh": len(meshes) - 1})
        for sname, spos, sex in getattr(self, "sockets", []):
            nodes.append({"name": sname, "translation": [float(x) for x in (spos * scale)], "extras": sex})
        doc = {"asset": {"version": "2.0", "generator": "airplanerescue tools/build_cub.py", **({"extras": extras} if extras else {})},
               "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes,
               "materials": mats, "images": gl_images, "textures": gl_tex,
               "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
               "buffers": [{"byteLength": len(buf)}], "bufferViews": views, "accessors": accs}
        js = json.dumps(doc, separators=(",", ":")).encode()
        while len(js) % 4:
            js += b" "
        while len(buf) % 4:
            buf.append(0)
        total = 12 + 8 + len(js) + 8 + len(buf)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, total))
            f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
            f.write(struct.pack("<II", len(buf), 0x004E4942) + bytes(buf))
