'use client';

import { CIV_IDS, CIVS } from '@/civs';
import { useSettings } from '@/state/settings';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { Segmented } from '../kit';

/** Which civilization an army fields. Shows nothing while there is only one to choose. */
export function CivPicker({ setting }: { setting: 'civ' | 'otherCiv' }) {
  const t = useT();
  const lang = useSettings((s) => s.lang);
  const value = useSettings((s) => s[setting]);
  const update = useSettings((s) => s.update);
  const animating = useGame((s) => s.phase === 'animating'); // a fight is using the camera
  if (CIV_IDS.length < 2) return null;
  return (
    <Segmented
      id={`${setting}-label`}
      label={setting === 'civ' ? t.yourArmy : t.otherArmy}
      value={value}
      columns={2}
      disabled={animating}
      onChange={(id) => update(setting === 'civ' ? { civ: id } : { otherCiv: id })}
      options={CIV_IDS.map((id) => ({ value: id, label: CIVS[id].name[lang] }))}
    />
  );
}
