import test from 'node:test';
import assert from 'node:assert/strict';
import {validasiExplainer} from '../../scripts/cek-explainer.mjs';
import {kotakItem} from '../../scripts/lib/explainer-cek/kotak.mjs';
import {importTs} from '../../scripts/lib/load-script.mjs';

const {hitungTransformItem} = await importTs('src/explainer/timing.ts');
const {FADE_JUDUL_HOOK, getExplainerDuration, hitungOpasitasJudulHook, slotHudScene} = await importTs('src/explainer/prep.ts');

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

test('mode seri menolak durasi > 150 detik (D3) dan < 45 detik (D4), menerima padat, Extended Domino, & Domino Panjang', async () => {
  const padat = await validasiExplainer(buatNaskahSeri(2), 'pilot-padat');
  assert.deepEqual(padat.warnings, []);

  const ideal = await validasiExplainer(buatNaskahSeri(3), 'pilot-ideal');
  assert.deepEqual(ideal.warnings, []);

  const extended = await validasiExplainer(buatNaskahSeri(5), 'pilot-extended');
  assert.deepEqual(extended.warnings, []);

  const panjang = await validasiExplainer(buatNaskahSeri(6), 'pilot-domino-panjang');
  assert.deepEqual(panjang.warnings, []);

  const kepanjangan = await validasiExplainer(buatNaskahSeri(10), 'pilot-kepanjangan');
  assert.ok(kepanjangan.warnings.some((w) => w.includes('D3') && w.includes('batas 150')), kepanjangan.warnings.join('\n'));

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

test('skema menerima niche & formatHook valid dan menolak nilai di luar enum (S1)', async () => {
  const ok = buatNaskahSeri(3);
  ok.niche = 'bahaya';
  ok.formatHook = 'pov';
  delete ok.scenes[0].fase;
  ok.scenes[0].narasi = 'POV: kabel lift putus di lantai tiga puluh.';
  const resOk = await validasiExplainer(ok, 'pilot-niche-ok');
  assert.deepEqual(resOk.errors, []);
  assert.deepEqual(resOk.warnings, []);

  const salah = buatNaskahSeri(3);
  salah.niche = 'kuliner';
  salah.formatHook = 'clickbait';
  const resSalah = await validasiExplainer(salah, 'pilot-niche-salah');
  assert.ok(resSalah.errors.some((e) => e.includes('niche "kuliner"')), resSalah.errors.join('\n'));
  assert.ok(resSalah.errors.some((e) => e.includes('formatHook "clickbait"')), resSalah.errors.join('\n'));
});

test('H1 melonggarkan batas minimal ke 5 kata untuk mode seri berformatHook (termasuk bikin); H7 murni warning (0 error)', async () => {
  const pendek5 = buatNaskahSeri(3);
  pendek5.niche = 'bahaya';
  pendek5.formatHook = 'pov';
  delete pendek5.scenes[0].fase;
  pendek5.scenes[0].narasi = 'Kabel lift putus, kamu jatuh?';
  const res5 = await validasiExplainer(pendek5, 'pilot-5-kata');
  assert.deepEqual(res5.errors, []);
  assert.deepEqual(res5.warnings, []);

  // formatHook 'bikin' juga menerima 5 kata dan fleksibel memakai atau mengosongkan fase di Scene 1 tanpa warning H7.
  const bikinPendek = buatNaskahSeri(3);
  bikinPendek.niche = 'bangun';
  bikinPendek.formatHook = 'bikin';
  delete bikinPendek.scenes[0].fase;
  bikinPendek.scenes[0].narasi = 'Kipas angin gak bikin dingin?';
  const resBikin5 = await validasiExplainer(bikinPendek, 'pilot-bikin-5-kata');
  assert.deepEqual(resBikin5.errors, []);
  assert.deepEqual(resBikin5.warnings, []);

  const bikinDenganFase = buatNaskahSeri(3);
  bikinDenganFase.niche = 'bangun';
  bikinDenganFase.formatHook = 'bikin';
  bikinDenganFase.scenes[0].narasi = 'Kipas angin gak bikin dingin?';
  const resBikinFase = await validasiExplainer(bikinDenganFase, 'pilot-bikin-fase');
  assert.deepEqual(resBikinFase.errors, []);
  assert.deepEqual(resBikinFase.warnings, []);

  const terlaluPendek = buatNaskahSeri(3);
  terlaluPendek.formatHook = 'pov';
  delete terlaluPendek.scenes[0].fase;
  terlaluPendek.scenes[0].narasi = 'Kabel lift putus sekarang?';
  const res4 = await validasiExplainer(terlaluPendek, 'pilot-4-kata');
  assert.ok(res4.warnings.some((w) => w.includes('H1') && w.includes('minimal 5')), res4.warnings.join('\n'));

  const pakaiFase = buatNaskahSeri(3);
  pakaiFase.formatHook = 'kenapa';
  pakaiFase.scenes[0].narasi = 'Bayangin lembaran baja di truk dikirim digulung semua orang takut.';
  pakaiFase.scenes[0].judulSampai = 'tidakada';
  const resH7 = await validasiExplainer(pakaiFase, 'pilot-h7');
  assert.deepEqual(resH7.errors, []);
  assert.ok(resH7.warnings.some((w) => w.includes('H7') && w.includes('masih memasang fase')), resH7.warnings.join('\n'));
  assert.ok(resH7.warnings.some((w) => w.includes('H7') && w.includes('pemanasan basi')), resH7.warnings.join('\n'));
  assert.ok(resH7.warnings.some((w) => w.includes('H7') && w.includes('judulSampai')), resH7.warnings.join('\n'));
});

test('hitungOpasitasJudulHook memudarkan judul Frame-0 selama 6 frame tepat sebelum slot HUD Scene 2', () => {
  assert.equal(hitungOpasitasJudulHook(0), 1);
  assert.equal(hitungOpasitasJudulHook(120), 1);
  assert.equal(hitungOpasitasJudulHook(100 - FADE_JUDUL_HOOK, 100), 1);
  assert.equal(hitungOpasitasJudulHook(97, 100), 0.5);
  assert.equal(hitungOpasitasJudulHook(100, 100), 0);
  assert.equal(hitungOpasitasJudulHook(115, 100), 0);
  // Mengambil batas terawal jika judulSampai lebih cepat daripada tutupJudulDi
  assert.equal(hitungOpasitasJudulHook(60, 100, 60), 0);
  assert.equal(hitungOpasitasJudulHook(54, 100, 60), 1);
});

test('gayaHud "bersih" & gayaCallout "aksen" lolos skema, membebaskan L1 zona atas & H7 fase scene 1, dan menolak enum salah', async () => {
  const bersih = buatNaskahSeri(3);
  bersih.gayaHud = 'bersih';
  bersih.formatHook = 'kenapa';
  bersih.scenes[1].items[0] = {
    kind: 'callout',
    teks: '+30% TINGGI',
    gayaCallout: 'aksen',
    x: 68,
    y: 18,
    targetX: 50,
    targetY: 48,
    di: 'patah',
  };
  const resOk = await validasiExplainer(bersih, 'pilot-hud-bersih');
  assert.deepEqual(resOk.errors, []);
  assert.deepEqual(resOk.warnings, []);

  // H1 panjang narasi hook tetap aktif walau gayaHud 'bersih'.
  const hookPendek = buatNaskahSeri(3);
  hookPendek.gayaHud = 'bersih';
  hookPendek.formatHook = 'kenapa';
  hookPendek.scenes[0].narasi = 'Kenapa lantai kosong?';
  const resH1 = await validasiExplainer(hookPendek, 'pilot-hud-h1');
  assert.ok(resH1.warnings.some((w) => w.includes('H1') && w.includes('minimal 5')), resH1.warnings.join('\n'));

  // Nilai gayaHud tidak dikenal ditolak skema S1.
  const salah = buatNaskahSeri(3);
  salah.gayaHud = 'minimalis';
  const resSalah = await validasiExplainer(salah, 'pilot-hud-salah');
  assert.ok(resSalah.errors.some((e) => e.includes('gayaHud "minimalis"')), resSalah.errors.join('\n'));
});

test('pengukur & lompatWaktu: nilai sah lolos, nilai salah ditolak', async () => {
  const sah = buatNaskahSeri(3);
  sah.scenes[1].pengukur = {ke: 0.8, di: 'patah', label: 'DALAM'};
  sah.scenes[1].lompatWaktu = {di: 'motor'};
  assert.deepEqual((await validasiExplainer(sah, 'pilot-overlay')).errors, []);

  const salah = buatNaskahSeri(3);
  salah.scenes[1].pengukur = {ke: 1.5, di: 'tidakada', sisi: 'atas'};
  salah.scenes[1].lompatWaktu = {sampai: 'entahlah'};
  const {errors} = await validasiExplainer(salah, 'pilot-overlay-salah');
  for (const cari of ['pengukur.ke', 'pengukur.sisi', 'pengukur.di "tidakada"', 'lompatWaktu.sampai "entahlah"']) {
    assert.ok(errors.some((e) => e.includes(cari)), `harusnya ada error ${cari}: ${errors.join('\n')}`);
  }
});
