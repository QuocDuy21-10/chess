"""
The rook: a chariot after the Qin bronze chariot no. 1: two horses side by side, a square car on two spoked wheels,
and a round parasol in the team's colour over one armoured driver in a long hat, holding a halberd (ji). It faces
forward, so its length runs along its square's depth. The horses lunge as he thrusts, rear when hit, and sink to their
knees as the car tips onto its side.

Run: npm run china rook
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Matrix, Quaternion, Vector  # noqa: E402

import heroic as E  # noqa: E402
from build_china_pawn import QIN_ARMOUR, feet, halberd, human, scalp, scarf, shoes  # noqa: E402
from build_daiviet_knight import armour  # noqa: E402
from heroic import H, LEFT, UP, aim, hoof, horse, pbone, point_prop, shift, stand, turn  # noqa: E402

GAP = 0.42  # between the horses' middles
HORSE_AHEAD = Vector((0, -0.7, 0))  # the horses stand this far before the origin, the car behind
AXLE_Y, WHEEL_R, WHEEL_X, FLOOR = 0.5, 0.36, 0.46, 0.42
DRIVER_Y, POLE_Y = AXLE_Y - 0.1, AXLE_Y + 0.12  # the driver stands before the parasol's pole
PARASOL_TOP, CANOPY = 2.45, 0.6  # the top of the canopy, and its radius
RIM = PARASOL_TOP - 0.12
SPOKES = 16
CAR_BONES = ["Car", "WheelLeft", "WheelRight"]
LEG_PARTS = ("Hips", "LeftUpLeg", "RightUpLeg")


def bone(rig, name):
    return rig.pose.bones[name]


# ---------------------------------------------------------------- the horses


def trappings(rig, suffix):
    """One horse's black mane, its ears and eyes; `suffix` is "" or "B", the pair's second horse."""
    neck, head = rig.data.bones["Neck" + suffix], rig.data.bones["Head" + suffix]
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
    brow, nose = head.head_local, head.tail_local
    face = (nose - brow).normalized()
    up = Vector((0, face.z, -face.y)).normalized()
    if up.z < 0:
        up.negate()
    for s in (-1, 1):
        ear = brow + up * 0.07 + Vector((s * 0.052, 0, 0))
        skull.cone(ear, ear + up * 0.12 - face * 0.02 + Vector((s * 0.025, 0, 0)), 0.028, 0.003, E.ROBE, 6, squash=0.6)
        skull.ball(brow + face * 0.1 + up * 0.035 + Vector((s * 0.073, 0, 0)), (0.014, 0.018, 0.018), E.BLACK, 8, 5)
    return [mane.build("Mane" + suffix, "Neck" + suffix), skull.build("HorseHead" + suffix, "Head" + suffix)]


# ---------------------------------------------------------------- the chariot


def car_parts(rig):
    """The square car, its axle, the pole and yoke to the horses, the two wheels and the parasol."""
    shape = E.Shape()
    half, front, back, high = 0.31, AXLE_Y - 0.3, AXLE_Y + 0.2, 0.32
    shape.box((0, (front + back) / 2, FLOOR - 0.02), (2 * half, back - front, 0.04), E.WOOD)
    corners = [Vector((x, y, FLOOR)) for x, y in ((-half, front), (half, front), (half, back), (-half, back))]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        outward = Vector((a.x + b.x, a.y + b.y - front - back, 0)).normalized()
        quad = [a, b, b + UP * high, a + UP * high]
        if (quad[1] - quad[0]).cross(quad[3] - quad[0]).dot(outward) < 0:
            quad.reverse()
        shape.slab(quad, outward, 0.022, E.BLACK_LACQUER)
        shape.tube([a + UP * high, b + UP * high], 0.016, E.CINNABAR, 6)
    shape.cone((-WHEEL_X - 0.04, AXLE_Y, WHEEL_R), (WHEEL_X + 0.04, AXLE_Y, WHEEL_R), 0.028, 0.028, E.WOOD, 8)
    shape.cone((0, AXLE_Y, WHEEL_R), (0, AXLE_Y, FLOOR), 0.05, 0.05, E.WOOD, 6)
    withers = bone(rig, "Spine3").tail
    yoke_y, yoke_z = withers.y + 0.04, withers.z + 0.15
    shape.tube([(0, front, FLOOR - 0.02), (0, front - 0.32, FLOOR + 0.06), (0, yoke_y + 0.3, yoke_z - 0.16),
                (0, yoke_y, yoke_z)], 0.022, E.WOOD, 7)
    reach = GAP / 2 + 0.14
    shape.cone((-reach, yoke_y, yoke_z), (reach, yoke_y, yoke_z), 0.024, 0.024, E.WOOD, 8)
    for s in (-1, 1):  # the saddle-piece on each neck
        shape.ball((s * GAP / 2, yoke_y, yoke_z), (0.05, 0.05, 0.035), E.BRONZE, 10, 6)
    # the parasol: its canopy is what the camera sees from above, in the team's colour
    shape.cone((0, POLE_Y, FLOOR), (0, POLE_Y, PARASOL_TOP), 0.022, 0.018, E.BRONZE, 8)
    shape.cone((0, POLE_Y, RIM), (0, POLE_Y, PARASOL_TOP), CANOPY, 0.05, E.TEAM, 16)
    shape.ball((0, POLE_Y, PARASOL_TOP + 0.02), (0.045, 0.045, 0.045), E.TEAM, 10, 6)
    for k in range(8):
        a = math.pi * k / 4
        end = (math.cos(a) * CANOPY, POLE_Y + math.sin(a) * CANOPY, RIM - 0.008)
        shape.cone((0, POLE_Y, RIM - 0.03), end, 0.012, 0.008, E.BLACK_LACQUER, 5)
    parts = [shape.build("Car", "Car")]
    for side, name in ((1, "WheelLeft"), (-1, "WheelRight")):
        wheel = E.Shape()
        centre = Vector((side * WHEEL_X, AXLE_Y, WHEEL_R))
        wheel.torus(centre, WHEEL_R - 0.022, 0.024, E.WOOD, axis=(1, 0, 0), segments=28)
        wheel.cone(centre - Vector((0.055, 0, 0)), centre + Vector((0.055, 0, 0)), 0.06, 0.06, E.BRONZE, 10)
        for k in range(SPOKES):
            a = 2 * math.pi * k / SPOKES
            end = centre + Vector((0, math.cos(a), math.sin(a))) * (WHEEL_R - 0.03)
            wheel.cone(centre, end, 0.012, 0.008, E.WOOD, 5)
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
    for name in CAR_BONES[1:]:
        bone(rig, name).rotation_quaternion = Quaternion((0, 1, 0), turns * 2 * math.pi)
    E.update()


# ---------------------------------------------------------------- the driver


def driver_guard(rig):
    """Braced on the floor of the car, the halberd upright in his right hand, the left held forward."""
    E.legs(rig, (0.13, -0.1, -0.99), (0.05, 0.04, -1.0), (-0.13, 0.08, -0.99), (-0.05, 0.1, -0.99))
    aim(pbone(rig, "LeftArm"), (0.35, -0.45, -0.82))
    aim(pbone(rig, "LeftForeArm"), (-0.05, -0.97, -0.2))
    aim(pbone(rig, "RightArm"), (-0.35, -0.15, -0.92))
    aim(pbone(rig, "RightForeArm"), (-0.1, -0.95, 0.15))
    E.curl_fingers(rig, "Left")
    E.curl_fingers(rig, "Right")


def long_hat(box):
    """The charioteer's long hat: a board from the crown, backward and up, on a band round the head."""
    shape = E.Shape()
    tilt = Quaternion((1, 0, 0), math.radians(30))
    start = Vector((0, box["mid"], box["top"] + 0.012))
    shape.box(start + tilt @ Vector((0, 0.1, 0)), (0.07, 0.2, 0.04), E.BLACK_LACQUER, rotation=tilt.to_matrix())
    shape.torus((0, box["mid"], box["eyes"].z + 0.065), box["half"] + 0.012, 0.009, E.BLACK_LACQUER, segments=18, sides=4)
    return shape.build("LongHat", H("Head"))


