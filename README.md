https://www.printables.com/model/1348037-dwarf-3-tripod-wedge by https://www.printables.com/@dmark_249431 is a nice wedge for the dwarf3 at 41 degrees lattitude.  And in a slicer you can sort of scale x y z and squawsh the triangle to get the complementary angle 90 - lattitude = you angle in that bottom corner..... but then i mess up the dwarf3 57.5mm mounting width etc.
so as yet another gemini ai exercise i fool around with the prompt to generate an openscad version to set a parameter for lattitude.  First day it generates the wedge and then i ask to translate dmark's stl/step file to an openscad script using that generated wedge.  This turned out to be a disaster of trying to convert the step to stl and then to openscad which turns out to be numerical list of positions .. nice model but no code to set parameters. https://raviriley.github.io/STL-to-OpenSCAD-Converter/ very nicely makes a pretty scad
than gemini tries to pip install pythonocc-core and completely fails because this is a conda package   .. so i manually install conda in wsl-ub24 and restart gemini inside this conda env .. install pythonocc-core and then that allows conversion.  This doesn't do anythng but exercise python .. i mean the stl file already exists on printables.com ... but it wants to convert it...
so that fails and then gemini reads a 2d profile of the stl and then ports that to openscad ... and gee whiz that works .. F6 gets me a wedge.
but then the projection of that 2d profile on the 3d wedge has an odd hole artifact which i can't get rid of .. hull is suppose to fix the projection hole but that doesn't work either ... i finally just rotate the project outside the wedge...and i still don't understand why openscad script needs to import the 41degree stl file. as the dreaded openscad base object ..
so i export the stl and wack off the holes in the slicer ... and this is sort of a 33 degree wedge for the dwarf3 w/ a 57.5mm base  .. a bit long because the coordinates centered at 0,0,0 instead of offset up ... so i shrink 400 down to 100 and that gets me 200?  Still i prefer openscad code that i can read rather than slicer scale/measure's .. but really slicer could of done this in 10 minutes .. instead of 2 days with gemini 50 api calls/ 300k tokens trying to install python conversion scripts that didn't work anyway.


20251203 so how is slant3d doing this??  i thought a llm training on openscad code exporting stl a million times....  but no? ... the google console has gemini-pro3 preview and i restart w/ a series of prompts that almost do the same thing as gemini2.5 cli but different and a strange  solution.
in a python3.12 venv  (cascadio has a python3.14 repo release)
python -m pip install numpy-stl  gmsh trimesh cascadio
and again 2 python scripts to convert a stl or step to a series of polygon mesh numbers in the scad file

python .\step_to_parametricopenscad.py dwarf-3-tripod-plate.step geminiStep2parametricopenscad.scad
Loading dwarf-3-tripod-plate.step...
Processed object: dwarf_3_tripod_plate_v10 (12022 vertices)
Successfully wrote geminiStep2parametricopenscad.scad

but this time the prompts are:

"how about a step file to openscad programming code defining hull,poly objects so that we can modify the shapes via parameters"

"scale_dwarf_3_tripod_plate_v10=[1,1,1] gives a latitude of 41.7 degrees for a eq wedge; what is the scale factor for 33 degree latitude?"

and now we got a header w/ 4 parmeters ... a lot of poly mesh numbers and then a bottom  boilerplate 
 calling parameters/meshmodel polygondump/output and the scale factor is now [1,1,1]at 41.7 degrees to [1,1,1.372] for 33 degrees latitude


 i pasted some of the chat into the scad  file for documentation but formatting is all messed up .. so just ask  any ai engine for the math
 everyone skips over the ai slop  but the reasoning is interesting and the math is correct .. and my excuse is future  "model collapse" training on generated ai data


 
