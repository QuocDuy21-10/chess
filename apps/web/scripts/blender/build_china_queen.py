"""
The queen: a Han empress in a layered deep robe (shenyi) with the crossed collar and wide sleeves, a Han-purple sash,
her hair in a high bun with two jade pins. The outer robe wears the team's colour. She moves like the Đại Việt queen,
sweeping her sleeve where that one sweeps her fan: a ribbon of light streams out / raises a hand before her face /
sinks to her knees.

Run: npm run china queen
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Vector  # noqa: E402

import heroic as E  # noqa: E402
from build_china_pawn import human  # noqa: E402
from build_daiviet_queen import CLIPS, guard, robe, stroke_of_light  # noqa: E402
from heroic import H, UP, pbone  # noqa: E402


def high_bun(body, box):
    """Hair drawn up into a high bun, two jade pins crossing through it."""
    eyes, top, mid = box["eyes"], box["top"], box["mid"]

    def keep(c, n, bone):
        return c.z > top - 0.32 and (c.z > eyes.z + 0.05 or (c.y > eyes.y + 0.07 and c.z > eyes.z - 0.1))

    cap = E.shell(body, "Hair", keep, 0.012, lambda c: E.HAIR)
    bun = Vector((0, mid + 0.02, top + 0.06))
    shape = E.Shape()
    shape.cone((0, mid + 0.02, top - 0.005), bun, 0.045, 0.028, E.HAIR, 12, smooth=True)
    shape.ball(bun, (0.04, 0.038, 0.036), E.HAIR, 14, 9)
    for s in (-1, 1):
        along = Vector((s * 0.9, 0, 0.44)).normalized()
        shape.cone(bun - along * 0.08, bun + along * 0.08, 0.007, 0.002, E.JADE, 6)
        shape.ball(bun - along * 0.08, (0.012, 0.012, 0.012), E.JADE, 8, 5)
    return [cap, shape.build("HighBun", H("Head"))]


def build():
    body, rig, eyes = human({"gender": 0.0, "age": 0.4, "muscle": 0.4, "weight": 0.4, "height": 0.58})
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    front = min(v.co.y for v in body.data.vertices if v.co.z > pbone(rig, "Hips").head.z)
    light = stroke_of_light(rig, Vector((0, front - 0.22, pbone(rig, "LeftArm").head.z)))
    E.reset(rig)
    E.join(body, [*robe(body, rig, collar=E.CINNABAR, sash=E.HAN_PURPLE), *high_bun(body, box), light])
    body.name = "HanEmpress"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, (E.EFFECT,)


if __name__ == "__main__":
    E.main(build)
