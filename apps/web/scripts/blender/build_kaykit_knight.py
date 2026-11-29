"""
Builds the upgraded Stylized Knight (Mounted Knight) model:
- Rider: KayKit Knight seated astride the horse in full plate armor
- Weapon: Tournament jousting lance with conical handguard and steel spearhead
- Mount: Stylized armored warhorse with caparison, saddle, bridle and mane
- Clips: the rider's KayKit clips, astride; the horse bobs as it walks, rears when hit and topples when it dies
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector, Euler

sys.path.append(os.path.dirname(__file__))
import kaykit  # noqa: E402

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
KAYKIT_DIR = os.path.join(BASE_DIR, "assets-src/kaykit/KayKit_Adventurers_2.0_FREE")
ANIMS_DIR = os.path.join(BASE_DIR, "assets-src/kaykit-anims/KayKit_Character_Animations_1.1")
OUTPUT_GLB = os.path.join(BASE_DIR, "assets-src/living/knight-upgraded.glb")

SADDLE = 0.64  # how far the rider's hips rise to sit on the horse
# Where each leg bone points while astride, for the left side (+X); the horse's front is -Y.
LEGS = {"upperleg": (0.9, -0.42, -0.2), "lowerleg": (0.12, 0.05, -1.0), "foot": (0.1, -0.85, -0.4)}


def seat(rig, action, clip):
    """Rewrites a clip made for a man on foot: the rider stays astride, and the horse acts the clip with him."""
    scene = bpy.context.scene
    rig.animation_data.action = action
    if action.slots:
        rig.animation_data.action_slot = action.slots[0]
    start, end = (int(round(f)) for f in action.frame_range)
    bones = rig.pose.bones
    # Read every frame before writing any: a new key would change what the next frame reads.
    poses = []
    for frame in range(start, end + 1):
        scene.frame_set(frame)
        poses.append({b.name: b.matrix_basis.copy() for b in bones})
    for index, frame in enumerate(range(start, end + 1)):
        t = index / max(end - start, 1)
        scene.frame_set(frame)
        rig.animation_data.action = None
        # Walking and dying, the rider holds the first pose (the lance upright, then still) while the horse moves.
        for name, basis in poses[0 if clip in ("walk", "die") else index].items():
            bones[name].matrix_basis = basis
        angle, axis, lift = 0.0, "X", 0.0
        if clip == "die":
            fall = min(t / 0.7, 1.0) ** 2
            angle, axis, lift = 82 * fall, "Y", 0.36 * fall
        elif clip == "hit":
            angle = -16 * math.sin(math.pi * t)  # rears
        elif clip == "walk":
            lift = 0.07 * abs(math.sin(2 * math.pi * t))
        root = bones["root"]
        rest = root.bone.matrix_local
        root.matrix = Matrix.Translation((0, 0, lift)) @ Matrix.Rotation(math.radians(angle), 4, axis) @ rest
        bpy.context.view_layer.update()
        hips = bones["hips"]
        hips.location = (0, SADDLE, 0)  # the hips bone's Y is up; the clip's own hip travel would sink him
        bpy.context.view_layer.update()
        for side, mirror in (("l", 1), ("r", -1)):
            for part, (x, y, z) in LEGS.items():
                bone = bones[f"{part}.{side}"]
                rest = bone.bone.matrix_local.to_3x3()
                wanted = root.matrix.to_3x3() @ root.bone.matrix_local.to_3x3().inverted() @ Vector((x * mirror, y, z)).normalized()
                turn = rest.col[1].rotation_difference(wanted)
                bone.matrix = Matrix.Translation(bone.head) @ (turn.to_matrix() @ rest).to_4x4()
                bpy.context.view_layer.update()
        keyed = {b.name: b.matrix_basis.copy() for b in bones}
        rig.animation_data.action = action
        if action.slots:
            rig.animation_data.action_slot = action.slots[0]
        for name, basis in keyed.items():
            bone = bones[name]
            bone.matrix_basis = basis
            bone.keyframe_insert("location", frame=frame)
            rotation = "rotation_quaternion" if bone.rotation_mode == "QUATERNION" else "rotation_euler"
            bone.keyframe_insert(rotation, frame=frame)
    print(f"Seated clip: {clip}")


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

    # 4. The warhorse, modelled under the rider; it moves with the root bone
    horse = kaykit.Parts()
    coat, dark, cloth, leather, gold = (6, 0), (2, 0), (0, 1), (5, 1), (4, 1)
    horse.box((0, 0.1, 0.72), (0.8, 1.42, 0.52), coat, bevel=0.16)
    horse.box((0, 0.14, 0.64), (0.9, 1.1, 0.46), cloth, bevel=0.07)  # caparison, in the team's colour
    horse.box((0, 0.08, 0.99), (0.6, 0.5, 0.1), leather, bevel=0.03)  # saddle
    horse.box((0, -0.62, 1.07), (0.42, 0.46, 0.76), coat, tilt=32, bevel=0.12)  # neck
    horse.box((0, -0.46, 1.22), (0.14, 0.16, 0.74), dark, tilt=32, bevel=0.04)  # mane
    horse.box((0, -0.96, 1.4), (0.46, 0.6, 0.4), coat, tilt=22, bevel=0.12)  # head
    horse.box((0, -1.2, 1.3), (0.38, 0.18, 0.32), dark, tilt=22, bevel=0.06)  # muzzle
    horse.box((0, -1.04, 1.37), (0.49, 0.07, 0.43), gold, tilt=22, bevel=0.02)  # bridle
    for x in (-0.23, 0.23):
        horse.box((x, -1.0, 1.5), (0.03, 0.08, 0.08), dark, bevel=0)  # eyes
        horse.cone((x * 0.7, -0.78, 1.66), 0.08, 0.005, 0.24, coat, segments=4)  # ears
        for y in (-0.4, 0.58):
            horse.box((x * 1.2, y, 0.3), (0.23, 0.24, 0.5), coat, bevel=0.05)  # legs
            horse.box((x * 1.2, y - 0.02, 0.06), (0.26, 0.29, 0.12), dark, bevel=0.03)  # hooves
    horse.box((0, 0.93, 0.66), (0.22, 0.22, 0.64), dark, tilt=32, bevel=0.1)  # tail
    kaykit.follow(horse.object("Horse", "knight"), rig, "root")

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
    for name in sorted(target_action_names):
        seat(rig, bpy.data.actions[name], name)
    rig.animation_data.action = None
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()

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
