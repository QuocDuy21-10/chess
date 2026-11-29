'use client';

import { useT } from './i18n';

/** Stockfish is GPL-3.0: the game serves its licence and says where its source is. */
export function EngineCredit() {
  const t = useT();
  const link = 'inline-flex min-h-11 items-center underline decoration-gold/40 underline-offset-2 hover:text-gold-light';
  return (
    <p className="text-xs text-muted">
      {t.engineCredit}{' '}
      <a href="/engine/Copying.txt" target="_blank" className={link}>
        {t.engineLicense}
      </a>
      {' · '}
      <a href="https://github.com/nmrugg/stockfish.js" target="_blank" rel="noreferrer" className={link}>
        {t.engineSource}
      </a>
    </p>
  );
}
