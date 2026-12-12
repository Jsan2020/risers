// Christmas set, Bow v1: Bedrock v1 body with a heart-loop bow lattice.
// y=0 is the lip end of the plate.

half_length = false;                      // true = half-length prototype (87.5 mm)
width       = half_length ? 87.5 : 175;

// v6 plate: back_height 70.5 - panel_top_trim 1.0 - boss_h 4.1
panel_h  = 65.4;
edge_extra = 2;                           // extra solid border past the v6 plate edge (free-edge side only); hex grid and slot positions unchanged
plate_d  = panel_h + edge_extra;
wall     = 2;                             // lip thickness (v6 `wall`)
back_extra = 0.24;                        // v6: 2 * 0.12 extra layers on the back
plate_t  = wall + back_extra;
bottom_lip_depth = 20;                    // v6 lip depth, measured from the back face's y datum
lip_h    = bottom_lip_depth + back_extra; // lip height from the bed: sticks out 18 mm past the front face, same as v6
fillet_in = 1.5;                          // where the lip meets the plate

// bow lattice
border_x   = 4;
border_top = 6;
band_h     = 5;
cols       = 7;
rows       = 3;
frame_bite = 0.8;                         // how far the outer bows run into the frame
bow_bite_x = 1.2;                         // overlap between neighbouring bows
tall       = 1.06;                        // slight stretch so the tails reach the row below
join_r     = 0.3;                         // rounds and thickens the joints
knot_line  = 0.5;
knot_depth = 0.68;                        // ring groove depth into the front face (bed side): 0.2 first layer + 4 x 0.12
white_h    = 0.44;                        // white knot centres: first 3 layers (0.2 + 2 x 0.12), so colour swaps stop after layer 3

// tabs on the lip top, slots in the plate
tab_len     = 22;
tab_h       = 3;                          // tabs stick up past lip_h
tab_clear   = 0.2;                        // slot clearance per side
slot_from_edge = 3;                       // free edge to slot centre line (hex area ends border_top = 6 from the edge)
ramp_depth = 1.0;                         // funnel depth into the plate from the back face, leaves plate_t - ramp_depth straight
ramp_run_y = 1.4;                         // flare on the hex side of each slot only, none on the free-edge side (stops short of the hex area at 1.8 mm)
ramp_run_x = 3.0;                         // flare past each end, gentler lead-in

// shingle step used by the storage case: how far each piece sits along y from the one below when stacked tight
// (the lip wall and its fillet need 3.5 mm, plus 0.1)
stack_step = 3.6;
assert(stack_step >= wall + fillet_in, "stack_step too small to clear the lip wall and fillet");

tab_xs = [width / 4, 3 * width / 4];     // two tabs, at the quarter points (full width: 43.75 and 131.25)
left_end  = tab_xs[0] - (tab_len / 2 + tab_clear);   // free stretches either side of the slots, where the text goes
right_beg = tab_xs[1] + (tab_len / 2 + tab_clear);

// engraved logo and version on the front face, in the solid strip along the free edge, either side of the slots
engrave      = true;
brand_text   = "BlueBytes";
version_text = "Bow v1";
tag_size     = 3.5;
tag_depth    = 0.7;
tag_font     = "Liberation Sans:style=Bold";

$fn = 32;

