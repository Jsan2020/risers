// One riser as it sits in use: front (the face printed against the bed) up, free edge on the table toward the viewer,
// lip edge on the table at the back. dims = true adds dimension lines (width, footprint depth, height).
dims = false;
stl  = "../../bedrock-v1/bedrock_v1_flat_riser.stl";
tilt = atan(20.24 / 66.4);                 // lip height over plate depth: free edge and lip edge both on the table (~17 deg)
W = 175; YF = -64.47; YB = 6.52; ZT = -21.79; ZTOP = 0;   // footprint and table level in this pose (measured from the STL)
off = 14; gap = 3; ts = 6.5; lw = 0.45;

rotate([tilt, 0, 0]) rotate([180, 0, 0]) color([0.88, 0.88, 0.88]) import(stl);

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
