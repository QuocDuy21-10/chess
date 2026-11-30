'use client';

import { PerformanceMonitor, useGLTF } from '@react-three/drei';
import { Canvas, useFrame, type Dpr } from '@react-three/fiber';
import { useEffect, useState } from 'react';
import { civ, DEFAULT_CIV } from '@/civs';
import { useSettings } from '@/state/settings';
import { useGame } from '@/state/store';
import { useT } from '@/ui/i18n';
import { Board } from './Board';
import { CameraRig } from './CameraRig';
import { Courtyard } from './Courtyard';
import { PieceActor } from './Piece';
import { probeWebGL } from './renderer';
import { PALETTE } from './theme';
import { tickTweens } from './tween';

// The default set is fetched as soon as the scene's code loads, so the pieces swap during the opening camera descent.
for (const { url } of Object.values(civ(DEFAULT_CIV).models)) useGLTF.preload(url, false, true);

/** Fetches the models of both armies' civilizations as soon as they are chosen, before the pieces ask for them. */
function PreloadArmies() {
  const w = useGame((s) => s.armies.w);
  const b = useGame((s) => s.armies.b);
  useEffect(() => {
    for (const id of new Set([w, b])) for (const { url } of Object.values(civ(id).models)) useGLTF.preload(url, false, true);
  }, [w, b]);
  return null;
}

function TweenTicker() {
  useFrame((_, delta) => tickTweens(delta * 1000));
  return null;
}

/** Loaded with ssr: false, so `document` is always available here. */
export default function Scene({ orbit }: { orbit: boolean }) {
  const pieces = useGame((s) => s.pieces);
  const select = useGame((s) => s.select);
  const side = useSettings((s) => s.side);
  const seat = useGame((s) => s.seat);
  const lightZ = (seat ?? side) === 'w' ? 6 : -6; // the key light stays on the camera's side
  const [{ webgl, software }] = useState(probeWebGL);
  // The GPU's cost grows with the pixel count: 1.5 looks as sharp as 2 on a retina screen; a slow GPU drops to 1.
  const [dpr, setDpr] = useState<Dpr>([1, 1.5]);
  const t = useT();

  if (!webgl) {
    return (
      <div className="grid h-full place-items-center p-6">
        <p role="alert" className="max-w-sm rounded-lg border border-gold/20 bg-surface p-6 text-center text-muted shadow-card">
          {t.noWebGL}
        </p>
      </div>
    );
  }

  return (
    // On a CPU renderer every pixel is costly: draw at a lower resolution and without shadows, to stay playable.
    <Canvas shadows={!software} dpr={software ? 0.5 : dpr} onPointerMissed={() => select(null)}>
      <PerformanceMonitor onDecline={() => setDpr(1)} />
      <color attach="background" args={[PALETTE.background]} />
      <fog attach="fog" args={[PALETTE.background, 18, 45]} />
      <hemisphereLight args={[PALETTE.skyFill, PALETTE.earth, 0.8]} />
      <directionalLight
        position={[5, 10, lightZ]}
        color={PALETTE.sun}
        intensity={1.8}
        castShadow
        shadow-mapSize={[2048, 2048]}
        // the shadow map covers the board, not the courtyard, so the pieces' shadows stay sharp
        shadow-camera-left={-6}
        shadow-camera-right={6}
        shadow-camera-top={6}
        shadow-camera-bottom={-6}
      />
      <TweenTicker />
      <PreloadArmies />
      <CameraRig orbit={orbit} />
      <Courtyard />
      <Board />
      {pieces.map((piece) => (
        <PieceActor key={piece.id} piece={piece} />
      ))}
    </Canvas>
  );
}
