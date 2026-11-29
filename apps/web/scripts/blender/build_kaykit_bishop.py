"""
Builds the upgraded Stylized Bishop (Cleric/Mage) model from KayKit modular assets:
- Character: KayKit Mage with robes, cowl/hat and white beard
- Right hand: staff (magic golden/wood staff with gem)
- Texture: mage_texture with magenta team-color cloth for real-time shader recoloring
- Clips: idle, walk, attack (magic shoot), hit, die
"""
import math
import os
import bpy
from mathutils import Matrix, Vector

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
KAYKIT_DIR = os.path.join(BASE_DIR, "assets-src/kaykit/KayKit_Adventurers_2.0_FREE")
ANIMS_DIR = os.path.join(BASE_DIR, "assets-src/kaykit-anims/KayKit_Character_Animations_1.1")
OUTPUT_GLB = os.path.join(BASE_DIR, "assets-src/living/bishop-upgraded.glb")

def build_bishop():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # 1. Import Mage base character
    mage_path = os.path.join(KAYKIT_DIR, "Characters/gltf/Mage.glb")
    bpy.ops.import_scene.gltf(filepath=mage_path)

    rig = bpy.data.objects.get("Rig_Medium")
    assert rig is not None, "Rig_Medium not found"

    for o in list(bpy.data.objects):
        if o.name in ["Camera", "Cube", "Light", "Icosphere"]:
            bpy.data.objects.remove(o, do_unlink=True)

    # 2. Update mage material with magenta texture so team recoloring works
    magenta_tex_path = os.path.join(BASE_DIR, "assets-src/kaykit/mage_texture_magenta.png")
    if os.path.exists(magenta_tex_path):
        tex_img = bpy.data.images.load(magenta_tex_path)
        tex_img.name = "mage_texture"
        mat = bpy.data.materials.get("mage")
        if mat and mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type == "TEX_IMAGE":
                    node.image = tex_img

    # 3. Import and attach staff to right hand
    staff_path = os.path.join(KAYKIT_DIR, "Assets/gltf/staff.gltf")
    bpy.ops.import_scene.gltf(filepath=staff_path)
    staff = bpy.data.objects.get("staff")
    if staff:
        staff.parent = rig
        staff.parent_type = 'BONE'
        staff.parent_bone = 'handslot.r'
        staff.location = (0, 0, -0.2)
        staff.rotation_euler = (0, 0, 0)

    # 4. Import and transfer animations: idle, walk, attack, hit, die
    anims_to_import = [
        (os.path.join(KAYKIT_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_General.glb"), [
            ("Idle_A", "idle"),
            ("Hit_A", "hit"),
            ("Death_A", "die"),
        ]),
        (os.path.join(KAYKIT_DIR, "Animations/gltf/Rig_Medium/Rig_Medium_MovementBasic.glb"), [
            ("Walking_A", "walk"),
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

    # 5. Export optimized GLB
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
    print(f"Exported upgraded Bishop to {OUTPUT_GLB}")

if __name__ == "__main__":
    build_bishop()
