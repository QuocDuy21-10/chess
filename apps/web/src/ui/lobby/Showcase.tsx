'use client';

import { m } from 'motion/react';
import { EngineCredit } from '../EngineCredit';
import { useT } from '../i18n';
import { Keyboard, Swords, Users } from '../icons';
import { CARD } from '../kit';
import { EASE } from '../motion';

const ICONS = [Swords, Users, Keyboard];

/** "How it plays", revealed on scroll, and the footer. */
export function Showcase() {
  const t = useT();
  return (
    <>
      <section id="how" aria-labelledby="how-title" className="scroll-mt-6 py-16">
        <div className="flex items-center gap-4">
          <h2 id="how-title" className="font-display text-3xl font-bold text-ivory sm:text-4xl">
            {t.howItPlays}
          </h2>
          <div aria-hidden className="h-px flex-1 bg-gradient-to-r from-gold/35 to-transparent" />
        </div>
        <ul className="mt-8 grid gap-4 md:grid-cols-3">
          {t.features.map((feature, i) => {
            const Icon = ICONS[i];
            return (
              <m.li
                key={feature.title}
                initial={{ opacity: 0, y: 24 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.4 }}
                transition={{ duration: 0.5, ease: EASE, delay: i * 0.08 }}
                className={`${CARD} relative overflow-hidden p-6 transition-colors hover:border-gold/40`}
              >
                <div aria-hidden className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-gold/40 to-transparent" />
                <div className="flex items-center justify-between">
                  <span aria-hidden className="grid size-11 place-items-center rounded-md border border-gold/25 bg-gold/10 text-gold-light">
                    <Icon className="size-6" />
                  </span>
                  <span aria-hidden className="font-display text-2xl font-bold text-gold/25 tabular-nums">
                    0{i + 1}
                  </span>
                </div>
                <h3 className="mt-4 font-display text-xl font-bold text-ivory">{feature.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-muted">{feature.body}</p>
              </m.li>
            );
          })}
        </ul>
      </section>
      <footer className="flex flex-col gap-1 border-t border-gold/15 pt-4 text-xs text-muted sm:flex-row sm:items-center sm:justify-between">
        {/* the year at build and in the browser can differ on New Year's Eve */}
        <p suppressHydrationWarning>{t.footerRights(new Date().getFullYear())}</p>
        {/* the page Google's sign-in screen links to; a new tab, because leaving this one would lose the game */}
        <a href="/privacy.html" target="_blank" className="inline-flex min-h-11 items-center underline decoration-gold/40 underline-offset-2 hover:text-gold-light">
          {t.privacy}
        </a>
        <EngineCredit />
      </footer>
    </>
  );
}
