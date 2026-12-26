"""Glow ears and eyes for the stackable OptiPlex Micro sphinx shelf: one plug-in piece per face, pushed in from inside.
Same artwork and positions as ../../stackable-shelf-sphinx/source/stack_shelf_sphinx.py. Prints flat, back plate down."""
import sys, pathlib, cadquery as cq
from shapely.geometry import Polygon, box
here = pathlib.Path(__file__).resolve().parent; out = sys.argv[1]
shelf = cq.importers.importStep(str(here / "../../stackable-shelf-sphinx/source/stack_shelf_sphinx.step"))
W, D, PY, N, K, BASE, X1 = 207.6, 185.0, 30.0, 3, 0.25, 11.0, 4.0
GAP, BACK = 0.2, 1.2                 # clearance per side of a plug; back plate thickness
HEAD = [(32,8),(80,52),(120,52),(168,8),(176,92),(150,140),(100,168),(50,140),(24,92)]
HOLES = [[(42,26),(70,54),(40,66)], [(158,26),(130,54),(160,66)],
         [(50,86),(86,96),(82,108),(58,103)], [(150,86),(114,96),(118,108),(142,103)]]
mm = lambda p: Polygon([((u-100)*K, BASE + (140-v)*K) for u, v in p])
def ext(g, x0, x1):
    return cq.Workplane("YZ", origin=(x0,0,0)).polyline(list(g.exterior.coords)[:-1]).close().extrude(x1-x0)
back = mm(HEAD).buffer(-1.0, join_style=2).intersection(box(-50, BASE + (140-114)*K, 50, 60))  # stays above the nose
p = ext(back, X1, X1 + BACK)
for h in HOLES: p = p.union(ext(mm(h).buffer(-GAP, join_style=2), 0.0, X1 + .1))
assert p.solids().size() == 1 and p.val().isValid()
STEP = (D - 2*PY) / N
cy = [PY + STEP*(i+.5) for i in range(N)]
left = [p.translate((0, c, 0)) for c in cy]
allp = left + [q.mirror("YZ").translate((W, 0, 0)) for q in left]
vol = lambda a: sum(q.Volume() for q in a.solids().vals())
pc = cq.Workplane("XY").box(182, 178.56, 36, centered=False).translate((12.8, 3.2, 3.2))
for q in allp:
    print("overlap shelf %.4f PC %.4f" % (vol(q.intersect(shelf)), vol(q.intersect(pc))))
for d in (1, 2, 3, 4, 5): print("push-in path, %d mm out: overlap %.4f" % (d, vol(left[1].translate((d,0,0)).intersect(shelf))))
flat = p.rotate((0,0,0),(0,1,0),-90)
bb = flat.val().BoundingBox()
# back plate must be on the bed
if vol(flat.intersect(cq.Workplane("XY").box(99,99,.5).translate((bb.center.x,bb.center.y,bb.zmin+.25)))) < 100: 
    flat = flat.rotate((0,0,0),(1,0,0),180); bb = flat.val().BoundingBox()
flat = flat.translate((-bb.center.x, -bb.center.y, -bb.zmin)); bb = flat.val().BoundingBox()
plate = cq.Workplane("XY")
for i in range(6): plate = plate.add(flat.translate(((i%3-1)*(bb.xlen+6), (i//3-.5)*(bb.ylen+6), 0)))
print("one piece mm", round(bb.xlen,1), round(bb.ylen,1), round(bb.zlen,1), "cm3", round(vol(p)/1000,2))
cq.exporters.export(flat, out+"/glow_insert.stl", tolerance=.02); cq.exporters.export(flat, out+"/glow_insert.step")
cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound(plate.vals())), out+"/glow_inserts_set_of_6.stl", tolerance=.02)
