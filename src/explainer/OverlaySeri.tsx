import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {frameOfWord, type TimedWord} from '../lib/kata';
import {explainerTheme} from './theme';
import type {LompatWaktu, Pengukur} from './types';

const TINTA = '#15181E';

/** Frame kata `target` di scene ini, atau `cadangan` kalau kosong/tidak ketemu. */
const frameKata = (words: TimedWord[], target: string | undefined, cadangan: number) =>
  target ? (frameOfWord(words, target) ?? cadangan) : cadangan;

/** Masuk dengan pegas di frame `mulai`, keluar memudar 8 frame sebelum `akhir`. */
const useTampil = (mulai: number, akhir: number) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const masuk = spring({frame: frame - mulai, fps, config: {damping: 16, mass: 0.6}});
  const keluar = interpolate(frame, [akhir - 8, akhir], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return {frame, fps, masuk: Math.min(masuk, keluar)};
};

/**
 * Pengukur vertikal (kedalaman, tekanan, ketinggian air) di sisi layar.
 * Isi bergerak dari `dari` ke `ke` mulai kata `di`, tampil sampai kata `sampai`.
 */
export const PengukurSeri: React.FC<{pengukur: Pengukur; words: TimedWord[]; durasi: number}> = ({pengukur, words, durasi}) => {
  const mulai = frameKata(words, pengukur.di, 0);
  const akhir = frameKata(words, pengukur.sampai, durasi);
  const {frame, fps, masuk} = useTampil(mulai, akhir);
  if (masuk <= 0.001) return null;

  const dari = pengukur.dari ?? 0;
  const isi = interpolate(frame, [mulai + 6, mulai + 6 + Math.round(fps * 1.4)], [dari, pengukur.ke], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });
  const warna = pengukur.warna ?? '#2F80ED';
  const kiri = (pengukur.sisi ?? 'kiri') === 'kiri';

  return (
    <AbsoluteFill style={{zIndex: 34, pointerEvents: 'none'}}>
      <div
        style={{
          position: 'absolute',
          top: '29%',
          height: '30%',
          [kiri ? 'left' : 'right']: '6%',
          width: 52,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 12,
          opacity: masuk,
          transform: `translateX(${(1 - masuk) * (kiri ? -40 : 40)}px)`,
        }}
      >
        <div
          style={{
            position: 'relative',
            flex: 1,
            width: 44,
            borderRadius: 22,
            background: 'rgba(255, 255, 255, 0.96)',
            border: `4px solid ${TINTA}`,
            boxShadow: '0 6px 18px rgba(0, 0, 0, 0.22)',
            overflow: 'hidden',
          }}
        >
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              bottom: 0,
              height: `${Math.max(0, Math.min(1, isi)) * 100}%`,
              background: warna,
            }}
          />
          {[0.25, 0.5, 0.75].map((t) => (
            <div
              key={t}
              style={{position: 'absolute', left: 0, width: 14, top: `${t * 100}%`, height: 3, background: TINTA, opacity: 0.55}}
            />
          ))}
        </div>
        {pengukur.label ? (
          <div
            style={{
              fontFamily: explainerTheme.fontBody,
              fontWeight: 900,
              fontSize: 24,
              letterSpacing: 0.6,
              textTransform: 'uppercase',
              color: TINTA,
              background: 'rgba(255, 255, 255, 0.94)',
              padding: '4px 10px',
              borderRadius: 8,
              whiteSpace: 'nowrap',
            }}
          >
            {pengukur.label}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

/** Ikon ⏩ kanan atas penanda lompatan waktu ("beberapa bulan kemudian"), tampil dari kata `di` sampai `sampai`. */
export const LompatWaktuSeri: React.FC<{lompat: LompatWaktu; words: TimedWord[]; durasi: number}> = ({lompat, words, durasi}) => {
  const mulai = frameKata(words, lompat.di, 0);
  const akhir = frameKata(words, lompat.sampai, durasi);
  const {frame, fps, masuk} = useTampil(mulai, akhir);
  if (masuk <= 0.001) return null;
  const denyut = 1 + 0.06 * Math.sin(((frame - mulai) / fps) * Math.PI * 2.2);

  return (
    <AbsoluteFill style={{zIndex: 34, pointerEvents: 'none'}}>
      <div
        style={{
          position: 'absolute',
          top: '25.5%',
          right: '7%',
          width: 92,
          height: 64,
          borderRadius: 16,
          background: 'rgba(255, 255, 255, 0.95)',
          border: `4px solid ${TINTA}`,
          boxShadow: '0 6px 18px rgba(0, 0, 0, 0.22)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          opacity: masuk,
          transform: `scale(${(0.6 + 0.4 * masuk) * denyut})`,
        }}
      >
        <svg width="56" height="34" viewBox="0 0 56 34" aria-hidden>
          <path d="M2 2 L26 17 L2 32 Z" fill={TINTA} />
          <path d="M28 2 L52 17 L28 32 Z" fill={TINTA} />
        </svg>
      </div>
    </AbsoluteFill>
  );
};
