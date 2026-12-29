import { Config } from '@remotion/cli/config';

Config.setEntryPoint('src/index.ts');
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(100); // the default (80) smears small UI text
Config.setColorSpace('bt709'); // the default stores HD film with old SD colours: players then show a red logo as orange
// On some machines Remotion's bundled headless browser hangs. Point CHROME_PATH at an installed Chrome to use that one.
if (process.env.CHROME_PATH) {
	Config.setBrowserExecutable(process.env.CHROME_PATH);
	Config.setChromeMode('chrome-for-testing');
}
