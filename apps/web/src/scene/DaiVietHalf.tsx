import { useMemo } from 'react';
import { CanvasTexture, DoubleSide, Shape, SRGBColorSpace, Vector2 } from 'three';
import { Brazier } from './Brazier';
import { karstView, noRaycast, ownHalf, ring } from './courtyardLayout';
import { Flagstones, Gallery, RingBoxes } from './halfParts';
import { COURTYARD, PALETTE, TEAM } from './theme';

const { floorY, wallRadius: R, wallHeight: H, merlonHeight: M } = COURTYARD;
const WALL_HEIGHT = H + M; // no merlons, and high enough for the seam's pillar to cover the join
const WALL = ownHalf(ring(R, 32));
const DRUMS = ownHalf([{ x: 2.67, z: R - 3.6 }, { x: -2.67, z: R - 3.6 }, { x: 2.67, z: 3.6 - R }, { x: -2.67, z: 3.6 - R }]); // before the gallery
const BRAZIERS = ownHalf([{ x: 5, z: 5 }, { x: -5, z: 5 }, { x: 5, z: -5 }, { x: -5, z: -5 }]); // the top step's corners
const FAR = karstView();
const TIERS = 9;
const FLAG = new Shape([new Vector2(0, 0), new Vector2(1.5, 0), new Vector2(1.15, 0.4), new Vector2(1.5, 0.8), new Vector2(0, 0.8)]); // swallow-tailed

/** A bronze drum's face: a star in the middle, rings, and birds flying round it, after the Đông Sơn drums but not a
 *  copy of any one. */
function drumFace() {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 128;
  const g = canvas.getContext('2d')!;
  g.fillStyle = PALETTE.bronze;
  g.fillRect(0, 0, 128, 128);
  g.strokeStyle = g.fillStyle = PALETTE.base;
  g.lineWidth = 2;
  g.beginPath(); // the star: twelve points
  for (let i = 0; i < 24; i++) {
    const r = i % 2 ? 7 : 20;
    const a = (i / 24) * Math.PI * 2;
    g.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r);
  }
  g.closePath();
  g.fill();
  for (const r of [26, 30, 50, 54, 62]) {
    g.beginPath();
    g.arc(64, 64, r, 0, Math.PI * 2);
    g.stroke();
  }
  for (let i = 0; i < 6; i++) {
    const a = -(i / 6) * Math.PI * 2; // a bird: swept wings and a tail, heading anticlockwise round the ring
    g.save();
    g.translate(64 + Math.cos(a) * 40, 64 + Math.sin(a) * 40);
    g.rotate(a);
    g.beginPath();
    g.moveTo(-7, 3);
    g.lineTo(0, -3);
    g.lineTo(7, 3);
    g.moveTo(0, -3);
    g.lineTo(0, 6);
    g.stroke();
    g.restore();
  }
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  return texture;
}

/** A Trần palace's half of the courtyard: a brick wall under a tiled roof over a gallery of red-lacquered columns,
 *  two bronze drums, and beyond the wall limestone peaks and the Phổ Minh tower. Authored for the first army's side
 *  (+z); Courtyard turns it for the other. */
export function DaiVietHalf({ side }: { side: 1 | -1 }) {
  const face = useMemo(() => drumFace(), []);
  return (
    <group>
      <Flagstones color={PALETTE.brick} />
      <RingBoxes items={WALL} size={[2.45, WALL_HEIGHT, 0.8]} y={floorY + WALL_HEIGHT / 2} color={PALETTE.brick} />

      <Gallery column={PALETTE.lacquer} lintel={PALETTE.lacquer} roof={PALETTE.tile} />

      {DRUMS.map(({ x, z }) => (
        <group key={`${x},${z}`} position={[x, floorY, z]}>
          <mesh position={[0, 0.45, 0]} raycast={noRaycast}>
            <boxGeometry args={[1.1, 0.9, 1.1]} />
            <meshStandardMaterial color={PALETTE.stone} roughness={0.9} />
          </mesh>
          {/* the drum: a flared foot, a straight waist, a bulging top under its face */}
          {[
            [1.05, 0.4, 0.5],
            [1.35, 0.38, 0.4],
            [1.65, 0.55, 0.42],
          ].map(([y, top, bottom]) => (
            <mesh key={y} position={[0, y, 0]} raycast={noRaycast}>
              <cylinderGeometry args={[top, bottom, 0.3, 20]} />
              <meshStandardMaterial color={PALETTE.bronze} metalness={0.6} roughness={0.45} />
            </mesh>
          ))}
          <mesh position={[0, 1.801, 0]} rotation-x={-Math.PI / 2} raycast={noRaycast}>
            <circleGeometry args={[0.55, 32]} />
            <meshStandardMaterial map={face} metalness={0.5} roughness={0.5} />
          </mesh>
        </group>
      ))}
      {BRAZIERS.map(({ x, z }) => (
        <Brazier key={`${x},${z}`} x={x} z={z} side={side} />
      ))}

      {/* between the drums, a swallow-tailed flag in this army's colour; higher or nearer the wall, it would stand in
          front of the camera when that is tilted low or circling */}
      <group position={[0, floorY, R - 3.2]}>
        <mesh position={[0, 1.7, 0]} raycast={noRaycast}>
          <cylinderGeometry args={[0.05, 0.07, 3.4, 8]} />
          <meshStandardMaterial color={PALETTE.lacquer} roughness={0.8} />
        </mesh>
        <mesh position={[0.05, 2.5, 0]} raycast={noRaycast}>
          <shapeGeometry args={[FLAG]} />
          <meshStandardMaterial color={TEAM[side === 1 ? 'w' : 'b']} side={DoubleSide} roughness={0.9} />
        </mesh>
      </group>

      {/* beyond the wall: limestone peaks in the haze and the Phổ Minh tower before them */}
      {FAR.peaks.map(({ x, z, angle, radius, height }) => (
        // no fog, as with Egypt's pyramids: this far off they would vanish into it, so their colour is already halfway there
        <mesh key={x} position={[x, floorY + height / 2, z]} rotation-y={angle} raycast={noRaycast}>
          <coneGeometry args={[radius, height, 5]} />
          <meshLambertMaterial color={PALETTE.limestone} fog={false} />
        </mesh>
      ))}
      <group position={[FAR.tower.x, floorY, FAR.tower.z]} rotation-y={FAR.tower.angle}>
        {Array.from({ length: TIERS }, (_, i) => {
          const w = 2.2 - i * 0.15;
          return (
            <group key={i} position={[0, 0.4 + i * 0.8, 0]}>
              <mesh raycast={noRaycast}>
                <boxGeometry args={[w, 0.8, w]} />
                <meshStandardMaterial color={PALETTE.brick} roughness={0.9} />
              </mesh>
              <mesh position={[0, 0.4, 0]} raycast={noRaycast}>
                <boxGeometry args={[w + 0.4, 0.12, w + 0.4]} />
                <meshStandardMaterial color={PALETTE.tile} roughness={0.9} />
              </mesh>
            </group>
          );
        })}
        {/* the lotus-bud top */}
        <mesh position={[0, TIERS * 0.8 + 0.35, 0]} scale={[1, 1.5, 1]} raycast={noRaycast}>
          <sphereGeometry args={[0.35, 12, 8]} />
          <meshStandardMaterial color={PALETTE.bronze} roughness={0.6} />
        </mesh>
      </group>
    </group>
  );
}
