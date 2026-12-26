"""Sphinx edition. Half-rack shelf for a Dell OptiPlex 3080 Micro (182 x 178 x 36 mm). Weight rests on the device below.
x = from the left wood upright, y = back from the rail face, z = up. Bolts to the 1U wood-mount rail."""
import sys, math, cadquery as cq
TOTAL_W, BACK, T, EAR_T = 228.6, 180.0, 3.2, 5.0
WALL_X, WALL_T, EAR_H = 22.0, 4.0, 42.0
PC_X, PC_W = 42.0, 183.6            # clear width for the 182 mm PC
PC_Y0, PC_Y1 = -2.0, 177.0          # 179 mm for the 178 mm PC
FEET = 5.0                          # assumed stick-on foot height; the ear slots take up the difference
box = lambda x0, x1, y0, y1, z0, z1: cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
s = box(WALL_X, TOTAL_W, -EAR_T, BACK, 0, T)
s = s.union(box(1.5, WALL_X + WALL_T, -EAR_T, 0, 0, EAR_H))                         # ear
s = s.union(cq.Workplane("YZ", origin=(WALL_X, 0, 0)).polyline(                    # side wall / brace
    [(-EAR_T, 0), (BACK, 0), (BACK, 10), (90, 10), (0, EAR_H), (-EAR_T, EAR_H)]).close().extrude(WALL_T))
s = s.union(box(TOTAL_W - 3, TOTAL_W, -EAR_T, BACK, 0, T + 8))                      # right lip
for y in (15, 130): s = s.union(box(PC_X - 3, PC_X, y, y + 30, 0, T + 8))           # left guides
for x in (PC_X, PC_X + PC_W - 25):
    s = s.union(box(x, x + 25, BACK - 3, BACK, 0, T + 8))                           # rear stops
    s = s.union(box(x, x + 25, -EAR_T, PC_Y0, 0, T + 2.5))                          # low front stops
# NEON PULSE Print sphinx face (the site artwork) in the floor: solid face on a slotted background; ears, eyes, nose cut through
K, CX, CY = 0.82, PC_X + PC_W / 2, 87.0
HEAD = [(32,8),(80,52),(120,52),(168,8),(176,92),(150,140),(100,168),(50,140),(24,92)]
HALF = [[(42,26),(70,54),(40,66)], [(50,86),(86,96),(82,108),(58,103)]]              # ear, eye
LINES = [((82,62),(89,90)), ((58,115),(85,121)), ((63,127),(87,133)), ((73,139),(91,146))]  # facet and cheek slits
WHISK = [[(62,126),(30,126),(0,104)], [(64,138),(0,138)]]
pt = lambda u, v: (CX + (u - 100) * K, CY + (88 - v) * K)
ext = lambda pts: cq.Workplane("XY").polyline([pt(*q) for q in pts]).close().extrude(T)
mir = lambda pts: [(200 - u, v) for u, v in pts]
def stroke(a, b, w):
    (x0, y0), (x1, y1) = pt(*a), pt(*b); L = math.hypot(x1-x0, y1-y0)
    return cq.Workplane("XY").center((x0+x1)/2, (y0+y1)/2).transformed(rotate=(0, 0, math.degrees(math.atan2(y1-y0, x1-x0)))).slot2D(L + w, w).extrude(T)
air = None
for i in range(-5, 6):                                                               # background slots
    q = cq.Workplane("XY").center(CX + i * 15.2, CY).slot2D(136, 9.5, 90).extrude(T)
    air = q if air is None else air.union(q)
air = air.cut(ext(HEAD))
for w in WHISK:
    for path in (w, mir(w)):
        for a, b in zip(path, path[1:]): air = air.cut(stroke(a, b, 4.5))
for q in air.solids().vals():
    if q.Volume() / T > 45: s = s.cut(cq.Workplane(obj=q))                            # skip slivers
for h in HALF:
    s = s.cut(ext(h)).cut(ext(mir(h)))
s = s.cut(ext([(93,124),(107,124),(100,133)]))
for a, b in LINES:
    s = s.cut(stroke(a, b, 3.2)).cut(stroke(*mir([a, b]), 3.2))
floor = s.intersect(box(PC_X, PC_X + PC_W, 0, 177, 0, T))
print("floor open under PC cm2", round((PC_W * 177 - floor.val().Volume() / T) / 100, 1), "(plain shelf: 90.8)")
for x in (33, 220):
    for y in (8, 168): s = s.cut(cq.Workplane("XY").center(x, y).circle(6.5).extrude(0.6))  # foot recesses
for h in (22.225, 38.10):                                                            # M6 slots
    s = s.cut(cq.Workplane("XZ", origin=(13.45, 0, h - FEET)).slot2D(6.6 + 5, 6.6, 90).extrude(EAR_T))
assert s.solids().size() == 1
pc = box(PC_X + .8, PC_X + .8 + 182, -1.5, 176.5, T, T + 36)
assert s.intersect(pc).solids().size() == 0, "PC does not fit"
b = s.val().BoundingBox(); print("mm", [round(v, 1) for v in (b.xlen, b.ylen, b.zlen)], "in", [round(v/25.4, 2) for v in (b.xlen, b.ylen, b.zlen)])
cq.exporters.export(s, sys.argv[1] + "/shelf_left_sphinx.stl", tolerance=0.03); cq.exporters.export(pc, sys.argv[2] + "/pc.stl")

cq.exporters.export(s, sys.argv[1] + "/shelf_left_sphinx.step")
