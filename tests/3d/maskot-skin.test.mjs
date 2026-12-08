// Pengujian palet & output PNG 1024x1024 tekstur skin maskot anime kasual (@okesini-id).
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import sharp from 'sharp';
import {SVG_SKIN_MASKOT, buatSkinMaskot} from '../../scripts/blender/buat-skin-maskot.mjs';

test('SVG_SKIN_MASKOT memakai palet anime kasual minimalis tanpa sisa jaket oranye lama', async () => {
  for (const lama of ['#EE6734', '#DC5220', '#BA3E12', '#C94617', '#F5C518']) {
    assert.ok(!SVG_SKIN_MASKOT.includes(lama), `Masih ada warna lama ${lama}`);
  }
  for (const baru of ['#F8C9B0', '#AAA59F', '#4A494D', '#E6E8EC', '#32363C']) {
    assert.ok(SVG_SKIN_MASKOT.includes(baru), `Warna baru ${baru} belum ada`);
  }
  assert.ok(SVG_SKIN_MASKOT.includes('Oke, Sini.'), 'Teks dada "Oke, Sini." belum ada di kaus');
  assert.ok(SVG_SKIN_MASKOT.includes('id="sepatu-desain"'), 'Elemen desain sneakers belum terpasang');

  const out = path.join(os.tmpdir(), `uji-skin-maskot-${process.pid}.png`);
  try {
    await buatSkinMaskot(out);
    const meta = await sharp(out).metadata();
    assert.equal(meta.width, 1024);
    assert.equal(meta.height, 1024);
  } finally {
    fs.rmSync(out, {force: true});
  }
});
