import { Banner } from './Banner';
import { Brazier } from './Brazier';
import { noRaycast, ownHalf, ring } from './courtyardLayout';
import { Flagstones, RingBoxes } from './halfParts';
import { COURTYARD, PALETTE, TEAM } from './theme';

const { floorY, wallRadius: R, wallHeight: H, merlonHeight: M } = COURTYARD;
const WALL = ownHalf(ring(R, 32));
const MERLONS = ownHalf(ring(R, 64));
const TOWERS = ownHalf(ring(R, 4, Math.PI / 4));
const BRAZIERS = ownHalf([{ x: 5, z: 5 }, { x: -5, z: 5 }, { x: 5, z: -5 }, { x: -5, z: -5 }]); // the top step's corners

/** The castle's half of the courtyard, authored for the first army's side (+z); Courtyard turns it for the other. */
export function MedievalHalf({ side }: { side: 1 | -1 }) {
  return (
    <group>
      <Flagstones color={PALETTE.stone} />
      <RingBoxes items={WALL} size={[2.45, H, 0.8]} y={floorY + H / 2} color={PALETTE.stone} />
      <RingBoxes items={MERLONS} size={[0.55, M, 0.8]} y={floorY + H + M / 2} color={PALETTE.stone} />
      {TOWERS.map(({ x, z }) => (
        <group key={`${x},${z}`} position={[x, floorY, z]}>
          <mesh position={[0, 2.1, 0]} raycast={noRaycast}>
            <cylinderGeometry args={[1.3, 1.4, 4.2, 16]} />
            <meshStandardMaterial color={PALETTE.stone} roughness={0.95} />
          </mesh>
          <mesh position={[0, 5.1, 0]} raycast={noRaycast}>
            <coneGeometry args={[1.65, 1.8, 16]} />
            <meshStandardMaterial color={PALETTE.roof} roughness={0.8} />
          </mesh>
        </group>
      ))}
      {BRAZIERS.map(({ x, z }) => (
        <Brazier key={`${x},${z}`} x={x} z={z} side={side} />
      ))}
      {/* the banner stands behind this half's army, in its colour */}
      <Banner color={TEAM[side === 1 ? 'w' : 'b']} side={1} />
    </group>
  );
}
