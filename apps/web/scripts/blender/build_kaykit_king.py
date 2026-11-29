"""
Builds the upgraded Stylized King model from KayKit modular assets:
- Character: Royal Armored King with long cape, golden crown
- Right hand: sword_2handed_color (majestic royal greatsword)
- Texture: knight_texture with magenta team-color cloth for real-time shader recoloring
- Clips: idle, walk, attack (royal greatsword slash/chop), hit, die
"""
import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
KAYKIT_DIR = os.path.join(BASE_DIR, "assets-src/kaykit/KayKit_Adventurers_2.0_FREE")
ANIMS_DIR = os.path.join(BASE_DIR, "assets-src/kaykit-anims/KayKit_Character_Animations_1.1")
OUTPUT_GLB = os.path.join(BASE_DIR, "assets-src/living/king-upgraded.glb")

def build_king():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # 1. Import Knight base character
    knight_path = os.path.join(KAYKIT_DIR, "Characters/gltf/Knight.glb")
    bpy.ops.import_scene.gltf(filepath=knight_path)

    rig = bpy.data.objects.get("Rig_Medium")
    assert rig is not None, "Rig_Medium not found"

    for o in list(bpy.data.objects):
        if o.name in ["Camera", "Cube", "Light", "Icosphere"]:
            bpy.data.objects.remove(o, do_unlink=True)

    # 2. Update knight material with magenta texture so team recoloring works
    magenta_tex_path = os.path.join(BASE_DIR, "assets-src/kaykit/knight_texture_magenta.png")
    if os.path.exists(magenta_tex_path):
        tex_img = bpy.data.images.load(magenta_tex_path)
        tex_img.name = "knight_texture"
        mat = bpy.data.materials.get("knight")
        if mat and mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type == "TEX_IMAGE":
                    node.image = tex_img

    # 3. Add majestic golden crown to head bone
    crown_mesh = bpy.data.meshes.new("Crown")
    bm = bmesh.new()

    # Crown base ring
    ring = bmesh.ops.create_cone(
        bm,
        cap_ends=False,
        segments=16,
        radius1=0.48,
        radius2=0.52,
        depth=0.18
    )

    # 5 crown points
    for i in range(5):
        angle = i * (2 * math.pi / 5)
        point = bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            segments=4,
            radius1=0.12,
            radius2=0.01,
            depth=0.32
        )
        bmesh.ops.translate(bm, vec=(0.50 * math.sin(angle), 0.50 * math.cos(angle), 0.22), verts=point['verts'])

    bm.to_mesh(crown_mesh)
    bm.free()

    crown_obj = bpy.data.objects.new("Crown", crown_mesh)
    bpy.context.scene.collection.objects.link(crown_obj)
    mat = bpy.data.materials.get("knight")
    if mat:
        crown_obj.data.materials.append(mat)

    # UV map crown to gold region (~0.78, 0.78)
    uv_layer = crown_mesh.uv_layers.new(name="UVMap")
    for loop in crown_mesh.loops:
        uv_layer.data[loop.index].uv = (0.78, 0.78)

    crown_obj.parent = rig
    crown_obj.parent_type = 'BONE'
    crown_obj.parent_bone = 'head'
    crown_obj.location = (0, -0.05, 0.55)
    crown_obj.rotation_euler = (0, 0, 0)

    # 4. Import and attach royal greatsword
    sword_path = os.path.join(KAYKIT_DIR, "Assets/gltf/sword_2handed_color.gltf")
    bpy.ops.import_scene.gltf(filepath=sword_path)
    sword = bpy.data.objects.get("sword_2handed_color")
    if sword:
        sword.parent = rig
        sword.parent_type = 'BONE'
        sword.parent_bone = 'handslot.r'
        sword.location = (0, 0, -0.3)
        sword.rotation_euler = (0, 0, 0)

    # 5. Import and transfer animations: idle, walk, attack, hit, die
    anims_to_import = [
        (os.path.join(KAYKIT_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_General.glb"), [
            ("Idle_A", "idle"),
            ("Hit_A", "hit"),
            ("Death_A", "die"),
        ]),
        (os.path.join(KAYKIT_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_MovementBasic.glb"), [
            ("Walking_A", "walk"),
        ]),
        (os.path.join(ANIMS_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_CombatMelee.glb"), [
            ("Melee_2H_Attack_Slice", "attack"),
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
    print(f"Exported upgraded King to {OUTPUT_GLB}")

if __name__ == "__main__":
    build_king()
