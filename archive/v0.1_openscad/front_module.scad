// =====================================================================
//  1:7 speedrun – FRONT MODULE (one piece) – concept sketch v0.1
//  One-piece front chassis section with
//    - integrated front diff housing (top-loaded bearing cradles)
//    - input-shaft tower (top-loaded bearing cradles)
//    - 4 pivot pillars for upper + lower wishbones (pivot-ball suspension)
//    - integrated steering-post bosses
//    - splitter nose
//    - rear lap joint to the center module
//  Everything rotating is dropped in from the top and locked by the carbon
//  top deck (+ caps). Upper hinge pins sit in open-top U-slots and are
//  clamped directly by the deck.
//
//  ALL DONOR DIMENSIONS ARE PLACEHOLDERS – measure the ARRMA Limitless V2
//  parts (diff, bearings, input shaft, hinge pins) before going further.
//
//  Axes: X = left/right, Y = forward (+Y = front), Z = up,
//        z = 0 is the underside of the floor, origin = diff axis in X/Y.
// =====================================================================

/* [View] */
part        = "assembly"; // [assembly, exploded, module, caps, deck]
show_ghosts = true;       // donor parts, arms, pins (visual only)
explode     = 30;         // mm, used by part = "exploded"

/* [Donor parts – MEASURE (placeholders)] */
diff_axis_z     = 35;   // diff axis height above floor underside
diff_inner_span = 60;   // gap between bearing walls (diff + shims)
diff_brg_od     = 24;   // diff side bearing OD
diff_brg_w      = 5;    // diff side bearing width
diff_shoulder_d = 18;   // bearing shoulder / outdrive clearance
diff_case_d     = 31;   // diff case diameter (ghost)
ring_od         = 56;   // ring gear OD (ghost + deck window)
ring_w          = 9;    // ring gear width
ring_x          = 10;   // ring gear centre plane (x)
in_brg_od       = 16;   // input shaft bearing OD
in_brg_w        = 5;    // input shaft bearing width
in_brg_y        = [-38, -58]; // input bearing centres
in_clear_d      = 10;   // input shaft clearance
pin_d           = 4;    // hinge pin diameter

/* [Layout] */
floor_t      = 5;
deck_z       = 54;      // underside of carbon top deck
deck_t       = 3;
half_w       = 62;      // half floor width
y_rear       = -72;     // rear edge (start of lap joint)
y_front      = 34;      // front edge of floor (before nose)
lap_len      = 12;      // rear lap joint length (half thickness)

wall_t        = 8;      // diff bearing wall thickness (x)

arm_gap      = 40;      // gap between front and rear pillar (arm inner width)
pillar_len   = 12;      // pillar length (y)
pillar_x_in  = 38;
pillar_x_out = 60;
lower_pin_x  = 44;
lower_pin_z  = 10;
upper_pin_x  = 50;      // further out than lower -> shorter upper arm

tower_half_w = 14;      // input shaft tower
tower_y0     = -30;     // front face
tower_y1     = -66;     // rear face

steer_x      = 26;      // steering posts
steer_y      = -50;
steer_boss_d = 13;
steer_boss_h = 8;       // above floor
steer_tap_d  = 4.2;     // M5 tap

nose_half_w  = 35;      // splitter nose
nose_y0      = 30;
nose_y1      = 64;
nose_h       = 12;
splitter_x   = [-24, 0, 24];
splitter_y   = 56;

cap_proud    = 0.1;     // caps stand proud -> deck preload
tap_m3       = 2.5;
clear_m3     = 3.2;

$fn = 64;

// ---------------- derived ----------------
wall_x_in   = diff_inner_span / 2;
wall_x_out  = wall_x_in + wall_t;
upper_pin_z = deck_z - pin_d / 2;     // pin top flush with deck underside
pil_f0 =  arm_gap / 2;                // front pillar y range
pil_f1 =  arm_gap / 2 + pillar_len;
pil_r0 = -arm_gap / 2 - pillar_len;   // rear pillar y range
pil_r1 = -arm_gap / 2;
ring_top = diff_axis_z + ring_od / 2;

