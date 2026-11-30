"""Tests for egypt.py's pure helpers, run inside Blender: npm run egypt:test (from apps/web)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh  # noqa: E402
import bpy  # noqa: E402

import egypt  # noqa: E402


class Swatches(unittest.TestCase):
    def test_a_swatch_centre_reads_back_as_that_swatch(self):
        for index in range(len(egypt.SWATCHES)):
            self.assertEqual(egypt.swatch_at(*egypt.swatch_uv(index)), index)

    def test_team_faces_move_to_the_second_material(self):
        mesh = bpy.data.meshes.new("t")
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=2, y_segments=1, size=1)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new("t", mesh)
        bpy.context.scene.collection.objects.link(obj)
        egypt.set_uvs(obj, lambda poly: egypt.TEAM if poly.index == 0 else egypt.LINEN)
        egypt.split_team(obj)
        self.assertEqual([p.material_index for p in mesh.polygons], [1, 0])


class Shapes(unittest.TestCase):
    def test_a_shape_paints_each_part_and_skins_it(self):
        shape = egypt.Shape()
        shape.box((0, 0, 0), (1, 1, 1), egypt.GOLD)
        shape.ball((2, 0, 0), (0.5, 0.5, 0.5), egypt.LAPIS)
        obj = shape.build("s", "Root")
        uv = obj.data.uv_layers.active.data
        painted = {egypt.swatch_at(*uv[p.loop_start].uv) for p in obj.data.polygons}
        self.assertEqual(painted, {egypt.GOLD, egypt.LAPIS})
        self.assertEqual([g.name for g in obj.vertex_groups], ["Root"])


result = unittest.main(argv=["test_egypt"], exit=False).result
if not result.wasSuccessful():
    raise RuntimeError("egypt tests failed")  # --python-exit-code 1 turns this into exit status 1
