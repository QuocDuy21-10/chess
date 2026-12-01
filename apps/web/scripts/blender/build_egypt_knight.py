"""
The knight: a light two-wheeled chariot with one horse and one archer, who drives with the reins round his waist, as
on the temple reliefs of Ramesses II. The team's colour is on the horse's cloth and the chariot's sides. Its attack
draws the composite bow and looses; no arrow flies.

Run: npm run egypt knight
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

import egypt as E  # noqa: E402
from egypt import H, LEFT, UP, aim, pbone, point_prop, shift, turn  # noqa: E402

HORSE = {
    "length": 0.72, "leg": 0.74, "chest": 0.34, "neck": 0.5, "head": 0.34, "tail": 0.5, "hooves": True,
    "trunk": {"Spine1": (0.17, 0.155), "Spine2": (0.155, 0.17), "Spine3": (0.18, 0.16), "Neck": (0.13, 0.068),
              "Head": (0.088, 0.045)},
    "limbs": {"FrontUpper": (0.08, 0.04), "FrontLower": (0.037, 0.027), "BackUpper": (0.125, 0.045),
              "BackLower": (0.042, 0.028)},
    "tail_hair": (0.045, 0.08, 0.015),
}
HORSE_AHEAD = Vector((0, -0.62, 0))  # the horse stands this far before the origin, the car behind
AXLE_Y, WHEEL_R, WHEEL_X, FLOOR = 0.47, 0.3, 0.43, 0.38
ANKLE = 0.115  # how high a hoof's joint stands

# ---------------------------------------------------------------- the horse's poses


def bone(rig, name):
    return rig.pose.bones[name]


def horse(rig, drop=0.0, pitch=0.0, neck=(0, -0.55, 0.83), head=(0, -0.72, -0.7), tail=((0, 0.75, -0.66), (0, 0.25, -0.97))):
    """Places the horse: its hips `drop` lower than at rest, its back pitched up by `pitch` degrees."""
    rest = rig.data.bones["Root"].head_local
    E.place(rig, "Root", rest + Vector((0, 0, -drop)))
    a = math.radians(pitch)
    for name in ("Spine1", "Spine2", "Spine3"):
        aim(bone(rig, name), (0, -math.cos(a), math.sin(a)))
    aim(bone(rig, "Neck"), neck)
    aim(bone(rig, "Head"), head)
    aim(bone(rig, "Tail1"), tail[0])
    aim(bone(rig, "Tail2"), tail[1])


def hoof(rig, leg, dy=0.0, z=ANKLE, foot=(0.0, -0.3, -0.95)):
    top = bone(rig, leg + "Upper").head
    E.reach(rig, leg, (top.x, top.y + dy, z), foot, knee_back=leg.startswith("Back"))


def stand(rig, drop=0.0):
    horse(rig, drop=drop)
    for leg in E.LEG_ENDS:
        hoof(rig, leg, dy=0.03 if leg.startswith("Back") else -0.01)


# ---------------------------------------------------------------- the chariot


def car_parts(rig):
    """The D-shaped car, its shafts to the horse's withers, the quiver and the two six-spoked wheels."""
    shape = E.Shape()
    front, back, half = AXLE_Y - 0.28, AXLE_Y + 0.14, 0.34
    curve = [Vector((half * math.sin(a), back - (back - front) * math.cos(a), FLOOR))
             for a in [math.radians(d) for d in range(-90, 91, 15)]]
    shape.slab(curve, UP, 0.045, E.WOOD)
    rise = 0.42
    for a, b in zip(curve, curve[1:]):  # the sides, in the team's colour, higher at the front
        ha = rise * (0.6 + 0.4 * max(0.0, 1 - abs(a.x) / half))
        hb = rise * (0.6 + 0.4 * max(0.0, 1 - abs(b.x) / half))
        outward = Vector((a.x + b.x, (a.y + b.y) - 2 * back, 0)).normalized()
        quad = [a, b, b + UP * hb, a + UP * ha]
        if (quad[1] - quad[0]).cross(quad[3] - quad[0]).dot(outward) < 0:
            quad.reverse()
        shape.slab(quad, outward, 0.022, E.TEAM)
        shape.cone(a + UP * ha, b + UP * hb, 0.022, 0.022, E.GOLD, 6)
        shape.cone(a + UP * 0.05, b + UP * 0.05, 0.014, 0.014, E.GOLD, 5)
    for x in (-half, half):
        shape.cone((x, back, FLOOR), (x, back, FLOOR + rise * 0.6), 0.02, 0.02, E.GOLD, 6)
    shape.cone((-WHEEL_X - 0.04, AXLE_Y, WHEEL_R), (WHEEL_X + 0.04, AXLE_Y, WHEEL_R), 0.028, 0.028, E.WOOD, 8)
    shape.cone((0, AXLE_Y, WHEEL_R), (0, AXLE_Y, FLOOR), 0.05, 0.05, E.WOOD, 6)
    withers = bone(rig, "Spine3").tail
    for s in (-1, 1):  # two shafts run along the horse's flanks to its collar
        shape.tube([(s * 0.18, front + 0.04, FLOOR - 0.02), (s * 0.24, front - 0.22, FLOOR + 0.08),
                    (s * 0.235, withers.y + 0.32, withers.z - 0.1), (s * 0.15, withers.y + 0.03, withers.z + 0.06)],
                   0.019, E.WOOD, 7)
    shape.cone((-0.17, withers.y + 0.03, withers.z + 0.07), (0.17, withers.y + 0.03, withers.z + 0.07), 0.024, 0.024,
               E.GOLD, 8)
    # the quiver on the right side of the car, with its arrows
    q0 = Vector((-half - 0.07, back - 0.04, FLOOR + 0.04))
    q1 = q0 + Vector((-0.02, -0.17, 0.46))
    shape.cone(q0, q1, 0.045, 0.062, E.OCHRE, 10)
    shape.torus(q1, 0.062, 0.009, E.GOLD, axis=q1 - q0, segments=12, sides=4)
    for dx, dy in ((-0.025, 0.0), (0.02, 0.012), (0.0, -0.025)):
        tip = q1 + (q1 - q0).normalized() * 0.16 + Vector((dx, dy, 0))
        shape.cone(q1, tip, 0.006, 0.006, E.WOOD, 5)
        shape.cone(tip - (q1 - q0).normalized() * 0.06, tip, 0.022, 0.003, E.LINEN, 4, squash=0.3)
    parts = [shape.build("Car", "Car")]
    for side, name in ((1, "WheelLeft"), (-1, "WheelRight")):
        wheel = E.Shape()
        centre = Vector((side * WHEEL_X, AXLE_Y, WHEEL_R))
        wheel.torus(centre, WHEEL_R - 0.022, 0.024, E.WOOD, axis=(1, 0, 0), segments=28)
        wheel.cone(centre - Vector((0.05, 0, 0)), centre + Vector((0.05, 0, 0)), 0.055, 0.055, E.BRONZE, 10)
        for k in range(6):
            a = math.pi * k / 3
            end = centre + Vector((0, math.cos(a), math.sin(a))) * (WHEEL_R - 0.03)
            wheel.cone(centre, end, 0.017, 0.013, E.WOOD, 6)
        parts.append(wheel.build(name, name))
    return parts


