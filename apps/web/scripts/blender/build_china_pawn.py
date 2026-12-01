"""
The pawn: a Qin infantryman as the terracotta army shows him in its original paint. Topknot on the right of the crown,
a knee-length robe whose sleeves and skirt wear the team's colour, lamellar armour laced in red, green leggings,
square-toed shoes, a scarf, a moustache and chin beard, and a halberd (ji). He moves like the Egyptian spearman (as the Đại Việt pawn does): thrust / back
on guard / falls sideways; his left hand is empty, as the terracotta infantry's.

The build also writes the statue the Chinese half of the courtyard repeats: this pawn standing, in bare clay.

Run: npm run china pawn  -> assets-src/china/pawn.glb, statue.glb, and renders in assets-src/china/renders/pawn/
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Vector  # noqa: E402

import heroic as E  # noqa: E402
from build_daiviet_knight import FEET, armour  # noqa: E402
from build_daiviet_pawn import CLIPS, guard  # noqa: E402
from heroic import H, UP, pbone  # noqa: E402

RACE = {"african": 0.0, "asian": 0.9, "caucasian": 0.1}  # Đại Việt's mix, with a fairer skin (the owner's choice)
QIN_ARMOUR = (E.BLACK_LACQUER, E.CINNABAR)  # dark lacquered plates, red lacing
STATUE_TRIS = 3000  # up to 56 statues stand in a game


def human(macro):
    """A Chinese figure: an MPFB 2 human of RACE with the FAIR skin. Returns (body, rig, eyes)."""
    return E.human(macro, RACE, E.FAIR)


def scalp(body, box):
    """Hair over the whole crown, combed up into the knot: from a hairline on the forehead to the nape."""
    eyes = box["eyes"]

    def keep(c, n, bone):
        return c.z > box["top"] - 0.30 and (c.z > eyes.z + 0.065 or (c.y > eyes.y + 0.08 and c.z > eyes.z - 0.07))

    return E.shell(body, "Hair", keep, 0.008, lambda c: E.HAIR)


def topknot(box):
    """The Qin soldier's topknot, on the right of the crown (his right is -x), tied with a red cord."""
    knot = Vector((-0.045, box["mid"] + 0.015, box["top"] + 0.012))
    shape = E.Shape()
    shape.ball(knot, (0.04, 0.045, 0.038), E.HAIR)
    shape.torus(knot - UP * 0.025, 0.03, 0.007, E.CINNABAR, segments=12, sides=4)
    return shape.build("Topknot", H("Head"))


def whiskers(body, box):
    """A drooping moustache and a pointed chin beard, as many terracotta soldiers wear."""
    eyes = box["eyes"]
    face = E.torso_surface(body, bones=("Head",))

    def on_face(x, z):  # a point just off the skin
        hit = face.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))[0]
        return Vector((x, hit.y - 0.004, z))

    shape = E.Shape()
    mouth = eyes.z - 0.066
    for s in (-1, 1):
        middle, bend, tip = on_face(s * 0.003, mouth + 0.004), on_face(s * 0.022, mouth), on_face(s * 0.036, mouth - 0.02)
        shape.cone(middle, bend, 0.005, 0.004, E.HAIR, 6)
        shape.cone(bend, tip, 0.004, 0.001, E.HAIR, 6)
    chin = on_face(0, eyes.z - 0.1)
    shape.cone(chin, chin + Vector((0, -0.006, -0.04)), 0.012, 0.002, E.HAIR, 8, squash=1.4)
    return shape.build("Whiskers", H("Head"))


