"""
The pawn: a Trần foot soldier, as in the wars against the Yuan. Head wrap, short fitted tunic, trousers rolled below
the knee, barefoot; a long spear and a round rattan shield whose face, with the belt, wears the team's colour. He
moves like the Egyptian spearman: thrust / back behind the shield / falls sideways. No tattoo (spec, decision 5).

Run: npm run daiviet pawn
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Vector  # noqa: E402

import heroic as E  # noqa: E402
from build_egypt_pawn import fall_sideways, guard, hit, idle_breath, thrust, windup  # noqa: E402
from heroic import H, UP, pbone  # noqa: E402


def human(macro):
    """A Đại Việt figure: an MPFB 2 human with mostly Asian features and the Đại Việt skin. Returns (body, rig, eyes)."""
    body, rig = E.make_human({**macro, "race": {"african": 0.0, "asian": 0.9, "caucasian": 0.1}})
    return body, rig, E.finish_body(body, E.TAN)


def head_wrap(body, box):
    """A dark cloth wound round the head, its knot at the back."""
    eyes = box["eyes"]

    def scalp(c, n, bone):
        return c.z > box["top"] - 0.30 and (c.z > eyes.z + 0.03 or (c.y > eyes.y + 0.075 and c.z > eyes.z - 0.07))

    wrap = E.shell(body, "HeadWrap", scalp, 0.016, lambda c: E.BLACK_LACQUER)
    knot = E.Shape()
    knot.ball((0, eyes.y + 0.17, eyes.z + 0.03), (0.045, 0.04, 0.04), E.BLACK_LACQUER)
    return [wrap, knot.build("Knot", H("Head"))]


def tunic(body, rig):
    """A short fitted tunic with short sleeves, down to the hips."""
    hips = pbone(rig, "Hips").head.z
    keep = lambda c, n, bone: bone in E.TORSO + ("LeftArm", "RightArm") and c.z > hips - 0.1  # noqa: E731
    return E.shell(body, "Tunic", keep, 0.016, lambda c: E.ROBE)


def trousers(body, rig):
    """Trousers rolled just below the knee."""
    knee = pbone(rig, "LeftLeg").head.z
    keep = lambda c, n, bone: bone in ("Hips", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg") and c.z > knee - 0.06  # noqa: E731
    return E.shell(body, "Trousers", keep, 0.009, lambda c: E.BLACK_LACQUER)


def belt(body, rig):
    """A cloth belt in the team's colour."""
    z_top = pbone(rig, "Hips").head.z + 0.1
    return E.drape(body, rig, "Belt", z_top, z_top - 0.08, lambda r, s: E.TEAM, margin=0.032, flare=0.0)  # outside the tunic


def shield(rig):
    """A round rattan shield, its face in the team's colour, a bronze boss in the middle. Faces forward from the left
    hand."""
    grip = E.grip_point(rig, "Left")
    centre = grip + E.FORWARD * 0.09 + UP * 0.02
    r, depth = 0.3, 0.035
    at = [Vector((centre.x + math.cos(a) * r, centre.y, centre.z + math.sin(a) * r))
          for a in (2 * math.pi * k / 20 for k in range(20))]
    shape = E.Shape()
    shape.slab(at, E.FORWARD, depth, E.RATTAN)
    inner = [centre + (p - centre) * 0.84 + E.FORWARD * 0.006 for p in at]
    shape.slab(inner, E.FORWARD, 0.006, E.TEAM)
    shape.ball(centre + E.FORWARD * 0.03, (0.05, 0.03, 0.05), E.BRONZE)
    shape.cone(grip - UP * 0.07, grip + UP * 0.07, 0.014, 0.014, E.WOOD)  # the handle in the fist
    for end in (-0.07, 0.07):
        shape.cone(grip + UP * end, Vector((grip.x, centre.y, grip.z + end)), 0.012, 0.012, E.WOOD)
    return shape.build("Shield", H("LeftHand"))


def spear(rig):
    """An upright spear: wooden shaft, a red tassel under the bronze leaf blade, gripped by the right hand."""
    grip = E.grip_point(rig, "Right")
    x, y = grip.x, grip.y
    bottom, top = 0.03, 2.0
    shape = E.Shape()
    shape.cone((x, y, bottom + 0.05), (x, y, top - 0.26), 0.018, 0.015, E.WOOD)
    shape.cone((x, y, bottom), (x, y, bottom + 0.05), 0.022, 0.022, E.BRONZE)
    shape.ball((x, y, top - 0.3), (0.04, 0.04, 0.06), E.LACQUER)  # the tassel
    shape.cone((x, y, top - 0.28), (x, y, top - 0.24), 0.024, 0.018, E.BRONZE)
    shape.cone((x, y, top - 0.24), (x, y, top), 0.065, 0.004, E.BRONZE, 6, squash=0.25)  # leaf blade
    return shape.build("Spear", H("RightHand"))


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": E.walk_clip(),
    "attack": (0.7, [(0.0, E.REST), (0.35, windup), (0.6, thrust), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, hit), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, E.buckle), (1.0, E.grounded(fall_sideways))]),
}


def build():
    body, rig, eyes = human({"gender": 1.0, "age": 0.45, "muscle": 0.7, "weight": 0.4, "height": 0.5})
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    E.join(body, [tunic(body, rig), trousers(body, rig), belt(body, rig), *head_wrap(body, box), shield(rig),
                  spear(rig)])
    body.name = "TranFootSoldier"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, ()


if __name__ == "__main__":
    E.main(build)
