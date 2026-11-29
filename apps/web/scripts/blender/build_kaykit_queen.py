"""
Builds the upgraded Stylized Queen model from KayKit modular assets:
- Character: KayKit Rogue base (slender silhouette, flowing hair, cape)
- Head: Royal golden tiara / crown
- Right hand: wand (royal sceptre with gem)
- Texture: rogue_texture with magenta team-color cloth for real-time shader recoloring
- Clips: idle, walk (graceful stride), attack (magic shoot), hit, die
"""
import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
KAYKIT_DIR = os.path.join(BASE_DIR, "assets-src/kaykit/KayKit_Adventurers_2.0_FREE")
ANIMS_DIR = os.path.join(BASE_DIR, "assets-src/kaykit-anims/KayKit_Character_Animations_1.1")
OUTPUT_GLB = os.path.join(BASE_DIR, "assets-src/living/queen-upgraded.glb")

def build_queen():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # 1. Import Rogue base character
    rogue_path = os.path.join(KAYKIT_DIR, "Characters/gltf/Rogue.glb")
    bpy.ops.import_scene.gltf(filepath=rogue_path)

    rig = bpy.data.objects.get("Rig_Medium")
    assert rig is not None, "Rig_Medium not found"

    for o in list(bpy.data.objects):
        if o.name in ["Camera", "Cube", "Light", "Icosphere"]:
            bpy.data.objects.remove(o, do_unlink=True)

    # 2. Update rogue material with magenta texture so team recoloring works
    magenta_tex_path = os.path.join(BASE_DIR, "assets-src/kaykit/rogue_texture_magenta.png")
    if os.path.exists(magenta_tex_path):
        tex_img = bpy.data.images.load(magenta_tex_path)
        tex_img.name = "rogue_texture"
        mat = bpy.data.materials.get("rogue")
        if mat and mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type == "TEX_IMAGE":
                    node.image = tex_img

    # 3. Add graceful golden tiara / crown to head bone
    tiara_mesh = bpy.data.meshes.new("Tiara")
    bm = bmesh.new()

    # Base ring
    ring = bmesh.ops.create_cone(
        bm,
        cap_ends=False,
        segments=16,
        radius1=0.42,
        radius2=0.46,
        depth=0.12
    )

    # 6 elegant crown points
    for i in range(6):
        angle = i * (2 * math.pi / 6)
        point = bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            segments=4,
            radius1=0.08,
            radius2=0.005,
            depth=0.25
        )
        bmesh.ops.translate(bm, vec=(0.44 * math.sin(angle), 0.44 * math.cos(angle), 0.16), verts=point['verts'])

    bm.to_mesh(tiara_mesh)
    bm.free()

    tiara_obj = bpy.data.objects.new("Tiara", tiara_mesh)
    bpy.context.scene.collection.objects.link(tiara_obj)
    mat = bpy.data.materials.get("rogue")
    if mat:
        tiara_obj.data.materials.append(mat)

    # UV map tiara to gold region (~0.78, 0.78)
    uv_layer = tiara_mesh.uv_layers.new(name="UVMap")
    for loop in tiara_mesh.loops:
        uv_layer.data[loop.index].uv = (0.78, 0.78)

    tiara_obj.parent = rig
    tiara_obj.parent_type = 'BONE'
    tiara_obj.parent_bone = 'head'
    tiara_obj.location = (0, -0.05, 0.52)
    tiara_obj.rotation_euler = (0, 0, 0)

    # 4. Attach wand (sceptre) to right hand
    wand_path = os.path.join(KAYKIT_DIR, "Assets/gltf/wand.gltf")
    bpy.ops.import_scene.gltf(filepath=wand_path)
    wand = bpy.data.objects.get("wand")
    if wand:
        wand.parent = rig
        wand.parent_type = 'BONE'
        wand.parent_bone = 'handslot.r'
        wand.location = (0, 0, -0.2)
        wand.rotation_euler = (0, 0, 0)

    # 5. Import and transfer animations: idle, walk, attack, hit, die
    anims_to_import = [
        (os.path.join(KAYKIT_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_General.glb"), [
            ("Idle_A", "idle"),
            ("Hit_A", "hit"),
            ("Death_A", "die"),
        ]),
        (os.path.join(KAYKIT_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_MovementBasic.glb"), [
            ("Walking_C", "walk"),
        ]),
        (os.path.join(ANIMS_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_CombatRanged.glb"), [
            ("Ranged_Magic_Shoot", "attack"),
        ]),
    ]

    target_action_names = {"idle", "walk", "attack", "hit", "die"}

    for anim_file, clip_map in anims_to_import:
        bpy.ops.import_scene.gltf(filepath=anim_file)
        for src_name, target_name in clip_map:
            action = bpy.data.actions.get(src_name)
            if action:
                action.name = target_name
                action.use_fake_user = True

    # Clean up dummy meshes and temporary armatures
    for o in list(bpy.data.objects):
        if "Mannequin" in o.name:
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.type == "ARMATURE" and o != rig:
            bpy.data.objects.remove(o, do_unlink=True)

    for action in list(bpy.data.actions):
        if action.name not in target_action_names:
            bpy.data.actions.remove(action)
        else:
            action.use_fake_user = True
            print(f"Keeping target action: {action.name}")

    if rig.animation_data is None:
        rig.animation_data_create()
    rig.animation_data.action = None

    # 6. Export optimized GLB
    os.makedirs(os.path.dirname(OUTPUT_GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=OUTPUT_GLB,
        export_format='GLB',
        export_animation_mode='ACTIONS',
        export_skins=True,
        export_yup=True,
        export_force_sampling=True,
        export_optimize_animation_size=False
    )
    print(f"Exported upgraded Queen to {OUTPUT_GLB}")

if __name__ == "__main__":
    build_queen()