def add_car_bones(rig):
    E.activate(rig, "EDIT")
    bones = rig.data.edit_bones
    car = bones.new("Car")
    car.head, car.tail = (0, AXLE_Y, WHEEL_R), (0, AXLE_Y, WHEEL_R + 0.2)
    car.parent = bones["Root"]
    for name, x in (("WheelLeft", WHEEL_X), ("WheelRight", -WHEEL_X)):
        wheel = bones.new(name)
        wheel.head, wheel.tail = (x, AXLE_Y, WHEEL_R), (x + 0.12, AXLE_Y, WHEEL_R)
        wheel.parent = car
    E.activate(rig, "OBJECT")
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"


def spin(rig, turns):
    """Turns the wheels forward, in the bone's own axis, so the keys run on round without flipping back."""
    for name in ("WheelLeft", "WheelRight"):
        bone(rig, name).rotation_quaternion = Quaternion((0, 1, 0), turns * 2 * math.pi)
    E.update()


# ---------------------------------------------------------------- the horse's trappings


def trappings(rig):
    neck, head = rig.data.bones["Neck"], rig.data.bones["Head"]
    spine = rig.data.bones["Spine2"]
    mane = E.Shape()
    along = neck.tail_local - neck.head_local
    over = Vector((0, along.z, -along.y)).normalized()  # square to the neck, up and back
    if over.z < 0:
        over.negate()
    for i in range(9):
        t = 0.08 + i * 0.108
        at = neck.head_local + along * t + over * (0.125 - 0.062 * t)
        mane.cone(at - over * 0.02, at + over * (0.075 - 0.02 * t) + Vector((0, 0.045, 0)), 0.038, 0.006, E.BLACK, 6,
                  squash=0.45)
    skull = E.Shape()
    brow = head.head_local
    nose = head.tail_local
    face = (nose - brow).normalized()
    up = Vector((0, face.z, -face.y)).normalized()
    if up.z < 0:
        up.negate()
    for s in (-1, 1):
        ear = brow + up * 0.07 + Vector((s * 0.052, 0, 0))
        skull.cone(ear, ear + up * 0.12 - face * 0.02 + Vector((s * 0.025, 0, 0)), 0.028, 0.003, E.WOOD, 6, squash=0.6)
        skull.ball(brow + face * 0.1 + up * 0.035 + Vector((s * 0.073, 0, 0)), (0.014, 0.018, 0.018), E.BLACK, 8, 5)
        skull.ball(nose + Vector((s * 0.025, 0, 0)) + up * 0.012, (0.012, 0.014, 0.014), E.BLACK, 6, 4)
    # headstall of gold and a standing crest of feathers
    for t, r in ((0.2, 0.09), (0.72, 0.062)):
        skull.torus(brow.lerp(nose, t), r, 0.011, E.GOLD, axis=face, segments=16, sides=4)
    crest = brow + up * 0.085
    skull.ball(crest, (0.028, 0.028, 0.028), E.GOLD, 8, 5)
    for k, lean in enumerate((-0.07, 0.0, 0.07)):
        skull.cone(crest, crest + up * (0.2 if k == 1 else 0.17) + face * lean, 0.03, 0.004,
                   E.TEAM if k == 1 else E.GOLD, 6, squash=0.35)
    collar = E.Shape()
    root = neck.head_local.lerp(neck.tail_local, 0.14)
    collar.torus(root, 0.135, 0.02, E.GOLD, axis=along, segments=20, sides=5)
    collar.torus(root + along.normalized() * 0.045, 0.125, 0.014, E.LAPIS, axis=along, segments=20, sides=5)
    # the cloth over its back, hanging to either side, with a gold hem
    cloth = E.Shape()
    a, b = spine.head_local, spine.tail_local
    rows = []
    for i in range(5):
        y = a.y + 0.03 - i * (a.y - b.y + 0.1) / 4
        z = a.z + (b.z - a.z) * i / 4
        rows.append([Vector((math.sin(d) * 0.192, y, z + math.cos(d) * 0.192))
                     for d in [math.radians(v) for v in range(-120, 121, 20)]])
    for i in range(4):
        for j in range(12):
            quad = [rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]]
            middle = sum(quad, Vector()) / 4
            if (quad[1] - quad[0]).cross(quad[3] - quad[0]).dot(Vector((middle.x, 0, middle.z - a.z))) < 0:
                quad.reverse()
            cloth.poly(quad, E.TEAM)
    for j in (0, 12):
        cloth.tube([row[j] for row in rows], 0.014, E.GOLD, 5)
    return [mane.build("Mane", "Neck"), skull.build("HorseHead", "Head"), collar.build("HorseCollar", "Neck"),
            cloth.build("BackCloth", "Spine2")]