// ---------------- helpers ----------------
module mirror_x() { children(); mirror([1, 0, 0]) children(); }
module box(x0, x1, y0, y1, z0, z1) translate([x0, y0, z0]) cube([x1 - x0, y1 - y0, z1 - z0]);
module cyl_x(d, x0, x1, y, z) translate([x0, y, z]) rotate([0, 90, 0]) cylinder(d = d, h = x1 - x0);
module cyl_y(d, y0, y1, x, z) translate([x, y0, z]) rotate([-90, 0, 0]) cylinder(d = d, h = y1 - y0);
module cyl_z(d, z0, z1, x, y) translate([x, y, z0]) cylinder(d = d, h = z1 - z0);
// open-top U-slots (semicircle bottom on the axis, open to the top)
module uslot_x(d, x0, x1, y, z, ztop) { cyl_x(d, x0, x1, y, z); box(x0, x1, y - d/2, y + d/2, z, ztop); }
module uslot_y(d, y0, y1, x, z, ztop) { cyl_y(d, y0, y1, x, z); box(x - d/2, x + d/2, y0, y1, z, ztop); }

// deck screw positions (M3 into the module)
function deck_holes() = concat(
    [for (sx = [-1, 1], yy = [(pil_f0 + pil_f1) / 2, (pil_r0 + pil_r1) / 2], xx = [43, 56]) [sx * xx, yy]],
    [for (sx = [-1, 1], sy = [-1, 1]) [sx * (wall_x_in + wall_t / 2), sy * 15.5]],
    [for (sx = [-1, 1], yy = [tower_y0 - 4, tower_y1 + 4]) [sx * 11, yy]]
);

// =====================================================================
//  THE ONE-PIECE FRONT MODULE
// =====================================================================
module front_module() {
    difference() {
        union() {
            // floor + rear lap tongue (lower half thickness)
            box(-half_w, half_w, y_rear, y_front, 0, floor_t);
            box(-half_w, half_w, y_rear - lap_len, y_rear + 0.01, 0, floor_t / 2);
            // splitter nose
            box(-nose_half_w, nose_half_w, nose_y0, nose_y1, 0, nose_h);
            // diff bearing walls – run the full pillar length, so wall + pillars
            // form one stiff side bulkhead per side (CVD exits through the U-slot)
            mirror_x() box(wall_x_in, wall_x_out, pil_r0, pil_f1, 0, deck_z);
            // pivot pillars, front + rear, both sides
            mirror_x() {
                box(pillar_x_in, pillar_x_out, pil_f0, pil_f1, 0, deck_z);
                box(pillar_x_in, pillar_x_out, pil_r0, pil_r1, 0, deck_z);
            }
            // input shaft tower
            box(-tower_half_w, tower_half_w, tower_y1, tower_y0, 0, deck_z);
            // steering post bosses
            mirror_x() cyl_z(steer_boss_d, 0, floor_t + steer_boss_h, steer_x, steer_y);
        }

        // --- diff side bearings: seat (inner) + shoulder (outer), top-loaded
        mirror_x() {
            uslot_x(diff_brg_od, wall_x_in - 1, wall_x_in + diff_brg_w, 0, diff_axis_z, deck_z + 1);
            uslot_x(diff_shoulder_d, wall_x_in + diff_brg_w - 0.01, wall_x_out + 1, 0, diff_axis_z, deck_z + 1);
        }

        // --- input shaft: clearance slot + two bearing seats, top-loaded
        uslot_y(in_clear_d, tower_y1 - 1, tower_y0 + 1, 0, diff_axis_z, deck_z + 1);
        for (yc = in_brg_y)
            uslot_y(in_brg_od, yc - in_brg_w / 2, yc + in_brg_w / 2, 0, diff_axis_z, deck_z + 1);

        // --- lower hinge pins: through front pillar, blind in rear pillar (3 mm left)
        mirror_x() cyl_y(pin_d, pil_r0 + 3, pil_f1 + 1, lower_pin_x, lower_pin_z);
        // keeper screw (M3 + washer) on the front face covers the pin end
        mirror_x() cyl_y(tap_m3, pil_f1 - 8, pil_f1 + 1, lower_pin_x + 4, lower_pin_z);

        // --- upper hinge pins: open-top U-slot, clamped by the deck
        mirror_x() uslot_y(pin_d, pil_r0 - 1, pil_f1 + 1, upper_pin_x, upper_pin_z, deck_z + 1);

        // --- deck screws (M3 tap, 10 deep)
        for (p = deck_holes()) cyl_z(tap_m3, deck_z - 10, deck_z + 1, p[0], p[1]);

        // --- steering posts: M5 tap for shoulder screw / post
        mirror_x() cyl_z(steer_tap_d, 1, floor_t + steer_boss_h + 1, steer_x, steer_y);

        // --- splitter screws, counterbored from the top
        for (x = splitter_x) {
            cyl_z(clear_m3, -1, nose_h + 1, x, splitter_y);
            cyl_z(6, nose_h - 3, nose_h + 1, x, splitter_y);
        }

        // --- front kick chamfer on the nose
        translate([-nose_half_w - 1, 0, 0]) rotate([90, 0, 90])
            linear_extrude(2 * nose_half_w + 2)
                polygon([[nose_y1 - 7, -1], [nose_y1 + 1, -1], [nose_y1 + 1, 7]]);

        // --- rear lap joint: 2 dowels + 2 screws
        mirror_x() {
            cyl_z(4, -1, floor_t + 1, 30, y_rear - lap_len / 2);
            cyl_z(clear_m3, -1, floor_t + 1, 50, y_rear - lap_len / 2);
        }
    }
}

