"""Slide-in caddy for one 2.5-inch, 7 mm SSD, for the six-bay stackable SSD shelf. Rocket in the floor webbing and in the front.
x = across, y = back from the shelf front, z = up from the ledge. Prints flat as drawn, no supports.
Drive holes from SFF-8201: M3, 61.72 mm apart, 14.0 and 90.6 mm from the connector end."""
import sys, pathlib, cadquery as cq
here = pathlib.Path(__file__).resolve().parent; out = sys.argv[1]
W, T = 70.2, 2.4                     # width (bay is 70.8), floor thickness
Y0, Y1 = 2.9, 104.1                  # floor sits between the shelf's end stops
FT, FH = 2.6, 12.9                   # front plate thickness and height
C, DRV = W/2, 103.45                 # centre line; connector end of the drive
box = lambda x0, x1, y0, y1, z0, z1: cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
vol = lambda a: sum(q.Volume() for q in a.solids().vals())
flat = lambda q: cq.Workplane("XY").polyline(q).close().extrude(T)
sym = lambda h: [(C - a, y) for a, y in h] + [(C + a, y) for a, y in reversed(h)]
# floor frame, open in the middle, notched at the back for the SATA plugs
s = box(0, W, Y0, Y1, 0, T).edges("|Z").fillet(1.5)
s = s.cut(box(9, W - 9, 10, 85, -1, T + 1)).cut(box(8, W - 8, 94, 120, -1, T + 1))
# rocket: nose to the front, flame on the back rail
r = flat(sym([(1.6, 9), (4.5, 16), (8, 25), (10, 35), (10, 58), (7, 68)]))
for m in (1, -1):
    X = lambda a: C + m * a
    r = r.union(flat([(X(9), 46), (X(19), 60), (X(19), 74), (X(6.5), 66)]))                     # fin
    r = r.union(flat([(X(18), 62), (X(27), 58), (X(27), 63), (X(18), 67)]))                     # fin to rail
    r = r.union(flat([(X(8), 27), (X(27), 17), (X(27), 21.5), (X(8.5), 31.5)]))                 # shoulder to rail
    r = r.union(flat([(X(1), 67), (X(6), 67), (X(8), 76), (X(5.5), 86), (X(3.5), 78), (X(1), 86)]))    # flame
r = r.cut(cq.Workplane("XY").center(C, 34).circle(5).extrude(T))                                # porthole
r = r.cut(box(C - 10.5, C - 2, 50, 51.8, -1, 9)).cut(box(C + 2, C + 10.5, 50, 51.8, -1, 9))     # panel line
s = s.union(r)
# front plate, joined to the floor between the ledges, with a finger tab
s = s.union(box(3.2, W - 3.2, -1, Y0 + 1, 0, T)).union(box(0, W, -.4 - FT, -.4, 0, FH).edges("|Y").fillet(1.2))
s = s.union(cq.Workplane("XY").center(C, -3).slot2D(30, 16).extrude(T).cut(box(0, W, -1, 20, -1, 9)))
Z = 7.6
cut = lambda q: cq.Workplane("XZ", origin=(0, 1, 0)).polyline([(x, Z + z) for x, z in q]).close().extrude(6)
nose = [(64, 0), (59, 2.1), (54.5, 3), (54.5, -3), (59, -2.1)]
body = [(53, 3.2), (40, 3.2), (40, -3.2), (53, -3.2)]
fins = [(38.5, 3), (36, 4.1), (30, 4.1), (33.5, 1.5), (33.5, -1.5), (30, -4.1), (36, -4.1), (38.5, -3)]
for q in (nose, body, fins): s = s.cut(cut(q))
for x0, z in ((9, 3), (6, 0), (9, -3)):                                                        # exhaust trail = air slots
    s = s.cut(cq.Workplane("XZ", origin=((x0 + 28.5)/2, 1, Z + z)).slot2D(28.5 - x0, 1.6).extrude(6))
for x in (C - 30.86, C + 30.86):                                                               # M3 flat-head screws from below
    for y in (DRV - 14.0, DRV - 90.6):
        s = s.cut(cq.Workplane("XY").center(x, y).circle(1.7).extrude(T))
        s = s.cut(cq.Workplane("XY").center(x, y).circle(3.1).workplane(offset=1.5).circle(1.7).loft())
assert s.solids().size() == 1 and s.val().isValid(), s.solids().size()
cq.exporters.export(s, out + "/ssd_caddy.stl", tolerance=.02); cq.exporters.export(s, out + "/ssd_caddy.step")
b = s.val().BoundingBox(); print("mm", round(b.xlen, 1), round(b.ylen, 1), round(b.zlen, 1), "cm3", round(vol(s)/1000, 1))
shelf = here / "../../stackable-ssd-nas/source"
if shelf.exists():
    base, lid = (cq.importers.importStep(str(shelf / f"ssd_nas_{n}.step")) for n in ("base", "lid"))
    drive = box(C - 34.925, C + 34.925, 3, DRV, T, T + 7)
    unit = s.union(drive); L = [3.2 + 14.2*i for i in range(3)]
    print("drive in caddy", round(vol(s.intersect(drive)), 3))
    for i, z in enumerate(L):
        for nm, d in (("seated", (0, 0)), ("lifted 1", (0, 1.0)), ("half out", (-50, 1.0))):
            u = unit.translate((12.3, d[0], z + d[1]))
            print("level", i, nm, "overlap with shelf", round(vol(u.intersect(base)), 3), end="; ")
        print()
    print("caddy to caddy, lower one lifted", round(vol(unit.translate((0, 0, 1)).intersect(unit.translate((0, 0, 14.2)))), 3))
    held = s.translate((12.3, -1, 3.2)); print("pulled 1 mm without lifting:", round(vol(held.intersect(base)), 1), "(>0: stops hold)")
    print("lid bounds z", lid.val().BoundingBox().zmin, lid.val().BoundingBox().zmax)
