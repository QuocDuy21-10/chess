import { useLayoutEffect, useRef } from 'react';
import { Color, Object3D, type InstancedMesh, type Texture } from 'three';
import { flagstones, noRaycast, ownHalf, type Placement } from './courtyardLayout';
import { COURTYARD } from './theme';

// What both courtyard halves are built from.

const SLABS = ownHalf(flagstones());
const dummy = new Object3D();

/** One half's flagstones, each a little darker or lighter than `color`. */
export function Flagstones({ color }: { color: string }) {
  const mesh = useRef<InstancedMesh>(null!);
  useLayoutEffect(() => {
    const shade = new Color();
    SLABS.forEach((slab, i) => {
      dummy.position.set(slab.x, COURTYARD.floorY + slab.y - 0.05, slab.z);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.set(slab.w, 1, slab.d);
      dummy.updateMatrix();
      mesh.current.setMatrixAt(i, dummy.matrix);
      mesh.current.setColorAt(i, shade.set(color).multiplyScalar(slab.shade));
    });
    mesh.current.instanceMatrix.needsUpdate = true;
    mesh.current.instanceColor!.needsUpdate = true;
    mesh.current.computeBoundingSphere();
  }, [color]);
  return (
    <instancedMesh ref={mesh} args={[undefined, undefined, SLABS.length]} receiveShadow raycast={noRaycast}>
      <boxGeometry args={[1, 0.1, 1]} />
      <meshStandardMaterial roughness={0.9} />
    </instancedMesh>
  );
}

/** Puts one instance at each placement, at height `y`, turned to its angle. `items` must keep the same identity. */
function usePlaced(items: Placement[], y: number) {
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
  return mesh;
}

/** One box per placement, laid along the wall's circle. */
export function RingBoxes({ items, size, y, color, map }: {
  items: Placement[];
  size: [number, number, number];
  y: number;
  color: string;
  map?: Texture;
}) {
  const mesh = usePlaced(items, y);
  return (
    <instancedMesh ref={mesh} args={[undefined, undefined, items.length]} receiveShadow raycast={noRaycast}>
      <boxGeometry args={size} />
      <meshStandardMaterial color={color} map={map} roughness={0.95} />
    </instancedMesh>
  );
}

/** One cylinder or cone (top radius, bottom radius, height, sides) per placement, its middle at height `y`. */
export function RingColumns({ items, shape, y, color }: {
  items: Placement[];
  shape: [number, number, number, number];
  y: number;
  color: string;
}) {
  const mesh = usePlaced(items, y);
  return (
    <instancedMesh ref={mesh} args={[undefined, undefined, items.length]} receiveShadow raycast={noRaycast}>
      <cylinderGeometry args={shape} />
      <meshStandardMaterial color={color} roughness={0.95} />
    </instancedMesh>
  );
}
