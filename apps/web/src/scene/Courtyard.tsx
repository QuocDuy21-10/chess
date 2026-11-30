import { DEFAULT_CIV, isCivId } from '@chess/shared/civs';
import { RoundedBox } from '@react-three/drei';
import { useGame } from '@/state/store';
import { DAIS_HALF, noRaycast } from './courtyardLayout';
import { HALVES } from './halves';
import { COURTYARD, PALETTE } from './theme';

const { floorY, wallRadius: R, wallHeight: H, merlonHeight: M } = COURTYARD;

/** Where two civilizations' halves meet, left and right of the board: a strip of plain paving and a pillar at the wall. */
function Seam() {
  const length = R - DAIS_HALF;
  return (
    <>
      {[1, -1].map((s) => (
        <group key={s}>
          <mesh position={[s * (DAIS_HALF + length / 2), floorY + 0.03, 0]} receiveShadow raycast={noRaycast}>
            <boxGeometry args={[length, 0.06, 1]} />
            <meshStandardMaterial color={PALETTE.stoneDark} roughness={0.95} />
          </mesh>
          <mesh position={[s * R, floorY + (H + M + 0.6) / 2, 0]} raycast={noRaycast}>
            <cylinderGeometry args={[0.75, 0.85, H + M + 0.6, 12]} />
            <meshStandardMaterial color={PALETTE.stone} roughness={0.95} />
          </mesh>
        </group>
      ))}
    </>
  );
}

/** The courtyard around the board: a shared dais and ground, and behind each army its civilization's half.
 *  Nothing here takes a click or casts a shadow. */
export function Courtyard() {
  const w = useGame((s) => s.armies.w);
  const b = useGame((s) => s.armies.b);
  // An id this build does not know (a newer server's) gets the default civilization's half.
  const White = HALVES[isCivId(w) ? w : DEFAULT_CIV];
  const Black = HALVES[isCivId(b) ? b : DEFAULT_CIV];
  return (
    <group>
      {/* the dais: two steps under the walnut base, whose bottom is at y = -0.5 */}
      <RoundedBox args={[11, 0.3, 11]} radius={0.06} position={[0, -0.65, 0]} receiveShadow raycast={noRaycast}>
        <meshStandardMaterial color={PALETTE.stone} roughness={0.85} />
      </RoundedBox>
      <RoundedBox args={[13, 0.3, 13]} radius={0.06} position={[0, -0.95, 0]} receiveShadow raycast={noRaycast}>
        <meshStandardMaterial color={PALETTE.stoneDark} roughness={0.9} />
      </RoundedBox>

      {/* grout between the flagstones, then earth beyond the wall that fades into the fog */}
      <mesh rotation-x={-Math.PI / 2} position={[0, floorY - 0.02, 0]} receiveShadow raycast={noRaycast}>
        <circleGeometry args={[R, 48]} />
        <meshStandardMaterial color={PALETTE.stoneDark} roughness={1} />
      </mesh>
      <mesh rotation-x={-Math.PI / 2} position={[0, floorY - 0.04, 0]} raycast={noRaycast}>
        <circleGeometry args={[80, 48]} />
        <meshStandardMaterial color={PALETTE.earth} roughness={1} />
      </mesh>
      <White side={1} />
      {/* turned, not mirrored, so normals and lettering stay right */}
      <group rotation-y={Math.PI}>
        <Black side={-1} />
      </group>
      {w !== b && <Seam />}
    </group>
  );
}
