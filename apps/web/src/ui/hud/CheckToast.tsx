'use client';

import { AnimatePresence, m } from 'motion/react';
import { useEffect, useState } from 'react';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { EASE } from '../motion';

/** "Check!" over the top of the board for a moment. Screen readers already hear it in the move ("Qh4+"). */
export function CheckToast() {
  const t = useT();
  const check = useGame((s) => (s.inCheck && !s.result ? s.history.length : null)); // one toast per checking move
  const [hidden, setHidden] = useState<number | null>(null);
  useEffect(() => {
    if (check === null) return;
    const timer = setTimeout(() => setHidden(check), 1200);
    return () => clearTimeout(timer);
  }, [check]);

  return (
    <div aria-hidden className="pointer-events-none absolute inset-x-0 top-4 flex justify-center">
      <AnimatePresence>
        {check !== null && check !== hidden && (
          <m.p
            key={check}
            initial={{ opacity: 0, y: -12, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ duration: 0.25, ease: EASE }}
            className="rounded-full border border-danger/50 bg-ink/85 px-5 py-1.5 font-display text-xl font-semibold tracking-wide text-danger shadow-raised backdrop-blur"
          >
            {t.check}!
          </m.p>
        )}
      </AnimatePresence>
    </div>
  );
}
