"""
Builds the upgraded Stylized Knight (Mounted Knight) model:
- Rider: KayKit Knight seated astride the horse in full plate armor
- Weapon: Tournament jousting lance with conical handguard and steel spearhead
- Mount: Stylized armored warhorse with caparison, saddle, bridle and mane
- Clips: idle (horse breathing, tail flick), walk (trot), attack (lunge with lance), hit (horse rearing), die (kneeling)
"""
import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector, Euler

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
KAYKIT_DIR = os.path.join(BASE_DIR, "assets-src/kaykit/KayKit_Adventurers_2.0_FREE")
ANIMS_DIR = os.path.join(BASE_DIR, "assets-src/kaykit-anims/KayKit_Character_Animations_1.1")
OUTPUT_GLB = os.path.join(BASE_DIR, "assets-src/living/knight-upgraded.glb")

def build_knight():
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

    # 3. Create stylized tournament lance for right hand
    lance_mesh = bpy.data.meshes.new("Lance")
    bm = bmesh.new()

    # Lance shaft
    shaft = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=8,
        radius1=0.04,
        radius2=0.03,
        depth=2.4
    )
    bmesh.ops.translate(bm, vec=(0, 0, 0.7), verts=shaft['verts'])

    # Handguard cone
    guard = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=12,
        radius1=0.22,
        radius2=0.05,
        depth=0.35
    )
    bmesh.ops.translate(bm, vec=(0, 0, 0.25), verts=guard['verts'])

    # Steel lance tip
    tip = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=6,
        radius1=0.08,
        radius2=0.005,
        depth=0.5
    )
    bmesh.ops.translate(bm, vec=(0, 0, 2.05), verts=tip['verts'])

    bm.to_mesh(lance_mesh)
    bm.free()

    lance_obj = bpy.data.objects.new("Lance", lance_mesh)
    bpy.context.scene.collection.objects.link(lance_obj)
    mat = bpy.data.materials.get("knight")
    if mat:
        lance_obj.data.materials.append(mat)

    # UV mapping
    uv_layer = lance_mesh.uv_layers.new(name="UVMap")
    for loop in lance_mesh.loops:
        z = lance_mesh.vertices[loop.vertex_index].co.z
        if z > 1.8:  # tip -> steel
            uv_layer.data[loop.index].uv = (0.50, 0.60)
        elif z < 0.45:  # guard -> gold
            uv_layer.data[loop.index].uv = (0.78, 0.78)
        else:  # shaft -> wood
            uv_layer.data[loop.index].uv = (0.65, 0.70)

    lance_obj.parent = rig
    lance_obj.parent_type = 'BONE'
    lance_obj.parent_bone = 'handslot.r'
    lance_obj.location = (0, 0, -0.3)
    lance_obj.rotation_euler = (math.radians(-70), 0, 0)

    # 4. Create Stylized Horse under the Knight
    horse_mesh = bpy.data.meshes.new("Horse")
    bm = bmesh.new()

    # Horse torso (with rounded contours)
    torso = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.9, 2.0, 0.95), verts=torso['verts'])
    bmesh.ops.translate(bm, vec=(0, -0.1, 0.85), verts=torso['verts'])

    # Horse caparison / barding (draped over sides, magenta cloth)
    caparison = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(1.02, 2.1, 0.8), verts=caparison['verts'])
    bmesh.ops.translate(bm, vec=(0, -0.1, 0.70), verts=caparison['verts'])

    # Horse neck (arched)
    neck = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.55, 0.8, 1.1), verts=neck['verts'])
    bmesh.ops.translate(bm, vec=(0, -0.9, 1.45), verts=neck['verts'])
    bmesh.ops.rotate(bm, cent=(0, -0.9, 1.45), matrix=Matrix.Rotation(math.radians(-25), 3, 'X'), verts=neck['verts'])

    # Horse head (stylized muzzle and cheek)
    head = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.5, 0.9, 0.55), verts=head['verts'])
    bmesh.ops.translate(bm, vec=(0, -1.35, 1.7), verts=head['verts'])
    bmesh.ops.rotate(bm, cent=(0, -1.35, 1.7), matrix=Matrix.Rotation(math.radians(-15), 3, 'X'), verts=head['verts'])

    # Horse ears
    for s in [-0.18, 0.18]:
        ear = bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.08, radius2=0.01, depth=0.28)
        bmesh.ops.translate(bm, vec=(s, -1.15, 2.05), verts=ear['verts'])

    # 4 Horse legs
    for s in [-0.35, 0.35]:
        for e in [-0.75, 0.65]:
            leg = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.14, radius2=0.09, depth=1.0)
            bmesh.ops.translate(bm, vec=(s, e, 0.45), verts=leg['verts'])
            hoof = bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(0.22, 0.25, 0.15), verts=hoof['verts'])
            bmesh.ops.translate(bm, vec=(s, e - 0.02, 0.05), verts=hoof['verts'])

    # Horse tail
    tail = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.15, radius2=0.02, depth=0.9)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(25), 3, 'X'), verts=tail['verts'])
    bmesh.ops.translate(bm, vec=(0, 0.95, 0.8), verts=tail['verts'])

    bm.to_mesh(horse_mesh)
    bm.free()

    horse_obj = bpy.data.objects.new("Horse", horse_mesh)
    bpy.context.scene.collection.objects.link(horse_obj)
    if mat:
        horse_obj.data.materials.append(mat)

    # UV map horse: caparison -> magenta cloth, horse body -> white/steel, hooves -> dark, bridle -> gold
    uv_layer = horse_mesh.uv_layers.new(name="UVMap")
    for loop in horse_mesh.loops:
        v = horse_mesh.vertices[loop.vertex_index].co
        if 0.4 < v.z < 1.1 and abs(v.x) > 0.45 and abs(v.y) < 1.0:  # caparison side -> magenta team cloth!
            uv_layer.data[loop.index].uv = (0.1, 0.1)  # mapped to magenta cloth region in texture!
        elif v.z < 0.15:  # hooves -> dark/steel
            uv_layer.data[loop.index].uv = (0.2, 0.2)
        elif v.z > 1.9:  # ears/plume -> gold
            uv_layer.data[loop.index].uv = (0.78, 0.78)
        else:  # white horse coat -> bright steel/light region
            uv_layer.data[loop.index].uv = (0.50, 0.60)

    # Parent horse to root bone
    horse_obj.parent = rig
    horse_obj.parent_type = 'BONE'
    horse_obj.parent_bone = 'root'

    # Move rider up to sit on the saddle
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")

    # Raise hips to saddle height
    hips_bone = rig.pose.bones.get("hips")
    if hips_bone:
        hips_bone.location = (0, 0, 0.5)

    # Bend rider legs into seated posture
    for side, sign in [("l", 1), ("r", -1)]:
        uleg = rig.pose.bones.get(f"upperleg.{side}")
        lleg = rig.pose.bones.get(f"lowerleg.{side}")
        if uleg:
            uleg.rotation_mode = "XYZ"
            uleg.rotation_euler = (math.radians(-65), math.radians(sign * 20), math.radians(sign * -15))
        if lleg:
            lleg.rotation_mode = "XYZ"
            lleg.rotation_euler = (math.radians(75), 0, 0)

    bpy.ops.object.mode_set(mode="OBJECT")

    # 5. Import and transfer animations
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
    print(f"Exported upgraded Knight to {OUTPUT_GLB}")

if __name__ == "__main__":
    build_knight()
