"""Six-bay 2.5-inch SSD shelf that stacks with the OptiPlex Micro shelves. Two parts: base and lid.
x = across, y = back from the front, z = up. Posts, pegs and sockets match ../../stackable-shelf-sphinx.
Drive size from SFF-8201: 69.85 (+0.25) x 100.45 mm max, 7 or 9.5 mm thick."""
import sys, math, cadquery as cq
T, PITCH, PX, PY = 3.2, 50.0, 12.0, 30.0
PEG_X, PEG_Y, PEG_H, GAP, SOCKET_H = 6.4, 22.0, 7.0, 0.3, 8.0
W, D = 207.6, 185.0
BAY_W, DRV_L, Y0 = 70.8, 101.0, 3.0            # clear bay width; drive length plus play; front of the drive
STEP, LEDGE, BUMP = 14.2, 2.6, 0.9             # drive-to-drive height, ledge width, end-stop height
TOP, LID_T, WT = 46.6, 3.2, 3.0                # wall height, lid thickness, wall thickness
DIV = PX + BAY_W                               # inner divider starts here (mirrored on the right)
Y1 = Y0 + DRV_L                                # back of the drives
box = lambda x0, x1, y0, y1, z0, z1: cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
mirx = lambda s: s.mirror("YZ").translate((W, 0, 0))
vol = lambda a: sum(q.Volume() for q in a.solids().vals())
posts = [(x, y) for x in (PX/2, W - PX/2) for y in (PY/2, D - PY/2)]
levels = [T + i * STEP for i in range(3)]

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

def base():
    s = box(0, W, 0, D, 0, T).edges("|Z").fillet(4)
    for x, y in posts: s = s.union(box(x-PX/2, x+PX/2, y-PY/2, y+PY/2, 0, PITCH).edges("|Z").fillet(2))
    side = box(PX - WT, PX, PY - 2, D - PY + 2, 0, TOP).union(box(DIV, DIV + WT, 0, Y1 + 3, 0, TOP))
    for z in levels:                                                       # ledges with 45-degree undersides: no supports
        for x, d in ((PX, 1), (DIV, -1)):
            if z > T:
                side = side.union(cq.Workplane("XZ", origin=(0, Y0 - 3, 0)).polyline(
                    [(x - d, z), (x + d*LEDGE, z), (x + d*LEDGE, z - .8), (x, z - .8 - LEDGE), (x - d, z - .8 - LEDGE)]).close().extrude(-(DRV_L + 6)))
            for y in (.5, Y1 + .3):                                        # end stops
                a, b = sorted((x - d, x + d*LEDGE)); side = side.union(box(a, b, y, y + 2.2, z - .5, z + BUMP))
    s = s.union(side).union(mirx(side))
    s = s.union(box(DIV + 1, W - DIV - 1, 0, WT, 0, TOP))                  # front panel between the bays
    s = s.union(box(PX - 1, W - PX + 1, D - WT, D, 0, TOP))                # rear wall
    boss = [(DIV + WT + 3.2, Y1 - 6), (W - DIV - WT - 3.2, Y1 - 6), (38, D - WT - 3), (W - 38, D - WT - 3)]
    for x, y in boss: s = s.union(cq.Workplane("XY").center(x, y).circle(4).extrude(TOP))
    s = s.intersect(box(0, W, 0, D, 0, 99))
    for x, y in boss: s = s.cut(cq.Workplane("XY", origin=(0, 0, TOP - 12)).center(x, y).circle(1.4).extrude(20))
    for c in sphinx("XZ", .205, None, 20, slits=False): s = s.cut(c.translate((W/2, 0, 25)))   # front face: eyes, ears, nose
    # 40 mm fan at the back (32 mm hole spacing) and two open cable gates that the lid closes
    s = s.cut(cq.Workplane("XZ", origin=(W/2, D + 1, 25)).circle(18.5).extrude(WT + 2))
    s = s.cut(cq.Workplane("XZ", origin=(W/2, D + 1, 25)).rect(32, 32, forConstruction=True).vertices().circle(1.7).extrude(WT + 2))
    for x in (62, W - 62): s = s.cut(box(x - 14, x + 14, D - WT - 1, D + 1, 22, 60))
    for x0 in (PX + 9, W - PX - BAY_W + 9):                                # floor vents under the lowest drives and the back
        for i in range(5):
            s = s.cut(cq.Workplane("XY").center(x0 + 2 + i * 12.2, 55).slot2D(72, 6, 90).extrude(T))
    for i in range(12): s = s.cut(cq.Workplane("XY").center(W/2 + (i - 5.5) * 12.2, 143).slot2D(44, 6, 90).extrude(T))
    for sx in (0, 1):                                                      # side vents behind the drives
        for i in range(4):
            v = cq.Workplane("YZ", origin=(PX - WT - 1, 114 + i * 11, 25)).slot2D(30, 5.5, 90).extrude(WT + 2); s = s.cut(mirx(v) if sx else v)
    for x in (PX + 14, W - PX - 14):
        for y in (12, D - 12): s = s.cut(cq.Workplane("XY").center(x, y).circle(6.5).extrude(0.6))   # foot recesses
    for x, y in posts:
        s = s.union(box(x-PEG_X/2, x+PEG_X/2, y-PEG_Y/2, y+PEG_Y/2, PITCH - 1, PITCH + PEG_H).edges(">Z").chamfer(1.2))
        sx, sy = PEG_X + 2*GAP, PEG_Y + 2*GAP
        s = s.cut(box(x-sx/2, x+sx/2, y-sy/2, y+sy/2, 0, SOCKET_H))
        s = s.cut(cq.Workplane("XY").center(x, y).rect(sx + 1.6, sy + 1.6).workplane(offset=0.8).rect(sx, sy).loft())
    return s, boss

