"""Sphinx top cap for the OptiPlex Micro stack. Drops onto the four pegs of the top shelf; no screws.
x = across, y = back, z = up; z = 0 is the top of the posts."""
import sys, math, pathlib, cadquery as cq
here = pathlib.Path(__file__).resolve().parent
PITCH, PX, PY = 50.0, 12.0, 30.0     # shelf spacing and post size
PEG_X, PEG_Y, GAP, SOCKET_H = 6.4, 22.0, 0.3, 8.0
W, D = 207.6, 185.0
box = lambda x0, x1, y0, y1, z0, z1: cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
vol = lambda a: sum(q.Volume() for q in a.solids().vals())
posts = [(x, y) for x in (PX/2, W - PX/2) for y in (PY/2, D - PY/2)]
HEAD = [(32,8),(80,52),(120,52),(168,8),(176,92),(150,140),(100,168),(50,140),(24,92)]
CUTS = [[(42,26),(70,54),(40,66)], [(158,26),(130,54),(160,66)], [(50,86),(86,96),(82,108),(58,103)],
        [(150,86),(114,96),(118,108),(142,103)], [(92,123),(108,123),(100,134)]]
SLITS = [((82,62),(89,90)), ((58,115),(85,121)), ((63,127),(87,133)), ((73,139),(91,146))]
WHISK = [[(62,126),(30,126),(0,104)], [(64,138),(0,138)]]
def sphinx(plane, K, slots, t, slits=True, wh=4.0):
    """Cutters: slotted background with the solid face left in it, plus ears, eyes and nose. Drawn around (0,0)."""
    pt = lambda u, v: ((u - 100) * K, (88 - v) * K)
    poly = lambda q: cq.Workplane(plane).polyline([pt(*a) for a in q]).close().extrude(t, both=True)
    def stroke(a, b, w):
        (x0, y0), (x1, y1) = pt(*a), pt(*b)
        return cq.Workplane(plane).center((x0+x1)/2, (y0+y1)/2).transformed(rotate=(0, 0, math.degrees(math.atan2(y1-y0, x1-x0)))).slot2D(math.hypot(x1-x0, y1-y0) + w, w).extrude(t, both=True)
    mir = lambda q: [(200 - u, v) for u, v in q]
    out = []
    if slots:
        n, px, wd, ln = slots; air = None
        for i in range(n):
            q = cq.Workplane(plane).center((i - (n-1)/2) * px, 0).slot2D(ln, wd, 90).extrude(t, both=True); air = q if air is None else air.union(q)
        air = air.cut(poly(HEAD))
        for w in WHISK:
            for p in (w, mir(w)):
                for a, b in zip(p, p[1:]): air = air.cut(stroke(a, b, wh))
        out += [cq.Workplane(obj=q) for q in air.solids().vals() if q.Volume() / (2*t) > 20]
    out += [poly(c) for c in CUTS]
    if slits: out += [stroke(*s, 3.0) for s in SLITS] + [stroke(*mir(s), 3.0) for s in SLITS]
    return out
H, T, RIM = 10.0, 3.0, 2.4           # total height, top thickness, rim thickness
c = box(0, W, 0, D, 0, H).edges("|Z").fillet(4).faces(">Z").edges().chamfer(1.0)
c = c.cut(box(RIM, W - RIM, RIM, D - RIM, -1, H - T))
for x, y in posts:
    b = box(x - PX/2, x + PX/2, y - PY/2, y + PY/2, 0, H - .5).edges("|Z").fillet(2); c = c.union(b)
c = c.intersect(box(0, W, 0, D, 0, H).edges("|Z").fillet(4))
for x, y in posts:                   # same socket as under every shelf
    sx, sy = PEG_X + 2*GAP, PEG_Y + 2*GAP
    c = c.cut(box(x-sx/2, x+sx/2, y-sy/2, y+sy/2, -1, SOCKET_H))
    c = c.cut(cq.Workplane("XY").center(x, y).rect(sx + 1.6, sy + 1.6).workplane(offset=0.8).rect(sx, sy).loft())
for q in sphinx("XY", .82, (11, 15.2, 9.0, 146), 8): c = c.cut(q.translate((W/2, D/2, H)))
assert c.solids().size() == 1 and c.val().isValid()
up = c.translate((0, 0, PITCH))
for n in ("stackable-shelf/source/stack_shelf", "stackable-shelf-sphinx/source/stack_shelf_sphinx", "stackable-ssd-nas/source/ssd_nas_base"):
    f = here / f"../../{n}.step"
    if not f.exists(): continue      # fit check only for the shelves you have
    s = cq.importers.importStep(str(f))
    assert vol(up.intersect(s)) < 1e-3, n
    print(n.split("/")[-1], "overlap 0; pushed 1 mm sideways:", round(vol(up.translate((1, 0, 0)).intersect(s)), 1), "(>0: pegs hold)")
flat = c.rotate((0, 0, 0), (0, 1, 0), 180).translate((W, 0, H))
out = sys.argv[1]; cq.exporters.export(flat, out + "/top_cap_sphinx.stl", tolerance=.03); cq.exporters.export(flat, out + "/top_cap_sphinx.step")
if len(sys.argv) > 2: cq.exporters.export(c, sys.argv[2] + "/cap_up.stl", tolerance=.03)
b = flat.val().BoundingBox(); print([round(v, 1) for v in (b.xlen, b.ylen, b.zlen)], "cm3", round(vol(c)/1000, 1))