def make_driver():
    """The driver, dressed and posed, standing on the car's floor. Returns (body, rig)."""
    body, rig, eyes = human({"gender": 1.0, "age": 0.5, "muscle": 0.75, "weight": 0.45, "height": 0.55})
    E.reset(rig)
    driver_guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    hips, knee = pbone(rig, "Hips").head.z, pbone(rig, "LeftLeg").head.z

    def green(name, keep, offset):
        return E.shell(body, name, keep, offset, lambda c: E.MALACHITE)

    sleeves = green("Sleeves", lambda c, n, b: b in ("LeftForeArm", "RightForeArm"), 0.012)
    # the thighs too, so a leg pushing through the skirt shows no skin
    trousers = green("Trousers", lambda c, n, b: b in ("LeftLeg", "RightLeg") or (b in LEG_PARTS and c.z < hips - 0.08),
                     0.009)
    skirt = E.drape(body, rig, "Skirt", hips + 0.06, knee - 0.02, lambda r, s: E.MALACHITE, margin=0.03)
    hat = long_hat(box)
    assert FLOOR + max(v.co.z for v in hat.data.vertices) < RIM, "the hat reaches into the parasol"
    ji = halberd(rig, top=1.55)
    assert FLOOR + max(v.co.z for v in ji.data.vertices) < RIM, "the halberd reaches into the parasol"
    E.join(body, [armour(body, rig, *QIN_ARMOUR), scarf(rig), sleeves, trousers, skirt, feet(body), *shoes(rig),
                  scalp(body, box), hat, ji])
    move = Matrix.Translation((0, DRIVER_Y, FLOOR))
    body.data.transform(move)
    rig.data.transform(move)
    E.update()
    return body, rig


# ---------------------------------------------------------------- clips: pose the left horse, then twin() the right


