import { useGLTF } from '@react-three/drei';
import { Suspense, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { Box3, DoubleSide, Object3D, type InstancedMesh, type Mesh } from 'three';
import { Brazier } from './Brazier';
import { greatWallView, noRaycast, ownHalf, ring, STATUE, terracottaRanks } from './courtyardLayout';
import { Flagstones, Gallery, RingBoxes } from './halfParts';
import { ModelBoundary } from './pieces/ModelBoundary';
import { probeWebGL } from './renderer';
import { COURTYARD, PALETTE, TEAM } from './theme';

const { floorY, wallRadius: R, wallHeight: H, merlonHeight: M } = COURTYARD;
const WALL_HEIGHT = H + M; // no merlons, and high enough for the seam's pillar to cover the join
const WALL = ownHalf(ring(R, 32));
const DING = ownHalf([{ x: 2.67, z: R - 3.6 }, { x: -2.67, z: R - 3.6 }, { x: 2.67, z: 3.6 - R }, { x: -2.67, z: 3.6 - R }]); // before the gallery
const BRAZIERS = ownHalf([{ x: 5, z: 5 }, { x: -5, z: 5 }, { x: 5, z: -5 }, { x: -5, z: -5 }]); // the top step's corners
const RANKS = terracottaRanks();
const STATUE_HEIGHT = 1.25; // the pawn's, in squares
const FAR = greatWallView();
const SEGMENTS = FAR.wall.slice(1).map((b, i) => ({ a: FAR.wall[i], b }));
const dummy = new Object3D();

/** The terracotta statues: one mesh drawn at every place in RANKS, standing on the floor. */
function Statues() {
  const [{ software }] = useState(probeWebGL);
  const { scene } = useGLTF(STATUE, false, true);
  const part = useMemo(() => {
    scene.updateMatrixWorld(true);
    return scene.getObjectsByProperty('isMesh', true)[0] as Mesh;
  }, [scene]);
  const mesh = useRef<InstancedMesh>(null!);
  useLayoutEffect(() => {
    const { min, max } = new Box3().setFromObject(part);
    const scale = STATUE_HEIGHT / (max.y - min.y);
    RANKS.forEach(({ x, z, angle }, i) => {
      dummy.position.set(x, floorY - min.y * scale, z);
      dummy.rotation.set(0, angle, 0);
      dummy.scale.setScalar(scale);
      dummy.updateMatrix();
      // the file's node transform goes into each instance: its vertices are quantized integers, which cannot hold it
      mesh.current.setMatrixAt(i, dummy.matrix.multiply(part.matrixWorld));
    });
    mesh.current.instanceMatrix.needsUpdate = true;
    mesh.current.computeBoundingSphere();
  }, [part]);
  // dispose={null}: the geometry and material are the cached file's, shared with the other half.
  // Not drawn by a software renderer, where two Chinese halves' statues would halve the frame rate.
  return (
    <instancedMesh ref={mesh} args={[part.geometry, part.material, RANKS.length]} visible={!software} raycast={noRaycast} dispose={null} />
  );
}

/** The Great Wall's segments, each a box from one point to the next, and its towers. */
function GreatWall() {
  const mesh = useRef<InstancedMesh>(null!);
  useLayoutEffect(() => {
    SEGMENTS.forEach(({ a, b }, i) => {
      dummy.position.set((a.x + b.x) / 2, floorY + (a.y + b.y) / 2 + 0.4, (a.z + b.z) / 2);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.set(1, 1, 1);
      dummy.lookAt(b.x, floorY + b.y + 0.4, b.z); // its +z toward the next point
      dummy.scale.set(1, 1, Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z) + 0.3); // a little overlap at the joints
      dummy.updateMatrix();
      mesh.current.setMatrixAt(i, dummy.matrix);
    });
    mesh.current.instanceMatrix.needsUpdate = true;
    mesh.current.computeBoundingSphere();
  }, []);
  return (
    <>
      <instancedMesh ref={mesh} args={[undefined, undefined, SEGMENTS.length]} raycast={noRaycast}>
        <boxGeometry args={[0.8, 0.8, 1]} />
        <meshLambertMaterial color={PALETTE.farWall} fog={false} />
      </instancedMesh>
      {FAR.towers.map((i) => (
        <mesh key={i} position={[FAR.wall[i].x, floorY + FAR.wall[i].y + 0.9, FAR.wall[i].z]} raycast={noRaycast}>
          <boxGeometry args={[1.3, 1.8, 1.3]} />
          <meshLambertMaterial color={PALETTE.farWall} fog={false} />
        </mesh>
      ))}
    </>
  );
}

