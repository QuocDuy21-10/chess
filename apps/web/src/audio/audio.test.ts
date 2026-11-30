import { afterEach, beforeEach, expect, test, vi } from 'vitest';

// audio.ts listens for the first gesture on `window` when it loads, so each test loads a fresh copy after putting
// fake browser objects in place, then "clicks".

const created: FakeAudio[] = [];

class FakeAudio {
  loop = false;
  src: string;
  paused = false;
  load = vi.fn();
  constructor(src: string) {
    this.src = src;
    created.push(this);
  }
  play() {
    return Promise.resolve();
  }
  pause() {
    this.paused = true;
  }
  removeAttribute(name: string) {
    if (name === 'src') this.src = '';
  }
}

const node = () => ({ connect: vi.fn(), disconnect: vi.fn(), start: vi.fn(), gain: { value: 1, setTargetAtTime: vi.fn() } });
const sources: { element: FakeAudio; connect: ReturnType<typeof vi.fn> }[] = [];

class FakeAudioContext {
  currentTime = 0;
  destination = {};
  createGain = node;
  createBufferSource = node;
  createMediaElementSource = (element: FakeAudio) => {
    const source = { ...node(), element };
    sources.push(source);
    return source;
  };
  decodeAudioData = async () => ({});
}

beforeEach(() => {
  created.length = 0;
  sources.length = 0;
  vi.resetModules();
  vi.stubGlobal('window', new EventTarget());
  vi.stubGlobal('AudioContext', FakeAudioContext);
  vi.stubGlobal('Audio', FakeAudio);
  vi.stubGlobal('fetch', vi.fn(async () => new Response(new ArrayBuffer(0))));
});
afterEach(() => vi.unstubAllGlobals());

/** A fresh audio module; `before` runs before the player's first click. */
async function firstClick(before: (audio: typeof import('./audio')) => void = () => {}) {
  const audio = await import('./audio');
  before(audio);
  window.dispatchEvent(new Event('pointerdown'));
  return audio;
}

const music = () => created.filter((element) => element.src === '/audio/music.mp3');

test('nothing is downloaded before the first click', async () => {
  const audio = await import('./audio');
  audio.setMuted(false);
  audio.setVolume('music', 1);
  expect(music()).toHaveLength(0);
  expect(fetch).not.toHaveBeenCalled();
});

test('the first click starts the music when it can be heard', async () => {
  await firstClick();
  expect(music()).toHaveLength(1);
  expect(music()[0].loop).toBe(true);
});

test('muted, the music is not downloaded; unmuting starts it, once', async () => {
  const audio = await firstClick((a) => a.setMuted(true));
  expect(music()).toHaveLength(0);
  expect(fetch).toHaveBeenCalled(); // the sound effects still load
  audio.setMuted(false);
  audio.setMuted(false);
  expect(music()).toHaveLength(1);
});

test('with the music at 0 it is not downloaded; raising it starts it, and lowering only silences it', async () => {
  const audio = await firstClick((a) => a.setVolume('music', 0));
  expect(music()).toHaveLength(0);
  audio.setVolume('music', 0.5);
  expect(music()).toHaveLength(1);
  audio.setVolume('music', 0);
  audio.setVolume('music', 1);
  expect(music()).toHaveLength(1);
});

/** The level a track is heading for: the last target set on the gain its source feeds. */
function heading(url: string) {
  const source = sources.find((s) => s.element.src === url)!;
  const gain = source.connect.mock.calls[0][0] as ReturnType<typeof node>;
  return gain.gain.setTargetAtTime.mock.calls.at(-1)?.[0];
}

test('two tracks play together, the focused one heard; refocusing crossfades without restarting either', async () => {
  const audio = await firstClick((a) => a.setMusic(['/audio/a.mp3', '/audio/b.mp3'], '/audio/a.mp3'));
  expect(created.map((element) => element.src)).toEqual(['/audio/a.mp3', '/audio/b.mp3']);
  expect(created.every((element) => element.loop)).toBe(true);
  expect([heading('/audio/a.mp3'), heading('/audio/b.mp3')]).toEqual([1, 0]);

  audio.setMusic(['/audio/a.mp3', '/audio/b.mp3'], '/audio/b.mp3');
  expect(created).toHaveLength(2);
  expect([heading('/audio/a.mp3'), heading('/audio/b.mp3')]).toEqual([0, 1]);
});

test('a track no longer wanted stops and stops downloading', async () => {
  const audio = await firstClick((a) => a.setMusic(['/audio/a.mp3', '/audio/b.mp3'], '/audio/a.mp3'));
  const b = created[1];
  audio.setMusic(['/audio/a.mp3'], '/audio/a.mp3');
  expect(b.paused).toBe(true);
  expect(b.src).toBe('');
  expect(b.load).toHaveBeenCalled(); // without it the element goes on downloading what it had
  expect(created).toHaveLength(2);
});

test('the music chosen before the first click waits for it, and the same track is never created twice', async () => {
  const audio = await import('./audio');
  audio.setMusic(['/audio/a.mp3', '/audio/a.mp3'], '/audio/a.mp3');
  expect(created).toHaveLength(0);
  window.dispatchEvent(new Event('pointerdown'));
  expect(created.map((element) => element.src)).toEqual(['/audio/a.mp3']);
});
