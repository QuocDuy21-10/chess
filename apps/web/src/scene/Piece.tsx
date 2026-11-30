import { useFrame } from '@react-three/fiber';
import { Suspense, useDeferredValue, useEffect, useLayoutEffect, useRef } from 'react';
import { Vector3, type Group } from 'three';
import { civ } from '@/civs';
import { squareToWorld } from '@/game/squares';
import type { Piece, Point } from '@/game/types';
import { useGame } from '@/state/store';
import { actors, type ActorHandle } from './actors';
import { Bishop } from './pieces/Bishop';
import { GlbPiece } from './pieces/GlbPiece';
import { ModelBoundary } from './pieces/ModelBoundary';
import { King } from './pieces/King';
import { Knight } from './pieces/Knight';
import { Pawn } from './pieces/Pawn';
import { Queen } from './pieces/Queen';
import type { Rig } from './pieces/rig';
import { Rook } from './pieces/Rook';
import { TEAM, TIMING, walkMs } from './theme';
import { tween } from './tween';

const BUILT = { p: Pawn, n: Knight, b: Bishop, r: Rook, q: Queen, k: King };
const CLIP_MS = { attack: TIMING.attackMs, hit: TIMING.hitMs, die: TIMING.dieMs } as const;

/** One piece on the board. Owns its position and facing, and registers itself as an actor. */
export function PieceActor({ piece }: { piece: Piece }) {
  const group = useRef<Group>(null!); // position and facing
  const model = useRef<Group>(null!); // promotion pop and idle breathing
  const rig = useRef<Rig>(null!);
  const select = useGame((s) => s.select);
  const home = piece.color === 'w' ? Math.PI : 0; // models face +z; the first army faces -z

  // The refs are null once the piece is unmounted, so every tween callback guards against that.
  const turnTo = (angle: number) => {
    const from = group.current.rotation.y;
    const delta = Math.atan2(Math.sin(angle - from), Math.cos(angle - from)); // shortest way round
    void tween(TIMING.turnMs, (t) => {
      if (group.current) group.current.rotation.y = from + delta * t;
    });
  };
  const angleTo = (point: Point) =>
    Math.atan2(point.x - group.current.position.x, point.z - group.current.position.z);

  useEffect(() => {
    const handle: ActorHandle = {
      face: (point) => turnTo(angleTo(point)),
      async moveTo(point, mode) {
        const from = group.current.position.clone();
        const to = new Vector3(point.x, point.y, point.z);
        const distance = from.distanceTo(to);
        if (distance < 1e-3) return;
        turnTo(angleTo(point));
        const ms = mode === 'hop' ? TIMING.hopMs : walkMs(distance);
        await tween(ms, (t) => {
          if (!group.current) return;
          group.current.position.lerpVectors(from, to, t);
          if (mode === 'hop') group.current.position.y = Math.sin(t * Math.PI) * TIMING.hopHeight;
          rig.current?.stride(t === 1 ? 0 : t * distance);
        });
      },
      play: (clip) => tween(CLIP_MS[clip], (t) => rig.current?.[clip]?.(t)),
    };
    actors.set(piece.id, handle);
    return () => void actors.delete(piece.id);
  }, [piece.id]);

  // Snap to the square whenever it changes. After an animated move the piece is already there,
  // so this only shows on a new game or a resync. Then turn back to the home facing.
  useLayoutEffect(() => {
    const { x, y, z } = squareToWorld(piece.square);
    group.current.position.set(x, y, z);
    turnTo(home);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [piece.square]);

  // Promotion: pop when the type changes (not on first mount).
  const shownType = useRef(piece.type);
  useEffect(() => {
    if (shownType.current === piece.type) return;
    shownType.current = piece.type;
    void tween(TIMING.promoteMs, (t) => model.current?.scale.setScalar(0.4 + 0.6 * t));
  }, [piece.type]);

  // Idle: a slight breathing motion, offset per piece so the ranks do not move in unison.
  const offset = piece.id.charCodeAt(4) * 1.7 + piece.id.charCodeAt(5);
  useFrame(({ clock }) => {
    const m = model.current;
    m.scale.y = m.scale.x * (1 + Math.sin(clock.elapsedTime * 2 + offset) * 0.015);
  });

  const Built = BUILT[piece.type];
  const color = TEAM[piece.color];
  const built = <Built ref={rig} color={color} />;
  const armyId = useGame((s) => s.armies[piece.color]);
  // Deferred: while a new set loads, React keeps showing the old one instead of the Suspense fallback.
  const army = civ(useDeferredValue(armyId));
  return (
    <group
      ref={group}
      rotation-y={home}
      onClick={(event) => {
        event.stopPropagation();
        select(piece.square);
      }}
    >
      <group ref={model}>
        <ModelBoundary resetKey={army.models[piece.type].url} fallback={built}>
          <Suspense fallback={built}>
            <GlbPiece model={army.models[piece.type]} height={army.height[piece.type]} ref={rig} color={color} />
          </Suspense>
        </ModelBoundary>
      </group>
    </group>
  );
}
