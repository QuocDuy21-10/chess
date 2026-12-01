'use client';

import { play } from '@/audio/audio';
import { useComputer } from '@/engine/computer';
import { COMPUTER_TIMES, LEVELS } from '@/engine/levels';
import { useSettings } from '@/state/settings';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { BUTTON, Segmented } from '../kit';
import { CivPicker } from './CivPicker';
import { SidePicker } from './SidePicker';

/** Choosing the side, the computer's strength and the time, then starting. */
export function ComputerPanel({ onBack, onPlay }: { onBack: () => void; onPlay: () => void }) {
  const t = useT();
  const level = useSettings((s) => s.computerLevel);
  const minutes = useSettings((s) => s.computerMinutes);
  const update = useSettings((s) => s.update);
  const failed = useComputer((s) => s.error !== null);
  const start = useComputer((s) => s.start);
  const animating = useGame((s) => s.phase === 'animating');

  function begin() {
    play('click');
    void start(); // the engine loads behind the camera's descent; the machine moves once it is ready
    onPlay();
  }

  return (
    <>
      {failed && (
        <p role="alert" className="text-sm text-danger">
          {t.engineError}
        </p>
      )}
      <SidePicker />
      <CivPicker setting="civ" />
      <Segmented
        id="level-label"
        label={t.strength}
        value={level}
        columns={2}
        onChange={(value) => update({ computerLevel: value })}
        options={LEVELS.map((value) => ({ value, label: t.level[value] }))}
      />
      <Segmented
        id="computer-time-label"
        label={t.timeControl}
        value={minutes}
        columns={2}
        onChange={(value) => update({ computerMinutes: value })}
        options={COMPUTER_TIMES.map((value) => ({ value, label: value ? t.minutes(value) : t.unlimited }))}
      />
      <button autoFocus onClick={begin} disabled={animating} className={BUTTON.gold}>
        {t.start}
      </button>
      <button onClick={onBack} className={BUTTON.secondary}>
        {t.back}
      </button>
    </>
  );
}
