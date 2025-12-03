import numpy as np
import trimesh
import sys
import os

def clean_scad_var_name(name):
    """Sanitizes strings to be valid OpenSCAD variable names."""
    clean = "".join(c if c.isalnum() else "_" for c in name)
    if clean[0].isdigit():
        clean = "obj_" + clean
    return clean.lower()

def format_list(data):
    """Formats a list for OpenSCAD output."""
    return str(data.tolist() if isinstance(data, np.ndarray) else data).replace("(", "[").replace(")", "]")

def step_to_scad(input_path, output_path, use_hull=False):
    """
    Converts STEP geometry to OpenSCAD modules with parametric transforms.
    
    Args:
        input_path (str): Path to .step or .stp file
        output_path (str): Path to .scad file
        use_hull (bool): If True, generates hull() around vertices instead of exact polyhedron.
    """
    
    print(f"Loading {input_path}...")
    try:
        # Load the mesh. If it's an assembly, it returns a Scene.
        # Force return as a Scene to handle single or multiple objects uniformly.
        mesh_data = trimesh.load(input_path, force='scene')
    except Exception as e:
        print(f"Error loading STEP file (ensure gmsh is installed): {e}")
        return

    scad_header = []
    scad_modules = []
    scad_instantiations = []
    
    scad_header.append("// Generated Parametric OpenSCAD")
    scad_header.append(f"// Source: {input_path}\n")
    
    # Iterate through geometries in the scene
    # Trimesh Scenes store geometries in a dictionary
    for name, geom in mesh_data.geometry.items():
        if not isinstance(geom, trimesh.Trimesh):
            continue

        var_name = clean_scad_var_name(name)
        
        # 1. Create Parameters for this object
        scad_header.append(f"// Parameters for {var_name}")
        scad_header.append(f"show_{var_name} = true;")
        scad_header.append(f"pos_{var_name} = [0, 0, 0];")
        scad_header.append(f"rot_{var_name} = [0, 0, 0];")
        scad_header.append(f"scale_{var_name} = [1, 1, 1];\n")

        # 2. Extract Geometry
        # We round vertices to reduce file size and floating point errors
        verts = np.round(geom.vertices, 6)
        faces = geom.faces

        # 3. generate the Module
        module_code = []
        module_code.append(f"module {var_name}_shape() {{")
        
        if use_hull:
            # OPTION A: HULL METHOD
            # This creates a convex hull around the points. 
            # Useful if you want to modify the shape heavily or clean up bad geometry.
            module_code.append("    hull() {")
            module_code.append(f"        polyhedron(points={format_list(verts)}, faces={format_list(faces)});")
            module_code.append("    }")
        else:
            # OPTION B: EXACT POLYHEDRON
            module_code.append("    polyhedron(")
            module_code.append(f"        points={format_list(verts)},")
            module_code.append(f"        faces={format_list(faces)}")
            module_code.append("    );")
            
        module_code.append("}")
        scad_modules.append("\n".join(module_code))

        # 4. Instantiate with Parameters
        instance_code = []
        instance_code.append(f"if (show_{var_name}) {{")
        instance_code.append(f"    translate(pos_{var_name})")
        instance_code.append(f"    rotate(rot_{var_name})")
        instance_code.append(f"    scale(scale_{var_name})")
        instance_code.append(f"    {var_name}_shape();")
        instance_code.append("}")
        scad_instantiations.append("\n".join(instance_code))

        print(f"Processed object: {var_name} ({len(verts)} vertices)")

    # Write to file
    with open(output_path, 'w') as f:
        f.write("\n".join(scad_header))
        f.write("\n\n// --- MODULE DEFINITIONS ---\n\n")
        f.write("\n\n".join(scad_modules))
        f.write("\n\n// --- INSTANTIATIONS ---\n\n")
        f.write("\n\n".join(scad_instantiations))

    print(f"Successfully wrote {output_path}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python step_to_scad.py <input.step> <output.scad> [--hull]")
    else:
        input_file = sys.argv[1]
        output_file = sys.argv[2]
        use_hull_mode = "--hull" in sys.argv
        
        step_to_scad(input_file, output_file, use_hull_mode)
        