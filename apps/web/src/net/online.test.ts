import { createApp } from '@chess/server/app';
import { connectTest, truncate } from '@chess/server/test-db';
import type { CivId } from '@chess/shared/civs';
import type { ClientEvents, CreateAck, RoomState, ServerEvents } from '@chess/shared/protocol';
import { io, type Socket } from 'socket.io-client';
import { afterAll, afterEach, beforeEach, expect, test, vi } from 'vitest';
import { useSettings } from '@/state/settings';
import { useGame } from '@/state/store';
import { useAccount } from './account';
import { useOnline } from './online';

// This device's side of an online game, against the real server. The opponent is a bare socket.

type Client = Socket<ServerEvents, ClientEvents>;

const me = vi.hoisted(() => ({ cookie: '' })); // this device's sid cookie
vi.mock('socket.io-client', async (importOriginal) => {
  const real = await importOriginal<typeof import('socket.io-client')>();
  // A browser sends its cookie with the handshake; Node has no cookie jar, so the store's socket gets it here.
  // A socket that names its own headers (Bob's) keeps them.
  type Options = Parameters<typeof real.io>[1];
  const io = ((url: string, options: Options = {}) =>
    real.io(url, { extraHeaders: { cookie: me.cookie }, ...options })) as typeof real.io;
  return { ...real, io };
});

const online = () => useOnline.getState();
const game = () => useGame.getState();
const stored = new Map<string, string>();
const replaceState = vi.fn();
let app: ReturnType<typeof createApp>;
let port: number;
let skew: number; // milliseconds added to the server's clock
let bob: Client;
let bobCookie: string;
const { pool, db } = connectTest();
afterAll(() => pool.end());

/** A new user with a session. Returns their sid cookie. */
async function signUp(name: string) {
  const { rows } = await pool.query('INSERT INTO users (display_name) VALUES ($1) RETURNING id', [name]);
  return `sid=${await app.sessions.create(rows[0].id)}`;
}

/** A bare client signed in as `cookie`. */
const connectAs = (cookie: string): Client =>
  io(`http://localhost:${port}`, { transports: ['websocket'], reconnection: false, extraHeaders: { cookie } });

beforeEach(async () => {
  skew = 0;
  await truncate(pool);
  app = createApp({ db, providers: {}, now: () => Date.now() + skew });
  port = await app.listen(0);
  me.cookie = await signUp('Me');
  bobCookie = await signUp('Bob');
  stored.clear();
  replaceState.mockClear();
  vi.stubEnv('NEXT_PUBLIC_SERVER_URL', `http://localhost:${port}`);
  vi.stubGlobal('location', { protocol: 'http:', hostname: 'localhost', pathname: '/' });
  vi.stubGlobal('history', { replaceState });
  vi.stubGlobal('localStorage', {
    getItem: (name: string) => stored.get(name) ?? null,
    setItem: (name: string, value: string) => void stored.set(name, value),
  });
  bob = connectAs(bobCookie);
});

afterEach(async () => {
  online().leave();
  bob.disconnect();
  await until(() => game().phase !== 'animating');
  await app.close();
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});

async function until(condition: () => boolean) {
  while (!condition()) await new Promise((resolve) => setTimeout(resolve, 10));
}

const bobJoins = (roomId: string) => new Promise((resolve) => bob.emit('join', { roomId }, resolve));
const bobMoves = (move: string) => new Promise((resolve) => bob.emit('move', move, resolve));

/** This device creates a room and plays the first army; Bob joins it. */
async function startGame() {
  online().create(5);
  await until(() => online().status === 'waiting');
  const roomId = online().roomId!;
  await bobJoins(roomId);
  await until(() => online().status === 'playing');
  return roomId;
}

test('a created room waits for an opponent, then both sides play', async () => {
  useGame.setState({ armies: { w: 'stale', b: 'stale' } } as never);
  online().create(5);
  expect(online().status).toBe('connecting');
  await until(() => online().status === 'waiting');
  const roomId = online().roomId!;
  expect(replaceState).toHaveBeenLastCalledWith(null, '', `?room=${roomId}`);
  expect(game()).toMatchObject({ seat: 'w', mode: 'online' });
  expect(game().submitText('e4')).toBe(false); // nobody to play against yet

  await bobJoins(roomId);
  await until(() => online().status === 'playing');
  expect(online()).toMatchObject({ running: 'w', connected: true, opponentOnline: true });
  expect(online().players).toEqual({
    w: { name: 'Me', rating: 1500, civ: 'medieval' },
    b: { name: 'Bob', rating: 1500, civ: 'medieval' },
  });
  expect(game().armies).toEqual({ w: 'medieval', b: 'medieval' }); // the board follows the room's seats
  expect(online().clocks.w).toBeGreaterThan(299_000);

  // A move made here reaches the opponent.
  const seen = new Promise<RoomState>((resolve) => bob.on('state', (s) => s.moves.length === 1 && resolve(s)));
  expect(game().submitText('e4')).toBe(true);
  expect((await seen).moves).toEqual(['e2e4']);
  await until(() => game().phase === 'idle' && online().running === 'b');
  expect(game().submitText('d4')).toBe(false); // the turn has passed

  // A move made there is played here.
  await bobMoves('e7e5');
  await until(() => game().history.length === 2);
  expect(game().history).toEqual(['e4', 'e5']);
  expect(online().running).toBe('w');

  // A resignation is a result only the server knows.
  bob.emit('resign', () => {});
  await until(() => game().result !== null);
  expect(game().result).toEqual({ reason: 'resign', winner: 'w' });
  expect(online().running).toBeNull();

  online().leave();
  expect(online()).toMatchObject({ status: 'off', roomId: null, error: null });
  expect(game()).toMatchObject({ seat: null, send: null });
  expect(replaceState).toHaveBeenLastCalledWith(null, '', '/');
  await until(() => game().history.length === 0 && game().result === null);
});

