// Copy this file and change the steps for your app.
//   npx playwright test -c capture/playwright.config.ts -g motion     records out/motion/<clip>/
//   python3 capture/frames_to_video.py                              makes public/motion/<clip>.mp4 + .json
//   npx playwright test -c capture/playwright.config.ts -g stills     writes sharp stills to public/ui/
import { test } from '@playwright/test';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { Recorder, film_page } from './recorder';

const URL_ = process.env.CAPTURE_URL ?? pathToFileURL(path.resolve('capture', 'example.html')).href;
const DESKTOP = { width: 1440, height: 900 };
const PHONE = { width: 390, height: 844 };

test('motion', async ({ browser }) => {
	const page = await film_page(browser, URL_, DESKTOP);
	// Answers that need a server or a model can be scripted here, before the first click. Label them in the film.
	// await page.route('**/api/ask', (route) => route.fulfill({ json: { answer: 'A real-looking, true answer.' } }));
	const r = new Recorder(page, 'example');
	await r.start(900, 700);
	await r.wait(200);
	await r.click(page.getByRole('textbox'), 500, 0.3);
	await r.type('hello there');
	await r.click(page.getByRole('button', { name: 'Send' }), 400);
	await r.mark('answer', page.locator('#answer'));
	await r.wait(500);
	const bar = (await page.getByRole('separator').boundingBox())!;
	await r.move(bar.x + bar.width / 2, 450, 400);
	await r.press();
	await r.move(bar.x - 260, 450, 600);
	await r.release();
	await r.wait(300);
	await r.stop();
});

test('stills', async ({ browser }) => {
	for (const [name, size] of [['desktop', DESKTOP], ['phone', PHONE]] as const)
		for (const colorScheme of ['dark', 'light'] as const) {
			const context = await browser.newContext({ viewport: size, deviceScaleFactor: 3, colorScheme, timezoneId: 'UTC' });
			const page = await context.newPage();
			await page.goto(URL_);
			await page.waitForLoadState('networkidle').catch(() => undefined);
			await page.waitForTimeout(500);
			await page.screenshot({ path: `public/ui/${name}-${colorScheme}.png` });
			await context.close();
		}
});
