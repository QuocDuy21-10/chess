import { RoundedBox } from '@react-three/drei';
import { useFrame } from '@react-three/fiber';
import { useRef } from 'react';
import type { Group } from 'three';
import { isDark, SQUARES, squareToWorld } from '@/game/squares';
import { prefersReducedMotion } from '@/state/settings';
import { useGame } from '@/state/store';
import { PALETTE } from './theme';

export function Board() {
  const select = useGame((s) => s.select);
  const selected = useGame((s) => s.selected);
  const targets = useGame((s) => s.targets);
  const lastMove = useGame((s) => s.lastMove);
  const checked = useGame((s) =>
    s.inCheck ? (s.pieces.find((p) => p.type === 'k' && p.color === s.turn)?.square ?? null) : null,
  );
  const markersRef = useRef<Group>(null);

  useFrame(({ clock }) => {
    if (!markersRef.current || prefersReducedMotion()) return;
    const pulse = 1 + Math.sin(clock.elapsedTime * 4) * 0.08;
    for (const child of markersRef.current.children) {
      child.scale.set(pulse, pulse, 1);
    }
  });

  return (
    <group>
      <RoundedBox args={[8.6, 0.4, 8.6]} radius={0.08} position={[0, -0.3, 0]} receiveShadow>
        <meshStandardMaterial color={PALETTE.base} roughness={0.7} />
      </RoundedBox>

      {SQUARES.map((square) => {
        const { x, z } = squareToWorld(square);
        const dark = isDark(square);
        const isChecked = square === checked;
        const isSelected = square === selected;
        const isLast = square === lastMove?.from || square === lastMove?.to;
        const color = isChecked
          ? PALETTE.check
          : isSelected
            ? PALETTE.selected
            : isLast
              ? PALETTE.lastMove
              : dark
                ? PALETTE.darkTile
                : PALETTE.lightTile;
        const emissive = isChecked
          ? PALETTE.check
          : isSelected
            ? PALETTE.selected
            : isLast
              ? PALETTE.lastMove
              : '#000000';
        const emissiveIntensity = isChecked ? 0.65 : isSelected ? 0.28 : isLast ? 0.12 : 0;

        return (
          // tile tops sit at y = 0 (light) and y = -0.02 (dark) so the seams catch the light
          <RoundedBox
            key={square}
            args={[0.98, 0.12, 0.98]}
            radius={0.02}
            position={[x, dark ? -0.08 : -0.06, z]}
            receiveShadow
            onClick={(event) => {
              event.stopPropagation();
              select(square);
            }}
          >
            <meshStandardMaterial
              color={color}
              roughness={dark ? 0.85 : 0.5}
              // glows, so a red king does not blend into its own square
              emissive={emissive}
              emissiveIntensity={emissiveIntensity}
            />
          </RoundedBox>
        );
      })}

      <group ref={markersRef}>
        {targets.map((move) => {
          const { x, z } = squareToWorld(move.to);
          return (
            // a ring marks a capture, a dot marks a quiet move; promotions list one move per piece
            <mesh key={move.san} position={[x, 0.02, z]} rotation={[-Math.PI / 2, 0, 0]}>
              {move.captured ? <ringGeometry args={[0.35, 0.44, 28]} /> : <circleGeometry args={[0.14, 24]} />}
              <meshBasicMaterial color={move.captured ? PALETTE.check : PALETTE.marker} transparent opacity={0.88} />
            </mesh>
          );
        })}
      </group>
    </group>
  );
}