def robe(body, rig):
    """The robe under the armour, in the team's colour: sleeves to the wrists and a skirt to the knees. The thighs wear
    it too, so a leg pushing through the skirt shows no skin."""
    sleeves = E.shell(body, "Sleeves", lambda c, n, bone: bone in ("LeftForeArm", "RightForeArm"), 0.012,
                      lambda c: E.TEAM)
    hips, knee = pbone(rig, "Hips").head.z, pbone(rig, "LeftLeg").head.z
    # outside the armour, hiding its cut lower edge
    skirt = E.drape(body, rig, "Skirt", hips + 0.06, knee - 0.02, lambda r, s: E.TEAM, margin=0.03)
    thighs = E.shell(body, "Thighs", lambda c, n, bone: bone in ("Hips", "LeftUpLeg", "RightUpLeg") and c.z < hips - 0.08,
                     0.008, lambda c: E.TEAM)
    return [sleeves, skirt, thighs]


def scarf(rig):
    """The soldier's neck scarf, which also hides the armour's cut neckline."""
    neck = pbone(rig, "Neck").head
    shape = E.Shape()
    shape.torus((neck.x, neck.y - 0.014, neck.z - 0.026), 0.072, 0.029, E.HAN_PURPLE, axis=(0, 0.3, 1), segments=18,
                sides=6)
    return shape.build("Scarf", H("Spine2"))


def leggings(body):
    return E.shell(body, "Leggings", lambda c, n, bone: bone in ("LeftLeg", "RightLeg"), 0.01, lambda c: E.MALACHITE)


def shoes(rig):
    """Square toes on the shoes; the shell of `feet` covers the rest."""
    parts = []
    for side in ("Left", "Right"):
        ankle = pbone(rig, side + "Foot").head
        shape = E.Shape()
        shape.box((ankle.x, ankle.y - 0.06, 0.035), (0.1, 0.25, 0.07), E.BLACK)
        parts.append(shape.build(side + "Shoe", H(side + "Foot")))
    return parts


def feet(body):
    return E.shell(body, "Feet", lambda c, n, bone: bone in FEET, 0.012, lambda c: E.BLACK)


def halberd(rig, top=2.0):
    """A ji: a spear point and below it a dagger-axe blade jutting forward, on a black shaft held upright in the right
    hand, a red tassel under the blades."""
    grip = E.grip_point(rig, "Right")
    x, y = grip.x, grip.y
    shape = E.Shape()
    shape.cone((x, y, 0.05), (x, y, top - 0.22), 0.018, 0.015, E.BLACK_LACQUER)
    shape.cone((x, y, 0.03), (x, y, 0.05), 0.022, 0.022, E.BRONZE)
    shape.cone((x, y, top - 0.22), (x, y, top), 0.035, 0.003, E.BRONZE, 6, squash=0.3)
    blade = [(0.0, -0.02), (0.0, 0.04), (0.2, 0.025), (0.26, -0.01), (0.2, -0.03)]  # (forward, up) from the shaft
    shape.slab([Vector((x + 0.006, y - f, top - 0.32 + u)) for f, u in blade], (1, 0, 0), 0.012, E.BRONZE)
    shape.ball((x, y, top - 0.36), (0.035, 0.035, 0.05), E.CINNABAR)
    return shape.build("Halberd", H("RightHand"))


def build():
    body, rig, eyes = human({"gender": 1.0, "age": 0.45, "muscle": 0.7, "weight": 0.4, "height": 0.5})
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    E.join(body, [*robe(body, rig), armour(body, rig, *QIN_ARMOUR), scarf(rig), leggings(body), feet(body), *shoes(rig),
                  scalp(body, box), topknot(box), whiskers(body, box), halberd(rig)])
    body.name = "QinInfantryman"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, ()


if __name__ == "__main__":
    body = E.main(build)
    out, renders = (os.path.abspath(a) for a in sys.argv[sys.argv.index("--") + 1:][:2])
    statue = E.statue(body, E.CLAY, STATUE_TRIS)
    body.hide_render = True
    E.render(os.path.join(renders, "statue.png"), statue, 35)
    E.export_selected(statue, os.path.join(os.path.dirname(out), "statue.glb"))
    print("BUILD statue tris", E.tri_count(statue))