# ---------------------------------------------------------------- the archer


def bow_arm(rig):
    """At rest: the bow held low and to the left, the other hand by the reins."""
    aim(pbone(rig, "LeftArm"), (0.55, -0.35, -0.76))
    aim(pbone(rig, "LeftForeArm"), (0.35, -0.9, -0.15))
    aim(pbone(rig, "RightArm"), (-0.28, -0.1, -0.95))
    aim(pbone(rig, "RightForeArm"), (0.1, -0.9, -0.4))


def archer_guard(rig):
    bow_arm(rig)
    E.legs(rig, (0.13, -0.1, -0.99), (0.05, 0.04, -1.0), (-0.13, 0.08, -0.99), (-0.05, 0.1, -0.99))
    E.curl_fingers(rig, "Left")
    E.curl_fingers(rig, "Right", angles=(35, 45, 35))


def bow(rig):
    """A composite bow: limbs curving back and flicking forward at the tips, strung."""
    grip = E.grip_point(rig, "Left")
    shape = E.Shape()
    limb = [(0.0, 0.0), (-0.035, 0.12), (-0.015, 0.25), (0.05, 0.37), (0.075, 0.43), (0.05, 0.5)]  # (back, up)
    for s in (1, -1):
        points = [grip + Vector((0, y, s * z)) for y, z in limb]
        for i, (a, b) in enumerate(zip(points, points[1:])):
            shape.cone(a, b, 0.022 - i * 0.003, 0.019 - i * 0.003, E.BLACK if i == len(limb) - 2 else E.WOOD, 6)
    shape.cone(grip - UP * 0.055, grip + UP * 0.055, 0.027, 0.027, E.GOLD, 8)
    shape.cone(grip + Vector((0, 0.05, -0.5)), grip + Vector((0, 0.05, 0.5)), 0.0035, 0.0035, E.LINEN, 4)
    return shape.build("Bow", H("LeftHand"))


