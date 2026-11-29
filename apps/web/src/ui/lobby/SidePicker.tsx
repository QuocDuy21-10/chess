'use client';

import { TEAM } from '@/scene/theme';
import { useSettings } from '@/state/settings';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { Segmented } from '../kit';

/** Which army stands nearest the player. */
export function SidePicker() {
  const t = useT();
  const side = useSettings((s) => s.side);
  const update = useSettings((s) => s.update);
  const animating = useGame((s) => s.phase === 'animating'); // a fight is using the camera
  return (
    <Segmented
      id="side-label"
      label={t.sideLabel}
      value={side}
      disabled={animating}
      onChange={(value) => update({ side: value })}
      options={(['w', 'b'] as const).map((color) => ({
        value: color,
        label: (
          <>
            <span aria-hidden className="size-3 rounded-full" style={{ background: TEAM[color] }} />
            {t.team[color]}
          </>
        ),
      }))}
    />
  );
}
