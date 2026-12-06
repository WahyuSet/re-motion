import {estimateSeconds, NARASI_DELAY, spreadWords, transitionFrames} from '../lib/kata';
import {applyNarasi} from '../lib/narasi';
import {tampilBanner} from './bab';
import type {VideoScript, WordTiming} from '../types';
import type {ExplainerScene, ExplainerScript} from './types';

/**
 * Frame tambahan di akhir scene terakhir. TTS hampir tanpa jeda setelah kalimat penutup, padahal
 * kalimat itu sering berisi punchline (callback); tanpa tahanan, visual gag-nya cuma lewat sekilas.
 */
export const TAHAN_AKHIR = 30;

/**
 * Jeda setelah kata terakhir sebelum scene berganti (frame). Lebih rapat dari NARASI_TAIL (12) milik
 * video sejarah: Shorts butuh tempo cepat. Dihitung dari akhir kata terakhir (kata.json), bukan dari
 * panjang file audio, jadi hening sisa potongan TTS tidak ikut memperlambat.
 */
export const EKOR_EXPLAINER = 6;
/** Ekor lebih rapat untuk mode seri 3D agar transisi antar-shot mengalir satu napas. */
export const EKOR_SERI = 2;

const TRANSISI_BAB = 'whip' as const;

const tahanAkhir = (scenes: ExplainerScene[]): ExplainerScene[] =>
  scenes.map((s, i) => (i === scenes.length - 1 ? {...s, duration: s.duration + TAHAN_AKHIR} : s));

export const explainerTransitionFrames = (scene?: Pick<ExplainerScene, 'transition'>) =>
  transitionFrames(scene?.transition ?? 'none');

export const getExplainerDuration = (script: ExplainerScript) =>
  script.scenes.reduce(
    (total, scene, i) => total + scene.duration - (i === 0 ? 0 : explainerTransitionFrames(scene)),
    0,
  );

export type HudSlot = {from: number; duration: number};

/** Lama fade-out judul Frame-0 HookScene tepat sebelum HeaderFase Scene 2 masuk atau saat judulSampai. */
export const FADE_JUDUL_HOOK = 6;

/**
 * Opasitas judul besar 2 baris pada HookScene (tanpa `fase`).
 * Jika `tutupJudulDi` (batas slot HUD Scene 2 saat transisi aktif) atau `judulSampaiFrame` diisi,
 * judul memudar mulus selama 6 frame dan sudah 0 tepat pada batas terawal agar tidak menabrak HeaderFase.
 */
export const hitungOpasitasJudulHook = (
  frame: number,
  tutupJudulDi?: number,
  judulSampaiFrame?: number,
): number => {
  const kandidat = [tutupJudulDi, judulSampaiFrame].filter(
    (v): v is number => typeof v === 'number' && Number.isFinite(v),
  );
  if (!kandidat.length) return 1;
  const batas = Math.min(...kandidat);
  if (frame >= batas) return 0;
  if (frame <= batas - FADE_JUDUL_HOOK) return 1;
  return (batas - frame) / FADE_JUDUL_HOOK;
};

/**
 * Rentang frame global non-tumpang-tindih untuk lapisan HUD (HeaderFase & ExplainerSubtitle)
 * di luar <TransitionSeries>. Slot scene sebelumnya berhenti tepat saat transisi scene berikutnya
 * dimulai, jadi HUD tidak pernah bertumpuk atau ikut tergeser/blur saat pergantian babak.
 */
export const slotHudScene = (scenes: Pick<ExplainerScene, 'duration' | 'transition'>[]): HudSlot[] => {
  const starts: number[] = [];
  let cursor = 0;
  for (let i = 0; i < scenes.length; i++) {
    if (i > 0) cursor -= explainerTransitionFrames(scenes[i]);
    starts.push(cursor);
    cursor += scenes[i].duration;
  }
  const total = cursor;
  return starts.map((from, i) => ({
    from,
    duration: Math.max(1, (i + 1 < starts.length ? starts[i + 1] : total) - from),
  }));
};

/**
 * Durasi scene bernarasi = jeda awal + sampai kata terakhir selesai + ekor + `tahan` + transisi berikutnya.
 * `duration` di naskah diabaikan untuk scene bernarasi: angka itu cuma perkiraan sebelum audio ada, dan
 * dulu membuat hening sampai 2 detik di antara scene. Jeda yang disengaja ditulis lewat `tahan`.
 */
const durasiNarasi = (scene: ExplainerScene, fps: number, nextTransition: number, ekor = EKOR_EXPLAINER) => {
  const kata = scene.kata as WordTiming[] | undefined;
  const last = kata?.[kata.length - 1];
  const akhir = Array.isArray(last) ? last[1] : estimateSeconds(scene.narasi ?? '');
  return NARASI_DELAY + Math.ceil(akhir * fps) + ekor + (scene.tahan ?? 0) + nextTransition;
};

export const prepareExplainerScript = async (
  script: ExplainerScript,
  fps: number,
): Promise<ExplainerScript> => {
  // Default transisi explainer adalah 'none' (cut langsung khas @NahhJadi).
  // Video long: pergantian bab diberi transisi supaya terasa sebagai babak baru.
  const format = script.format === 'landscape' ? 'landscape' : 'short';
  const normalizedScenes = script.scenes.map((s, i) => ({
    ...s,
    transition: s.transition ?? (tampilBanner(i, s, format) ? TRANSISI_BAB : ('none' as const)),
  }));
  const nextTransition = (i: number) =>
    i + 1 < normalizedScenes.length ? explainerTransitionFrames(normalizedScenes[i + 1]) : 0;

  let scenes: ExplainerScene[];
  if (!script.narasiAudio) {
    scenes = normalizedScenes.map((scene) =>
      scene.narasi ? {...scene, kata: spreadWords(scene.narasi, estimateSeconds(scene.narasi))} : scene,
    );
  } else {
    const res = await applyNarasi(
      {...(script as unknown as VideoScript), scenes: normalizedScenes as unknown as VideoScript['scenes']},
      fps,
      (i) => (i < normalizedScenes.length ? explainerTransitionFrames(normalizedScenes[i]) : 0),
    );
    scenes = res.scenes as unknown as ExplainerScene[];
  }

  const ekor = script.mode === 'seri' ? EKOR_SERI : EKOR_EXPLAINER;
  const rapat = scenes.map((scene, i) =>
    scene.narasi ? {...scene, duration: durasiNarasi(scene, fps, nextTransition(i), ekor)} : scene,
  );
  return {...script, scenes: tahanAkhir(rapat)};
};
