// Equatorial Wedge for Dwarf 3
// Customizable with user's latitude
//
// --- PARAMETERS ---
// Your geographical latitude (in degrees).
// Positive for Northern Hemisphere, negative for Southern Hemisphere.
latitude = 33.55; // Example: Los Angeles, CA latitude

// Version of the Dwarf telescope
dwarf_version = 3; // 2 or 3

// Dimensions you need to measure from your specific Dwarf 3 and tripod.
tripod_base_diameter = 45; // Placeholder: Diameter of the tripod mounting plate/screw pattern
dwarf_mount_diameter = (dwarf_version == 2) ? 52 : 57; // 52mm for Dwarf 2, 57mm for Dwarf 3
wedge_thickness = 50; // Overall thickness/width of the wedge
base_length = 100; // Length of the bottom plate (adjust as needed for stability)
base_width = 100; // Width of the bottom plate

// Screw hole parameters (adjust as needed)
screw_hole_diameter = 6; // e.g., for an M6 bolt
tripod_hole_offset = 15; // Placeholder: Distance from the center for tripod holes
dwarf_hole_offset = 15; // Placeholder: Distance from the center for Dwarf holes

// Dwarf 3 base parameters
dwarf3_base_diameter = 57; // Diameter of the Dwarf 3 base
notch_depth = 3; // Depth of the notches to grip the base
notch_width = 10; // Width of the notches

// --- CALCULATIONS ---
// The angle the wedge needs to be is 90 - latitude.
wedge_angle = 90 - abs(latitude);
// For the polygon definition, we need the height 'h' of the triangle.
// h = base * tan(angle)
// The length along the horizontal can be calculated to keep the center of gravity aligned.
// This is a simplified length calculation for the basic shape:
wedge_height = base_length * tan(wedge_angle);

// --- MODULES ---

// A large solid used to cut the main body into a wedge shape.
// It has a flat bottom and a top angled by 'angle' around the Y-axis.
module cutting_wedge(angle) {
    size = 100; // This should be larger than the model. why is this the length of the mount??? 400 gets me a 800mm tall model? center 0,0,0 and then +200 -200 each side?
    
    // A polyhedron is used for a robust definition of the wedge shape.
    // The top face is angled based on the provided angle.
    polyhedron(
        points=[
            // Bottom face points
            [-size/2, -size/2, -size/2],                 // 0
            [size/2, -size/2, -size/2],                  // 1
            [size/2, size/2, -size/2],                   // 2
            [-size/2, size/2, -size/2],                  // 3
            // Top face points (angled)
            [-size/2, -size/2, size + (-size/2)*tan(angle)],      // 4
            [size/2, -size/2, size + (size/2)*tan(angle)],        // 5
            [size/2, size/2, size + (size/2)*tan(angle)],         // 6
            [-size/2, size/2, size + (-size/2)*tan(angle)]        // 7
        ],
        faces=[
            [0,1,2,3], // bottom
            [4,5,6,7], // top
            [0,1,5,4], // front
            [1,2,6,5], // right
            [2,3,7,6], // back
            [3,0,4,7]  // left
        ]
    );
}

// Mounting plate holes for the Dwarf telescope
module dwarf_mount_features() {
        cylinder(h = wedge_thickness + 1, r = screw_hole_diameter/2, center = true);
        dwarf3_base_cutout();
}

// Dwarf 3 base cutout with notches
module dwarf3_base_cutout() {
    difference() {
        cylinder(h = wedge_thickness + 1, r = dwarf3_base_diameter / 2, center = true);
        for (i = [0, 1, 2]) {
            rotate([0, 0, i * 120]) {
                translate([dwarf3_base_diameter / 2 - notch_depth, -notch_width / 2, 0]) {
                    cube([notch_depth * 2, notch_width, wedge_thickness + 2], center = true);
                }
            }
        }
    }
}

// --- ASSEMBLY ---

// The final wedge is created by taking the profile of the STL, extruding it,
// and then cutting it at an angle defined by the latitude.
difference() {
    intersection() {
        // 1. Extrude the 2D profile of the tripod plate to create a solid body.
        translate([0,0,-wedge_thickness/2])
        linear_extrude(height = 250, center = true) {
            projection(cut = false) {
                // Orient the STL as it was in the original file before replacement
                rotate([90,0,0])
                import("dwarf-3-tripod-plate.stl", center=true);
            }
        }

        // 2. A large cutting wedge, angled according to latitude.
        // The angle of the top plate of an equatorial wedge should be equal to the latitude.
        cutting_wedge(latitude);
    }

    // 3. Subtract the mounting features for the Dwarf telescope from the top.
    // We rotate the features to match the angled top surface of the wedge.
    rotate([0, latitude, 0]) {
        // Translate to position the features on the top surface.
        // This position may need to be adjusted depending on the STL's size.
        // code is translate([0,0,20]) which makes a huge hole in the model
        // if i move to 45,40,40 the hole is smaller but why is this
        // left over projection cut making a hole in the model?
        // is it a misplaced screw hole?
        translate([45, 40, 40]) { 
             dwarf_mount_features();
        }
    }
}