bow_aspect = 0.7443;
bow_pts = [[-0.4267, 0.3223], [-0.4431, 0.3005], [-0.4525, 0.281], [-0.4579, 0.2599], [-0.4595, 0.228], [-0.4556, 0.2007], [-0.4454, 0.1672], [-0.4228, 0.1235], [-0.4548, 0.0931], [-0.4758, 0.0659], [-0.4914, 0.0355], [-0.4992, 0.0066], [-0.5, -0.0246], [-0.4969, -0.0417], [-0.4899, -0.062], [-0.479, -0.0822], [-0.4634, -0.1033], [-0.447, -0.1196], [-0.4314, -0.1313], [-0.401, -0.1469], [-0.3784, -0.1532], [-0.3566, -0.1563], [-0.3309, -0.1563], [-0.3129, -0.1539], [-0.281, -0.1469], [-0.2592, -0.1399], [-0.2194, -0.1235], [-0.1539, -0.0877], [-0.2942, -0.3192], [-0.2935, -0.3277], [-0.2872, -0.3355], [-0.2825, -0.3379], [-0.2763, -0.3387], [-0.1672, -0.2677], [-0.1274, -0.3667], [-0.1228, -0.3706], [-0.1165, -0.3714], [-0.1064, -0.3698], [-0.0994, -0.3644], [-0.0113, -0.0401], [-0.009, -0.037], [0.0082, -0.037], [0.0986, -0.3659], [0.1041, -0.3698], [0.1189, -0.3714], [0.1251, -0.3675], [0.1656, -0.267], [0.2724, -0.3379], [0.2794, -0.3387], [0.2841, -0.3363], [0.2919, -0.327], [0.2927, -0.3207], [0.2903, -0.3145], [0.1524, -0.0885], [0.1539, -0.0877], [0.1843, -0.1064], [0.221, -0.1251], [0.2553, -0.1391], [0.3059, -0.1532], [0.3301, -0.1563], [0.3558, -0.1563], [0.3971, -0.1477], [0.4213, -0.1368], [0.4369, -0.1267], [0.4517, -0.1142], [0.4696, -0.0939], [0.4891, -0.0604], [0.4961, -0.0386], [0.4992, -0.0175], [0.4977, 0.0082], [0.4914, 0.0316], [0.4813, 0.0542], [0.4641, 0.0807], [0.4501, 0.097], [0.4213, 0.1235], [0.4415, 0.161], [0.4548, 0.203], [0.4579, 0.2241], [0.4579, 0.2514], [0.454, 0.2716], [0.4423, 0.2997], [0.4236, 0.3246], [0.4018, 0.3441], [0.3698, 0.362], [0.3371, 0.3714], [0.3005, 0.3722], [0.2888, 0.3706], [0.2654, 0.3644], [0.2459, 0.3566], [0.2069, 0.334], [0.1656, 0.3005], [0.1243, 0.2568], [0.0853, 0.2062], [0.0456, 0.1415], [0.0246, 0.15], [0.0051, 0.1532], [-0.0269, 0.15], [-0.0472, 0.1415], [-0.0674, 0.1765], [-0.0924, 0.214], [-0.1173, 0.2467], [-0.1446, 0.2779], [-0.175, 0.3075], [-0.2085, 0.334], [-0.2334, 0.3496], [-0.2623, 0.3628], [-0.2794, 0.3683], [-0.3028, 0.3722], [-0.3293, 0.3722], [-0.3465, 0.3698], [-0.3628, 0.3652], [-0.387, 0.3542], [-0.408, 0.3402], [0.2786, 0.2506], [0.3005, 0.2506], [0.3231, 0.2443], [0.3379, 0.235], [0.3472, 0.2249], [0.3527, 0.2147], [0.3566, 0.1968], [0.3535, 0.1703], [0.3449, 0.1477], [0.3301, 0.1228], [0.3192, 0.1095], [0.3184, 0.1041], [0.3449, 0.0846], [0.3652, 0.0643], [0.3792, 0.0417], [0.3839, 0.023], [0.3831, 0.0097], [0.3792, -0.0027], [0.3722, -0.0144], [0.3613, -0.0261], [0.3371, -0.0409], [0.3129, -0.0472], [0.2888, -0.0472], [0.2693, -0.0433], [0.242, -0.0339], [0.2124, -0.0199], [0.175, 0.0012], [0.1329, 0.0292], [0.097, 0.0573], [0.0963, 0.0635], [0.0978, 0.0737], [0.1321, 0.1267], [0.1563, 0.1586], [0.1898, 0.1968], [0.2124, 0.2178], [0.2342, 0.2342], [0.2537, 0.2443], [-0.2818, 0.2506], [-0.2576, 0.2451], [-0.2381, 0.2358], [-0.2108, 0.2155], [-0.1882, 0.1937], [-0.1539, 0.1539], [-0.1251, 0.1142], [-0.0978, 0.0713], [-0.0986, 0.0573], [-0.1126, 0.0456], [-0.1687, 0.0058], [-0.2327, -0.0292], [-0.2771, -0.0448], [-0.2903, -0.0472], [-0.3145, -0.0472], [-0.3387, -0.0409], [-0.3535, -0.0331], [-0.3644, -0.0246], [-0.3753, -0.0121], [-0.3815, -0.0012], [-0.3854, 0.0136], [-0.3854, 0.0238], [-0.3807, 0.0417], [-0.3659, 0.0651], [-0.3465, 0.0846], [-0.32, 0.1041], [-0.32, 0.108], [-0.3277, 0.1173], [-0.3449, 0.1454], [-0.355, 0.1711], [-0.3581, 0.196], [-0.3542, 0.2147], [-0.3402, 0.2342], [-0.3231, 0.2451], [-0.3059, 0.2498]];
bow_paths = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112], [113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149], [150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184]];
knot_c = [-0.0004, 0.0573];
knot_r = 0.0959;

win_w = width - 2 * border_x;
win_h = panel_h - band_h - border_top;
bow_w = (win_w + 2 * frame_bite + (cols - 1) * bow_bite_x) / cols;
pitch_x = bow_w - bow_bite_x;
bow_h = bow_w * bow_aspect * tall;
pitch_y = (win_h + 2 * frame_bite - bow_h) / (rows - 1);

module at_bows() {
    for (i = [0 : cols - 1], j = [0 : rows - 1])
        translate([border_x - frame_bite + bow_w / 2 + i * pitch_x,
                   band_h - frame_bite + bow_h / 2 + j * pitch_y])
            mirror([0, 1]) scale([1, tall]) children();
}

