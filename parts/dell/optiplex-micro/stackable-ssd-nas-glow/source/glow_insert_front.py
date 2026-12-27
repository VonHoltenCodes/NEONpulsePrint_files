"""Glow ears and eyes for the sphinx on the front of the six-bay SSD shelf. One piece, pushed in from behind the front
panel (3 mm thick). The back plate glows through the nose hole. Prints flat, back plate down. Same artwork as ../../stackable-ssd-nas."""
import sys, pathlib, cadquery as cq
from shapely.geometry import Polygon
from shapely.affinity import scale
here = pathlib.Path(__file__).resolve().parent; out = sys.argv[1]
W, T, K, ZC = 207.6, 3.0, 0.205, 25.0  # shelf width, panel thickness, artwork scale, face centre height
GAP, SLIM, BACK = 0.2, 0.98, 1.2       # clearance per side; plugs also 2% smaller; back plate thickness
HEAD = [(32,8),(80,52),(120,52),(168,8),(176,92),(150,140),(100,168),(50,140),(24,92)]
CUTS = [[(42,26),(70,54),(40,66)], [(158,26),(130,54),(160,66)], [(50,86),(86,96),(82,108),(58,103)],
        [(150,86),(114,96),(118,108),(142,103)], [(92,123),(108,123),(100,134)]]
poly = lambda q: Polygon([((u-100)*K, (88-v)*K) for u, v in q])
ext = lambda g, z0, z1: cq.Workplane("XY", origin=(0,0,z0)).polyline(list(g.exterior.coords)[:-1]).close().extrude(z1-z0)
vol = lambda a: sum(q.Volume() for q in a.solids().vals())
back = poly(HEAD); p = ext(back, -BACK, 0)
for i, c in enumerate(CUTS):
    h = poly(c); assert h.within(back)
    if i == 4: continue                                   # nose: no plug, too small to survive
    g = scale(h, SLIM, SLIM, origin="centroid").buffer(-GAP-.2, join_style=2).buffer(.2, quad_segs=6)  # rounded corners
    assert g.within(h); print("plug %d: gap %.2f mm, area %.0f%% of the hole" % (i, h.exterior.distance(g), 100*g.area/h.area))
    p = p.union(ext(g, -.1, T))
assert p.solids().size() == 1 and p.val().isValid()
at = p.rotate((0,0,0),(1,0,0),90).translate((W/2, T, ZC))  # plugs point to the front
f = here / "../../stackable-ssd-nas/source/ssd_nas_base.step"
if f.exists():
    base = cq.importers.importStep(str(f)); core = ext(back, -BACK, 0).rotate((0,0,0),(1,0,0),90).translate((W/2, T, ZC))
    print("overlap with shelf %.2f mm3, back plate %.3f; front face at y=%.2f" % (vol(at.intersect(base)), vol(core.intersect(base)), at.val().BoundingBox().ymin))
    slid = [round(vol(core.translate((0, .01, z)).intersect(base)), 3) for z in (5, 10, 25)]
    print("room to lower the piece in from above:", slid)
b = p.val().BoundingBox(); print("mm", round(b.xlen,1), round(b.ylen,1), round(b.zlen,1), "cm3", round(vol(p)/1000,2))
flat = p.translate((0,0,BACK)); cq.exporters.export(flat, out+"/glow_insert_front.stl", tolerance=.01); cq.exporters.export(flat, out+"/glow_insert_front.step")
if len(sys.argv) > 2: cq.exporters.export(at, sys.argv[2]+"/face.stl", tolerance=.01)
