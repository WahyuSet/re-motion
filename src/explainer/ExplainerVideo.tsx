import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {linearTiming, springTiming, TransitionSeries} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {wipe} from '@remotion/transitions/wipe';
import {CHANNEL} from '../channel';
import {Sfx, SfxContext} from '../components/Sfx';
import {dorong, kartu, whip, zoom} from '../components/transitions';
import {frameOfWord, rentangSuara, sceneWords, TRANSITION_FRAMES, type TimedWord, volumeMusik} from '../lib/kata';
import {NARASI_DELAY, narasiFile} from '../lib/narasi';
import type {Scene as HistoryScene, TransitionType, VideoScript} from '../types';
import {explainerTransitionFrames, getExplainerDuration, prepareExplainerScript, slotHudScene} from './prep';
import {gerakLatar} from './timing';
import {BeatSceneView} from './scenes/BeatScene';
import {DiagramSceneView} from './scenes/DiagramScene';
import {HookSceneView} from './scenes/HookScene';
import {StageSceneView} from './scenes/StageScene';
import {ExplainerSfx, GayaTeksContext} from './Stage';
import {HeaderFase} from './HeaderFase';
import {LompatWaktuSeri, PengukurSeri} from './OverlaySeri';
import {ExplainerSubtitle} from './Subtitle';
import {nomorBab, tampilBanner} from './bab';
import {BabBanner} from './BabBanner';
import {explainerTheme} from './theme';
import {profilDari, type FormatExplainer} from './format';
import type {ExplainerScene, ExplainerScript, PhaseHeader} from './types';

export {explainerTransitionFrames, getExplainerDuration, prepareExplainerScript};

const FullSceneBackdrop: React.FC<{scene: ExplainerScene; index: number; format: FormatExplainer}> = ({scene, index, format}) => {
  const frame = useCurrentFrame();
  if (scene.latarVideo) {
    // Klip (mis. render Blender) sudah punya gerak kamera sendiri, jadi tanpa zoom tambahan.
    return (
      <AbsoluteFill style={{zIndex: 0, overflow: 'hidden', pointerEvents: 'none'}}>
        <OffthreadVideo src={staticFile(scene.latarVideo)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
    );
  }
  if (!scene.latar) return null;
  const p = Math.min(1, Math.max(0, frame / Math.max(1, scene.duration)));
  const {scale, geserX} = gerakLatar(index, p, format);

  return (
    <AbsoluteFill style={{zIndex: 0, overflow: 'hidden', pointerEvents: 'none'}}>
      <Img
        src={staticFile(scene.latar)}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          opacity: 1,
          transform: geserX ? `translateX(${geserX}%) scale(${scale})` : `scale(${scale})`,
        }}
      />
    </AbsoluteFill>
  );
};

const faseSama = (a?: PhaseHeader, b?: PhaseHeader) =>
  Boolean(a && b && a.label === b.label && a.judul === b.judul && (a.warna ?? 'biru') === (b.warna ?? 'biru'));

const renderExplainerScene = (
  scene: ExplainerScene,
  words: TimedWord[],
  index: number,
  format: FormatExplainer,
  tutupJudulDi?: number,
  sembunyikanJudulHook = false,
) => {
  return (
    <AbsoluteFill>
      <FullSceneBackdrop scene={scene} index={index} format={format} />
      {scene.type === 'hook' ? (
        <HookSceneView scene={scene} words={words} tutupJudulDi={tutupJudulDi} sembunyikanJudul={sembunyikanJudulHook} />
      ) : null}
      {scene.type === 'beat' ? <BeatSceneView scene={scene} words={words} /> : null}
      {scene.type === 'stage' ? <StageSceneView scene={scene} words={words} /> : null}
      {scene.type === 'diagram' ? <DiagramSceneView scene={scene} words={words} /> : null}
      {(scene.sfx ?? []).map((ev, k) => {
        const at = (ev.di ? (frameOfWord(words, ev.di) ?? 0) : 0) + (ev.delay ?? 0);
        return <ExplainerSfx key={`scene-sfx-${k}`} name={ev.name} at={at} volume={ev.volume} />;
      })}
    </AbsoluteFill>
  );
};

const renderTransition = (type: TransitionType = 'none', key: string) => {
  switch (type) {
    case 'none':
      return null;
    case 'dorong':
      return (
        <TransitionSeries.Transition
          key={key}
          presentation={dorong()}
          timing={springTiming({config: {damping: 200}, durationInFrames: TRANSITION_FRAMES})}
        />
      );
    case 'kartu':
      return (
        <TransitionSeries.Transition
          key={key}
          presentation={kartu()}
          timing={springTiming({config: {damping: 200}, durationInFrames: TRANSITION_FRAMES})}
        />
      );
    case 'whip':
      return (
        <TransitionSeries.Transition
          key={key}
          presentation={whip()}
          timing={springTiming({config: {damping: 200}, durationInFrames: TRANSITION_FRAMES})}
        />
      );
    case 'zoom':
      return (
        <TransitionSeries.Transition
          key={key}
          presentation={zoom()}
          timing={springTiming({config: {damping: 200}, durationInFrames: TRANSITION_FRAMES})}
        />
      );
    case 'slide':
      return (
        <TransitionSeries.Transition
          key={key}
          presentation={slide({direction: 'from-right'})}
          timing={springTiming({config: {damping: 200}, durationInFrames: TRANSITION_FRAMES})}
        />
      );
    case 'wipe':
      return (
        <TransitionSeries.Transition
          key={key}
          presentation={wipe({direction: 'from-left'})}
          timing={linearTiming({durationInFrames: TRANSITION_FRAMES})}
        />
      );
    case 'fade':
      return (
        <TransitionSeries.Transition
          key={key}
          presentation={fade()}
          timing={linearTiming({durationInFrames: TRANSITION_FRAMES, easing: Easing.inOut(Easing.cubic)})}
        />
      );
  }
};

