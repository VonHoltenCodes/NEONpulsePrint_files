"""Stackable OptiPlex Micro shelf with NEON PULSE Print sphinx faces as side webbing.
Starts from the plain shelf (../../stackable-shelf/source/stack_shelf.step). Shapes come from the site artwork."""
import sys, pathlib, cadquery as cq
here = pathlib.Path(__file__).resolve().parent
s = cq.importers.importStep(str(here / "../../stackable-shelf/source/stack_shelf.step"))
W, D, T, PITCH, PY = 207.6, 185.0, 3.2, 50.0, 30.0
N, K = 3, 0.25                       # faces per side; mm per SVG unit
BASE = 11.0                          # top of the low strip; the jaw corner (svg y=140) sits here
STEP = (D - 2 * PY) / N
F0, S0, X1 = 0.0, 1.0, 4.0           # face front, strip/whisker front, back (outer side of the shelf)
HEAD = [(32,8),(80,52),(120,52),(168,8),(176,92),(150,140),(100,168),(50,140),(24,92)]
HOLES = [[(42,26),(70,54),(40,66)], [(158,26),(130,54),(160,66)],            # ears
         [(50,86),(86,96),(82,108),(58,103)], [(150,86),(114,96),(118,108),(142,103)],  # eyes
         [(93,124),(107,124),(100,133)]]                                     # nose
z = lambda v: BASE + (140 - v) * K
def ext(pts, x0, x1): return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(pts).close().extrude(x1 - x0)
def bar(a, b, t=2.0):                # whisker trace of constant height t
    return ext([(a[0], a[1]-t/2), (b[0], b[1]-t/2), (b[0], b[1]+t/2), (a[0], a[1]+t/2)], S0, X1)
p = cq.Workplane("XY").box(X1 - S0, D - 2*PY + 2, BASE - T + 1, centered=False).translate((S0, PY - 1, T - 1))
RAIL0, RAIL1 = 42.0, 46.0            # top rail; the ear tips (z = 44) run up into it
p = p.union(cq.Workplane("XY").box(X1 - S0, D - 2*PY + 2, RAIL1 - RAIL0, centered=False).translate((S0, PY - 1, RAIL0)))
cy = [PY + STEP * (i + .5) for i in range(N)]
for c in cy:
    p = p.union(ext([(c + (u-100)*K, z(v)) for u, v in HEAD], F0, X1))
for i in range(N + 1):               # whiskers: face to face, or face to post
    m = PY + STEP * i
    l, r = m - (STEP/2 - 10) if i else m - 1, m + (STEP/2 - 10) if i < N else m + 1
    lo, up0, up1 = 17.0, 22.0, 25.0
    p = p.union(bar((l, lo), (r, lo)))
    if i: p = p.union(bar((m - 6, up0), (m, up1))).union(bar((l, up0), (m - 6, up0)))
    if i < N: p = p.union(bar((m, up1), (m + 6, up0))).union(bar((m + 6, up0), (r, up0)))
    if 0 < i < N:
        for h in (lo, up1): p = p.union(cq.Workplane("YZ", origin=(F0, 0, 0)).center(m, h).circle(1.8).extrude(X1 - F0))
for c in cy:                         # small 45-degree gussets inside the ear tips shorten the bridge under the rail
    for d in (-1, 1):
        e = c + d * 15.5
        p = p.union(ext([(e + d, RAIL0 + .5), (e - d*4, RAIL0 + .5), (e - d*4, RAIL0), (e + d, RAIL0 - 5)], S0, X1))
for c in cy:
    for h in HOLES: p = p.cut(ext([(c + (u-100)*K, z(v)) for u, v in h], F0 - 1, X1 + 1))
s = s.union(p).union(p.mirror("YZ").translate((W, 0, 0)))
assert s.solids().size() == 1 and s.val().isValid()
vol = lambda a: sum(q.Volume() for q in a.solids().vals())
pc = cq.Workplane("XY").box(182, 178.56, 36, centered=False).translate((12.8, 3.2, T))
up = s.translate((0, 0, PITCH))
assert vol(s.intersect(pc)) < 1e-3 and vol(s.intersect(up)) < 1e-3 and vol(up.intersect(pc)) < 1e-3
b = s.val().BoundingBox(); print("mm", [round(v, 1) for v in (b.xlen, b.ylen, b.zlen)], "cm3", round(vol(s)/1000, 1), "face top z", z(8), "| PC and stacking overlap 0")
side = vol(p.intersect(cq.Workplane("XY").box(.2, D - 2*PY, PITCH - T, centered=False).translate((2.4, PY, T)))) / .2
print("side opening still open: %d%%" % (100 - 100 * side / ((D - 2*PY) * (PITCH - T))))
cq.exporters.export(s, sys.argv[1] + "/stack_shelf_sphinx.stl", tolerance=0.03); cq.exporters.export(s, sys.argv[1] + "/stack_shelf_sphinx.step")
