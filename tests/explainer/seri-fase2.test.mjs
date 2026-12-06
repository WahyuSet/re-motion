import test from 'node:test';
import assert from 'node:assert/strict';
import {validasiExplainer} from '../../scripts/cek-explainer.mjs';
import {kotakItem} from '../../scripts/lib/explainer-cek/kotak.mjs';
import {importTs} from '../../scripts/lib/load-script.mjs';

const {hitungTransformItem} = await importTs('src/explainer/timing.ts');
const {getExplainerDuration, slotHudScene} = await importTs('src/explainer/prep.ts');

// Pakai klip existing yang pasti ada di public/ agar tidak bergantung pada render baru.
const KLIP = [
  'klip/plafon-tinggi/scene-01.mp4',
  'klip/plafon-tinggi/scene-02.mp4',
  'klip/plafon-tinggi/scene-04.mp4',
  'klip/plafon-tinggi/scene-05.mp4',
  'klip/plafon-tinggi/scene-06.mp4',
];

const kalimatPendek = (jumlahKalimat) =>
  Array.from({length: jumlahKalimat}, () => 'Baja berdiri kaku menahan beban berat dari atas jalan itu.').join(' ');

const buatNaskahSeri = (kalimatPerScene = 3) => ({
  format: 'short',
  mode: 'seri',
  gayaSubtitle: 'aktif',
  scenes: [
    {
      type: 'hook',
      duration: 150,
      latarVideo: KLIP[0],
      baris1: 'BIKIN JEMBATAN',
      fase: {label: 'BIKIN JEMBATAN DARI NOL', judul: 'Kamu bikin *jembatan!*', warna: 'biru'},
      narasi: 'Kalau kamu taruh dua batang bambu di atas parit kamu punya jembatan.',
    },
    {
      type: 'stage',
      duration: 300,
      latarVideo: KLIP[1],
      fase: {label: 'MASALAH: BAMBUNYA PATAH', judul: 'Bambu *melengkung*', warna: 'merah'},
      narasi: `Pas motor lewat bambunya patah dan nyemplung. ${kalimatPendek(kalimatPerScene)}`,
      items: [
        {
          kind: 'callout',
          teks: '✗ jalannya patah',
          gayaCallout: 'peringatan',
          x: 68,
          y: 36,
          targetX: 50,
          targetY: 52,
          di: 'patah',
        },
      ],
    },
    {
      type: 'stage',
      duration: 300,
      latarVideo: KLIP[2],
      fase: {label: 'SOLUSI', judul: 'Pasang *tiang pancang*', warna: 'biru'},
      narasi: `Di bawah pilar tancapkan tiang panjang sampai tanah keras. ${kalimatPendek(kalimatPerScene)}`,
      items: [
        {
          kind: 'callout',
          teks: 'TIANG PANCANG',
          gayaCallout: 'label',
          x: 68,
          y: 54,
          targetX: 50,
          targetY: 58,
          di: 'tiang',
        },
      ],
    },
    {
      type: 'stage',
      duration: 300,
      latarVideo: KLIP[3],
      fase: {label: 'SOLUSI', judul: 'Pasang *rangka pengaku*', warna: 'biru'},
      narasi: `Pasang rangka segitiga di bawah jalan biar kaku. ${kalimatPendek(kalimatPerScene)}`,
      items: [],
    },
    {
      type: 'stage',
      duration: 300,
      latarVideo: KLIP[4],
      fase: {label: 'SELESAI', judul: 'Jembatan *selesai!*', warna: 'hijau'},
      narasi: `Selamat kamu udah bikin jembatan habis ini mau bikin apa. ${kalimatPendek(kalimatPerScene)}`,
      items: [],
    },
  ],
});

test('mode seri 72 detik dengan latarVideo, fase, dan callout lulus tanpa error/peringatan', async () => {
  const {errors, warnings} = await validasiExplainer(buatNaskahSeri(3), 'pilot-seri');
  assert.deepEqual(errors, []);
  assert.deepEqual(warnings, []);
});

