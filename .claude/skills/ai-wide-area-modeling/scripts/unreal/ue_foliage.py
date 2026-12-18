r"""Lawn, rough grass, clipped hedges ... with Unreal's Foliage system (UE 5.9+): FoliageType assets + InstancedFoliageActor.

  python ue_foliage.py <config.json> [types|place|all]

config.json (model metres, z up; model (x, y, z) -> UE (100 x, -100 y, 100 z) cm):
  {"folder": "/Game/<Project>/Foliage",
   "colors": {"<mat>": [[root r, g, b], [tip r, g, b]], ...},              # linear RGB, from the photos
   "types": {"<Name>": {"fbx": "<path>.fbx", "mat": "<mat>", "cull": [start_cm, end_cm], "shadow": true}, ...},
   "instances": "<instances.json>"}                                      # {"<Name>": [[x, y, z, yaw_deg, scale], ...  or
                                                                         #             [x, y, z, nx, ny, nz, spin_rad, scale]]}
The 8-value form aligns the mesh's +z with the normal (n) - hedge twigs on a hedge core, moss on stones.
Meshes: small clumps made in Blender with UV v = 0 at the root, 1 at the tip (blades, twigs, leaves; no alpha cards needed);
the master material M_Foliage (two-sided foliage shading) colours them root -> tip and varies each instance (PerInstanceRandom).
Nanite is enabled on every mesh. Instances are added in chunks; existing instances of a type are removed first.
See references/unreal.md "Foliage"."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ue_py import run, call

MAT = r'''
import json
D = json.loads(@DATA@)
at = unreal.AssetToolsHelpers.get_asset_tools(); mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
F = D["folder"]; eal.make_directory(F); out = {}
path = F + "/M_Foliage"
if eal.does_asset_exist(path):
    m = eal.load_asset(path); mel.delete_all_material_expressions(m)
else:
    m = at.create_asset("M_Foliage", F, unreal.Material, unreal.MaterialFactoryNew())
m.set_editor_property("two_sided", True)
m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
new = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)
uv = new(unreal.MaterialExpressionTextureCoordinate, -1200, 0)
mk = new(unreal.MaterialExpressionComponentMask, -1000, 0); mk.set_editor_property("r", False); mk.set_editor_property("g", True)
mel.connect_material_expressions(uv, "", mk, "")
root = new(unreal.MaterialExpressionVectorParameter, -1000, 200); root.set_editor_property("parameter_name", "Root")
tip = new(unreal.MaterialExpressionVectorParameter, -1000, 400); tip.set_editor_property("parameter_name", "Tip")
lp = new(unreal.MaterialExpressionLinearInterpolate, -700, 200)          # FBX flips V: the root (Blender v = 0) arrives at V = 1
mel.connect_material_expressions(tip, "", lp, "A"); mel.connect_material_expressions(root, "", lp, "B"); mel.connect_material_expressions(mk, "", lp, "Alpha")
pr = new(unreal.MaterialExpressionPerInstanceRandom, -900, 600)
l2 = new(unreal.MaterialExpressionLinearInterpolate, -700, 600); l2.set_editor_property("const_a", 0.72); l2.set_editor_property("const_b", 1.28)
mel.connect_material_expressions(pr, "", l2, "Alpha")
mu = new(unreal.MaterialExpressionMultiply, -450, 300); mel.connect_material_expressions(lp, "", mu, "A"); mel.connect_material_expressions(l2, "", mu, "B")
mel.connect_material_property(mu, "", unreal.MaterialProperty.MP_BASE_COLOR)
sc = new(unreal.MaterialExpressionMultiply, -450, 500); mel.connect_material_expressions(tip, "", sc, "A"); sc.set_editor_property("const_b", 0.6)
mel.connect_material_property(sc, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
ro = new(unreal.MaterialExpressionConstant, -450, 700); ro.set_editor_property("r", 0.65); mel.connect_material_property(ro, "", unreal.MaterialProperty.MP_ROUGHNESS)
spc = new(unreal.MaterialExpressionConstant, -450, 800); spc.set_editor_property("r", 0.25); mel.connect_material_property(spc, "", unreal.MaterialProperty.MP_SPECULAR)
mel.recompile_material(m); eal.save_loaded_asset(m, False)
for name, (rc, tc) in D["colors"].items():
    p = F + "/MI_Foliage_" + name
    mi = eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset("MI_Foliage_" + name, F, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, m)
    mel.set_material_instance_vector_parameter_value(mi, "Root", unreal.LinearColor(rc[0], rc[1], rc[2], 1))
    mel.set_material_instance_vector_parameter_value(mi, "Tip", unreal.LinearColor(tc[0], tc[1], tc[2], 1))
    mel.update_material_instance(mi); eal.save_loaded_asset(mi, False)
out["errors"] = [e.get_name() for e in mel.get_material_error_expressions(m)]
out
'''

TYPES = r'''
import json
D = json.loads(@DATA@)
at = unreal.AssetToolsHelpers.get_asset_tools(); eal = unreal.EditorAssetLibrary; sm_ = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
F = D["folder"]; out = {}
for name, t in D["types"].items():
    mesh = eal.load_asset(F + "/SM_Foliage_" + name)
    mesh.set_material(0, eal.load_asset(F + "/MI_Foliage_" + t["mat"]))
    ns = sm_.get_nanite_settings(mesh); ns.enabled = True; sm_.set_nanite_settings(mesh, ns, True)
    eal.save_loaded_asset(mesh, False)
    p = F + "/FT_" + name
    ft = eal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset("FT_" + name, F, unreal.FoliageType_InstancedStaticMesh, unreal.FoliageType_InstancedStaticMeshFactory())
    ft.set_editor_property("mesh", mesh); errs = []
    for k, v in (("cull_distance", unreal.Int32Interval(min=t["cull"][0], max=t["cull"][1])), ("cast_shadow", t.get("shadow", True)),
                 ("cast_dynamic_shadow", t.get("shadow", True)), ("mobility", unreal.ComponentMobility.STATIC), ("affect_distance_field_lighting", False)):
        try: ft.set_editor_property(k, v)
        except Exception as e: errs.append(k + ": " + str(e)[:80])
    try:
        bi = ft.get_editor_property("body_instance"); bi.set_editor_property("collision_enabled", unreal.CollisionEnabled.NO_COLLISION); ft.set_editor_property("body_instance", bi)
    except Exception as e: errs.append("collision: " + str(e)[:80])
    eal.save_loaded_asset(ft, False); out[name] = errs
out
'''

ADD = r'''
import json, math
D = json.loads(@DATA@)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); ft = unreal.EditorAssetLibrary.load_asset(D["ft"])
if D["clear"]: unreal.InstancedFoliageActor.remove_all_instances(w, ft)
xf = []
for it in D["inst"]:
    if len(it) == 5:
        x, y, z, yaw, s = it
        rot = unreal.Rotator(roll=0, pitch=0, yaw=-yaw)
    else:
        x, y, z, nx, ny, nz, spin, s = it
        zax = unreal.Vector(nx, -ny, nz); ref = unreal.Vector(1, 0, 0) if abs(nz) > 0.9 else unreal.Vector(0, 0, 1)
        xax = unreal.Vector.cross(zax, ref).normal(); yax = unreal.Vector.cross(zax, xax)
        rot = unreal.MathLibrary.make_rot_from_zx(zax, xax * math.cos(spin) + yax * math.sin(spin))
    xf.append(unreal.Transform(location=unreal.Vector(100 * x, -100 * y, 100 * z), rotation=rot, scale=unreal.Vector(s, s, s)))
unreal.InstancedFoliageActor.add_instances(w, ft, xf)
len(xf)
'''

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    C = json.load(open(a[0], encoding="utf-8")); step = a[1] if len(a) > 1 else "all"
    if step in ("types", "all"):
        for name, t in C["types"].items():
            call("EditorToolset.StaticMeshToolset", "ImportFile", {"folderPath": C["folder"], "assetName": "SM_Foliage_" + name, "sourceFile": t["fbx"],
                 "bImportMaterials": False, "bImportTextures": False, "bCombineMeshes": True, "bReplaceExisting": True, "bSave": True})
        print("material:", run(MAT.replace("@DATA@", repr(json.dumps(dict(folder=C["folder"], colors=C["colors"]))))), flush=True)
        print("types:", run(TYPES.replace("@DATA@", repr(json.dumps(dict(folder=C["folder"], types=C["types"]))))), flush=True)
    if step in ("place", "all"):
        I = json.load(open(C["instances"], encoding="utf-8")); t0 = time.time()
        for name, inst in I.items():
            for k in range(0, max(len(inst), 1), 6000):
                part = [[round(float(v), 4) for v in it] for it in inst[k:k + 6000]]
                run(ADD.replace("@DATA@", repr(json.dumps(dict(ft=C["folder"] + "/FT_" + name, clear=(k == 0), inst=part)))))
            print(name, len(inst), "%.0f s" % (time.time() - t0), flush=True)
        print("saved:", run("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()"), flush=True)