export const ExplainerVideo: React.FC<{script: ExplainerScript}> = ({script}) => {
  const {fps, durationInFrames, width, height} = useVideoConfig();
  const profil = profilDari(width, height);
  const posWatermark = profil.watermark;
  const suara = rentangSuara(script.scenes as unknown as HistoryScene[], fps);
  const watermarkText =
    typeof script.watermark === 'string' && script.watermark.trim() ? script.watermark : null;

  const gayaSubtitle = script.gayaSubtitle ?? (script.mode === 'seri' ? 'aktif' : 'kotak');
  const hudBersih = script.gayaHud === 'bersih';

  const wordsPerScene = script.scenes.map((scene) => sceneWords(scene, fps));
  const hudSlots = slotHudScene(script.scenes);

  const children = script.scenes.flatMap((scene, i) => {
    const narasi = narasiFile(script as unknown as VideoScript, i);
    const trans = scene.transition ?? 'none';
    const nextScene = i + 1 < script.scenes.length ? script.scenes[i + 1] : undefined;
    // Jika Scene 1 Hook tampil tanpa HeaderFase dan Scene 2 memakai transisi + HeaderFase,
    // pudarkan judul besar tepat sebelum slot HUD Scene 2 dimulai agar tidak saling menabrak.
    const tutupJudulDi =
      !hudBersih &&
      i === 0 &&
      scene.type === 'hook' &&
      !scene.fase &&
      nextScene?.fase &&
      explainerTransitionFrames(nextScene) > 0
        ? hudSlots[0]?.duration
        : undefined;
    return [
      i === 0 ? null : renderTransition(trans, `t-${i}`),
      <TransitionSeries.Sequence key={`s-${i}`} durationInFrames={scene.duration}>
        {renderExplainerScene(scene, wordsPerScene[i], i, profil.format, tutupJudulDi, hudBersih)}
        {tampilBanner(i, scene, profil.format) ? <BabBanner nomor={nomorBab(script.scenes, i) ?? 0} judul={scene.bab ?? ''} /> : null}
        {i > 0 && trans !== 'none' && trans !== 'fade' ? <Sfx name="whoosh" at={0} /> : null}
        {narasi ? (
          <Sequence from={NARASI_DELAY} layout="none">
            <Audio src={staticFile(narasi)} />
          </Sequence>
        ) : null}
      </TransitionSeries.Sequence>,
    ];
  });

  const hudLayers = script.scenes.map((scene, i) => {
    const slot = hudSlots[i];
    const prevFase = i > 0 ? script.scenes[i - 1]?.fase : undefined;
    return (
      <Sequence key={`hud-${i}`} from={slot.from} durationInFrames={slot.duration} layout="none">
        {!hudBersih && scene.fase ? <HeaderFase fase={scene.fase} lanjut={faseSama(scene.fase, prevFase)} /> : null}
        {!hudBersih && scene.pengukur ? <PengukurSeri pengukur={scene.pengukur} words={wordsPerScene[i]} durasi={slot.duration} /> : null}
        {!hudBersih && scene.lompatWaktu ? (
          <LompatWaktuSeri lompat={scene.lompatWaktu === true ? {} : scene.lompatWaktu} words={wordsPerScene[i]} durasi={slot.duration} />
        ) : null}
        <ExplainerSubtitle
          words={wordsPerScene[i]}
          accentColor={scene.accentColor}
          overPhoto={Boolean(scene.latar || scene.latarVideo)}
          gaya={gayaSubtitle}
        />
      </Sequence>
    );
  });

  return (
    <SfxContext.Provider value={script.sfx !== false}>
      <GayaTeksContext.Provider value={script.gayaTeks ?? 'kotak'}>
        <AbsoluteFill style={{backgroundColor: script.bg ?? explainerTheme.bg}}>
          <TransitionSeries>{children.filter(Boolean)}</TransitionSeries>
          {hudLayers}
          {watermarkText ? (
            // Di atas semua scene (latar foto menutup lapisan di bawahnya). Pojok kiri atas, tepat di atas
            // area aman Shorts: sisi kanan atas dipakai ikon aplikasi, judul hook mulai sekitar 13%.
            <div
              style={{
                position: 'absolute',
                left: posWatermark.left,
                top: posWatermark.top,
                fontFamily: explainerTheme.fontBody,
                fontWeight: 700,
                fontSize: 28,
                color: 'rgba(255, 255, 255, 0.92)',
                backgroundColor: 'rgba(0, 0, 0, 0.32)',
                padding: '6px 16px',
                borderRadius: 999,
                letterSpacing: 0.5,
                zIndex: 50,
                pointerEvents: 'none',
              }}
            >
              {watermarkText}
            </div>
          ) : null}
          {script.music ? (
            <Audio
              src={staticFile(script.music)}
              loop
              volume={(f) =>
                volumeMusik(f, durationInFrames, fps, suara, script.musicVolume, Boolean(script.voiceover))
              }
            />
          ) : null}
          {script.voiceover ? <Audio src={staticFile(script.voiceover)} /> : null}
        </AbsoluteFill>
      </GayaTeksContext.Provider>
    </SfxContext.Provider>
  );
};