test('mode seri menolak durasi > 85 detik (D3) dan < 45 detik (D4), menerima 56-72 detik', async () => {
  const padat = await validasiExplainer(buatNaskahSeri(2), 'pilot-padat');
  assert.deepEqual(padat.warnings, []);

  const ideal = await validasiExplainer(buatNaskahSeri(3), 'pilot-ideal');
  assert.deepEqual(ideal.warnings, []);

  const kepanjangan = await validasiExplainer(buatNaskahSeri(4), 'pilot-panjang');
  assert.ok(kepanjangan.warnings.some((w) => w.includes('D3') && w.includes('batas 85')), kepanjangan.warnings.join('\n'));

  const kependekan = await validasiExplainer(buatNaskahSeri(0), 'pilot-pendek');
  assert.ok(kependekan.warnings.some((w) => w.includes('D4')), kependekan.warnings.join('\n'));
});

test('mode standar tetap membatasi short di 60 detik (D3 tidak longgar)', async () => {
  const naskah = buatNaskahSeri(3);
  delete naskah.mode;
  const {warnings} = await validasiExplainer(naskah, 'pilot-standar');
  assert.ok(warnings.some((w) => w.includes('D3') && w.includes('batas 60')), warnings.join('\n'));
});

test('skema menolak mode, gayaSubtitle, gayaCallout, dan fase tidak valid', async () => {
  const naskah = buatNaskahSeri();
  naskah.mode = 'aneh';
  naskah.gayaSubtitle = 'karoke';
  naskah.scenes[1].fase = {label: '', judul: '', warna: 'ungu'};
  naskah.scenes[1].items[0].gayaCallout = 'neon';
  const {errors} = await validasiExplainer(naskah, 'pilot-salah');
  for (const cari of ['mode "aneh"', 'gayaSubtitle "karoke"', 'fase.label', 'fase.judul', 'fase.warna "ungu"', 'gayaCallout "neon"']) {
    assert.ok(errors.some((e) => e.includes(cari)), `harusnya ada error ${cari}: ${errors.join('\n')}`);
  }
});

test('kotakItem menghitung callout dan L1 menjaga jarak bawah HeaderFase (26%)', async () => {
  const item = {kind: 'callout', teks: 'TIANG PANCANG', x: 50, y: 20, targetX: 50, targetY: 50};
  const k = kotakItem(item);
  assert.ok(k && k.kanan > k.kiri && k.bawah > k.atas);

  const naskah = buatNaskahSeri();
  naskah.scenes[1].items[0].y = 20;
  const {warnings} = await validasiExplainer(naskah, 'pilot-tabrak');
  assert.ok(warnings.some((w) => w.includes('L1') && w.includes('26%')), warnings.join('\n'));
});

test('callout tidak mengambang (float mati secara bawaan)', () => {
  const tf = hitungTransformItem(
    {kind: 'callout', teks: 'PIPA', x: 60, y: 50, masuk: 'none', delay: 0},
    45,
    30,
    [],
    120,
  );
  assert.equal(tf.ty, 0);
  assert.equal(tf.rotate, 0);
});

test('scene.sfx menerima SFX fisika valid dan menolak nama/kata pemicu tidak valid', async () => {
  const ok = buatNaskahSeri();
  ok.scenes[1].sfx = [
    {name: 'crack', di: 'patah', volume: 0.4},
    {name: 'splash', di: 'nyemplung'},
    {name: 'wave', di: 'lewat', volume: 0.3},
  ];
  const resOk = await validasiExplainer(ok, 'pilot-sfx-ok');
  assert.deepEqual(resOk.errors, []);
  assert.deepEqual(resOk.warnings, []);

  const salah = buatNaskahSeri();
  salah.scenes[1].sfx = [
    {name: 'ledakan-nuklir', di: 'patah'},
    {name: 'rumble', di: 'kata-ga-ada'},
  ];
  const resSalah = await validasiExplainer(salah, 'pilot-sfx-salah');
  assert.ok(resSalah.errors.some((e) => e.includes('ledakan-nuklir')), resSalah.errors.join('\n'));
  assert.ok(resSalah.errors.some((e) => e.includes('kata-ga-ada')), resSalah.errors.join('\n'));
});

