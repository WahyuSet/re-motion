import test from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';

test('skill video-explainer tidak berubah', () => {
  execFileSync('git', ['diff', '--quiet', '062115e', '--', '.claude/skills/video-explainer']);
});

test('skill video-seri-3d dan referensinya tersedia dengan aturan narasi, sinematografi, audio, dan thumbnail 3D', () => {
  const seri = fs.readFileSync('.claude/skills/video-seri-3d/SKILL.md', 'utf8').replaceAll('\r\n', '\n');
  assert.match(seri, /^---\nname: video-seri-3d\n/);
  for (const kata of [
    '3/4',
    'Tanpa Analogi',
    'antislop-copywriting',
    'humanizer-indonesia',
    'CHECKPOINT 1',
    'CHECKPOINT 2',
    'Peta Aksi',
    'impor_maskot',
    'blok_tebing',
    'Anti-Koplanar',
    'domino',
    'getar_kamera',
    'dof',
    'maskot_lihat',
    'referensi/narasi-seri.md',
    'referensi/sinematografi.md',
    'referensi/aset-dan-audio.md',
    'referensi/thumbnail-3d.md',
  ]) {
    assert.ok(seri.includes(kata), kata);
  }
  const aset = fs.readFileSync('.claude/skills/video-seri-3d/referensi/aset-dan-audio.md', 'utf8');
  assert.ok(aset.includes('maskot_dorong'), 'maskot_dorong');
  const sinema = fs.readFileSync('.claude/skills/video-seri-3d/referensi/sinematografi.md', 'utf8');
  for (const kata of ['K1-K7', 'Gaya Kamera', 'zoom-in', 'zoom-out', 'rentang', 'whip', 'napas', 'motion_blur', 'jangkar', 'Hero Anchor', 'multi-beat', 'transition', 'W6', 'halangan dekat lensa', 'Staging 9:16', 'lontar_jatuh', 'kepul_asap', 'Show What You Say', 'fokus gerak', 'Anti No-Op']) {
    assert.ok(seri.includes(kata) || sinema.includes(kata) || aset.includes(kata), kata);
  }
  const narasi = fs.readFileSync('.claude/skills/video-seri-3d/referensi/narasi-seri.md', 'utf8');
  assert.ok(narasi.includes('Tanpa analogi'), 'Tanpa analogi');
  assert.ok(seri.includes('55–75') && seri.includes('45–150') && seri.includes('9–12'), 'standar durasi baru di SKILL.md');
  assert.ok(narasi.includes('55–75') && narasi.includes('45–150') && narasi.includes('135–185'), 'standar durasi baru di narasi-seri.md');
  for (const kata of ['Extended Domino', 'Delayed Title Payoff', 'Wrong Turn', 'micro-simile']) {
    assert.ok(seri.includes(kata) && narasi.includes(kata), `pola narasi viral "${kata}" harus ada di SKILL.md dan narasi-seri.md`);
  }
  assert.ok(sinema.includes('9-12 scene'), 'pacing K5 9-12 scene di sinematografi.md');
  assert.ok(!seri.includes('75–125') && !narasi.includes('75–125') && !seri.includes('45–110') && !narasi.includes('45–110'), 'batas durasi lama masih tertinggal');
  for (const kata of ['niche', 'formatHook', 'bahaya', 'rahasia', 'bangun', 'eksperimen', 'kenapa', 'pov', 'akibat', 'peringatan', 'hari-ke']) {
    assert.ok(seri.includes(kata) && narasi.includes(kata), `kata kunci niche/hook "${kata}" harus ada di SKILL.md dan narasi-seri.md`);
  }
  assert.ok(narasi.includes('3 Format Hook Utama'), 'pengelompokan 3 format hook utama di narasi-seri.md');
  assert.ok(fs.existsSync('.claude/skills/video-seri-3d/referensi/sinematografi.md'));
  assert.ok(fs.existsSync('.claude/skills/video-seri-3d/referensi/aset-dan-audio.md'));
  assert.ok(fs.existsSync('.claude/skills/video-seri-3d/referensi/katalog.md'));
  assert.ok(fs.existsSync('.claude/skills/video-seri-3d/referensi/thumbnail-3d.md'));
});

test('skill video-seri-3d memuat aturan kontinuitas bangun, cutaway presisi, efisiensi sesi.py, dan standar prosedural 1:1', () => {
  const seri = fs.readFileSync('.claude/skills/video-seri-3d/SKILL.md', 'utf8');
  const narasi = fs.readFileSync('.claude/skills/video-seri-3d/referensi/narasi-seri.md', 'utf8');
  const sinema = fs.readFileSync('.claude/skills/video-seri-3d/referensi/sinematografi.md', 'utf8');
  const aset = fs.readFileSync('.claude/skills/video-seri-3d/referensi/aset-dan-audio.md', 'utf8');

  for (const kata of ['Master World', 'Progres Kumulatif', 'Kronologi Fisik Maju', 'Peta Dunia', 'In-Place', 'Mode Arsitektural', 'Diegetic']) {
    assert.ok(seri.includes(kata), `SKILL.md harus memuat "${kata}"`);
  }
  for (const kata of ['Uji Peta Dunia', 'Uji Kronologi Maju', 'Progres Kumulatif', 'Mode Arsitektural']) {
    assert.ok(narasi.includes(kata), `narasi-seri.md harus memuat "${kata}"`);
  }
  for (const kata of [
    '_bangun_dunia_tetap',
    'Zone Culling',
    'In-Place Cutaway',
    'In-Place Swap',
    'Spatial Continuity Bridge',
    '25-35%',
    '35-55%',
    'buka_dinding_depan',
    'INTERIOR = False',
    'Diegetic',
    'Mode Arsitektural',
  ]) {
    assert.ok(sinema.includes(kata), `sinematografi.md harus memuat "${kata}"`);
  }
  for (const kata of ['Body-Fit', '3.0-3.5 m', 'truk boks', 'teks_3d', 'Diegetic']) {
    assert.ok(aset.includes(kata), `aset-dan-audio.md harus memuat "${kata}"`);
  }
});