def lid(boss):                                                             # drops between the posts, flush under the next shelf
    g = .4
    l = box(PX + g, W - PX - g, 0, D, TOP, TOP + LID_T).union(box(PX - WT, W - PX + WT, PY + g, D - PY - g, TOP, TOP + LID_T))
    for x, y in boss:
        l = l.cut(cq.Workplane("XY", origin=(x, y, TOP - 1)).circle(1.7).extrude(9))
        l = l.cut(cq.Workplane("XY", origin=(x, y, TOP + LID_T)).circle(3.3).workplane(offset=-1.7).circle(1.6).loft())
    keep = None
    for x, y in boss:
        q = cq.Workplane("XY", origin=(x, y, 0)).circle(6.5).extrude(90); keep = q if keep is None else keep.union(q)
    for x in (DIV + WT/2, W - DIV - WT/2): keep = keep.union(box(x - 2.2, x + 2.2, 0, Y1 + 3, 0, 90))   # rests on the dividers
    for c in sphinx("XY", .82, (11, 15.2, 9.0, 146), 5): l = l.cut(c.translate((W/2, D/2, TOP + LID_T/2)).cut(keep))
    return l

if __name__ == "__main__":
    out = sys.argv[1]
    b, boss = base(); l = lid(boss)
    for n, p in (("base", b), ("lid", l)): assert p.solids().size() == 1 and p.val().isValid(), n
    drv = [box(x + (BAY_W - 70.1)/2, x + (BAY_W + 70.1)/2, Y0 + .1, Y0 + 100.55, z, z + 9.5) for x in (PX, W - DIV) for z in levels]
    fan = box(W/2 - 20, W/2 + 20, D - WT - 20, D - WT, 5, 45)
    for i, d in enumerate(drv):
        for m, q in (("base", b), ("lid", l)): assert vol(d.intersect(q)) < 1e-3, f"drive {i} hits {m} {vol(d.intersect(q))}"
        up = d.translate((0, -60, BUMP + .02)); assert vol(up.intersect(b)) < 1e-3, f"drive {i} cannot slide out"
    assert vol(fan.intersect(b)) < 1e-3 and vol(fan.intersect(l)) < 1e-3, "fan"
    nxt = b.translate((0, 0, PITCH))
    pc = cq.importers.importStep(sys.argv[2]).translate((0, 0, PITCH)) if len(sys.argv) > 2 else nxt
    for m, q in (("base-lid", b.intersect(l)), ("next", nxt.intersect(b)), ("next-lid", nxt.intersect(l)), ("pc shelf", pc.intersect(b)), ("pc shelf-lid", pc.intersect(l))):
        assert vol(q) < 1e-3, m
    print("6 drives (9.5 mm) fit, lift %.1f mm to slide out; fan, lid, stacking: no overlap" % BUMP)
    lf = l.rotate((0, 0, 0), (0, 1, 0), 180).translate((W, 0, TOP + LID_T))                  # top face down on the plate
    for n, p in (("ssd_nas_base", b), ("ssd_nas_lid", lf)):
        bb = p.val().BoundingBox(); print(n, [round(v, 1) for v in (bb.xlen, bb.ylen, bb.zlen)], "cm3", round(vol(p)/1000, 1))
        cq.exporters.export(p, f"{out}/{n}.stl", tolerance=.03); cq.exporters.export(p, f"{out}/{n}.step")
    if len(sys.argv) > 3:
        cq.exporters.export(l, sys.argv[3] + "/lid_up.stl", tolerance=.03)
        cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound([d.val() for d in drv[:-1]])), sys.argv[3] + "/drives.stl")
        cq.exporters.export(fan, sys.argv[3] + "/fan.stl")
    t = b.intersect(box(PX - WT, DIV + WT, 0, 12, 0, TOP))                                   # one bay, 12 mm deep: checks drive width and height
    t = cq.Workplane(obj=max(t.solids().vals(), key=lambda q: q.Volume()))
    cq.exporters.export(t, f"{out}/ssd_slot_test.stl", tolerance=.03); print("slot test cm3", round(vol(t)/1000, 1))