module bow_cut2d() {
    difference() {
        translate([border_x, band_h]) square([win_w, win_h]);
        offset(r = -join_r) offset(r = join_r) {
            at_bows() scale(bow_w) polygon(bow_pts, bow_paths);
            difference() {
                translate([border_x - 2, band_h - 2]) square([win_w + 4, win_h + 4]);
                translate([border_x, band_h]) square([win_w, win_h]);
            }
        }
    }
}

// knot rings and the white centres are on the front face, the one printed against the bed (z = 0)
module knot_grooves() {
    translate([0, 0, -0.5]) linear_extrude(knot_depth + 0.5)
        at_bows() translate(knot_c * bow_w) difference() {
            circle(r = knot_r * bow_w + knot_line / 2);
            circle(r = knot_r * bow_w - knot_line / 2);
        }
}

// white inlay: the disc inside each ring, first white_h of the print
module knot_centres2d() { at_bows() translate(knot_c * bow_w) circle(r = knot_r * bow_w - knot_line / 2, $fn = 64); }
module white_knots() { linear_extrude(white_h) knot_centres2d(); }

// (y, z) profile of plate + lip + fillet, extruded along x
module body() {
    r = wall / 2;
    rotate([90, 0, 90]) linear_extrude(width) union() {
        square([plate_d, plate_t]);
        square([wall, lip_h - r]);
        translate([r, lip_h - r]) circle(r = r, $fn = 32);       // rounded lip top, as in v6
        difference() {
            translate([wall - 0.01, plate_t - 0.01]) square([fillet_in + 0.01, fillet_in + 0.01]);
            translate([wall + fillet_in, plate_t + fillet_in]) circle(r = fillet_in);
        }
    }
}

module tabs() {
    r = wall / 2;
    z0 = lip_h - r;                       // starts inside the rounded lip top
    for (x = tab_xs)
        translate([x - tab_len / 2, 0, 0]) rotate([90, 0, 90]) linear_extrude(tab_len) union() {
            translate([0, z0]) square([wall, tab_h]);                         // up to where the round starts
            translate([r, lip_h + tab_h - r]) circle(r = r, $fn = 32);        // rounded tab top, same radius as the lip
        }
}

module slots() {
    sw = wall + 2 * tab_clear;
    sl = tab_len + 2 * tab_clear;
    y0 = panel_h - slot_from_edge - sw / 2;
    for (x = tab_xs) {
        translate([x - sl / 2, y0, -1]) cube([sl, sw, plate_t + 2]);
        // lead-in funnel on the back face (z=0, the bed side), the face the tab enters from
        hull() {
            translate([x - sl / 2, y0, ramp_depth - 0.01]) cube([sl, sw, 0.01]);
            translate([x - sl / 2 - ramp_run_x, y0 - ramp_run_y, -0.01]) cube([sl + 2 * ramp_run_x, sw + ramp_run_y, 0.01]);
        }
    }
}

// text is centred on its cap height in the solid strip between the hex area and the free edge
// (cap height of Liberation Sans Bold = 0.954 x size; the text is turned 180 deg, so its up is -y)
cap_h     = 0.954 * tag_size;
strip_mid = ((panel_h - border_top) + plate_d) / 2;
module tag_text(txt, x_pos) {
    translate([x_pos, strip_mid + cap_h / 2, plate_t - tag_depth]) rotate([0, 0, 180])
        linear_extrude(height = tag_depth + 0.5)
            text(txt, size = tag_size, font = tag_font, halign = "center", valign = "baseline");
}

module riser() {
    difference() {
        union() { body(); tabs(); }
        translate([0, 0, -1]) linear_extrude(plate_t + 2) bow_cut2d();
        knot_grooves();
        if (white_knots) translate([0, 0, -0.5]) linear_extrude(white_h + 0.5) knot_centres2d();   // room for the white inlay
        slots();
        if (engrave) {
            tag_text(brand_text, (border_x + left_end) / 2);
            tag_text(version_text, (right_beg + width - border_x) / 2);
        }
    }
}

// two boxes over the engraved text areas, in the riser's own coordinates, to load into the slicer as modifiers
// (ironing is a slicer setting; this just marks where). "riser" | "white_knots" | "iron_modifiers"
// two-colour print: load the riser and white_knots STLs as one object with two parts, white on the knots
output = "riser";
white_knots = true;                       // false = single colour, knot centres solid
module iron_boxes() {
    for (x0 = [border_x + 1, right_beg + 1])
        translate([x0, panel_h - border_top, 0])
            cube([left_end - border_x - 2, plate_d - (panel_h - border_top), plate_t + 0.7]);
}

render_riser = true;
if (render_riser) { if (output == "iron_modifiers") iron_boxes(); else if (output == "white_knots") white_knots(); else riser(); }