def headcloth(body, box):
    eyes = box["eyes"]

    def cap(c, n, bone_name):
        return c.z > box["top"] - 0.3 and (c.z > eyes.z + 0.04 or (c.y > eyes.y + 0.06 and c.z > eyes.z - 0.13))

    return E.shell(body, "HeadCloth", cap, 0.014, lambda c: E.LAPIS if int(c.z * 42) % 2 else E.GOLD)


def make_archer():
    """The archer, dressed and posed, standing on the car's floor. Returns (body, rig)."""
    body, rig = E.make_human({"gender": 1.0, "age": 0.5, "muscle": 0.72, "weight": 0.42, "height": 0.55})
    eyes = E.finish_body(body)
    E.reset(rig)
    archer_guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    z_top = pbone(rig, "Hips").head.z + 0.06
    z_bottom = (pbone(rig, "LeftLeg").head.z + z_top) / 2 - 0.08
    kilt = E.drape(body, rig, "Kilt", z_top, z_bottom, lambda r, s: E.GOLD if r == 0 else E.LINEN)
    apron = E.apron(kilt, "Apron", z_top - 0.03, (z_top - z_bottom) * 0.9, 0.065, 0.1, E.LAPIS)
    chest = E.torso_surface(body)
    E.join(body, [kilt, apron, *E.collar(body, chest), headcloth(body, box), bow(rig)])
    move = Matrix.Translation((0, AXLE_Y - 0.04, FLOOR))
    body.data.transform(move)
    rig.data.transform(move)
    E.update()
    return body, rig


