"""
Builds the upgraded Stylized Pawn model from KayKit modular assets:
- Character: KayKit Knight (proper humanoid topology & rigged armature)
- Texture: knight_texture with magenta team-color cloth for real-time shader recoloring
- Left hand: shield_round_color (round shield with gold trim and team-color field)
- Right hand: Stylized spear (wood shaft, gold collar, steel spearhead)
- Clips: idle, walk, attack, hit, die (from KayKit animation sets)
"""
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
KAYKIT_DIR = os.path.join(BASE_DIR, "assets-src/kaykit/KayKit_Adventurers_2.0_FREE")
ANIMS_DIR = os.path.join(BASE_DIR, "assets-src/kaykit-anims/KayKit_Character_Animations_1.1")
OUTPUT_GLB = os.path.join(BASE_DIR, "assets-src/living/pawn-upgraded.glb")

def build_pawn():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # 1. Import Knight base character
    knight_path = os.path.join(KAYKIT_DIR, "Characters/gltf/Knight.glb")
    bpy.ops.import_scene.gltf(filepath=knight_path)

    rig = bpy.data.objects.get("Rig_Medium")
    assert rig is not None, "Rig_Medium not found"

    # Remove default scene garbage if any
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

    # 3. Import and attach round shield to left hand slot
    shield_path = os.path.join(KAYKIT_DIR, "Assets/gltf/shield_round_color.gltf")
    bpy.ops.import_scene.gltf(filepath=shield_path)
    shield = bpy.data.objects.get("shield_round_color")
    if shield:
        shield.parent = rig
        shield.parent_type = 'BONE'
        shield.parent_bone = 'handslot.l'
        shield.location = (0, 0, 0)
        shield.rotation_euler = (0, 0, 0)

    # 4. Create and attach stylized spear to right hand slot
    spear_mesh = bpy.data.meshes.new("Spear")
    bm = bmesh.new()

    shaft = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=10,
        radius1=0.035,
        radius2=0.035,
        depth=2.2
    )
    bmesh.ops.translate(bm, vec=(0, 0, 0.6), verts=shaft['verts'])

    head = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=6,
        radius1=0.10,
        radius2=0.005,
        depth=0.55
    )
    bmesh.ops.translate(bm, vec=(0, 0, 1.95), verts=head['verts'])
    for v in head['verts']:
        v.co.x *= 0.35

    collar = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=10,
        radius1=0.055,
        radius2=0.055,
        depth=0.08
    )
    bmesh.ops.translate(bm, vec=(0, 0, 1.68), verts=collar['verts'])

    bm.to_mesh(spear_mesh)
    bm.free()

    spear_obj = bpy.data.objects.new("Spear", spear_mesh)
    bpy.context.scene.collection.objects.link(spear_obj)
    mat = bpy.data.materials.get("knight")
    if mat:
        spear_obj.data.materials.append(mat)

    # Assign UVs to map to knight_texture regions (shaft=wood, head=steel, collar=gold)
    uv_layer = spear_mesh.uv_layers.new(name="UVMap")
    mesh_loops = spear_mesh.loops
    for loop in mesh_loops:
        z = spear_mesh.vertices[loop.vertex_index].co.z
        if z > 1.7:  # Spearhead -> steel
            uv_layer.data[loop.index].uv = (0.50, 0.60)
        elif z > 1.6:  # Collar -> gold
            uv_layer.data[loop.index].uv = (0.78, 0.78)
        else:  # Shaft -> wood
            uv_layer.data[loop.index].uv = (0.65, 0.70)

    spear_obj.parent = rig
    spear_obj.parent_type = 'BONE'
    spear_obj.parent_bone = 'handslot.r'
    spear_obj.location = (0, 0, -0.4)
    spear_obj.rotation_euler = (0, 0, 0)

    # 5. Import and transfer animations
    # We need: idle, walk, attack, hit, die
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
            ("Melee_1H_Attack_Stab", "attack"),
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

    # Clean up imported dummy meshes and temporary armatures from anim files
    for o in list(bpy.data.objects):
        if "Mannequin" in o.name:
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.type == "ARMATURE" and o != rig:
            bpy.data.objects.remove(o, do_unlink=True)

    # Remove all actions EXCEPT the 5 target actions
    for action in list(bpy.data.actions):
        if action.name not in target_action_names:
            bpy.data.actions.remove(action)
        else:
            action.use_fake_user = True
            print(f"Keeping target action: {action.name}")

    if rig.animation_data is None:
        rig.animation_data_create()
    
    # Do NOT leave active action pinned so all 5 actions are exported cleanly as ACTIONS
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
    print(f"Exported upgraded Pawn to {OUTPUT_GLB}")

if __name__ == "__main__":
    build_pawn()