test('opsi praRender melewati cek eksistensi file latarVideo & thumbnail.latar yang belum dirender', async () => {
  const naskah = buatNaskahSeri();
  naskah.thumbnail = {baris1: 'BIKIN JEMBATAN', baris2: 'DARI NOL!', latar: 'latar/belum-ada-thumb.png'};
  naskah.scenes.forEach((s, i) => {
    s.latarVideo = `klip/belum-ada/scene-0${i + 1}.mp4`;
  });

  const ketat = await validasiExplainer(naskah, 'pilot-belum-ada');
  assert.ok(ketat.errors.some((e) => e.includes('thumbnail') && e.includes('tidak ditemukan')));
  assert.ok(ketat.errors.some((e) => e.includes('latarVideo') && e.includes('tidak ditemukan')));

  const pra = await validasiExplainer(naskah, 'pilot-belum-ada', {praRender: true});
  assert.deepEqual(pra.errors, []);
  assert.deepEqual(pra.warnings, []);
});

test('validasi scene.transition: menolak enum tidak valid (S1), memperingatkan scene 1 & intra-babak, meloloskan antar-babak', async () => {
  const ok = buatNaskahSeri();
  ok.scenes[1].transition = 'fade';
  ok.scenes[2].transition = 'whip';
  ok.scenes[4].transition = 'zoom';
  const resOk = await validasiExplainer(ok, 'pilot-trans-ok');
  assert.deepEqual(resOk.errors, []);
  assert.deepEqual(resOk.warnings, []);

  const salah = buatNaskahSeri();
  salah.scenes[0].transition = 'whip';
  salah.scenes[1].transition = 'whip-pan';
  salah.scenes[3].fase = {...salah.scenes[2].fase};
  salah.scenes[3].transition = 'fade';
  const resSalah = await validasiExplainer(salah, 'pilot-trans-salah');
  assert.ok(resSalah.errors.some((e) => e.includes('S1 transition "whip-pan"')), resSalah.errors.join('\n'));
  assert.ok(resSalah.warnings.some((w) => w.includes('pada scene 1 diabaikan engine')), resSalah.warnings.join('\n'));
  assert.ok(resSalah.warnings.some((w) => w.includes('di dalam babak fase yang sama')), resSalah.warnings.join('\n'));
});

test('slotHudScene membagi rentang HUD kontigu tanpa celah atau tumpang-tindih saat transisi aktif', () => {
  assert.deepEqual(slotHudScene([]), []);

  const tanpaTrans = [{duration: 100, transition: 'none'}, {duration: 120, transition: 'none'}, {duration: 90, transition: 'none'}];
  assert.deepEqual(slotHudScene(tanpaTrans), [
    {from: 0, duration: 100},
    {from: 100, duration: 120},
    {from: 220, duration: 90},
  ]);

  const campur = [
    {duration: 100},
    {duration: 120, transition: 'fade'},
    {duration: 110, transition: 'none'},
    {duration: 90, transition: 'whip'},
  ];
  const slots = slotHudScene(campur);
  const total = getExplainerDuration({scenes: campur});
  assert.deepEqual(slots, [
    {from: 0, duration: 82},
    {from: 82, duration: 120},
    {from: 202, duration: 92},
    {from: 294, duration: 90},
  ]);
  for (let i = 1; i < slots.length; i++) {
    assert.equal(slots[i - 1].from + slots[i - 1].duration, slots[i].from);
  }
  const akhir = slots[slots.length - 1];
  assert.equal(akhir.from + akhir.duration, total);
});
