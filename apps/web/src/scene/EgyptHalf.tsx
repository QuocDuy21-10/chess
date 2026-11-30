import { useMemo } from 'react';
import { CanvasTexture, DoubleSide, SRGBColorSpace } from 'three';
import { Brazier } from './Brazier';
import { farView, noRaycast, ownHalf, ring } from './courtyardLayout';
import { Flagstones, RingBoxes, RingColumns } from './halfParts';
import { COURTYARD, PALETTE, TEAM } from './theme';

const { floorY, wallRadius: R, wallHeight: H, merlonHeight: M } = COURTYARD;
const WALL_HEIGHT = H + M; // no merlons, and high enough for the seam's pillar to cover the join
const COLUMN = H + 1.2;
const WALL = ownHalf(ring(R, 32));
const COLUMNS = ownHalf(ring(R - 1.6, 24, Math.PI / 24)); // none on the seam, and a gap for each obelisk
const OBELISKS = ownHalf([{ x: 2.67, z: R - 2 }, { x: -2.67, z: R - 2 }, { x: 2.67, z: 2 - R }, { x: -2.67, z: 2 - R }]);
const BRAZIERS = ownHalf([{ x: 5, z: 5 }, { x: -5, z: 5 }, { x: 5, z: -5 }, { x: -5, z: -5 }]); // the top step's corners
const FAR = farView();
const TRUNK = 4.2;
const FRONDS = FAR.palms.flatMap(({ x, z, angle }) =>
  Array.from({ length: 6 }, (_, i) => ({ x, z, angle: angle + (i / 6) * Math.PI * 2 })),
);

/** The painted band under the wall's top: bands of colour and rows of abstract marks, not readable writing. */
function frieze() {
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 48;
  const g = canvas.getContext('2d')!;
  const band = (y: number, h: number, color: string) => {
    g.fillStyle = color;
    g.fillRect(0, y, 256, h);
  };
  band(0, 48, PALETTE.lightTile);
  band(0, 6, PALETTE.lapis);
  band(6, 3, PALETTE.gold);
  band(39, 3, PALETTE.gold);
  band(42, 6, PALETTE.ochre);
  g.lineWidth = 3;
  for (let i = 0; i < 10; i++) {
    const x = 6 + i * 25.6;
    g.strokeStyle = g.fillStyle = [PALETTE.lapis, PALETTE.ochre, PALETTE.base][i % 3];
    g.beginPath();
    if (i % 5 === 0) g.arc(x + 7, 23, 7, 0, Math.PI * 2); // a disc
    else if (i % 5 === 1) for (let k = 0; k < 3; k++) g.rect(x, 14 + k * 8, 15, 3); // bars
    else if (i % 5 === 2) {
      g.moveTo(x, 30); // a zig-zag
      for (let k = 1; k <= 4; k++) g.lineTo(x + k * 4, k % 2 ? 18 : 30);
    } else if (i % 5 === 3) {
      g.ellipse(x + 7, 19, 4, 6, 0, 0, Math.PI * 2); // a loop over a cross
      g.moveTo(x + 7, 25);
      g.lineTo(x + 7, 35);
      g.moveTo(x + 1, 28);
      g.lineTo(x + 13, 28);
    } else {
      g.moveTo(x, 33); // a triangle
      g.lineTo(x + 7, 15);
      g.lineTo(x + 14, 33);
      g.closePath();
    }
    g.stroke();
  }
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  return texture;
}

/** The temple's half of the courtyard, a hall of papyrus columns above the Nile. Authored for the first army's side
 *  (+z); Courtyard turns it for the other. */
