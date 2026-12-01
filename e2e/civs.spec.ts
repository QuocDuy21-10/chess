import type { Page } from '@playwright/test';
import { expect, expectWebGL, test, typeMove, watch } from './fixtures.ts';

const EGYPT = 'New Kingdom Egypt';
const MEDIEVAL = 'Medieval Europe';
const DAIVIET = 'Đại Việt (Trần)';
const CHINA = 'Qin–Han China';

/** Starts the page with these civilizations already picked, as a returning player would. */
const pick = (page: Page, civ: string, otherCiv: string) =>
  page.addInitScript(
    ([civ, otherCiv]) =>
      localStorage.setItem('chess.settings', JSON.stringify({ state: { civ, otherCiv }, version: 0 })),
    [civ, otherCiv],
  );

/** Records every model and music request, and every failed model. */
function requests(page: Page) {
  const seen = { models: [] as string[], music: [] as string[], failed: [] as string[] };
  page.on('response', (response) => {
    const path = new URL(response.url()).pathname;
    if (path.startsWith('/models/')) (response.ok() ? seen.models : seen.failed).push(path);
    if (path.startsWith('/audio/music')) seen.music.push(path);
  });
  return seen;
}

/** Records every play() of a media element: the music tracks. */
const recordPlays = (page: Page) =>
  page.addInitScript(() => {
    const plays: string[] = ((window as unknown as { plays: string[] }).plays = []);
    const play = HTMLMediaElement.prototype.play;
    HTMLMediaElement.prototype.play = function () {
      plays.push(new URL(this.src).pathname);
      return play.call(this);
    };
  });
const plays = (page: Page) => page.evaluate(() => (window as unknown as { plays: string[] }).plays);

// the army, the other army, and the folders their models come from
for (const [mine, theirs, ...folders] of [
  [EGYPT, MEDIEVAL, '/models/egypt', '/models'],
  [DAIVIET, EGYPT, '/models/daiviet', '/models/egypt'],
  [CHINA, DAIVIET, '/models/china', '/models/daiviet'],
]) {
  test(`two players pick ${mine} and ${theirs}: both armies load`, async ({ page }) => {
    test.slow(); // two sets of models in a software-rendered scene
    const seen = requests(page);
    await page.goto('/');
    await expectWebGL(page);
    await page.getByRole('button', { name: 'Two players' }).click();
    await page.getByRole('group', { name: 'Your army' }).getByRole('button', { name: mine }).click();
    await page.getByRole('group', { name: 'Other army' }).getByRole('button', { name: theirs }).click();
    await page.getByRole('button', { name: 'Start', exact: true }).click();
    await typeMove(page, 'e4');
    // counted per army: the lobby may have fetched the default one before the pick
    for (const folder of folders) {
      const loaded = () =>
        new Set(seen.models.filter((path) => path.slice(0, path.lastIndexOf('/')) === folder && !path.includes('/statue-'))).size;
      await expect.poll(loaded, { message: folder, timeout: 30_000 }).toBe(6);
    }
    if (folders.includes('/models/china')) {
      await expect.poll(() => seen.models.includes('/models/china/statue-1.glb'), { message: 'the statues', timeout: 30_000 }).toBe(true);
    }
    expect(seen.failed).toEqual([]);
  });
}

test.describe('the courtyard, for review by eye', () => {
  test.use({ viewport: { width: 1800, height: 640 } }); // wide enough to see where the two halves meet, left and right

  for (const [civ, otherCiv] of [
    ['medieval', 'medieval'],
    ['egypt', 'medieval'],
    ['egypt', 'egypt'],
    ['daiviet', 'medieval'],
    ['daiviet', 'egypt'],
    ['daiviet', 'daiviet'],
    ['china', 'medieval'],
    ['china', 'egypt'],
    ['china', 'daiviet'],
    ['china', 'china'],
  ]) {
    test(`${civ} against ${otherCiv} (screenshot)`, async ({ page }) => {
      await pick(page, civ, otherCiv);
      await page.goto('/');
      await expectWebGL(page);
      await page.waitForLoadState('networkidle');
      // the lobby's panels would hide most of the scene
      await page.addStyleTag({ content: '* { visibility: hidden !important } canvas { visibility: visible !important }' });
      await page.waitForTimeout(2000); // the models are in; let a frame or two draw them
      await test.info().attach(`courtyard-${civ}-${otherCiv}.png`, { body: await page.screenshot(), contentType: 'image/png' });
    });
  }
});

