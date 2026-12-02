'use client';

import type { Color } from 'chess.js';
import { useEffect, useState } from 'react';
import { useComputer } from '@/engine/computer';
import { captured, GLYPH } from '@/game/material';
import { useOnline } from '@/net/online';
import { TEAM } from '@/scene/theme';
import { useGame } from '@/state/store';
import { useT } from '../i18n';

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
      className={`relative flex min-w-0 items-center gap-3 bg-surface px-3 py-2 transition-[box-shadow,border-color] duration-250 data-[active=true]:shadow-[inset_3px_0_0_var(--color-emerald-bright)] landscape:mx-3 landscape:my-1 landscape:rounded-md landscape:border landscape:border-line landscape:bg-surface-2/60 landscape:data-[active=true]:border-emerald/60 short:landscape:mx-2 short:landscape:gap-2 short:landscape:px-2 short:landscape:py-1 ${className}`}
    >
      <span
        aria-hidden
        data-check={inCheck}
        className="size-3 shrink-0 rounded-full ring-2 ring-ink data-[check=true]:animate-pulse-danger data-[check=true]:ring-danger"
        style={{ background: TEAM[color] }}
      />
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-medium text-ivory">
          {name}
          {color === seat && <span className="text-muted"> ({t.you})</span>}
        </p>
        <p className="flex min-h-4 items-center gap-1.5 text-xs text-muted">
          {taken.length > 0 && (
            <span className="truncate tracking-tighter" style={{ color: TEAM[other(color)] }}>
              <span className="sr-only">{t.captured}: </span>
              {taken.map((type) => GLYPH[type]).join('')}
            </span>
          )}
          {lead > 0 && <span className="font-semibold text-gold-light">+{lead}</span>}
          {thinking && (
            <span
              role="status"
              className="animate-shimmer bg-[linear-gradient(90deg,var(--color-muted),var(--color-ivory),var(--color-muted))] bg-[length:200%_100%] bg-clip-text text-transparent"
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
  return (
    <span
      data-running={color === running}
      data-low={seconds <= 30}
      className="rounded-sm px-2 py-0.5 text-lg font-semibold text-ivory tabular-nums data-[low=true]:text-danger data-[running=true]:data-[low=true]:animate-pulse-danger data-[running=true]:data-[low=false]:bg-emerald/10 data-[running=true]:data-[low=false]:text-emerald-bright landscape:text-2xl short:landscape:px-1 short:landscape:text-base"
    >
      {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, '0')}
    </span>
  );
}
