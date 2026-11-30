import { expect, expectWebGL, moveCount, test, typeMove } from './fixtures.ts';

test('two players on one device play to checkmate, and Undo reopens the game', async ({ page }) => {
  const engine: string[] = [];
  page.on('request', (request) => void (request.url().includes('/engine/') && engine.push(request.url())));
  const failedModels: string[] = [];
  page.on('response', (response) => {
    if (response.url().includes('/models/') && !response.ok()) failedModels.push(`${response.status()} ${response.url()}`);
  });
  await page.goto('/');
  await expectWebGL(page);
  await page.getByRole('button', { name: 'Two players' }).click();
  await page.getByRole('button', { name: 'Start', exact: true }).click();
  for (const move of ['f3', 'e5', 'g4', 'Qh4']) await typeMove(page, move);
  const over = page.getByRole('dialog', { name: 'Game over' });
  await expect(over).toContainText('Checkmate — Blue wins');
  await expect.poll(() => moveCount(page)).toBe(4);
  await over.getByRole('button', { name: 'View board' }).click();
  await page.getByRole('button', { name: 'Undo' }).click();
  await expect(over).toBeHidden();
  await expect.poll(() => moveCount(page)).toBe(3);
  expect(engine, 'a two-player game never loads the engine').toEqual([]);
  expect(failedModels, 'every piece model listed in scene/pieces/models.ts loads').toEqual([]);
});
