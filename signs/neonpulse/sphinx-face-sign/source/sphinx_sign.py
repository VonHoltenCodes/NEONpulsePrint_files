"""Flat NEON PULSE Print sphinx: black face, glow lines on top (one colour change). Same shapes as the site's sphinx face.
Writes base.stl (black) and glow.stl; slice with x2d-slice --combine."""
import sys, math, cadquery as cq
K, BASE, GLOW, CUT = 0.70, 2.4, 1.0, 0.4          # mm per SVG unit; base, glow height; facet groove depth
HEAD = [(32,8),(80,52),(120,52),(168,8),(176,92),(150,140),(100,168),(50,140),(24,92)]
EAR = [(42,26),(70,54),(40,66)]; EYE = [(50,86),(86,96),(82,108),(58,103)]; NOSE = [(92,123),(108,123),(100,134)]
WH = [[(62,126),(30,126),(16,114)], [(64,138),(24,138)]]
P = lambda q: ((q[0]-100)*K, (88-q[1])*K)
mir = lambda pts: [(200-u, v) for u, v in pts]
def poly(pts, z, h): return cq.Workplane("XY", origin=(0,0,z)).polyline([P(q) for q in pts]).close().extrude(h)
def dot(q, r, z, h): return cq.Workplane("XY", origin=(0,0,z)).center(*P(q)).circle(r).extrude(h)
def line(pts, w, z, h, close=False):
    out = None; pts = pts + pts[:1] if close else pts
    for a, b in zip(pts, pts[1:]):
        (x0,y0),(x1,y1) = P(a), P(b)
        s = cq.Workplane("XY", origin=((x0+x1)/2,(y0+y1)/2,z)).transformed(rotate=(0,0,math.degrees(math.atan2(y1-y0,x1-x0)))).slot2D(math.hypot(x1-x0,y1-y0)+w, w).extrude(h)
        out = s if out is None else out.union(s)
    return out
base = poly(HEAD, 0, BASE).union(line(HEAD, 5.0, 0, BASE, True))        # rounded rim under the outline
for w in WH:
    for p in (w, mir(w)): base = base.union(line(p, 5.0, 0, BASE)).union(dot(p[-1], 4.2, 0, BASE))
for g in ([(80,56),(88,110),(100,121),(112,110),(120,56)], [(100,136),(100,164)], [(28,93),(50,95)], [(172,93),(150,95)]):
    base = base.cut(line(g, 1.0, BASE-CUT, CUT))
for e in (EAR, mir(EAR)): base = base.cut(poly(e, BASE-CUT, CUT))
glow = line(HEAD, 2.4, BASE, GLOW, True)
for e in (EYE, mir(EYE), NOSE): glow = glow.union(poly(e, BASE, GLOW))
for w in WH:
    for p in (w, mir(w)): glow = glow.union(line(p, 2.0, BASE, GLOW)).union(dot(p[-1], 2.7, BASE, GLOW))
for n, s in (("base", base), ("glow", glow)):
    assert s.val().isValid(); cq.exporters.export(s, f"{sys.argv[1]}/{n}.stl", tolerance=.02)
b = base.val().BoundingBox(); print("sphinx mm", round(b.xlen,1), round(b.ylen,1), BASE+GLOW, "base solids", base.solids().size())
