"""Tests for heroic.py's pure helpers, run inside Blender: npm run heroic:test (from apps/web)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import heroic  # noqa: E402


class Swatches(unittest.TestCase):
    def test_a_swatch_centre_reads_back_as_that_swatch(self):
        for index in range(len(heroic.SWATCHES)):
            self.assertEqual(heroic.swatch_at(*heroic.swatch_uv(index)), index)

    def test_team_faces_move_to_the_second_material(self):
        mesh = bpy.data.meshes.new("t")
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=2, y_segments=1, size=1)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new("t", mesh)
        bpy.context.scene.collection.objects.link(obj)
        heroic.set_uvs(obj, lambda poly: heroic.TEAM if poly.index == 0 else heroic.LINEN)
        heroic.split_team(obj)
        self.assertEqual([p.material_index for p in mesh.polygons], [1, 0])

    def test_the_dai_viet_swatches_follow_egypts(self):
        self.assertEqual(heroic.SWATCHES[heroic.BLACK], "#141414")  # Egypt's last swatch keeps its place
        self.assertEqual([heroic.LACQUER, heroic.IMPERIAL], [13, 20])
        self.assertEqual(heroic.TAN, 21)  # the Đại Việt skin

    def test_the_chinese_swatches_follow_dai_viets(self):
        self.assertEqual(heroic.SWATCHES[heroic.TAN], "#c99367")  # the Đại Việt skin keeps its place
        self.assertEqual([heroic.CINNABAR, heroic.CLAY], [22, 26])
        self.assertEqual([heroic.FAIR, len(heroic.SWATCHES)], [27, 28])  # the Chinese skin


class Shapes(unittest.TestCase):
    def test_a_shape_paints_each_part_and_skins_it(self):
        shape = heroic.Shape()
        shape.box((0, 0, 0), (1, 1, 1), heroic.GOLD)
        shape.ball((2, 0, 0), (0.5, 0.5, 0.5), heroic.LAPIS)
        obj = shape.build("s", "Root")
        uv = obj.data.uv_layers.active.data
        painted = {heroic.swatch_at(*uv[p.loop_start].uv) for p in obj.data.polygons}
        self.assertEqual(painted, {heroic.GOLD, heroic.LAPIS})
        self.assertEqual([g.name for g in obj.vertex_groups], ["Root"])


class Skinning(unittest.TestCase):
    def test_a_garment_can_take_its_weights_from_some_bones_only(self):
        def points(name, groups):
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata([(x, 0, 0) for x, _ in groups], [], [])
            obj = bpy.data.objects.new(name, mesh)
            bpy.context.scene.collection.objects.link(obj)
            for i, (_, bone) in enumerate(groups):
                if bone:
                    (obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)).add([i], 1.0, "REPLACE")
            return obj

        body = points("body", [(0.0, heroic.H("Hips")), (1.0, heroic.H("RightHand"))])
        near_the_hand = points("band", [(0.9, None)])
        heroic.skin_like(near_the_hand, body, heroic.TORSO)
        self.assertEqual([g.name for g in near_the_hand.vertex_groups], [heroic.H("Hips")])


class Quadruped(unittest.TestCase):
    def test_a_quadruped_has_its_bones_and_a_skinned_body(self):
        body, rig = heroic.make_quadruped({"length": 0.66, "leg": 0.46, "front_leg": 0.62, "chest": 0.36, "neck": 0.22,
                                          "head": 0.2, "tail": 0.55})
        self.assertEqual(sorted(b.name for b in rig.data.bones), sorted(heroic.QUADRUPED_BONES))
        self.assertEqual(body.parent, rig)
        self.assertTrue(any(m.type == "ARMATURE" for m in body.modifiers))
        weighted = {g.name for g in body.vertex_groups}
        self.assertTrue({"FrontLeftLower", "BackRightFoot", "Head", "Spine2", "Tail2"} <= weighted)
        self.assertTrue(all(v.groups for v in body.data.vertices), "every vertex follows a bone")

    def test_a_paw_reaches_its_target(self):
        _, rig = heroic.make_quadruped({"length": 0.66, "leg": 0.46, "chest": 0.36, "neck": 0.22, "head": 0.2,
                                       "tail": 0.55})
        top = rig.pose.bones["FrontLeftUpper"].head.copy()
        target = top + heroic.Vector((0, -0.15, -0.3))
        heroic.reach(rig, "FrontLeft", target)
        self.assertLess((rig.pose.bones["FrontLeftLower"].tail - target).length, 0.005)

    def test_a_snout_hangs_from_the_head_only_when_asked(self):
        spec = {"length": 0.66, "leg": 0.46, "chest": 0.36, "neck": 0.22, "head": 0.2, "tail": 0.55}
        _, plain = heroic.make_quadruped(spec)
        self.assertEqual(sorted(b.name for b in plain.data.bones), sorted(heroic.QUADRUPED_BONES))
        body, rig = heroic.make_quadruped({**spec, "snout": (0.45, 0.07, 0.03)})
        chain = [rig.data.bones[n] for n in heroic.SNOUT]
        self.assertEqual([b.parent.name for b in chain], ["Head", "Snout1", "Snout2"])
        self.assertLess(chain[-1].tail_local.z, chain[0].head_local.z - 0.3)  # it hangs down
        self.assertTrue(set(heroic.SNOUT) <= {g.name for g in body.vertex_groups})


class Horse(unittest.TestCase):
    def test_a_horse_stands_square_on_its_hooves(self):
        _, rig = heroic.make_quadruped(heroic.HORSE, colour=heroic.WOOD)
        heroic.stand(rig)
        heroic.update()
        for leg in heroic.LEG_ENDS:
            self.assertAlmostEqual(rig.pose.bones[leg + "Lower"].tail.z, heroic.ANKLE, delta=0.01, msg=leg)


class Mount(unittest.TestCase):
    def test_a_rider_hangs_from_the_seat_bone(self):
        _, rig = heroic.make_quadruped({"length": 0.66, "leg": 0.46, "chest": 0.36, "neck": 0.22, "head": 0.2,
                                        "tail": 0.55})
        rider = bpy.data.objects.new("Rider", bpy.data.armatures.new("Rider"))
        bpy.context.scene.collection.objects.link(rider)
        heroic.activate(rider, "EDIT")
        hips = rider.data.edit_bones.new(heroic.H("Hips"))
        hips.head, hips.tail = (0, 0, 1.0), (0, 0, 1.1)
        heroic.activate(rider, "OBJECT")
        heroic.mount(rig, rider, "Spine2")
        self.assertEqual(rig.data.bones[heroic.H("Hips")].parent.name, "Spine2")


class Statue(unittest.TestCase):
    def test_a_statue_is_one_still_swatch_with_few_triangles(self):
        shape = heroic.Shape()
        shape.ball((0, 0, 1), (0.3, 0.3, 1.0), heroic.TEAM, segments=64, rings=32)
        shape.box((0, 0, 0), (0.5, 0.5, 0.1), heroic.GOLD)
        body = shape.build("Body", "Root")
        before = heroic.tri_count(body)
        statue = heroic.statue(body, heroic.CLAY, 800)
        self.assertLessEqual(heroic.tri_count(statue), 800)
        self.assertEqual(heroic.tri_count(body), before)  # the piece itself is untouched
        self.assertIsNone(statue.parent)
        self.assertEqual([len(statue.modifiers), len(statue.vertex_groups)], [0, 0])
        uv = statue.data.uv_layers.active.data
        self.assertEqual({heroic.swatch_at(*uv[p.loop_start].uv) for p in statue.data.polygons}, {heroic.CLAY})
        self.assertEqual({p.material_index for p in statue.data.polygons}, {0})


class Pair(unittest.TestCase):
    def test_a_pair_of_horses_is_one_rig_the_second_named_b(self):
        body, rig = heroic.pair_horses(0.42)
        self.assertEqual(sorted(b.name for b in rig.data.bones), sorted(heroic.QUADRUPED_BONES + heroic.TWIN))
        for name in heroic.QUADRUPED_BONES:
            parent, twin = rig.data.bones[name].parent, rig.data.bones[name + "B"].parent
            self.assertEqual(twin.name if twin else None, parent.name + "B" if parent else None, name)
        root, root_b = rig.data.bones["Root"].head_local, rig.data.bones["RootB"].head_local
        self.assertAlmostEqual(root.x - root_b.x, 0.42, places=3)
        self.assertAlmostEqual(root.x + root_b.x, 0.0, places=3)  # centred
        self.assertEqual(body.parent, rig)
        self.assertTrue({"FrontLeftUpper", "FrontLeftUpperB", "Head", "HeadB"} <= {g.name for g in body.vertex_groups})

    def test_twin_brings_the_second_horse_into_step(self):
        _, rig = heroic.pair_horses(0.42)
        heroic.horse_rear(rig)
        heroic.twin(rig)
        for name in ("Head", "FrontLeftFoot", "BackRightLower", "Tail2"):
            a, b = rig.pose.bones[name], rig.pose.bones[name + "B"]
            for end in ("head", "tail"):
                gap = getattr(a, end) - getattr(b, end) - Vector((0.42, 0, 0))
                self.assertAlmostEqual(gap.length, 0, places=3, msg=f"{name} {end}")


result = unittest.main(argv=["test_heroic"], exit=False).result
if not result.wasSuccessful():
    raise RuntimeError("heroic tests failed")  # --python-exit-code 1 turns this into exit status 1
