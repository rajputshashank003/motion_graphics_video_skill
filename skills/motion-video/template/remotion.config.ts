import { Config } from '@remotion/cli/config';

Config.setEntryPoint('src/index.ts');
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(100); // the default (80) smears small UI text
// On some machines Remotion's bundled headless browser hangs. Point CHROME_PATH at an installed Chrome to use that one.
if (process.env.CHROME_PATH) {
	Config.setBrowserExecutable(process.env.CHROME_PATH);
	Config.setChromeMode('chrome-for-testing');
}