test('a room joined from a link gives the free seat', async () => {
  const made = await new Promise<CreateAck>((resolve) =>
    bob.emit('create', { color: 'w', minutes: 5 }, resolve),
  );
  if ('error' in made) throw new Error(made.error);
  await bobJoins(made.roomId);

  online().join(made.roomId);
  await until(() => online().status === 'playing');
  expect(game().seat).toBe('b');
  expect(game().submitText('e5')).toBe(false); // the first army moves first

  await bobMoves('e2e4');
  await until(() => game().history.length === 1);
  expect(game().submitText('e5')).toBe(true);
});

test("create and join send the player's civilization", async () => {
  // With one civilization a sent id and a missing one mean the same, so send one the server refuses.
  useSettings.setState({ civ: 'atlantis' as CivId });
  online().create(5);
  await until(() => online().status === 'off' || online().status === 'waiting');
  expect(online().error).toBe('unreachable'); // what a refused create shows

  const made = await new Promise<CreateAck>((resolve) => bob.emit('create', { color: 'w', minutes: 5 }, resolve));
  if ('error' in made) throw new Error(made.error);
  online().join(made.roomId);
  await until(() => online().status === 'off' || online().status === 'waiting');
  expect(online().error).toBe('not-found'); // what a refused join shows
  useSettings.setState({ civ: 'medieval' });
});

test('a room that does not exist returns to the menu with the reason', async () => {
  online().join('abcdefgh');
  await until(() => online().error !== null);
  expect(online()).toMatchObject({ status: 'off', roomId: null, error: 'not-found' });
  expect(game().seat).toBeNull();
});

test('without a session the menu is told to sign in, and an invite link keeps its room', async () => {
  me.cookie = '';
  useAccount.setState({ status: 'signed-in' });
  online().join('abcdefgh');
  await until(() => online().error !== null);
  expect(online()).toMatchObject({ status: 'off', roomId: null, error: 'signed-out' });
  expect(useAccount.getState().status).toBe('signed-out');
  expect(replaceState).not.toHaveBeenCalled(); // the address still says ?room=abcdefgh
});

test('a server that cannot be reached is reported', async () => {
  vi.stubEnv('NEXT_PUBLIC_SERVER_URL', 'http://localhost:9'); // nothing listens there
  online().create(5);
  await until(() => online().error !== null);
  expect(online()).toMatchObject({ status: 'off', error: 'unreachable' });
});

test('a refused move puts the board back to what the server has', async () => {
  await startGame();
  skew = 5 * 60_000; // this side's clock has run out, though the server's timer has not fired
  expect(game().submitText('e4')).toBe(true);
  await until(() => game().result !== null);
  expect(game()).toMatchObject({ history: [], result: { reason: 'timeout', winner: 'b' } });
});

test('a dropped connection locks the board, then picks the game up where the server has it', async () => {
  await startGame();
  expect(game().submitText('e4')).toBe(true);
  await until(() => game().phase === 'idle' && online().running === 'b');

  for (const socket of app.io.sockets.sockets.values()) if (socket.data.color === 'w') socket.conn.close();
  await until(() => !online().connected);
  expect(game().send).toBeNull();

  await bobMoves('e7e5'); // played while this device was away
  await until(() => online().connected);
  await until(() => game().history.length === 2);
  expect(game().history).toEqual(['e4', 'e5']);
  expect(game().submitText('Nf3')).toBe(true);
});

test('when the same player joins from another tab, this one returns to the menu', async () => {
  const roomId = await startGame();
  bob.disconnect();
  const tab = connectAs(me.cookie);
  tab.emit('join', { roomId }, () => {});
  await until(() => online().error !== null);
  expect(online()).toMatchObject({ status: 'off', error: 'replaced' });
  tab.disconnect();
});

/** Sends `create` from a bare socket of this device's account, and waits for the answer. */
const createFrom = (client: Client) =>
  new Promise<CreateAck>((resolve) => client.emit('create', { color: 'w', minutes: 5 }, resolve));

test('a sixth unfinished room is refused, and the menu says why', async () => {
  const mine = connectAs(me.cookie);
  for (let i = 0; i < 5; i++) expect(await createFrom(mine)).toHaveProperty('roomId');
  online().create(5);
  await until(() => online().error !== null);
  expect(online()).toMatchObject({ status: 'off', error: 'too-many-rooms' });
  mine.disconnect();
});

test('an account that sends too many events is told to slow down', async () => {
  const mine = connectAs(me.cookie);
  // The limit is 20 events in 10 seconds; resigning without a seat costs a point like any event.
  for (let i = 0; i < 20; i++) await new Promise((resolve) => mine.emit('resign', resolve));
  online().create(5);
  await until(() => online().error !== null);
  expect(online()).toMatchObject({ status: 'off', error: 'rate-limited' });
  mine.disconnect();
});

test('a sixth tab of one account is told it has too many', async () => {
  const tabs = Array.from({ length: 5 }, () => connectAs(me.cookie));
  await until(() => tabs.every((tab) => tab.connected));
  online().create(5);
  await until(() => online().error !== null);
  expect(online()).toMatchObject({ status: 'off', error: 'too-many-tabs' });
  for (const tab of tabs) tab.disconnect();
});

test('leaving brings the lobby back to the armies picked there', async () => {
  await startGame();
  useGame.setState({ armies: { w: 'x' as CivId, b: 'y' as CivId } }); // as if the opponent had picked others
  const id = game().gameId;
  online().leave();
  await until(() => game().gameId !== id);
  expect(game().armies).toEqual({ w: 'medieval', b: 'medieval' });
});
