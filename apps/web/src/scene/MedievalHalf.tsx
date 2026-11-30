import { useLayoutEffect, useRef } from 'react';
import { Color, Object3D, type InstancedMesh } from 'three';
import { Banner } from './Banner';
import { Brazier } from './Brazier';
import { flagstones, noRaycast, ownHalf, ring, type Placement } from './courtyardLayout';
import { COURTYARD, PALETTE, TEAM } from './theme';

const { floorY, wallRadius: R, wallHeight: H, merlonHeight: M } = COURTYARD;
const SLABS = ownHalf(flagstones());
const WALL = ownHalf(ring(R, 32));
const MERLONS = ownHalf(ring(R, 64));
const TOWERS = ownHalf(ring(R, 4, Math.PI / 4));
const BRAZIERS = ownHalf([{ x: 5, z: 5 }, { x: -5, z: 5 }, { x: 5, z: -5 }, { x: -5, z: -5 }]); // the top step's corners
const dummy = new Object3D();

function Flagstones() {
  const mesh = useRef<InstancedMesh>(null!);
  useLayoutEffect(() => {
    const color = new Color();
    SLABS.forEach((slab, i) => {
      dummy.position.set(slab.x, floorY + slab.y - 0.05, slab.z);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.set(slab.w, 1, slab.d);
      dummy.updateMatrix();
      mesh.current.setMatrixAt(i, dummy.matrix);
      mesh.current.setColorAt(i, color.set(PALETTE.stone).multiplyScalar(slab.shade));
    });
    mesh.current.instanceMatrix.needsUpdate = true;
    mesh.current.instanceColor!.needsUpdate = true;
    mesh.current.computeBoundingSphere();
  }, []);
  return (
    <instancedMesh ref={mesh} args={[undefined, undefined, SLABS.length]} receiveShadow raycast={noRaycast}>
      <boxGeometry args={[1, 0.1, 1]} />
      <meshStandardMaterial roughness={0.9} />
    </instancedMesh>
  );
}

/** One box per placement, laid along the wall's circle. */
function RingBoxes({ items, size, y }: { items: Placement[]; size: [number, number, number]; y: number }) {
  const mesh = useRef<InstancedMesh>(null!);
  useLayoutEffect(() => {
    items.forEach(({ x, z, angle }, i) => {
      dummy.position.set(x, y, z);
      dummy.rotation.set(0, angle, 0);
      dummy.scale.set(1, 1, 1);
      dummy.updateMatrix();
      mesh.current.setMatrixAt(i, dummy.matrix);
    });
    mesh.current.instanceMatrix.needsUpdate = true;
    mesh.current.computeBoundingSphere();
  }, [items, y]);
  return (
    <instancedMesh ref={mesh} args={[undefined, undefined, items.length]} receiveShadow raycast={noRaycast}>
      <boxGeometry args={size} />
      <meshStandardMaterial color={PALETTE.stone} roughness={0.95} />
    </instancedMesh>
  );
}

/** The castle's half of the courtyard, authored for the first army's side (+z); Courtyard turns it for the other. */
export function MedievalHalf({ side }: { side: 1 | -1 }) {
  return (
    <group>
      <Flagstones />
      <RingBoxes items={WALL} size={[2.45, H, 0.8]} y={floorY + H / 2} />
      <RingBoxes items={MERLONS} size={[0.55, M, 0.8]} y={floorY + H + M / 2} />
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
