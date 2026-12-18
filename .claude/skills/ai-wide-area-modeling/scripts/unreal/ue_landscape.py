r"""The ground as an Unreal Landscape (UE 5.9+, unreal.LandscapeEditorSubsystem): material, landscape, layers, heights, weights.

  python ue_landscape.py <config.json> all | mat | create | fill | delete | probe

config.json:
  {"game": "/Game/MyScene/Landscape",          content folder for the material and the layer infos
   "dir": "D:/.../landscape",                  folder with height.png (16 bit) and w_<Layer>.png (8 bit), all n x n
   "n": 1009, "d": 0.5, "zs": 10.0,            vertices per side (63 * components + 1), spacing in metres, Z scale
   "layers": {"Grass": [0.04, 0.07, 0.02], "Gravel": [0.15, 0.135, 0.12], ...},      layer name -> linear base colour
   "label": "Landscape", "folder": "Ground", "roughness": 0.95}
Several landscapes can share a level (a fine one round the subject, a coarse one for the distant hills): give each config its own
"label"; the material is M_<label>, and create / fill / probe / delete touch only the landscape with that label.  Layer names are
shared by name: a layer info asset <Layer>_LayerInfo can be used by one landscape only, so give the layers of a second landscape
other names (e.g. "FarGrass").  For a coarse outer landscape, put the vertices that lie under the inner one about 1 m lower.

Writing the maps (outside Unreal, numpy + Pillow), centred on the model origin, half = d * (n - 1) / 2:
  column i <-> model x = -half + d * i ;  row j <-> model y = half - d * j      (Unreal Y = -100 * y grows with the row)
  height.png value = 32768 + z_cm * 128 / zs        (use the SAME height function as the ground meshes had, so that plants,
                                                     buildings and water need no re-placing)
  w_<Layer>.png    = 255 where the layer covers the vertex, blurred by about one pixel and normalised over the layers
The landscape is centred on the world origin.  Keep straight-edged surfaces (roads, parking lots, paths) as meshes a few cm above
it; remove the ground meshes it replaces; run the walk test again afterwards.  `probe` prints the height at the origin."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ue_py import run

MAT = r'''
import json
D = json.loads(@DATA@); at = unreal.AssetToolsHelpers.get_asset_tools(); mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
F = D["game"]; eal.make_directory(F); out = {}
p = F + "/M_" + D.get("label", "Landscape")
if eal.does_asset_exist(p):
    m = eal.load_asset(p); mel.delete_all_material_expressions(m)
else:
    m = at.create_asset("M_" + D.get("label", "Landscape"), F, unreal.Material, unreal.MaterialFactoryNew())
new = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)
prev = None; y = 0; ok = []
for name, rgb in D["layers"].items():
    c = new(unreal.MaterialExpressionConstant3Vector, -900, y); c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1))
    lw = new(unreal.MaterialExpressionLandscapeLayerWeight, -600, y); lw.set_editor_property("parameter_name", name)
    ok.append(mel.connect_material_expressions(c, "", lw, "Layer"))
    if prev is not None: ok.append(mel.connect_material_expressions(prev, "", lw, "Base"))
    prev = lw; y += 180
mel.connect_material_property(prev, "", unreal.MaterialProperty.MP_BASE_COLOR)
ro = new(unreal.MaterialExpressionConstant, -600, y); ro.set_editor_property("r", D.get("roughness", 0.95)); mel.connect_material_property(ro, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.recompile_material(m); eal.save_loaded_asset(m, False)
out["connect"] = all(ok); out["errors"] = [e.get_name() for e in mel.get_material_error_expressions(m)]          # errors -> the landscape shows the default checkerboard
out["layers"] = [str(n) for n in unreal.LandscapeEditorSubsystem.retrieve_target_layer_names_from_material(m)]
out
'''
CREATE = r'''
import json
D = json.loads(@DATA@); eal = unreal.EditorAssetLibrary; ls = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem); out = {}
for l in ls.get_landscapes():
    if l.get_actor_label() == D.get("label", "Landscape"): ls.delete_landscape(l); out["deleted_old"] = True
comp = (D["n"] - 1) // 63
land = ls.create_landscape(unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), unreal.Vector(100.0 * D["d"], 100.0 * D["d"], D["zs"]), unreal.IntPoint(comp, comp), 1, 63, eal.load_asset(D["game"] + "/M_" + D.get("label", "Landscape")))
land.set_actor_label(D.get("label", "Landscape")); land.set_folder_path(D.get("folder", "Ground"))
res = ls.get_landscape_resolution(land); out["res"] = [res.x, res.y]; have = [str(n) for n in ls.get_target_layer_names(land)]
for name in D["layers"]:
    if name not in have: ls.add_target_layer(land, name)
    p = D["game"] + "/" + name + "_LayerInfo"
    info = eal.load_asset(p) if eal.does_asset_exist(p) else ls.create_target_layer_info(name, D["game"])
    ls.set_target_layer_info(land, name, info); eal.save_loaded_asset(info, False)              # weights need a layer info
out["targets"] = [str(n) for n in ls.get_target_layer_names(land)]
out
'''
FILL = r'''
import json
D = json.loads(@DATA@); ls = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem); land = [l for l in ls.get_landscapes() if l.get_actor_label() == D.get("label", "Landscape")][0]
el = ls.get_edit_layer_names(land)[0]
ls.import_heightmap_from_file(land, el, D["dir"] + "/height.png", False, False)
for name in D["layers"]:
    ls.import_weightmap_from_file(land, el, name, D["dir"] + "/w_" + name + ".png", False, False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
h = ls.get_heightmap_data(land, ""); N = D["n"]
{"vertices": len(h), "z_cm": [min(h), max(h)], "origin_z_cm": h[(N // 2) * N + N // 2]}
'''
PROBE = r'''
import json
D = json.loads(@DATA@); ls = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem); land = [l for l in ls.get_landscapes() if l.get_actor_label() == D.get("label", "Landscape")][0]; N = D["n"]
h = ls.get_heightmap_data(land, "")
{"origin_z_cm": h[(N // 2) * N + N // 2], "z_cm": [min(h), max(h)], "targets": [str(n) for n in ls.get_target_layer_names(land)]}
'''
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    C = json.load(open(sys.argv[1], encoding="utf-8")); C["dir"] = C["dir"].replace("\\", "/"); step = sys.argv[2]; data = repr(json.dumps(C))
    if step in ("all", "mat"): print("material:", run(MAT.replace("@DATA@", data)), flush=True)
    if step in ("all", "create"): print("create:", run(CREATE.replace("@DATA@", data)), flush=True)
    if step in ("all", "fill"): print("fill:", run(FILL.replace("@DATA@", data)), flush=True)
    if step == "probe": print(run(PROBE.replace("@DATA@", data)))
    if step == "delete": print(run("ls = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem)\nfor l in ls.get_landscapes():\n    if l.get_actor_label() == '%s': ls.delete_landscape(l)\nTrue" % C.get("label", "Landscape")))
