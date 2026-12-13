import React from 'react';
import {Composition, Still} from 'remotion';
import {daftarExplainer} from './explainer/daftar';
import {ExplainerThumb} from './explainer/ExplainerThumb';
import {ExplainerVideo, getExplainerDuration, prepareExplainerScript} from './explainer/ExplainerVideo';
import {FORMAT_SIZE, THUMB_SIZE} from './lib/layout';

const FPS = 30;

// Satu <Composition> per video di src/explainer/daftar.ts (explainer 2D & seri 3D). Ukuran mengikuti `format` naskah.
// Video yang punya `thumbnail` juga mendapat <Still id="<Id>Thumb"> (dirender scripts/paket-youtube.mjs).
export const RemotionRoot: React.FC = () => {
  return (
    <>
      {daftarExplainer.map(({id, script}) => (
        <Composition
          key={id}
          id={id}
          component={ExplainerVideo}
          {...FORMAT_SIZE[script.format ?? 'short']}
          fps={FPS}
          durationInFrames={300}
          defaultProps={{script}}
          calculateMetadata={async ({props}) => {
            const prepared = await prepareExplainerScript(props.script, FPS);
            return {
              ...FORMAT_SIZE[prepared.format ?? 'short'],
              durationInFrames: getExplainerDuration(prepared),
              props: {script: prepared},
            };
          }}
        />
      ))}
      {daftarExplainer
        .filter(({script}) => script.thumbnail)
        .map(({id, script}) => (
          <Still
            key={`${id}Thumb`}
            id={`${id}Thumb`}
            component={ExplainerThumb}
            {...THUMB_SIZE[script.format ?? 'short']}
            defaultProps={{script}}
          />
        ))}
    </>
  );
};
