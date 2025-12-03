import sys
import numpy as np
from stl import mesh

def stl_to_openscad(input_stl_path, output_scad_path, object_name="converted_object"):
    """
    Converts an STL file to an OpenSCAD polyhedron module.
    """
    try:
        # Load the STL file
        print(f"Loading {input_stl_path}...")
        stl_mesh = mesh.Mesh.from_file(input_stl_path)
    except Exception as e:
        print(f"Error loading STL file: {e}")
        return

    # stl_mesh.vectors is a numpy array of shape (N, 3, 3)
    # N faces, 3 vertices per face, 3 coordinates (x, y, z) per vertex
    
    unique_points = []
    # Dictionary to map vertex coordinates (tuple) to their index in unique_points
    # Using a dictionary makes lookups O(1) which is much faster than list searches
    point_to_index = {}
    
    faces = []

    print("Processing geometry...")
    
    # Iterate over every face in the mesh
    for face in stl_mesh.vectors:
        face_indices = []
        
        # Iterate over the 3 vertices in the face
        for vertex in face:
            # Convert numpy array to tuple so it can be used as a dictionary key
            vertex_tuple = tuple(vertex)
            
            if vertex_tuple not in point_to_index:
                # If we haven't seen this point before, add it to our list
                point_to_index[vertex_tuple] = len(unique_points)
                unique_points.append(list(vertex_tuple))
            
            # Add the index of this point to the current face
            face_indices.append(point_to_index[vertex_tuple])
        
        faces.append(face_indices)

    print(f"Found {len(unique_points)} unique vertices and {len(faces)} faces.")

    # Generate OpenSCAD code
    print(f"Writing to {output_scad_path}...")
    
    scad_content = [
        f"// Generated from {input_stl_path}",
        f"module {object_name}() {{",
        "    polyhedron(",
        f"        points = {unique_points},",
        f"        faces = {faces}",
        "    );",
        "}",
        "",
        f"{object_name}();"  # Call the module so it appears when opened
    ]

    try:
        with open(output_scad_path, 'w') as f:
            f.write("\n".join(scad_content))
        print("Done!")
    except Exception as e:
        print(f"Error writing SCAD file: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python stl_to_scad.py <input.stl> <output.scad> [module_name]")
    else:
        input_file = sys.argv[1]
        output_file = sys.argv[2]
        name = sys.argv[3] if len(sys.argv) > 3 else "imported_mesh"
        
        stl_to_openscad(input_file, output_file, name)