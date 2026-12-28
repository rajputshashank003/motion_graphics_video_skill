// One clock for picture and sound. film.json holds the tempo, the scene lengths (in beats) and the voice lines; this file
// turns them into absolute film seconds. The scenes, the sound effects and scripts/compose_music.py all read the same
// numbers, so a cut, its hit and its music can never drift apart. All times are film seconds.
import film from '../film.json';
import voice from './voice.json';

export const FPS = film.fps;
export const BEAT = 60 / film.bpm;
export const BRAND = film.brand;

export type SceneId = 'hook' | 'reveal' | 'demo' | 'wall' | 'end';
type Span = { id: SceneId; start: number; end: number };

export const SCENES: Span[] = (() => {
	let beat = 0;
	return film.scenes.map((s) => {
		const start = beat * BEAT;
		beat += s.beats;
		return { id: s.id as SceneId, start, end: beat * BEAT };
	});
})();
export const DURATION_S = SCENES[SCENES.length - 1].end;
export const scene = (id: SceneId): Span => {
	const s = SCENES.find((x) => x.id === id);
	if (!s) throw new Error(`film.json has no scene "${id}"`);
	return s;
};
/** Film second of beat `n` of a scene (fractions allowed). */
export const beat = (id: SceneId, n: number) => scene(id).start + n * BEAT;

/** The 3 to 5 second trailer: moments of the real film, cut on beats. Shown to the user before the full build. */
export const TRAILER = film.trailer.map((c) => ({ from: beat(c.scene as SceneId, c.beat), seconds: c.beats * BEAT }));
export const TRAILER_S = TRAILER.reduce((sum, c) => sum + c.seconds, 0);

/* ---------- the spoken words (written by scripts/voice.py) ---------- */
export type Word = { text: string; start: number; end: number };
export const VOICE = voice as { file: string | null; words: Word[]; spans: [number, number][] };
const norm = (s: string) => s.toLowerCase().replace(/[\s.,?!…:;"'“”‘’\-–—।॥]/g, '');
/** Index of the nth time a phrase is spoken. Throws rather than guess: a word said twice matches its FIRST use. */
export const findPhrase = (phrase: string, nth = 0) => {
	const want = phrase.split(/\s+/).map(norm).filter(Boolean);
	let seen = 0;
	for (let i = 0; i + want.length <= VOICE.words.length; i++) {
		if (want.every((w, k) => norm(VOICE.words[i + k].text) === w) && seen++ === nth) return i;
	}
	throw new Error(`not in the voiceover: "${phrase}" (#${nth})`);
};
/** Film second at which a phrase starts being spoken; `fallback` is used while there is no voice. */
export const spoken = (phrase: string, fallback: number, nth = 0) => (VOICE.words.length ? VOICE.words[findPhrase(phrase, nth)].start : fallback);

/* ---------- typing: the letters and their key sounds come from the same function ---------- */
export type Typing = { text: string; start: number; step: number };
/** What a reader calls one letter: an emoji or a Hindi syllable with its vowel sign is one, not two or three. */
export const letters = (text: string) => Array.from(new Intl.Segmenter(undefined, { granularity: 'grapheme' }).segment(text), (s) => s.segment);
/** Typing that starts on `start`, one letter per 1/`perBeat` of a beat. */
export const typing = (text: string, start: number, perBeat = 8): Typing => ({ text, start, step: BEAT / perBeat });
export const typedCount = (t: number, ty: Typing) => (t < ty.start ? 0 : Math.min(letters(ty.text).length, Math.floor((t - ty.start) / ty.step + 1e-6) + 1));
export const keyTimes = (ty: Typing) => letters(ty.text).map((_, i) => ty.start + i * ty.step);
export const typedEnd = (ty: Typing) => ty.start + letters(ty.text).length * ty.step;
