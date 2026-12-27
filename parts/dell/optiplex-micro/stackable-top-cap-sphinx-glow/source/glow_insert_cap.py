"""Glow ears, eyes and nose for the sphinx top cap: one piece, pushed up from underneath. Prints flat, back plate down.
Same artwork as ../../stackable-top-cap-sphinx. z = 0 is the underside of the cap's top panel (3 mm thick)."""
import sys, pathlib, math, cadquery as cq
from shapely.geometry import Polygon, LineString, box
here = pathlib.Path(__file__).resolve().parent; out = sys.argv[1]
W, D, H, T, K = 207.6, 185.0, 10.0, 3.0, 0.82
GAP, BACK, RIB = 0.2, 1.2, 0.06      # clearance per side; back plate; how far the grip ribs bite past the hole wall
HEAD = [(32,8),(80,52),(120,52),(168,8),(176,92),(150,140),(100,168),(50,140),(24,92)]
CUTS = [[(42,26),(70,54),(40,66)], [(158,26),(130,54),(160,66)], [(50,86),(86,96),(82,108),(58,103)],
        [(150,86),(114,96),(118,108),(142,103)], [(92,123),(108,123),(100,134)]]
SLITS = [((82,62),(89,90)), ((58,115),(85,121)), ((63,127),(87,133)), ((73,139),(91,146))]
pt = lambda u, v: ((u-100)*K, (88-v)*K)
poly = lambda q: Polygon([pt(*a) for a in q])
mir = lambda q: [(200-u, v) for u, v in q]
def ext(g, z0, z1):
    f = lambda r: cq.Workplane("XY", origin=(0,0,z0)).polyline(list(r.coords)[:-1]).close().extrude(z1-z0)
    s = f(g.exterior)
    for r in g.interiors: s = s.cut(f(r))
    return s
back = poly(HEAD).buffer(-1.5, join_style=2).intersection(
    poly([(0,0),(200,0),(200,112),(110,112),(110,138),(90,138),(90,112),(0,112)]))
for s in SLITS:                      # keep every air slit open
    for q in (s, mir(s)): back = back.difference(LineString([pt(*a) for a in q]).buffer(1.5*K + .8))
assert back.geom_type == "Polygon", back.geom_type
back = back.simplify(.02)
p = ext(back, -BACK, 0)
for c in CUTS:
    h = poly(c); assert h.within(back) , c
    g = h.buffer(-GAP, join_style=2); p = p.union(ext(g, -.1, T))
    pts = list(h.exterior.coords)
    for (x0,y0),(x1,y1) in zip(pts, pts[1:]):         # one small grip rib in the middle of each edge
        L = math.hypot(x1-x0, y1-y0); nx, ny = (y1-y0)/L, -(x1-x0)/L
        mx, my = (x0+x1)/2, (y0+y1)/2
        if h.contains(LineString([(mx+nx*.01, my+ny*.01),(mx+nx*.02, my+ny*.02)])): nx, ny = -nx, -ny
        r = .6; p = p.union(cq.Workplane("XY", origin=(mx - nx*(r-RIB), my - ny*(r-RIB), -.1)).circle(r).extrude(2.1))
assert p.solids().size() == 1 and p.val().isValid()
vol = lambda a: sum(q.Volume() for q in a.solids().vals())
cap = cq.importers.importStep(str(here / "../../stackable-top-cap-sphinx/source/top_cap_sphinx.step"))
cap = cap.rotate((0,0,0),(0,1,0),180).translate((W, 0, H))
at = p.translate((W/2, D/2, H - T))
pc = cq.Workplane("XY").box(182, 178.56, 36, centered=False).translate((12.8, 3.2, 3.2 - 50))
print("overlap with cap (ribs only) %.2f mm3, PC %.3f; lowest point %.1f mm above the PC" % (vol(at.intersect(cap)), vol(at.intersect(pc)), at.val().BoundingBox().zmin + 10.8))
b = p.val().BoundingBox(); print("mm", round(b.xlen,1), round(b.ylen,1), round(b.zlen,1), "cm3", round(vol(p)/1000,1))
flat = p.translate((0, 0, BACK))
cq.exporters.export(flat, out+"/glow_insert_cap.stl", tolerance=.02); cq.exporters.export(flat, out+"/glow_insert_cap.step")
if len(sys.argv) > 2: cq.exporters.export(at, sys.argv[2]+"/ins.stl", tolerance=.02); cq.exporters.export(cap, sys.argv[2]+"/cap_up.stl", tolerance=.03)
