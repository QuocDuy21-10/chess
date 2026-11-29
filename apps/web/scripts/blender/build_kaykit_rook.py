"""
Builds the upgraded Stylized Rook (Heavy Warden) model from KayKit modular assets:
- Character: KayKit Knight in heavy plate
- Left hand: shield_square_color (large tower fortress shield with team-color field)
- Right hand: Spiked heavy flanged mace
- Clips: idle, walk, attack (heavy chop/bash), hit, die (heavy armored death)
"""
import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
KAYKIT_DIR = os.path.join(BASE_DIR, "assets-src/kaykit/KayKit_Adventurers_2.0_FREE")
ANIMS_DIR = os.path.join(BASE_DIR, "assets-src/kaykit-anims/KayKit_Character_Animations_1.1")
OUTPUT_GLB = os.path.join(BASE_DIR, "assets-src/living/rook-upgraded.glb")

def build_rook():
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

    # 3. Import and attach tower shield (shield_square_color) to left hand
    shield_path = os.path.join(KAYKIT_DIR, "Assets/gltf/shield_square_color.gltf")
    bpy.ops.import_scene.gltf(filepath=shield_path)
    shield = bpy.data.objects.get("shield_square_color")
    if shield:
        shield.parent = rig
        shield.parent_type = 'BONE'
        shield.parent_bone = 'handslot.l'
        shield.rotation_euler = (0, 0, math.pi)
        shield.location = (0, 0, 0)

    # 4. Create and attach heavy flanged mace to right hand
    mace_mesh = bpy.data.meshes.new("Mace")
    bm = bmesh.new()

    # Mace haft (handle)
    haft = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=8,
        radius1=0.045,
        radius2=0.045,
        depth=1.1
    )
    bmesh.ops.translate(bm, vec=(0, 0, 0.4), verts=haft['verts'])

    # Pommel (counterweight at base)
    pommel = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.08)
    bmesh.ops.translate(bm, vec=(0, 0, -0.15), verts=pommel['verts'])

    # Mace central head
    head = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=8,
        radius1=0.10,
        radius2=0.07,
        depth=0.35
    )
    bmesh.ops.translate(bm, vec=(0, 0, 0.85), verts=head['verts'])

    # Flanges / Spikes around the head (6 flanges)
    for i in range(6):
        angle = i * (math.pi / 3)
        flange = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.04, 0.16, 0.28), verts=flange['verts'])
        bmesh.ops.translate(bm, vec=(0, 0.11, 0.85), verts=flange['verts'])
        bmesh.ops.rotate(bm, cent=(0, 0, 0.85), matrix=Matrix.Rotation(angle, 3, 'Z'), verts=flange['verts'])

    # Top spike
    top_spike = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=6,
        radius1=0.05,
        radius2=0.005,
        depth=0.18
    )
    bmesh.ops.translate(bm, vec=(0, 0, 1.10), verts=top_spike['verts'])

    bm.to_mesh(mace_mesh)
    bm.free()

    mace_obj = bpy.data.objects.new("Mace", mace_mesh)
    bpy.context.scene.collection.objects.link(mace_obj)
    mat = bpy.data.materials.get("knight")
    if mat:
        mace_obj.data.materials.append(mat)

    # UV mapping: haft=wood/leather, head & flanges=steel, pommel & collar=gold
    uv_layer = mace_mesh.uv_layers.new(name="UVMap")
    for loop in mace_mesh.loops:
        z = mace_mesh.vertices[loop.vertex_index].co.z
        if z < 0.0:  # Pommel -> gold
            uv_layer.data[loop.index].uv = (0.78, 0.78)
        elif z > 0.65:  # Mace head & flanges -> steel
            uv_layer.data[loop.index].uv = (0.50, 0.60)
        else:  # Haft -> leather/wood
            uv_layer.data[loop.index].uv = (0.65, 0.70)

    mace_obj.parent = rig
    mace_obj.parent_type = 'BONE'
    mace_obj.parent_bone = 'handslot.r'
    mace_obj.location = (0, 0, -0.1)
    mace_obj.rotation_euler = (0, 0, 0)

    # 5. Import and transfer animations: idle, walk, attack, hit, die
    anims_to_import = [
        (os.path.join(KAYKIT_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_General.glb"), [
            ("Idle_B", "idle"),
            ("Hit_B", "hit"),
            ("Death_B", "die"),
        ]),
        (os.path.join(KAYKIT_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_MovementBasic.glb"), [
            ("Walking_B", "walk"),
        ]),
        (os.path.join(ANIMS_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_CombatMelee.glb"), [
            ("Melee_1H_Attack_Chop", "attack"),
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
    print(f"Exported upgraded Rook to {OUTPUT_GLB}")

if __name__ == "__main__":
    build_rook()
