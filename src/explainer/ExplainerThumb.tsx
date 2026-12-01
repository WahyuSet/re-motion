import React from 'react';
import {AbsoluteFill, Img, staticFile, useVideoConfig} from 'remotion';
import {CHANNEL} from '../channel';
import {GayaTeksContext, Stage} from './Stage';
import {explainerTheme} from './theme';
import {fitThumbFontSize} from './timing';
import {profilDari} from './format';
import type {ExplainerScript} from './types';

const STABILO_DEFAULT = '#f5c518';
const DARK_INK = '#111a22';

const outlineShadow = (r: number) => {
  const layers: string[] = [];
  const steps = 16;
  for (const rad of [r * 0.55, r]) {
    for (let i = 0; i < steps; i++) {
      const angle = (i * Math.PI * 2) / steps;
      const dx = (Math.cos(angle) * rad).toFixed(1);
      const dy = (Math.sin(angle) * rad).toFixed(1);
      layers.push(`${dx}px ${dy}px 0 #ffffff`);
    }
  }
  return layers.join(', ');
};

export const ExplainerThumb: React.FC<{script: ExplainerScript}> = ({script}) => {
  const thumb = script.thumbnail;
  const hook = script.scenes.find((s) => s.type === 'hook');
  const baris1 = thumb?.baris1 ?? (hook?.type === 'hook' ? hook.baris1 : 'EXPLAINER');
  const baris2 = thumb?.baris2 ?? (hook?.type === 'hook' ? hook.baris2 : undefined);
  const src = thumb?.src ?? (hook?.type === 'hook' ? hook.utama?.src : undefined);
  const latar = thumb?.latar ?? (hook?.type === 'hook' ? hook.latar : undefined);
  const stabilo = thumb?.stabilo ?? STABILO_DEFAULT;

  // Thumbnail dilihat kecil di grid channel/penelusuran: judul sebesar mungkin, dibatasi lebar 980 px.
  const {width, height} = useVideoConfig();
  const {thumb: tata} = profilDari(width, height);
  const f1 = fitThumbFontSize(baris1, tata.font1, tata.lebar1);
  const f2 = baris2 ? fitThumbFontSize(baris2, tata.font2, tata.lebar2) : tata.font2;
  const s1 = Math.max(10, Math.round(f1 * 0.16));
  const s2 = Math.max(9, Math.round(f2 * 0.15));

  return (
    <AbsoluteFill style={{backgroundColor: script.bg ?? DARK_INK}}>
      {latar ? (
        <Img
          src={staticFile(latar)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
          }}
        />
      ) : null}
      <AbsoluteFill
        style={{
          background:
            // Gelap hanya di pita judul atas; tengah dibiarkan terang supaya thumbnail tidak tenggelam di grid.
            'linear-gradient(180deg, rgba(11, 19, 27, 0.7) 0%, rgba(11, 19, 27, 0.25) 38%, rgba(11, 19, 27, 0.1) 70%, rgba(11, 19, 27, 0.35) 100%)',
        }}
      />

      {script.watermark !== false ? (
        <div
          style={{
            position: 'absolute',
            left: '50%',
            bottom: 44,
            transform: 'translateX(-50%)',
            zIndex: 30,
            fontFamily: explainerTheme.fontBody,
            fontWeight: 800,
            fontSize: 26,
            color: 'rgba(255, 255, 255, 0.78)',
            letterSpacing: 0.8,
            textShadow: '0 2px 10px rgba(0, 0, 0, 0.55)',
          }}
        >
          {script.watermark ?? `@${CHANNEL.nama}`}
        </div>
      ) : null}

      <div
        style={{
          position: 'absolute',
          top: tata.top,
          left: tata.side,
          right: tata.side,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 20,
          zIndex: 30,
        }}
      >
        <div
          style={{
            fontFamily: explainerTheme.fontBody,
            fontWeight: 900,
            fontSize: f1,
            lineHeight: 1.15,
            color: DARK_INK,
            textTransform: 'uppercase',
            textAlign: 'center',
            whiteSpace: 'nowrap',
            letterSpacing: 0.5,
            WebkitTextStroke: `${Math.round(s1 * 0.7)}px #ffffff`,
            paintOrder: 'stroke fill',
            textShadow: outlineShadow(s1),
            filter: 'drop-shadow(0 10px 0 rgba(0, 0, 0, 0.92)) drop-shadow(0 18px 22px rgba(0, 0, 0, 0.6))',
          }}
        >
          {baris1}
        </div>

        {baris2 ? (
          <div
            style={{
              background: stabilo,
              padding: '14px 34px',
              borderRadius: 16,
              transform: 'rotate(-1deg)',
              boxShadow: '0 12px 0 rgba(0, 0, 0, 0.55), 0 20px 28px rgba(0, 0, 0, 0.38)',
              display: 'inline-flex',
              justifyContent: 'center',
              alignItems: 'center',
            }}
          >
            <span
              style={{
                fontFamily: explainerTheme.fontBody,
                fontWeight: 900,
                fontSize: f2,
                lineHeight: 1.15,
                color: DARK_INK,
                textTransform: 'uppercase',
                textAlign: 'center',
                whiteSpace: 'nowrap',
                letterSpacing: 0.5,
                WebkitTextStroke: `${Math.round(s2 * 0.7)}px #ffffff`,
                paintOrder: 'stroke fill',
                textShadow: outlineShadow(s2),
              }}
            >
              {baris2}
            </span>
          </div>
        ) : null}
      </div>

      {src ? (
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', paddingTop: tata.propTop}}>
          <Img
            src={staticFile(src)}
            style={{
              // Prop potret tinggi dibatasi supaya tidak naik ke judul atau turun ke tepi bawah.
              maxWidth: tata.propMaxW,
              maxHeight: tata.propMaxH,
              objectFit: 'contain',
              filter: 'drop-shadow(0 22px 34px rgba(0, 0, 0, 0.52))',
            }}
          />
        </AbsoluteFill>
      ) : null}
      {thumb?.items ? (
        <GayaTeksContext.Provider value={script.gayaTeks ?? 'kotak'}>
          <Stage items={thumb.items} words={[]} duration={100} />
        </GayaTeksContext.Provider>
      ) : null}
    </AbsoluteFill>
  );
};
