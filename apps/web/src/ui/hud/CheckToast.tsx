'use client';

import { AnimatePresence, m } from 'motion/react';
import { useEffect, useState } from 'react';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { Shield } from '../icons';
import { EASE } from '../motion';

/** "Check!" over the top of the board for a moment. Screen readers already hear it in the move ("Qh4+"). */
export function CheckToast() {
  const t = useT();
  const check = useGame((s) => (s.inCheck && !s.result ? s.history.length : null)); // one toast per checking move
  const [hidden, setHidden] = useState<number | null>(null);
  useEffect(() => {
    if (check === null) return;
    const timer = setTimeout(() => setHidden(check), 1400);
    return () => clearTimeout(timer);
  }, [check]);

  return (
    <div aria-hidden className="pointer-events-none absolute inset-x-0 top-4 z-20 flex justify-center">
      <AnimatePresence>
        {check !== null && check !== hidden && (
          <m.div
            key={check}
            initial={{ opacity: 0, y: -14, scale: 0.92 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -8, scale: 0.96 }}
            transition={{ duration: 0.25, ease: EASE }}
            className="flex items-center gap-2 rounded-full border border-danger/60 bg-ink/90 px-5 py-1.5 font-display text-xl font-bold tracking-wider text-danger uppercase shadow-glow-danger backdrop-blur-md"
          >
            <Shield className="size-4 text-danger" />
            <span>{t.check}!</span>
          </m.div>
        )}
      </AnimatePresence>
    </div>
  );
}
