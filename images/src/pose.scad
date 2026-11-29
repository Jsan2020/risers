// In-use poses, shared by the image scenes. Flat (print) coords: y = plate depth (y=0 lip end), z = up from the bed.
// In use the bed face is up and the free-edge bottom corner F is on the table. At the back:
//  - linked: the lip edge LP rests on the bed face of the riser behind, on its slot line S, the tabs dropping through its slots;
//  - alone (or the last riser of a chain): it stands on its two tab tips TT (the tabs reach 3 mm past the lip edge).
// World: y toward the back, z up, table at z = 0.
stl = "../../bedrock-v1/bedrock_v1_flat_riser.stl";
F  = [67.4, 2.24];        // free edge, bottom corner in use (plate_d, plate_t)
LP = [1, 20.24];          // lip edge (wall / 2, lip_h)
TT = [1, 23.24];          // tab tip (wall / 2, lip_h + tab_h)
S  = [62.4, 0];           // slot centre line on the bed face (panel_h - slot_from_edge)

function m(p) = [-p[0], -p[1]];                                    // the 180 deg turn about x, in (y, z)
function rot(p, t) = [p[0] * cos(t) - p[1] * sin(t), p[0] * sin(t) + p[1] * cos(t)];
function vec(q) = m(q) - m(F);                                     // free edge -> back contact, turned
u  = vec(LP);
L  = norm(u);
a0 = atan2(u[1], u[0]);

// pose = [tilt, [Y, Z]]: translate([0, Y, Z]) rotate([tilt, 0, 0]) rotate([180, 0, 0]) part
function pose_on_table() = let (w = vec(TT), t = -atan2(w[1], w[0])) [t, -rot(m(F), t)];   // free edge and tab tips on the table
function pose_in_front_of(p) =                                       // free edge on the table, lip tip on p's slot line
    let (T = rot(m(S), p[0]) + p[1], t = asin(T[1] / L) - a0, Fw = T - rot(u, t)) [t, Fw - rot(m(F), t)];
function chain(i, n) = i == n - 1 ? pose_on_table() : pose_in_front_of(chain(i + 1, n));   // i = 0 is the front riser

module riser_at(p) translate([0, p[1][0], p[1][1]]) rotate([p[0], 0, 0]) rotate([180, 0, 0]) color([0.88, 0.88, 0.88]) import(stl);