// =====================================================================
//  CAPS (separate, printed) – fill the U-slots above the bearings
// =====================================================================
module diff_cap() {   // +X side, mirror for -X
    difference() {
        union() {
            box(wall_x_in, wall_x_in + diff_brg_w, -diff_brg_od / 2, diff_brg_od / 2, diff_axis_z, deck_z + cap_proud);
            box(wall_x_in + diff_brg_w, wall_x_out, -diff_shoulder_d / 2, diff_shoulder_d / 2, diff_axis_z, deck_z + cap_proud);
        }
        cyl_x(diff_brg_od, wall_x_in - 1, wall_x_in + diff_brg_w, 0, diff_axis_z);
        cyl_x(diff_shoulder_d, wall_x_in + diff_brg_w - 0.01, wall_x_out + 1, 0, diff_axis_z);
    }
}

module input_cap() {
    difference() {
        union() {
            box(-in_clear_d / 2, in_clear_d / 2, tower_y1, tower_y0, diff_axis_z, deck_z + cap_proud);
            for (yc = in_brg_y)
                box(-in_brg_od / 2, in_brg_od / 2, yc - in_brg_w / 2, yc + in_brg_w / 2, diff_axis_z, deck_z + cap_proud);
        }
        cyl_y(in_clear_d, tower_y1 - 1, tower_y0 + 1, 0, diff_axis_z);
        for (yc = in_brg_y) cyl_y(in_brg_od, yc - in_brg_w / 2, yc + in_brg_w / 2, 0, diff_axis_z);
    }
}

// ring gear sticks out above the deck -> small cover over a deck window
// 4x M3 beside the window (nuts under the deck); kept clear of the tower screws
gc_dx = 11;  gc_y = 24;
module gear_cover() {
    x0 = ring_x - gc_dx - 4;  x1 = ring_x + gc_dx + 4;
    difference() {
        box(x0, x1, -ring_od / 2 - 6, ring_od / 2 + 6, deck_z + deck_t, ring_top + 4);
        cyl_x(ring_od + 4, ring_x - ring_w / 2 - 3, ring_x + ring_w / 2 + 3, 0, diff_axis_z);
        for (sx = [-1, 1], sy = [-1, 1]) cyl_z(clear_m3, deck_z, ring_top + 5, ring_x + sx * gc_dx, sy * gc_y);
    }
}

// =====================================================================
//  CARBON TOP DECK (only the front part shown)
// =====================================================================
module deck() {
    difference() {
        box(-half_w, half_w, y_rear, y_front, deck_z, deck_z + deck_t);
        // notches for the upper wishbone inner ends
        mirror_x() box(upper_pin_x - 6, half_w + 1, -arm_gap / 2 + 0.5, arm_gap / 2 - 0.5, deck_z - 1, deck_z + deck_t + 1);
        // ring gear window
        box(ring_x - ring_w / 2 - 2, ring_x + ring_w / 2 + 2, -ring_od / 2 - 2, ring_od / 2 + 2, deck_z - 1, deck_z + deck_t + 1);
        for (p = deck_holes()) cyl_z(clear_m3, deck_z - 1, deck_z + deck_t + 1, p[0], p[1]);
        mirror_x() cyl_z(5.2, deck_z - 1, deck_z + deck_t + 1, steer_x, steer_y);
        for (sx = [-1, 1], sy = [-1, 1]) cyl_z(clear_m3, deck_z - 1, deck_z + deck_t + 1, ring_x + sx * gc_dx, sy * gc_y);
    }
}