/** A Qin–Han palace's half of the courtyard on a rammed-earth terrace: an earthen wall, a gallery of black-lacquered
 *  columns under a grey tiled roof, two bronze ding, a black flag, terracotta statues in files on both flanks of the
 *  dais, and beyond the wall hills crossed by the Great Wall. Authored for the first army's side (+z); Courtyard turns
 *  it for the other. */
export function ChinaHalf({ side }: { side: 1 | -1 }) {
  return (
    <group>
      <Flagstones color={PALETTE.loess} />
      <RingBoxes items={WALL} size={[2.45, WALL_HEIGHT, 0.8]} y={floorY + WALL_HEIGHT / 2} color={PALETTE.sandstoneDark} />
      <Gallery column={PALETTE.blackLacquer} lintel={PALETTE.lacquer} roof={PALETTE.roof} />

      {DING.map(({ x, z }) => (
        <group key={`${x},${z}`} position={[x, floorY, z]}>
          <mesh position={[0, 0.45, 0]} raycast={noRaycast}>
            <boxGeometry args={[1.1, 0.9, 1.1]} />
            <meshStandardMaterial color={PALETTE.stone} roughness={0.9} />
          </mesh>
          {/* a round ding: three legs, a deep bowl, two upright handles, its dark inside facing the camera above */}
          {[0, 1, 2].map((k) => (
            <mesh key={k} position={[Math.sin((k * 2 * Math.PI) / 3) * 0.28, 1.05, Math.cos((k * 2 * Math.PI) / 3) * 0.28]} raycast={noRaycast}>
              <cylinderGeometry args={[0.05, 0.06, 0.3, 8]} />
              <meshStandardMaterial color={PALETTE.bronze} metalness={0.6} roughness={0.45} />
            </mesh>
          ))}
          <mesh position={[0, 1.41, 0]} raycast={noRaycast}>
            <cylinderGeometry args={[0.5, 0.38, 0.42, 20]} />
            <meshStandardMaterial color={PALETTE.bronze} metalness={0.6} roughness={0.45} />
          </mesh>
          <mesh position={[0, 1.621, 0]} rotation-x={-Math.PI / 2} raycast={noRaycast}>
            <circleGeometry args={[0.46, 20]} />
            <meshStandardMaterial color={PALETTE.base} roughness={0.9} />
          </mesh>
          {[-1, 1].map((s) => (
            <mesh key={s} position={[s * 0.38, 1.62, 0]} rotation-y={Math.PI / 2} raycast={noRaycast}>
              <torusGeometry args={[0.1, 0.025, 6, 12, Math.PI]} />
              <meshStandardMaterial color={PALETTE.bronze} metalness={0.6} roughness={0.45} />
            </mesh>
          ))}
        </group>
      ))}
      {BRAZIERS.map(({ x, z }) => (
        <Brazier key={`${x},${z}`} x={x} z={z} side={side} />
      ))}

      {/* between the ding, a black flag bordered in this army's colour; higher or nearer the wall, it would stand in
          front of the camera when that is tilted low or circling */}
      <group position={[0, floorY, R - 3.2]}>
        <mesh position={[0, 1.7, 0]} raycast={noRaycast}>
          <cylinderGeometry args={[0.05, 0.07, 3.4, 8]} />
          <meshStandardMaterial color={PALETTE.blackLacquer} roughness={0.8} />
        </mesh>
        <mesh position={[0.8, 2.9, 0]} raycast={noRaycast}>
          <planeGeometry args={[1.5, 0.8]} />
          <meshStandardMaterial color={TEAM[side === 1 ? 'w' : 'b']} side={DoubleSide} roughness={0.9} />
        </mesh>
        {[0.01, -0.01].map((z) => (
          <mesh key={z} position={[0.8, 2.9, z]} raycast={noRaycast}>
            <planeGeometry args={[1.3, 0.6]} />
            <meshStandardMaterial color={PALETTE.blackLacquer} side={DoubleSide} roughness={0.9} />
          </mesh>
        ))}
      </group>

      {/* while the statues load, or if they fail, the half shows without them */}
      <ModelBoundary resetKey={STATUE} fallback={null}>
        <Suspense fallback={null}>
          <Statues />
        </Suspense>
      </ModelBoundary>

      {/* beyond the wall: hills in the haze and the Great Wall over them; no fog, as with the karst peaks */}
      {FAR.hills.map(({ x, z, angle, radius, height }) => (
        <mesh key={x} position={[x, floorY + height / 2, z]} rotation-y={angle} raycast={noRaycast}>
          <coneGeometry args={[radius, height, 7]} />
          <meshLambertMaterial color={PALETTE.farHill} fog={false} />
        </mesh>
      ))}
      <GreatWall />
    </group>
  );
}
