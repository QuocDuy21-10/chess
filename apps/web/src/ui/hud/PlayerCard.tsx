'use client';

import type { Color } from 'chess.js';
import { useEffect, useState } from 'react';
import { useComputer } from '@/engine/computer';
import { captured, GLYPH } from '@/game/material';
import { useOnline } from '@/net/online';
import { TEAM } from '@/scene/theme';
import { useGame } from '@/state/store';
import { useT } from '../i18n';
import { Cpu, Shield, Users } from '../icons';

const other = (color: Color): Color => (color === 'w' ? 'b' : 'w');

/** One army: who plays it, what it has taken, its clock. The side to move glows. Each name is rendered once. */
export function PlayerCard({ color, className = '' }: { color: Color; className?: string }) {
  const t = useT();
  const mode = useGame((s) => s.mode);
  const seat = useGame((s) => s.seat);
  const toMove = useGame((s) => s.result === null && s.turn === color);
  const inCheck = useGame((s) => s.result === null && s.inCheck && s.turn === color);
  const pieces = useGame((s) => s.pieces);
  const player = useOnline((s) => (mode === 'online' ? s.players[color] : null)); // online: the account in that seat
  const level = useComputer((s) => s.level);
  const machine = mode === 'computer' && color !== seat;
  const thinking = useComputer((s) => s.thinking) && machine;
  const { taken, lead } = captured(pieces)[color];
  const name = player ? `${player.name} · ${player.rating}` : machine ? t.computerName(t.level[level]) : t.team[color];

  return (
    <section
      aria-label={t.team[color]}
      data-active={toMove}
      data-check={inCheck}
      className={`relative flex min-w-0 items-center gap-3 border-b border-line/50 bg-surface/90 px-3 py-2 backdrop-blur-md transition-[box-shadow,border-color,background-color] duration-250 data-[active=true]:bg-surface-2/85 data-[active=true]:shadow-[inset_3px_0_0_var(--color-emerald-bright)] data-[check=true]:shadow-[inset_3px_0_0_var(--color-danger)] landscape:mx-3 landscape:my-1 landscape:rounded-lg landscape:border landscape:border-line/80 landscape:bg-surface-2/65 landscape:px-3 landscape:py-2.5 landscape:shadow-card landscape:data-[active=true]:border-emerald-bright/55 landscape:data-[active=true]:shadow-glow-emerald landscape:data-[check=true]:border-danger/60 landscape:data-[check=true]:shadow-glow-danger short:landscape:mx-2 short:landscape:gap-2 short:landscape:px-2.5 short:landscape:py-1.5 ${className}`}
    >
      {/* Army crest / avatar */}
      <div
        aria-hidden
        data-active={toMove}
        data-check={inCheck}
        className="relative grid size-9 shrink-0 place-items-center rounded-md border border-white/10 shadow-inner transition-transform duration-200 data-[active=true]:scale-105 data-[active=true]:animate-pulse-ring data-[check=true]:animate-pulse-danger short:landscape:size-7"
        style={{ background: `linear-gradient(135deg, ${TEAM[color]}, #090d14)` }}
      >
        {machine ? <Cpu className="size-4 text-ivory/90" /> : mode === 'online' ? <Shield className="size-4 text-ivory/90" /> : <Users className="size-4 text-ivory/90" />}
      </div>

      <div className="min-w-0 flex-1">
        <p className="flex items-center gap-1.5 truncate text-sm font-semibold text-ivory">
          <span className="truncate">{name}</span>
          {color === seat && (
            <span className="shrink-0 rounded-sm bg-gold/15 px-1.5 py-0.5 text-[0.625rem] font-semibold tracking-wider text-gold-light uppercase">
              {t.you}
            </span>
          )}
        </p>
        <p className="mt-0.5 flex min-h-4 items-center gap-1.5 text-xs text-muted">
          {taken.length > 0 && (
            <span className="truncate tracking-tighter" style={{ color: TEAM[other(color)] }}>
              <span className="sr-only">{t.captured}: </span>
              {taken.map((type) => GLYPH[type]).join('')}
            </span>
          )}
          {lead > 0 && (
            <span className="rounded-sm bg-gold/15 px-1 font-semibold text-gold-light tabular-nums">+{lead}</span>
          )}
          {thinking && (
            <span
              role="status"
              className="animate-shimmer bg-[linear-gradient(90deg,var(--color-muted),var(--color-gold-light),var(--color-muted))] bg-[length:200%_100%] bg-clip-text font-medium text-transparent"
            >
              {t.thinking}
            </span>
          )}
        </p>
      </div>
      <Clock color={color} />
    </section>
  );
}

/** A time is known when something happens; in between, this counts down. Only the running clock ticks. */
function Clock({ color }: { color: Color }) {
  const mode = useGame((s) => s.mode);
  const online = useOnline((s) => s);
  const computer = useComputer((s) => s);
  const { clocks, clocksAt, running } = mode === 'computer' ? computer : online;
  const [now, setNow] = useState(0);
  useEffect(() => {
    if (running !== color) return;
    const timer = setInterval(() => setNow(performance.now()), 250);
    return () => clearInterval(timer);
  }, [running, color]);
  if (mode === 'local' || (mode === 'computer' && !computer.minutes)) return null;

  // `now` is older than `clocksAt` until the first tick after a change, hence the floor at zero
  const elapsed = color === running ? Math.max(0, now - clocksAt) : 0;
  const seconds = Math.ceil(Math.max(0, clocks[color] - elapsed) / 1000);
  const urgency = seconds <= 30 ? 'danger' : seconds <= 60 ? 'warn' : 'normal';

  return (
    <span
      data-running={color === running}
      data-urgency={urgency}
      className="rounded-md border border-line/70 bg-ink/70 px-2.5 py-1 text-base font-bold text-ivory tabular-nums transition-colors data-[running=true]:border-emerald-bright/45 data-[running=true]:bg-emerald/15 data-[running=true]:text-emerald-bright data-[urgency=warn]:border-amber/50 data-[urgency=warn]:text-amber data-[urgency=danger]:border-danger/60 data-[urgency=danger]:bg-danger/15 data-[urgency=danger]:text-danger data-[running=true]:data-[urgency=danger]:animate-pulse-danger landscape:text-xl short:landscape:px-1.5 short:landscape:py-0.5 short:landscape:text-sm"
    >
      {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, '0')}
    </span>
  );
}