def reins(rig):
    """Two reins from the horse's muzzle over its back to the archer's waist, bending with both."""
    muzzle = rig.data.bones["Head"].head_local.lerp(rig.data.bones["Head"].tail_local, 0.75)
    withers = rig.data.bones["Spine3"].tail_local
    waist = rig.data.bones[H("Hips")].head_local + Vector((0, 0, 0.08))
    shape = E.Shape()
    for s in (-1, 1):
        path = [muzzle + Vector((s * 0.065, 0, 0)), withers + Vector((s * 0.15, -0.02, 0.2)),
                withers + Vector((s * 0.2, 0.42, 0.13)), waist + Vector((s * 0.14, -0.05, 0))]
        points = [a.lerp(b, k / 5) for a, b in zip(path, path[1:]) for k in range(5)] + [path[-1]]
        shape.tube(points, 0.007, E.BLACK, 5)
    shape.torus(waist, 0.155, 0.01, E.BLACK, segments=18, sides=4)
    obj = shape.build("Reins")
    groups = {n: obj.vertex_groups.new(name=n) for n in ("Head", "Spine3", H("Hips"))}
    for v in obj.data.vertices:
        t = min(max((v.co.y - muzzle.y) / (waist.y - 0.05 - muzzle.y), 0.0), 1.0)
        for name, w in (("Head", max(1 - 2 * t, 0)), ("Spine3", 1 - abs(2 * t - 1)), (H("Hips"), max(2 * t - 1, 0))):
            if w > 0:
                groups[name].add([v.index], w, "REPLACE")
    return obj


# ---------------------------------------------------------------- clips


def idle_breath(rig):
    stand(rig)
    horse(rig, neck=(0, -0.62, 0.78), head=(0, -0.65, -0.76), tail=((0.25, 0.7, -0.66), (0.45, 0.2, -0.87)))
    for leg in E.LEG_ENDS:
        hoof(rig, leg, dy=0.03 if leg.startswith("Back") else -0.01)
    turn(pbone(rig, "Spine1"), LEFT, -2.5)
    shift(bone(rig, "Car"), (0, 0, 0.004))


TROT = {"FrontLeft": 0.0, "BackRight": 0.0, "FrontRight": 0.5, "BackLeft": 0.5}  # the diagonal pairs move together
STEP, LIFT = 0.34, 0.17


def trotting(t):
    def pose(rig):
        bob = 0.022 * abs(math.sin(t * 2 * math.pi))
        horse(rig, drop=0.015 - bob, neck=(0, -0.6, 0.8), tail=((0, 0.9, -0.4), (0, 0.8, -0.6)))
        for leg, offset in TROT.items():
            p = (t - offset) % 1.0
            if p < 0.5:  # on the floor, sliding back under the body
                dy, z, foot = STEP * (p / 0.5 - 0.5), ANKLE, (0.0, -0.3, -0.95)
            else:  # lifted high, the hoof folded under, and carried forward
                q = (p - 0.5) / 0.5
                lift = math.sin(math.pi * q)
                dy, z, foot = STEP * (0.5 - q), ANKLE + LIFT * lift, (0.0, -0.3 + 0.9 * lift, -0.95 + 0.5 * lift)
            hoof(rig, leg, dy=dy, z=z, foot=foot)
        spin(rig, t)
        turn(pbone(rig, "Spine"), LEFT, 4)
    return pose


def draw(rig):
    stand(rig)
    turn(pbone(rig, "Spine1"), UP, -18)
    aim(pbone(rig, "LeftArm"), (0.5, -0.86, 0.06))
    aim(pbone(rig, "LeftForeArm"), (0.2, -0.98, 0.04))
    point_prop(rig, "LeftHand", (0.0, 0.0, 1.0))
    aim(pbone(rig, "RightArm"), (-0.85, -0.2, 0.15))
    aim(pbone(rig, "RightForeArm"), (0.9, -0.35, 0.25))


def loose(rig):
    stand(rig)
    turn(pbone(rig, "Spine1"), UP, -14)
    aim(pbone(rig, "LeftArm"), (0.42, -0.9, -0.05))
    aim(pbone(rig, "LeftForeArm"), (0.12, -0.99, -0.1))
    point_prop(rig, "LeftHand", (0.0, -0.4, 0.92))  # the bow tips forward as the string is let go
    aim(pbone(rig, "RightArm"), (-0.8, 0.55, 0.2))
    aim(pbone(rig, "RightForeArm"), (0.2, 0.2, 0.96))


