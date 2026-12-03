import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {parseWords} from '../lib/kata';
import {explainerTheme} from './theme';
import type {PhaseHeader, PhaseHeaderColor} from './types';

// Palet terbatas berdasar status fase nyata (bukan dekorasi acak):
// biru = solusi/konstruksi, merah = masalah/kegagalan, hijau = selesai/berhasil, gelap = pembuka netral.
const WARNA_FASE: Record<PhaseHeaderColor, string> = {
  biru: '#1D5CE0',
  merah: '#C8281E',
  hijau: '#15803D',
  gelap: '#15181E',
};

const TINTA = '#15181E';

type SegmenJudul = {teks: string; seleksi: boolean};

const kelompokkanJudul = (judul: string): SegmenJudul[] => {
  const kata = parseWords(judul);
  const hasil: SegmenJudul[] = [];
  for (const w of kata) {
    const terakhir = hasil[hasil.length - 1];
    if (terakhir && terakhir.seleksi === w.highlight) {
      terakhir.teks = `${terakhir.teks} ${w.word}`;
    } else {
      hasil.push({teks: w.word, seleksi: w.highlight});
    }
  }
  return hasil;
};

const SudutSeleksi: React.FC<{posisi: React.CSSProperties; warna: string}> = ({posisi, warna}) => (
  <span
    style={{
      position: 'absolute',
      width: 11,
      height: 11,
      background: '#FFFFFF',
      border: `2.5px solid ${warna}`,
      boxSizing: 'border-box',
      ...posisi,
    }}
  />
);

/**
 * Header fase kiri atas + gradasi pengaman atas untuk seri "Bikin X dari Nol".
 * Gradasi krem tipis di bagian atas memastikan teks gelap tetap memenuhi kontras tinggi
 * meskipun adegan 3D di bawahnya berubah ke malam atau langit gelap.
 */
export const HeaderFase: React.FC<{fase: PhaseHeader; lanjut?: boolean}> = ({fase, lanjut = false}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const masuk = lanjut ? 1 : spring({frame, fps, config: {damping: 18, mass: 0.65}});
  const aksen = WARNA_FASE[fase.warna ?? 'biru'];
  const segmen = kelompokkanJudul(fase.judul);

  return (
    <AbsoluteFill style={{zIndex: 32, pointerEvents: 'none'}}>
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: '26%',
          background:
            'linear-gradient(180deg, rgba(250, 248, 243, 0.96) 0%, rgba(250, 248, 243, 0.90) 68%, rgba(250, 248, 243, 0.62) 84%, rgba(250, 248, 243, 0) 100%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: '7%',
          right: '14%',
          top: '12.6%',
          opacity: Math.min(1, masuk * 1.6),
          transform: `translateY(${(1 - masuk) * 14}px)`,
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            marginBottom: 8,
            fontFamily: explainerTheme.fontBody,
            fontWeight: 800,
            fontSize: 24,
            letterSpacing: 0.9,
            textTransform: 'uppercase',
            color: fase.warna === 'merah' ? aksen : '#334155',
          }}
        >
          <span
            style={{
              width: 11,
              height: 11,
              borderRadius: '50%',
              backgroundColor: aksen,
              flexShrink: 0,
            }}
          />
          <span>{fase.label}</span>
        </div>
        <div
          style={{
            fontFamily: explainerTheme.fontBody,
            fontWeight: 900,
            fontSize: 54,
            lineHeight: 1.18,
            letterSpacing: -1.1,
            color: TINTA,
            display: 'flex',
            flexWrap: 'wrap',
            alignItems: 'center',
            columnGap: '0.24em',
            rowGap: 6,
          }}
        >
          {segmen.map((s, idx) =>
            s.seleksi ? (
              <span
                key={idx}
                style={{
                  position: 'relative',
                  display: 'inline-block',
                  padding: '3px 16px 5px',
                  border: `3px solid ${aksen}`,
                  borderRadius: 6,
                  backgroundColor: aksen,
                  color: '#FFFFFF',
                  boxShadow: '0 4px 12px rgba(0, 0, 0, 0.16)',
                }}
              >
                {s.teks}
                <SudutSeleksi posisi={{top: -6, left: -6}} warna={aksen} />
                <SudutSeleksi posisi={{top: -6, right: -6}} warna={aksen} />
                <SudutSeleksi posisi={{bottom: -6, left: -6}} warna={aksen} />
                <SudutSeleksi posisi={{bottom: -6, right: -6}} warna={aksen} />
              </span>
            ) : (
              <span key={idx}>{s.teks}</span>
            ),
          )}
        </div>
      </div>
    </AbsoluteFill>
  );
};
