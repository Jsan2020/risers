// One riser as it sits in use on its own (see pose.scad): front (the face printed against the bed) up, free edge on the
// table toward the viewer, standing on its two tab tips at the back. dims = true adds dimension lines.
include <pose.scad>
dims = false;
W = 175; YF = -0.68; YB = 70.34; ZT = 0; ZTOP = 22.46;   // footprint and height in this pose (measured from the STL)
off = 14; gap = 3; ts = 6.5; lw = 0.45;

riser_at(pose_on_table());

module seg(a, b) hull() { translate(a) sphere(lw, $fn = 10); translate(b) sphere(lw, $fn = 10); }
module arrow(tip, dir) hull() { translate(tip) sphere(0.15, $fn = 8); translate(tip - 5 * dir) sphere(1.5, $fn = 12); }
module dimline(a, b) { d = (b - a) / norm(b - a); seg(a + 4 * d, b - 4 * d); arrow(a, -d); arrow(b, d); }
module label(t, ha = "center") linear_extrude(0.4) text(t, size = ts, font = "Liberation Sans:style=Bold", halign = ha, valign = "center");

if (dims) color([0.05, 0.05, 0.05]) {
  yw = YF - off;                                         // width, along the front edge on the table
  seg([0, YF - gap, ZT], [0, yw - 3, ZT]); seg([W, YF - gap, ZT], [W, yw - 3, ZT]);
  dimline([0, yw, ZT], [W, yw, ZT]);
  translate([W / 2, yw - 13, ZT]) label("175 mm (6.9 in)");
  xd = -off;                                             // depth, along the left end on the table
  seg([-gap, YF, ZT], [xd - 3, YF, ZT]); seg([-gap, YB, ZT], [xd - 3, YB, ZT]);
  dimline([xd, YF, ZT], [xd, YB, ZT]);
  translate([xd - 11, (YF + YB) / 2, ZT]) rotate([0, 0, -90]) label("71 mm (2.8 in)");
  seg([-gap, YB, ZTOP], [xd - 3, YB, ZTOP]);             // height, vertical at the back left corner
  dimline([xd, YB, ZT], [xd, YB, ZTOP]);
  translate([xd - 6, YB, (ZT + ZTOP) / 2]) rotate([90, 0, 0]) label("22 mm (0.9 in)", "right");
}
