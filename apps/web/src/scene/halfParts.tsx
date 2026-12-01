import { useLayoutEffect, useRef } from 'react';
import { Color, Object3D, type InstancedMesh, type Texture } from 'three';
import { flagstones, noRaycast, ownHalf, ring, type Placement } from './courtyardLayout';
import { COURTYARD, PALETTE } from './theme';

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

const { floorY, wallRadius: R, wallHeight: H, merlonHeight: M } = COURTYARD;
const GALLERY_TOP = floorY + H + M - 0.4; // under the wall's top, so the roof does not hide the far view
const EAVES = ownHalf(ring(R - 0.8, 32, Math.PI / 32)); // from the wall over the gallery; none on the seam
const LINTEL = ownHalf(ring(R - 1.6, 32, Math.PI / 32));
const COLUMNS = ownHalf(ring(R - 1.6, 24, Math.PI / 24)); // none on the seam
const WALL_TOP = ownHalf(ring(R, 32));

/** A roofed walkway along the inside of the wall: columns on stone bases, a lintel, one tiled roof from the wall
 *  over it, and a row of tiles on the wall's top. The Đại Việt and Chinese halves share it. */
export function Gallery({ column, lintel, roof }: { column: string; lintel: string; roof: string }) {
  return (
    <>
      <RingColumns items={COLUMNS} shape={[0.2, 0.2, GALLERY_TOP - floorY, 10]} y={(floorY + GALLERY_TOP) / 2} color={column} />
      <RingColumns items={COLUMNS} shape={[0.32, 0.38, 0.25, 10]} y={floorY + 0.125} color={PALETTE.stone} />
      <RingBoxes items={LINTEL} size={[2.3, 0.25, 0.3]} y={GALLERY_TOP - 0.12} color={lintel} />
      <RingBoxes items={EAVES} size={[2.5, 0.2, 2.9]} y={GALLERY_TOP + 0.1} color={roof} />
      <RingBoxes items={WALL_TOP} size={[2.46, 0.3, 0.4]} y={GALLERY_TOP + 0.28} color={roof} />
    </>
  );
}