export function EgyptHalf({ side }: { side: 1 | -1 }) {
  const painted = useMemo(() => frieze(), []);
  return (
    <group>
      <Flagstones color={PALETTE.sandstone} />
      <RingBoxes items={WALL} size={[2.45, WALL_HEIGHT, 0.8]} y={floorY + WALL_HEIGHT / 2} color={PALETTE.sandstone} />
      <RingBoxes items={WALL} size={[2.46, 0.5, 0.84]} y={floorY + WALL_HEIGHT - 0.45} color="#ffffff" map={painted} />

      {/* papyrus columns: shaft, painted ring and closed bud */}
      <RingColumns items={COLUMNS} shape={[0.38, 0.46, COLUMN, 12]} y={floorY + COLUMN / 2} color={PALETTE.sandstone} />
      <RingColumns items={COLUMNS} shape={[0.44, 0.44, 0.22, 12]} y={floorY + COLUMN * 0.7} color={PALETTE.lapis} />
      <RingColumns items={COLUMNS} shape={[0.48, 0.48, 0.12, 12]} y={floorY + COLUMN * 0.78} color={PALETTE.ochre} />
      <RingColumns items={COLUMNS} shape={[0.3, 0.56, 0.7, 12]} y={floorY + COLUMN + 0.35} color={PALETTE.sandstoneDark} />

      {OBELISKS.map(({ x, z }) => (
        <group key={`${x},${z}`} position={[x, floorY, z]} rotation-y={Math.PI / 4}>
          <mesh position={[0, 2.5, 0]} raycast={noRaycast}>
            <cylinderGeometry args={[0.24, 0.4, 5, 4]} />
            <meshStandardMaterial color={PALETTE.sandstoneDark} roughness={0.9} />
          </mesh>
          <mesh position={[0, 5.25, 0]} raycast={noRaycast}>
            <coneGeometry args={[0.24, 0.5, 4]} />
            <meshStandardMaterial color={PALETTE.gold} metalness={0.5} roughness={0.35} />
          </mesh>
        </group>
      ))}
      {BRAZIERS.map(({ x, z }) => (
        <Brazier key={`${x},${z}`} x={x} z={z} side={side} />
      ))}

      {/* a flagstaff before the pylon, its pennant in this army's colour */}
      <group position={[0, floorY, R - 0.9]}>
        <mesh position={[0, 2.6, 0]} raycast={noRaycast}>
          <cylinderGeometry args={[0.06, 0.09, 5.2, 8]} />
          <meshStandardMaterial color={PALETTE.wood} roughness={0.9} />
        </mesh>
        <mesh position={[0.85, 4.75, 0]} rotation-z={-Math.PI / 2} scale={[1, 1, 0.08]} raycast={noRaycast}>
          <coneGeometry args={[0.45, 1.6, 3]} />
          <meshStandardMaterial color={TEAM[side === 1 ? 'w' : 'b']} side={DoubleSide} roughness={0.9} />
        </mesh>
      </group>

      {/* beyond the wall: the Nile, palms on its bank and the pyramids far off */}
      <mesh rotation-x={-Math.PI / 2} position={[0, floorY - 0.03, 24]} raycast={noRaycast}>
        <planeGeometry args={[70, 9]} />
        <meshStandardMaterial color={PALETTE.nile} roughness={0.25} metalness={0.3} />
      </mesh>
      <RingColumns items={FAR.palms} shape={[0.12, 0.22, TRUNK, 6]} y={floorY + TRUNK / 2} color={PALETTE.wood} />
      {FRONDS.map(({ x, z, angle }) => (
        <group key={`${x},${angle}`} position={[x, floorY + TRUNK, z]} rotation-y={angle}>
          {/* a frond: a flattened cone reaching out and drooping */}
          <mesh position={[0, -0.15, 0.85]} rotation-x={Math.PI / 2 + 0.35} scale={[1, 1, 0.15]} raycast={noRaycast}>
            <coneGeometry args={[0.35, 1.9, 4]} />
            <meshStandardMaterial color={PALETTE.palm} roughness={0.9} />
          </mesh>
        </group>
      ))}
      {FAR.pyramids.map(({ x, z, angle }, i) => (
        // no fog: this far off they would vanish into it, so their colour is already halfway there
        <mesh key={x} position={[x, floorY + (i ? 3.4 : 4.2), z]} rotation-y={angle} raycast={noRaycast}>
          <coneGeometry args={[i ? 6.5 : 8, i ? 6.8 : 8.4, 4]} />
          <meshLambertMaterial color={PALETTE.haze} fog={false} />
        </mesh>
      ))}
    </group>
  );
}