def idle_breath(rig):
    stand(rig)
    horse(rig, neck=(0, -0.62, 0.78), head=(0, -0.65, -0.76), tail=((0.25, 0.7, -0.66), (0.45, 0.2, -0.87)))
    for leg in E.LEG_ENDS:
        hoof(rig, leg, dy=0.03 if leg.startswith("Back") else -0.01)
    E.twin(rig)
    turn(pbone(rig, "Spine1"), LEFT, -2.5)


def trotting(t):
    def pose(rig):
        E.trot(rig, t)
        E.twin(rig)
        spin(rig, t)
        turn(pbone(rig, "Spine"), LEFT, 4)
    return pose


def windup(rig):
    stand(rig, drop=0.04)
    E.twin(rig)
    turn(pbone(rig, "Spine1"), UP, -20)
    turn(pbone(rig, "Spine"), LEFT, -6)
    aim(pbone(rig, "RightArm"), (-0.85, 0.35, -0.3))
    aim(pbone(rig, "RightForeArm"), (-0.45, -0.45, 0.4))
    point_prop(rig, "RightHand", (0.0, -0.75, 0.66))


def thrust(rig):
    E.trot(rig, 0.25)
    shift(bone(rig, "Root"), (0, -0.08, 0))
    E.twin(rig)
    turn(pbone(rig, "Spine1"), UP, 14)
    turn(pbone(rig, "Spine"), LEFT, 14)
    aim(pbone(rig, "RightArm"), (-0.35, -0.9, -0.25))
    aim(pbone(rig, "RightForeArm"), (-0.05, -0.97, -0.25))
    point_prop(rig, "RightHand", (0.05, -0.93, -0.36))
    aim(pbone(rig, "LeftArm"), (0.5, 0.1, -0.86))


def rear(rig):
    E.horse_rear(rig)
    E.twin(rig)
    shift(bone(rig, "Car"), (0, 0, 0.065))  # the car jolts up; its wheels do not sink with the horses' hips
    turn(pbone(rig, "Spine"), LEFT, -16)
    turn(pbone(rig, "Head"), LEFT, -10)
    aim(pbone(rig, "LeftArm"), (0.7, 0.2, -0.3))


def buckle(rig):
    E.horse_buckle(rig)
    E.twin(rig)
    shift(bone(rig, "Car"), (0, 0, 0.14))
    turn(bone(rig, "Car"), LEFT, 10)  # the pole follows the horses down
    turn(pbone(rig, "Spine"), LEFT, 14)


def down(rig):
    """Both horses on their knees, the car tipped onto its right side and the driver slumped over its rail."""
    horse(rig, drop=0.16, pitch=-6, neck=(0.1, -0.93, 0.05), head=(0.1, -0.62, -0.78),
          tail=((0, 0.95, -0.3), (0.3, 0.9, -0.25)))
    for side in ("Left", "Right"):
        aim(bone(rig, f"Front{side}Upper"), (0, -0.55, -0.83))
        aim(bone(rig, f"Front{side}Lower"), (0, 0.96, -0.28))
        aim(bone(rig, f"Front{side}Foot"), (0, 0.95, -0.3))
        hoof(rig, "Back" + side, dy=-0.14)
    E.twin(rig)
    car = bone(rig, "Car")
    shift(car, (0, 0, 0.16))  # the wheels stay on the floor while the horses sink
    turn(car, LEFT, 18)  # the pole follows the horses down
    E.rotate(car, Quaternion((0, 1, 0), math.radians(-25)), pivot=(-WHEEL_X, car.head.y, 0.0))
    turn(pbone(rig, "Spine"), (0, 1, 0), -34)
    turn(pbone(rig, "Spine1"), LEFT, 30)
    turn(pbone(rig, "Head"), LEFT, 28)
    aim(pbone(rig, "RightArm"), (-0.75, -0.3, -0.6))
    aim(pbone(rig, "RightForeArm"), (-0.4, -0.5, -0.75))
    point_prop(rig, "RightHand", (-0.5, -0.85, 0.1))
    aim(pbone(rig, "LeftArm"), (0.2, -0.55, -0.8))


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": (1.0, [(i / 8, trotting(i / 8)) for i in range(9)]),
    "attack": (0.7, [(0.0, E.REST), (0.35, windup), (0.6, thrust), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, rear), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, buckle), (1.0, down)]),
}


def build():
    horse_body, rig = E.pair_horses(GAP, colour=E.ROBE)
    ahead = Matrix.Translation(HORSE_AHEAD)
    horse_body.data.transform(ahead)
    rig.data.transform(ahead)
    E.update()
    add_car_bones(rig)
    harness = [*trappings(rig, ""), *trappings(rig, "B"), *car_parts(rig)]
    driver_body, driver_rig = make_driver()
    E.mount(rig, driver_rig, "Car")  # one armature: the driver's bones join the horses', and he rides the car
    E.join(horse_body, [*harness, driver_body])
    horse_body.name = "QinChariot"
    animated = [*E.QUADRUPED_BONES, *E.TWIN, *CAR_BONES, *E.HUMAN_ANIMATED]
    return horse_body, rig, CLIPS, animated, ()


if __name__ == "__main__":
    E.main(build)
