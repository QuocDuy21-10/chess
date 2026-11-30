'use client';

import type { ReactNode } from 'react';
import { play } from '@/audio/audio';
import { useSettings, type Lang } from '@/state/settings';
import { EngineCredit } from './EngineCredit';
import { useT } from './i18n';
import { BUTTON, Segmented, Toggle } from './kit';
import { Modal } from './Modal';

const LANGUAGES: { value: Lang; label: string; lang: string }[] = [
  { value: 'en', label: 'English', lang: 'en' },
  { value: 'vi', label: 'Tiếng Việt', lang: 'vi' },
];

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-2 border-t border-line/60 pt-4 first:border-0 first:pt-0">
      <h3 className="text-xs font-semibold tracking-[0.15em] text-gold uppercase">{title}</h3>
      {children}
    </section>
  );
}

export function Settings({ onClose }: { onClose: () => void }) {
  const t = useT();
  const { lang, musicVolume, sfxVolume, muted, reduceMotion, update } = useSettings();
  const sample = () => play('select'); // lets the player hear the new effects level
  const slider = 'h-11 w-full accent-gold';

  return (
    <Modal label={t.settings} onCancel={onClose}>
      <h2 className="mb-5 font-display text-3xl font-semibold text-ivory">{t.settings}</h2>
      <div className="flex flex-col gap-4">
        <Section title={t.language}>
          <Segmented id="language-label" label={t.language} value={lang} onChange={(value) => update({ lang: value })} options={LANGUAGES} />
        </Section>

        <Section title={t.sound}>
          <Toggle label={t.mute} pressed={muted} onChange={(value) => update({ muted: value })} />
          <label className="flex flex-col text-sm text-muted">
            {t.musicVolume}
            <input type="range" min={0} max={100} value={Math.round(musicVolume * 100)} onChange={(event) => update({ musicVolume: Number(event.target.value) / 100 })} className={slider} />
          </label>
          <label className="flex flex-col text-sm text-muted">
            {t.sfxVolume}
            <input
              type="range"
              min={0}
              max={100}
              value={Math.round(sfxVolume * 100)}
              onChange={(event) => update({ sfxVolume: Number(event.target.value) / 100 })}
              onPointerUp={sample}
              onKeyUp={(event) => event.key !== 'Tab' && sample()}
              className={slider}
            />
          </label>
        </Section>

        <Section title={t.motion}>
          <Toggle label={t.reduceMotion} pressed={reduceMotion} onChange={(value) => update({ reduceMotion: value })} />
        </Section>

        <Section title={t.about}>
          <EngineCredit />
        </Section>

        <button autoFocus onClick={onClose} className={BUTTON.gold}>
          {t.done}
        </button>
      </div>
    </Modal>
  );
}