def rear(rig):
    horse(rig, drop=0.05, pitch=27, neck=(0, -0.2, 0.98), head=(0, -0.9, -0.4))
    hoof(rig, "BackLeft", dy=-0.08)
    hoof(rig, "BackRight", dy=0.02)
    hoof(rig, "FrontLeft", dy=-0.22, z=0.6, foot=(0, 0.4, -0.9))
    hoof(rig, "FrontRight", dy=-0.1, z=0.5, foot=(0, 0.4, -0.9))
    turn(pbone(rig, "Spine"), LEFT, -16)
    turn(pbone(rig, "Head"), LEFT, -10)
    aim(pbone(rig, "RightArm"), (-0.7, 0.2, -0.3))


def buckle(rig):
    horse(rig, drop=0.14, pitch=-12, neck=(0, -0.7, 0.7), head=(0, -0.6, -0.8))
    for side in ("Left", "Right"):
        hoof(rig, "Back" + side, dy=0.03)
        hoof(rig, "Front" + side, dy=0.18)
    turn(pbone(rig, "Spine"), LEFT, 14)


def down(rig):
    """The horse on its knees, the chariot tipped over to one side and the archer slumped across it."""
    horse(rig, drop=0.25, pitch=-6, neck=(0.1, -0.93, 0.05), head=(0.1, -0.62, -0.78),
          tail=((0, 0.95, -0.3), (0.3, 0.9, -0.25)))
    for side in ("Left", "Right"):
        aim(bone(rig, f"Front{side}Upper"), (0, -0.55, -0.83))
        aim(bone(rig, f"Front{side}Lower"), (0, 0.96, -0.28))
        aim(bone(rig, f"Front{side}Foot"), (0, 0.95, -0.3))
        hoof(rig, "Back" + side, dy=-0.14)
    car = bone(rig, "Car")
    shift(car, (0, 0, 0.25))  # the wheels stay on the floor while the horse sinks
    turn(car, LEFT, 13)  # the shafts follow the horse down
    E.rotate(car, Quaternion((0, 1, 0), math.radians(-15)), pivot=(-WHEEL_X, car.head.y, 0.0))
    turn(pbone(rig, "Spine"), (0, 1, 0), -34)
    turn(pbone(rig, "Spine1"), LEFT, 28)
    turn(pbone(rig, "Head"), LEFT, 30)
    aim(pbone(rig, "RightArm"), (-0.75, -0.3, -0.6))
    aim(pbone(rig, "RightForeArm"), (-0.2, -0.4, -0.9))
    aim(pbone(rig, "LeftArm"), (0.2, -0.55, -0.8))



CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": (1.0, [(i / 8, trotting(i / 8)) for i in range(9)]),
    "attack": (0.7, [(0.0, E.REST), (0.35, draw), (0.6, loose), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, rear), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, buckle), (1.0, down)]),
}


def build():
    horse_body, rig = E.make_quadruped(HORSE, colour=E.WOOD)
    # Move the horse ahead of the car, then make standing square on its hooves its rest pose.
    ahead = Matrix.Translation(HORSE_AHEAD)
    horse_body.data.transform(ahead)
    rig.data.transform(ahead)
    E.update()
    E.reset(rig)
    stand(rig)
    E.make_rest(horse_body, rig)
    E.reset(rig)
    add_car_bones(rig)
    harness = [*trappings(rig), *car_parts(rig)]
    archer_body, archer_rig = make_archer()
    # One armature: the archer's bones join the horse's, and he rides the car.
    E.activate(rig)
    archer_rig.select_set(True)
    bpy.ops.object.join()
    E.activate(rig, "EDIT")
    rig.data.edit_bones[H("Hips")].parent = rig.data.edit_bones["Car"]
    E.activate(rig, "OBJECT")
    E.reset(rig)
    E.join(horse_body, [*harness, archer_body, reins(rig)])
    horse_body.name = "Chariot"
    animated = [*E.QUADRUPED_BONES, "Car", "WheelLeft", "WheelRight", *E.HUMAN_ANIMATED]
    return horse_body, rig, CLIPS, animated, ()


E.main(build)
