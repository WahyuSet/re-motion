import test from 'node:test';
import assert from 'node:assert/strict';
import {cekSkema} from '../../scripts/3d/lib/aturan/skema.mjs';

const cek = (lookdev) => {
  const galat = [];
  const data = {slug: 'uji', klip: [], ...(lookdev === undefined ? {} : {lookdev})};
  cekSkema({slug: 'uji', teks: JSON.stringify(data), data, script: {format: 'short', scenes: []}}, {err: (_w, pesan) => galat.push(pesan)});
  return galat;
};

test('cek:3d J1 menerima lookdev anime/matte per video dan menolak nilai lain', () => {
  assert.deepEqual(cek(undefined), []);
  assert.deepEqual(cek('anime'), []);
  assert.deepEqual(cek('matte'), []);
  assert.ok(cek('neon').some((p) => p.includes('lookdev "neon"')));
});
