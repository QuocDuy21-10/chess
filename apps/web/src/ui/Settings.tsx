'use client';

import type { ReactNode } from 'react';
import { play } from '@/audio/audio';
import { useSettings, type Lang } from '@/state/settings';
import { EngineCredit } from './EngineCredit';
import { useT } from './i18n';
import { SoundOn } from './icons';
import { BUTTON, Segmented, Toggle, VolumeSlider } from './kit';
import { Modal } from './Modal';

const LANGUAGES: { value: Lang; label: string; lang: string }[] = [
  { value: 'en', label: 'English', lang: 'en' },
  { value: 'vi', label: 'Tiếng Việt', lang: 'vi' },
];

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-2.5 border-t border-line/60 pt-4 first:border-0 first:pt-0">
      <h3 className="text-xs font-semibold tracking-[0.15em] text-gold uppercase">{title}</h3>
      {children}
    </section>
  );
}

export function Settings({ onClose }: { onClose: () => void }) {
  const t = useT();
  const { lang, masterVolume, musicVolume, sfxVolume, muted, reduceMotion, update } = useSettings();
  const sample = () => play('select'); // lets the player hear the new effects level

  return (
    <Modal label={t.settings} onCancel={onClose}>
      <h2 className="mb-5 font-display text-3xl font-bold text-ivory">{t.settings}</h2>
      <div className="flex flex-col gap-4">
        <Section title={t.language}>
          <Segmented id="language-label" label={t.language} hideLabel value={lang} onChange={(value) => update({ lang: value })} options={LANGUAGES} />
        </Section>

        <Section title={t.sound}>
          <Toggle label={t.mute} pressed={muted} onChange={(value) => update({ muted: value })} />
          <VolumeSlider
            label={t.masterVolume}
            value={masterVolume}
            onChange={(value) => update({ masterVolume: value })}
            onCommit={sample}
          />
          <VolumeSlider
            label={t.musicVolume}
            value={musicVolume}
            onChange={(value) => update({ musicVolume: value })}
          />
          <VolumeSlider
            label={t.sfxVolume}
            value={sfxVolume}
            onChange={(value) => update({ sfxVolume: value })}
            onCommit={sample}
          />
          <button
            type="button"
            onClick={sample}
            className={`${BUTTON.secondary} self-start px-3 text-sm`}
          >
            <SoundOn className="size-4 text-gold-light" />
            {t.soundTest}
          </button>
        </Section>

        <Section title={t.motion}>
          <Toggle label={t.reduceMotion} pressed={reduceMotion} onChange={(value) => update({ reduceMotion: value })} />
        </Section>

        <Section title={t.about}>
          <EngineCredit />
        </Section>

        <button
          autoFocus
          onClick={() => {
            play('click');
            onClose();
          }}
          className={BUTTON.gold}
        >
          {t.done}
        </button>
      </div>
    </Modal>
  );
}