test.describe('the lobby at phone width', () => {
  test.use({ viewport: { width: 375, height: 812 } });

  test('four civilizations fit the pickers (screenshot)', async ({ page }) => {
    await page.goto('/');
    await expectWebGL(page);
    await page.getByRole('button', { name: 'Two players' }).click();
    for (const group of ['Your army', 'Other army']) {
      for (const name of [MEDIEVAL, EGYPT, DAIVIET, CHINA]) {
        await expect(page.getByRole('group', { name: group }).getByRole('button', { name })).toBeVisible();
      }
    }
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'no sideways scroll').toBe(true);
    await test.info().attach('lobby-phone.png', { body: await page.screenshot({ fullPage: true }), contentType: 'image/png' });
  });
});

test('two players hear both tracks, and moves never restart them', async ({ page }) => {
  test.slow(); // three animated moves in a software-rendered scene
  await recordPlays(page);
  await pick(page, 'egypt', 'medieval');
  await page.goto('/');
  await expectWebGL(page);
  await page.getByRole('button', { name: 'Two players' }).click(); // the first gesture: the lobby's track starts
  await expect.poll(() => plays(page)).toEqual(['/audio/music-egypt.mp3']);
  await page.getByRole('button', { name: 'Start', exact: true }).click();
  // the Egyptian track keeps playing; Start adds the other army's
  await expect.poll(() => plays(page)).toEqual(['/audio/music-egypt.mp3', '/audio/music.mp3']);
  for (const move of ['e4', 'e5', 'Nf3']) await typeMove(page, move);
  await expect(page.getByRole('list', { name: 'Moves' }).first()).toContainText('Nf3', { timeout: 30_000 });
  expect(await plays(page), 'no track played again after a move').toHaveLength(2);
});

test('against the computer only the player’s track is downloaded', async ({ page }) => {
  test.slow(); // as above, with the engine besides
  const seen = requests(page);
  await pick(page, 'egypt', 'medieval');
  await page.goto('/');
  await expectWebGL(page);
  await page.getByRole('button', { name: 'Play the computer' }).click();
  await page.getByRole('button', { name: 'Start', exact: true }).click();
  await typeMove(page, 'e4');
  // mine, and the computer's (Medieval, Đại Việt or China, which adds its statues): a third set when that is not the
  // one the lobby showed
  await expect.poll(() => new Set(seen.models).size, { timeout: 30_000 }).toBeGreaterThanOrEqual(12);
  await expect.poll(() => new Set(seen.music).size).toBeGreaterThan(0);
  expect(new Set(seen.music)).toEqual(new Set(['/audio/music-egypt.mp3']));
});

test('an invite link asks for the army, then joins', async ({ page, browser }) => {
  test.slow(); // two software-rendered scenes at once
  const ann = requests(page);
  await pick(page, 'egypt', 'medieval');
  await page.goto('/');
  await page.getByRole('button', { name: 'Play online' }).click();
  await page.getByRole('button', { name: 'Create room' }).click();
  await page.waitForURL(/\?room=/);

  const bobContext = await browser.newContext({ storageState: '.auth/bob.json', reducedMotion: 'reduce' });
  const bob = await bobContext.newPage();
  const bobProblems = watch(bob);
  const bobSeen = requests(bob);
  await bob.goto(page.url());
  await bob.getByRole('group', { name: 'Your army' }).getByRole('button', { name: MEDIEVAL }).click();
  await bob.getByRole('button', { name: 'Join room' }).click();
  await expect(page.getByText('E2E Bob')).toBeVisible();
  await expect(bob.getByText('E2E Ann')).toBeVisible();

  for (const seen of [ann, bobSeen]) {
    await expect.poll(() => new Set(seen.models).size, { timeout: 60_000 }).toBe(12);
    expect(seen.failed).toEqual([]);
  }
  expect(new Set(ann.music)).toEqual(new Set(['/audio/music-egypt.mp3']));
  expect(new Set(bobSeen.music)).toEqual(new Set(['/audio/music.mp3']));
  expect(bobProblems).toEqual([]);
  await bobContext.close();
});
