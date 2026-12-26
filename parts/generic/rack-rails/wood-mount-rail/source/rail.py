"""EIA-310 rack rail (L-shaped) that screws to the inside face of a wooden upright.

Same part fits left and right: turn it end for end. Printed standing on end, no supports.
usage: rail.py OUTDIR
"""
import sys, cadquery as cq
U = 44.45
HOLES = (6.35, 22.225, 38.10)      # hole centres within each U (EIA-310)
SIDE_T, SIDE_D = 6.0, 40.0         # flange against the wood: thickness, depth front to back
FRONT_T, FRONT_W = 8.0, 20.75      # flange the gear screws to: thickness, width from the wood
HOLE_X = 13.45                     # wood face to hole centre
END_GAP = 0.15                     # trimmed off each end so stacked pieces keep the pitch
FAST = {"m6": dict(clear=6.6, af=10.25, deep=5.4),       # M6 hex nut, 10 mm across flats
        "10-32": dict(clear=5.3, af=9.8, deep=3.6)}      # 10-32 hex nut, 3/8 in across flats
WOOD = dict(d=4.6, head=9.4)       # #8 flat-head wood screw

def rail(units, fast):
    f, L = FAST[fast], units * U
    r = (cq.Workplane("XY").box(SIDE_T, SIDE_D, L, centered=False)
         .union(cq.Workplane("XY").box(FRONT_W, FRONT_T, L, centered=False)))
    r = r.union(cq.Workplane("XY").polyline([(SIDE_T, FRONT_T), (SIDE_T + 4, FRONT_T), (SIDE_T, FRONT_T + 4)])
                .close().extrude(L))                      # corner reinforcement
    for u in range(units):
        for h in HOLES:
            z = u * U + h
            r = r.cut(cq.Workplane("XZ", origin=(HOLE_X, 0, z)).circle(f["clear"] / 2).extrude(-FRONT_T))
            pocket = (cq.Workplane("XZ", origin=(HOLE_X, FRONT_T - f["deep"], z))
                      .polygon(6, f["af"] / 0.8660254).extrude(-(f["deep"] + 5)))
            r = r.cut(pocket)
        for y, dz in ((20.0, U * 0.25), (32.0, U * 0.75)) if u < units / 2 else ((32.0, U * 0.25), (20.0, U * 0.75)):
            z = u * U + dz
            r = r.cut(cq.Workplane("YZ", origin=(0, y, z)).circle(WOOD["d"] / 2).extrude(SIDE_T))
            dep = (WOOD["head"] - WOOD["d"]) / 2
            r = r.cut(cq.Workplane("YZ", origin=(SIDE_T - dep, y, z)).circle(WOOD["d"] / 2)
                      .workplane(offset=dep).circle(WOOD["head"] / 2).loft())
        if u:
            r = r.cut(cq.Workplane("XY").box(FRONT_W, 0.5, 0.8, centered=False).translate((0, 0, u * U - 0.4)))
    keep = cq.Workplane("XY").box(100, 100, L - 2 * END_GAP, centered=False).translate((-1, -1, END_GAP))
    return r.intersect(keep).translate((0, 0, -END_GAP))

if __name__ == "__main__":
    for fast in FAST:
        for units in (1, 2, 4, 5):
            p = rail(units, fast)
            assert p.solids().size() == 1
            b = p.val().BoundingBox()
            print(fast, f"{units}U", [round(x, 2) for x in (b.xlen, b.ylen, b.zlen)], round(p.val().Volume() / 1000, 1), "cm3")
            cq.exporters.export(p, f"{sys.argv[1]}/rail_{units}u_{fast}.stl", tolerance=0.02, angularTolerance=0.1)