// =====================================================================
//  GHOSTS – donor parts, arms, pins (visual only, not to scale)
// =====================================================================
module ghosts() {
    // diff: case, outdrives, bearings, ring gear
    color("Teal", 0.55) {
        cyl_x(diff_case_d, -wall_x_in, wall_x_in, 0, diff_axis_z);
        mirror_x() cyl_x(14, wall_x_in, wall_x_out + 8, 0, diff_axis_z);
        cyl_x(ring_od, ring_x - ring_w / 2, ring_x + ring_w / 2, 0, diff_axis_z);
    }
    color("SteelBlue", 0.8) mirror_x() cyl_x(diff_brg_od - 0.4, wall_x_in, wall_x_in + diff_brg_w, 0, diff_axis_z);
    // input shaft, pinion, bearings, Safe-D cup, dogbone
    color("Teal", 0.55) {
        cyl_y(8, tower_y1 - 2, tower_y0 + 8, 0, diff_axis_z);
        cyl_y(14, tower_y0 + 1, tower_y0 + 9, 0, diff_axis_z);
        cyl_y(18, tower_y1 - 12, tower_y1 - 1, 0, diff_axis_z);
    }
    color("SteelBlue", 0.8) for (yc = in_brg_y) cyl_y(in_brg_od - 0.4, yc - in_brg_w / 2, yc + in_brg_w / 2, 0, diff_axis_z);
    color("Gray", 0.6) cyl_y(7, tower_y1 - 40, tower_y1 - 12, 0, diff_axis_z);
    // CVDs (straight, ride height)
    color("Gray", 0.6) mirror_x() cyl_x(12, wall_x_out + 8, 106, 0, diff_axis_z);
    // hinge pins
    color("Silver") mirror_x() {
        cyl_y(pin_d - 0.1, pil_r0 + 3, pil_f1, lower_pin_x, lower_pin_z);
        cyl_y(pin_d - 0.1, pil_r0, pil_f1, upper_pin_x, upper_pin_z);
    }
    // wishbones + pivot balls + hub carrier (pivot-ball architecture)
    color("Coral", 0.55) mirror_x() {
        hull() {   // lower wishbone
            box(lower_pin_x - 4, lower_pin_x + 4, pil_r1 + 0.5, pil_f0 - 0.5, lower_pin_z - 4, lower_pin_z + 4);
            box(100, 104, -5, 5, lower_pin_z - 3, lower_pin_z + 3);
        }
        hull() {   // upper wishbone
            box(upper_pin_x - 4, upper_pin_x + 4, pil_r1 + 0.5, pil_f0 - 0.5, upper_pin_z - 4, upper_pin_z + 3);
            box(92, 96, -4, 4, upper_pin_z - 3, upper_pin_z + 2);
        }
    }
    color("Goldenrod", 0.8) mirror_x() {
        translate([106, 0, lower_pin_z + 1]) sphere(d = 10);
        translate([98, 0, upper_pin_z - 1]) sphere(d = 9);
    }
    color("DimGray", 0.45) mirror_x() hull() {   // hub carrier
        translate([106, 0, lower_pin_z + 1]) sphere(d = 12);
        translate([98, 0, upper_pin_z - 1]) sphere(d = 11);
        translate([112, 0, diff_axis_z]) rotate([0, 90, 0]) cylinder(d = 22, h = 4);
    }
    // steering: post screws + bellcranks
    color("Silver") mirror_x() cyl_z(5, floor_t + steer_boss_h, deck_z + deck_t + 2, steer_x, steer_y);
    color("Orchid", 0.6) mirror_x() hull() {
        cyl_z(14, 24, 30, steer_x, steer_y);
        cyl_z(6, 24, 30, steer_x + 16, steer_y - 6);
    }
}

// =====================================================================
//  SCENES
// =====================================================================
module scene(e = 0) {
    color("#9aa3ad") front_module();
    color("#d4a72c") translate([0, 0, e]) {
        diff_cap();
        mirror([1, 0, 0]) diff_cap();
        input_cap();
    }
    color("#2b2b2b", 0.85) translate([0, 0, 2 * e]) deck();
    color("#3a3a3a", 0.9) translate([0, 0, 2.6 * e]) gear_cover();
    if (show_ghosts) ghosts();
}

if (part == "assembly") scene(0);
else if (part == "exploded") scene(explode);
else if (part == "module") color("#9aa3ad") front_module();
else if (part == "caps") { diff_cap(); mirror([1, 0, 0]) diff_cap(); input_cap(); gear_cover(); }
else if (part == "deck") deck();
