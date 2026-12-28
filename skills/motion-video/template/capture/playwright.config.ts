import { defineConfig } from '@playwright/test';

// CAPTURE_URL is the app to record. Without it the specs use example.html, so the whole pipeline can be tried at once.
export default defineConfig({
	testDir: '.',
	outputDir: 'test-results',
	workers: 1,
	reporter: 'list',
	timeout: 1_800_000, // everything runs slowed down
	use: { channel: process.env.PW_CHANNEL ?? 'chrome' },
});
