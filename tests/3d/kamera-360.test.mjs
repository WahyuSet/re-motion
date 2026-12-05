// Pengujian kamera parametrik (orbit, roll, gaya_kamera), dunia 360° di panggung.py, dan validator K1-K3 & C8.
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import {cek3dKonteks} from '../../scripts/3d/cek.mjs';
import {cariBlender} from '../../scripts/3d/lib/blender.mjs';
import {deltaSudut, klasifikasiGerakKamera, metrikKamera} from '../../scripts/3d/lib/aturan/kamera.mjs';
import {rencanaKlip} from '../../scripts/3d/lib/rencana.mjs';
import {ktxUji} from './bantu.mjs';

const buatMultiSceneKtx = async (daftarKamera, {mode = 'seri', kameraExtra = {}} = {}) => {
  const kata4 = [[0, 0.5], [0.5, 1], [1, 1.5], [1.5, 2]];
  return ktxUji((k) => {
    k.script.mode = mode;
    k.script.scenes = daftarKamera.map((_, i) => ({
      type: i === 0 ? 'hook' : 'stage',
      duration: 60,
      narasi: 'maling berjalan pelan sekarang',
      items: [],
    }));
    k.kataJson = Object.fromEntries(daftarKamera.map((_, i) => [i, kata4]));
    k.katalog.set.uji.syarat_hook = {};
    Object.assign(k.katalog.set.uji.kamera, kameraExtra);
    k.katalog.set.uji.kamera.k.zona_subjek = [15, 25, 85, 65];
    k.data.klip = daftarKamera.map((cam, i) => ({
      scene: i + 1,
      set: 'uji',
      kamera: cam,
      isi: {},
      gerak: i === 0 ? [] : [{jenis: 'g1', di: 'maling'}],
    }));
    k.rencanaMd = `## Peta Aksi\n| Shot | Klausa | Aktor | Aksi | Gerak | Di |\n|---|---|---|---|---|---|\n| 1-${daftarKamera.length} | uji | maling | gerak | g1 | maling |\n`;
    return k;
  });
};

test('rencanaKlip meneruskan orbit, roll, gaya_kamera dan metrikKamera menghitung sudut dengan tepat', async () => {
  const ktx = await ktxUji((k) => {
    k.katalog.set.uji.kamera.orb = {
      zona_subjek: [15, 25, 85, 65],
      lensa: [24, 34],
      orbit: {pusat: [0, 0, 1.5], radius: 8, sudut: [-45, 50], elevasi: [10, 42], langkah: 7},
      roll: [0, 5],
      gaya_kamera: 'snappy',
    };
    k.data.klip[0].kamera = 'orb';
    return k;
  });
  const r = rencanaKlip(ktx, ktx.data.klip[0]);
  assert.deepEqual(r.kamera.orbit.sudut, [-45, 50]);
  assert.deepEqual(r.kamera.roll, [0, 5]);
  assert.equal(r.kamera.gaya_kamera, 'snappy');
  assert.deepEqual(r.kamera.lensa, [24, 34]);
  assert.equal(r.kamera.rentang, undefined);
  assert.equal(r.kamera.napas, undefined);
  assert.equal(r.kamera.motion_blur, undefined);

  const ktxOpt = await ktxUji((k) => {
    k.katalog.set.uji.kamera.wh = {
      zona_subjek: [15, 25, 85, 65],
      dari: [0, -8, 2],
      ke: [4, -8, 2],
      lihat: [0, 0, 1],
      lihat_ke: [4, 0, 1],
      lensa: 30,
      rentang: [0.3, 0.65],
      gaya_kamera: 'whip',
      napas: false,
      motion_blur: true,
    };
    k.data.klip[0].kamera = 'wh';
    return k;
  });
  const rOpt = rencanaKlip(ktxOpt, ktxOpt.data.klip[0]);
  assert.deepEqual(rOpt.kamera.rentang, [0.3, 0.65]);
  assert.equal(rOpt.kamera.napas, false);
  assert.equal(rOpt.kamera.motion_blur, true);
  assert.equal(rOpt.kamera.gaya_kamera, 'whip');

  const m = metrikKamera(ktx.katalog.set.uji.kamera.orb);
  assert.equal(m.az0, -45);
  assert.equal(m.az1, 50);
  assert.equal(m.el0, 10);
  assert.equal(m.el1, 42);
  assert.equal(deltaSudut(175, -175), 10);
});

test('validator K1-K3 mendeteksi video seri monoton depan, dan mengabaikan non-seri', async () => {
  const monotonExtra = {
    d1: {dari: [-1.5, -9, 2.2], ke: [-1.1, -9, 2.2], lihat: [0, 0, 1.5], lensa: 28, zona_subjek: [15, 25, 85, 65], hook: true},
    d2: {dari: [0.1, -9.5, 1.8], ke: [0.3, -9.5, 1.8], lihat: [0, 0, 1.5], lensa: 35, zona_subjek: [15, 25, 85, 65]},
    d3: {dari: [-1.0, -9.2, 2.0], ke: [-0.8, -9.2, 2.0], lihat: [0, 0, 1.5], lensa: 32, zona_subjek: [15, 25, 85, 65]},
    d4: {dari: [0.2, -9.0, 1.9], ke: [0.4, -9.0, 1.9], lihat: [0, 0, 1.5], lensa: 42, zona_subjek: [15, 25, 85, 65]},
    d5: {dari: [-0.9, -9.4, 2.1], ke: [-0.6, -9.4, 2.1], lihat: [0, 0, 1.5], lensa: 30, zona_subjek: [15, 25, 85, 65]},
    d6: {dari: [0.1, -9.1, 1.7], ke: [0.2, -9.1, 1.7], lihat: [0, 0, 1.5], lensa: 45, zona_subjek: [15, 25, 85, 65]},
  };
  const ktxSeri = await buatMultiSceneKtx(['d1', 'd2', 'd3', 'd4', 'd5', 'd6'], {mode: 'seri', kameraExtra: monotonExtra});
  const resSeri = await cek3dKonteks(ktxSeri);
  assert.equal(resSeri.errors.length, 0, resSeri.errors.join('\n'));
  assert.ok(resSeri.warnings.some((w) => w.includes('K1 ')), resSeri.warnings.join('\n'));
  assert.ok(resSeri.warnings.some((w) => w.includes('K2 ')), resSeri.warnings.join('\n'));

  // Dua shot kembar berurutan memicu K3.
  const ktxKembar = await buatMultiSceneKtx(['d1', 'd1b', 'b3', 'l4', 'o5', 'f6'], {
    mode: 'seri',
    kameraExtra: {
      ...monotonExtra,
      d1b: {dari: [-1.4, -9.1, 2.1], ke: [-1.0, -9.1, 2.1], lihat: [0, 0, 1.5], lensa: 34, zona_subjek: [15, 25, 85, 65]},
      b3: {lensa: 24, orbit: {pusat: [0, 0, 1], radius: 8, sudut: [-30, 10], elevasi: [52, 58]}, zona_subjek: [15, 25, 85, 65]},
      l4: {lensa: 26, orbit: {pusat: [0, 0, 1], radius: 7, sudut: [55, 75], elevasi: [-8, 0]}, zona_subjek: [15, 25, 85, 65]},
      o5: {lensa: 30, orbit: {pusat: [0, 0, 1], radius: 6, sudut: [135, 165], elevasi: 15}, zona_subjek: [15, 25, 85, 65]},
      f6: {lensa: 48, orbit: {pusat: [0, 0, 1], radius: 3.2, sudut: [-65, -35], elevasi: 12}, zona_subjek: [15, 25, 85, 65]},
    },
  });
  const resKembar = await cek3dKonteks(ktxKembar);
  assert.ok(resKembar.warnings.some((w) => w.includes('K3 ')), resKembar.warnings.join('\n'));

  // Video non-seri (video-explainer) tidak dipaksa K1-K3.
  const ktxBiasa = await buatMultiSceneKtx(['d1', 'd2', 'd3', 'd4', 'd5', 'd6'], {mode: 'explainer', kameraExtra: monotonExtra});
  const resBiasa = await cek3dKonteks(ktxBiasa);
  assert.ok(!resBiasa.warnings.some((w) => /\bK[123]\b/.test(w)));
});

test('episode seri dengan Peta 6 Kuadran lolos 0 peringatan K1-K3; C8 menolak skema orbit/roll rusak', async () => {
  const beragam = {
    q1: {lensa: 26, orbit: {pusat: [0, 0, 1.5], radius: 9, sudut: [-48, -20], elevasi: [14, 22]}, zona_subjek: [15, 25, 85, 65], hook: true},
    q2: {lensa: 44, orbit: {pusat: [0, 0, 1.2], radius: 3.5, sudut: [55, 80], elevasi: [8, 12]}, dof: 2.8, zona_subjek: [15, 25, 85, 65]},
    q3: {lensa: 24, orbit: {pusat: [0, 0, 1.0], radius: 8.5, sudut: [-25, 15], elevasi: [52, 62]}, zona_subjek: [15, 25, 85, 65]},
    q4: {lensa: 26, orbit: {pusat: [0, 0, 2.0], radius: 7.0, sudut: [-70, -45], elevasi: [-8, 0]}, roll: 5, zona_subjek: [15, 25, 85, 65]},
    q5: {lensa: 30, orbit: {pusat: [0, 0, 1.5], radius: 6.5, sudut: [135, 165], elevasi: 15}, zona_subjek: [15, 25, 85, 65]},
    q6: {lensa: 28, orbit: {pusat: [0, 0, 1.8], radius: [6, 12], sudut: [25, 70], elevasi: [12, 32]}, gaya_kamera: 'snappy', zona_subjek: [15, 25, 85, 65]},
  };
  const ktxBagus = await buatMultiSceneKtx(['q1', 'q2', 'q3', 'q4', 'q5', 'q6'], {mode: 'seri', kameraExtra: beragam});
  const resBagus = await cek3dKonteks(ktxBagus);
  assert.ok(!resBagus.warnings.some((w) => /\bK[123]\b/.test(w)), resBagus.warnings.join('\n'));

  const ktxRusak = await ktxUji((k) => {
    k.katalog.set.uji.kamera.bad = {
      lensa: 30,
      orbit: {pusat: [0, 0], radius: -2},
      roll: 'miring',
      gaya_kamera: 'ngawur',
      zona_subjek: [15, 25, 85, 65],
    };
    k.data.klip[0].kamera = 'bad';
    return k;
  });
  const resRusak = await cek3dKonteks(ktxRusak);
  assert.ok(resRusak.errors.some((e) => e.includes('C8') && e.includes('orbit')), resRusak.errors.join('\n'));
  assert.ok(resRusak.errors.some((e) => e.includes('C8') && e.includes('roll')), resRusak.errors.join('\n'));
  assert.ok(resRusak.errors.some((e) => e.includes('C8') && e.includes('gaya_kamera')), resRusak.errors.join('\n'));
});

test('C8 memeriksa gambar, pusat_ke, langkah, lensa, dan wajib dari/ke/lihat non-orbit; K1/K3 mengenali orbit >180°', async () => {
  const ktxC8 = await ktxUji((k) => {
    k.katalog.set.uji.kamera.badOrb = {
      lensa: [24, 0],
      orbit: {pusat: [0, 0, 1], pusat_ke: [1, 2], radius: 6, langkah: 1},
      zona_subjek: [15, 25, 85, 65],
    };
    k.katalog.set.uji.kamera.kosong = {
      lensa: 30,
      zona_subjek: [15, 25, 85, 65],
    };
    k.katalog.set.uji.kamera.badProp = {
      prop: true,
      lensa: -10,
      roll: 'salah',
    };
    k.data.klip[0].kamera = 'badOrb';
    k.data.gambar = [
      {nama: 'thumb-penuh', set: 'uji', kamera: 'kosong', penuh: true, isi: {}},
      {nama: 'prop-rusak', set: 'uji', kamera: 'badProp', isi: {}},
    ];
    return k;
  });
  const resC8 = await cek3dKonteks(ktxC8);
  assert.ok(resC8.errors.some((e) => e.includes('C8') && e.includes('lensa') && e.includes('badOrb')), resC8.errors.join('\n'));
  assert.ok(resC8.errors.some((e) => e.includes('C8') && e.includes('pusat_ke')), resC8.errors.join('\n'));
  assert.ok(resC8.errors.some((e) => e.includes('C8') && e.includes('langkah')), resC8.errors.join('\n'));
  assert.ok(resC8.errors.some((e) => e.includes('thumb-penuh') && e.includes('C8') && e.includes('dari, ke, dan lihat')), resC8.errors.join('\n'));
  assert.ok(resC8.errors.some((e) => e.includes('prop-rusak') && e.includes('C8') && e.includes('roll')), resC8.errors.join('\n'));

  // Orbit 360° ([0, 360] dan [-180, 180]) tidak boleh dianggap koridor depan sempit (K1) atau sapuan 0 (K3).
  const orb360 = {
    s1: {lensa: 28, orbit: {pusat: [0, 0, 1], radius: 8, sudut: [0, 360], elevasi: [12, 48]}, zona_subjek: [15, 25, 85, 65], hook: true},
    s2: {lensa: 28, orbit: {pusat: [0, 0, 1], radius: 8, sudut: [-180, 180], elevasi: [0, 40]}, zona_subjek: [15, 25, 85, 65]},
    s3: {lensa: 28, orbit: {pusat: [0, 0, 1], radius: 8, sudut: [0, 360], elevasi: [10, 45]}, zona_subjek: [15, 25, 85, 65]},
    s4: {lensa: 28, orbit: {pusat: [0, 0, 1], radius: 8, sudut: [-180, 180], elevasi: [15, 50]}, zona_subjek: [15, 25, 85, 65]},
  };
  assert.equal(metrikKamera(orb360.s1).sapuan, 360);
  assert.equal(metrikKamera(orb360.s2).sapuan, 360);
  const ktx360 = await buatMultiSceneKtx(['s1', 's2', 's3', 's4'], {mode: 'seri', kameraExtra: orb360});
  const res360 = await cek3dKonteks(ktx360);
  assert.ok(res360.warnings.every((w) => !/\bK[13]\b/.test(w)), res360.warnings.join('\n'));
});

test('klasifikasiGerakKamera, validator K4, dan skema C8 baru (rentang, napas, motion_blur, jalur)', async () => {
  assert.equal(klasifikasiGerakKamera({dari: [0, -8, 1.5], ke: [0, -8, 1.5], lihat: [0, 0, 1.5], lensa: 35, napas: false}), 'diam');
  assert.equal(klasifikasiGerakKamera({dari: [0, -9, 2], ke: [0, -5, 2], lihat: [0, 0, 1.5], lensa: 30}), 'zoom-in');
  assert.equal(klasifikasiGerakKamera({dari: [0, -8, 1.5], ke: [0, -6.8, 1.5], lihat: [0, 0, 1.5], lensa: 30}), 'zoom-in');
  assert.equal(klasifikasiGerakKamera({dari: [0, -8, 2], ke: [0, -8, 2], lihat: [0, 0, 1.5], lensa: [28, 48]}), 'zoom-in');
  assert.equal(klasifikasiGerakKamera({orbit: {pusat: [0, 0, 1.5], radius: [9, 5], sudut: -35, elevasi: 14}, lensa: 30}), 'zoom-in');
  assert.equal(klasifikasiGerakKamera({orbit: {pusat: [0, 0, 1.5], radius: [4.5, 11], sudut: 25, elevasi: [12, 32]}, lensa: [32, 24]}), 'zoom-out');
  assert.equal(klasifikasiGerakKamera({orbit: {pusat: [0, 0, 1.5], radius: [10, 5], sudut: 20, elevasi: 12}, lensa: [46, 23]}), 'dolly-zoom');
  assert.equal(klasifikasiGerakKamera({dari: [-3, -8, 2], ke: [3, -8, 2], lihat: [-2, 0, 1.5], lihat_ke: [4, 0, 1.5], lensa: 36}), 'geser');
  assert.equal(
    klasifikasiGerakKamera({dari: [-2, -6, 1.6], ke: [3, -6, 1.8], lihat: [-2, 0, 1.4], lihat_ke: [3, 0, 1.6], lensa: 30, gaya_kamera: 'whip'}),
    'whip',
  );
  assert.equal(klasifikasiGerakKamera({orbit: {pusat: [0, 0, 1.5], radius: 8, sudut: [-40, 20], elevasi: 15}, lensa: 28}), 'orbit');

  // metrikKamera() meneruskan carry-forward lensa pada jalur sparse & menghormati root lensa rentang.
  const mSparse = metrikKamera({
    lensa: 30,
    lihat: [0, 0, 1],
    jalur: [
      {fraksi: 0, posisi: [0, -8, 2]},
      {fraksi: 0.6, posisi: [2, -6, 2], lensa: 50},
      {fraksi: 1, posisi: [2, -6, 2]},
    ],
  });
  assert.equal(mSparse.lensa0, 30);
  assert.equal(mSparse.lensa1, 50);
  const mRootLensa = metrikKamera({
    lensa: [24, 42],
    lihat: [0, 0, 1],
    jalur: [
      {fraksi: 0, posisi: [0, -8, 2]},
      {fraksi: 1, posisi: [2, -6, 2]},
    ],
  });
  assert.equal(mRootLensa.lensa0, 24);
  assert.equal(mRootLensa.lensa1, 42);

  // Episode 6 shot dengan beragam gaya gerak & 4+ kuadran lolos 0 peringatan K1-K4, termasuk match-cut diam -> punch-in.
  const camBeragam = {
    s1: {orbit: {pusat: [0, 0, 1.5], radius: 8.5, sudut: [-45, -18], elevasi: [16, 22]}, lensa: 26, zona_subjek: [15, 25, 85, 65], hook: true},
    s2: {dari: [5.5, -2.5, 1.6], ke: [5.5, -2.5, 1.6], lihat: [0, 0, 1.4], lensa: 36, napas: false, zona_subjek: [15, 25, 85, 65]},
    s3: {dari: [5.5, -2.5, 1.6], ke: [3.2, -1.5, 1.5], lihat: [0, 0, 1.4], lensa: [36, 46], rentang: [0.25, 0.55], gaya_kamera: 'snappy', zona_subjek: [15, 25, 85, 65]},
    s4: {dari: [-5, -6, 0.2], ke: [-5, -6, -1.8], lihat: [0, 0, 0.5], lihat_ke: [0, 0, -1.5], lensa: 40, zona_subjek: [15, 25, 85, 65]},
    s5: {dari: [-2, 6.5, 1.8], ke: [3.5, 6.5, 2.2], lihat: [-1, 0, 1.4], lihat_ke: [2.5, 0, 1.4], lensa: 30, rentang: [0.3, 0.6], gaya_kamera: 'whip', motion_blur: true, zona_subjek: [15, 25, 85, 65]},
    s6: {dari: [-1.5, -4, 3.2], ke: [-4.5, -9, 9.5], lihat: [0, 0, 1.2], lensa: [28, 22], zona_subjek: [15, 25, 85, 65]},
  };
  const ktxBeragam = await buatMultiSceneKtx(['s1', 's2', 's3', 's4', 's5', 's6'], {mode: 'seri', kameraExtra: camBeragam});
  const resBeragam = await cek3dKonteks(ktxBeragam);
  assert.equal(resBeragam.errors.length, 0, resBeragam.errors.join('\n'));
  assert.equal(resBeragam.warnings.length, 0, resBeragam.warnings.join('\n'));

  // 3 orbit berturut-turut dalam 8 shot (<= 40% total, tapi streak == 3) tetap memicu K4.
  const camStreak = {
    ...camBeragam,
    o2: {orbit: {pusat: [0, 0, 1.5], radius: 8, sudut: [45, 75], elevasi: 12}, lensa: 30, zona_subjek: [15, 25, 85, 65]},
    o3: {orbit: {pusat: [0, 0, 1.5], radius: 7, sudut: [-75, -40], elevasi: 48}, lensa: 28, zona_subjek: [15, 25, 85, 65]},
    g7: {dari: [0, -8, 1.6], ke: [3, -8, 1.6], lihat: [0, 0, 1.4], lihat_ke: [3, 0, 1.4], lensa: 34, zona_subjek: [15, 25, 85, 65]},
    g8: {dari: [4, -4, -0.5], ke: [4, -4, -0.5], lihat: [0, 0, 1.2], lensa: 28, zona_subjek: [15, 25, 85, 65]},
  };
  const ktxStreak = await buatMultiSceneKtx(['s1', 'o2', 'o3', 's2', 's3', 's4', 'g7', 'g8'], {mode: 'seri', kameraExtra: camStreak});
  const resStreak = await cek3dKonteks(ktxStreak);
  assert.ok(resStreak.warnings.some((w) => w.includes('K4 terlalu banyak gerak orbit')), resStreak.warnings.join('\n'));

  // Episode 6 shot tanpa zoom dan < 3 jenis gerak memicu K4 keragaman.
  const camDatar = {
    a1: {dari: [-5, -5, 1.5], ke: [-5, -5, 1.5], lihat: [0, 0, 1.5], lensa: 32, zona_subjek: [15, 25, 85, 65], hook: true},
    a2: {dari: [6, -4, 4.5], ke: [6, -4, 4.5], lihat: [0, 0, 1], lensa: 28, zona_subjek: [15, 25, 85, 65]},
    a3: {dari: [-6, 4, -0.5], ke: [-6, 4, -0.5], lihat: [0, 0, 1.5], lensa: 28, zona_subjek: [15, 25, 85, 65]},
    a4: {dari: [3, -7, 1], ke: [5, -7, 1], lihat: [0, 0, 1], lihat_ke: [2, 0, 1], lensa: 34, zona_subjek: [15, 25, 85, 65]},
    a5: {dari: [-2, 6, 2], ke: [-2, 6, 2], lihat: [0, 0, 1.2], lensa: 36, zona_subjek: [15, 25, 85, 65]},
    a6: {dari: [0, -8, 6], ke: [0, -8, 6], lihat: [0, 0, 1], lensa: 26, zona_subjek: [15, 25, 85, 65]},
  };
  const ktxDatar = await buatMultiSceneKtx(['a1', 'a2', 'a3', 'a4', 'a5', 'a6'], {mode: 'seri', kameraExtra: camDatar});
  const resDatar = await cek3dKonteks(ktxDatar);
  assert.ok(resDatar.warnings.some((w) => w.includes('K4 variasi gaya gerak kamera kurang')), resDatar.warnings.join('\n'));

  // C8 menolak rentang, napas, motion_blur, lihat_ke, dan jalur tidak valid.
  const ktxBad = await ktxUji((k) => {
    k.katalog.set.uji.kamera.badBaru = {
      dari: [0, -8, 2],
      ke: [0, -6, 2],
      lihat: [0, 0, 1],
      lihat_ke: [0, 0],
      lensa: 30,
      rentang: [0.7, 0.3],
      napas: 'ya',
      motion_blur: 1,
      jangkar: 'ya',
      zona_subjek: [15, 25, 85, 65],
    };
    k.katalog.set.uji.kamera.badJalur = {
      lensa: 30,
      orbit: {pusat: [0, 0, 1], radius: 6},
      rentang: [0.2, 0.8],
      jalur: [
        {fraksi: 0.6, posisi: [0, -6, 2]},
        {fraksi: 0.3, posisi: [0, -6], gaya: 'kilat', roll: 'miring', lensa: 0},
      ],
      zona_subjek: [15, 25, 85, 65],
    };
    k.data.klip[0].kamera = 'badBaru';
    k.data.klip.push({scene: 1, set: 'uji', kamera: 'badJalur', isi: {}, gerak: []});
    return k;
  });
  const resBad = await cek3dKonteks(ktxBad);
  assert.ok(resBad.errors.some((e) => e.includes('C8 rentang')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('C8 napas')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('C8 motion_blur')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('C8 jangkar')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('C8 lihat_ke')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('menggabungkan orbit dan jalur')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('menggabungkan jalur dan rentang')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('fraksi jalur[1]')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('C8 titik jalur[1]')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('C8 gaya pada jalur[1]')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('C8 roll pada jalur[1]')), resBad.errors.join('\n'));
  assert.ok(resBad.errors.some((e) => e.includes('C8 lensa pada jalur[1]')), resBad.errors.join('\n'));
});

test('validator K5-K7 (pacing multi-beat, anti-snappy panjang, Hero Anchor jangkar, transisi antar-babak, dan roll krisis)', async () => {
  const kataPanjang = (detik) => [[0, 0.5], [0.5, 1], [1, 1.5], [1.5, detik]];
  const camK = {
    h_diam: {dari: [-4, -6, 2], ke: [-4, -6, 2], lihat: [0, 0, 1], lensa: 28, hook: true, jangkar: true, zona_subjek: [15, 25, 85, 65]},
    h_aktif: {orbit: {pusat: [0, 0, 1.2], radius: [8.5, 6.2], sudut: -40, elevasi: 18}, lensa: 28, rentang: [0, 0.4], gaya_kamera: 'snappy', hook: true, jangkar: true, zona_subjek: [15, 25, 85, 65]},
    panjang_polos: {dari: [5, -4, 1.5], ke: [5, -4, 1.5], lihat: [0, 0, 1.2], lensa: 36, zona_subjek: [15, 25, 85, 65]},
    panjang_snappy: {dari: [5, -5, 1.8], ke: [2.5, -2.5, 1.4], lihat: [0, 0, 1.2], lensa: 32, gaya_kamera: 'snappy', zona_subjek: [15, 25, 85, 65]},
    panjang_multibeat: {
      lensa: 34,
      lihat: [0, 0, 1.2],
      jalur: [
        {fraksi: 0, posisi: [5, -5, 2.2], lihat: [0, 0, 1.2]},
        {fraksi: 0.45, posisi: [5, -5, -1.0], lihat: [0, 0, -0.8], gaya: 'whip'},
        {fraksi: 1, posisi: [4.2, -4.5, -1.0], lihat: [0, 0, -0.8]},
      ],
      zona_subjek: [15, 25, 85, 65],
    },
    roll_solusi: {dari: [-5, -5, 0], ke: [-4, -4, 0.4], lihat: [0, 0, 1.2], lensa: 26, roll: [0, 5], zona_subjek: [15, 25, 85, 65]},
    roll_masalah: {dari: [-5, -5, -0.4], ke: [-4, -4, 0.2], lihat: [0, 0, 1.2], lensa: 26, roll: [0, 5], zona_subjek: [15, 25, 85, 65]},
    jangkar_tengah: {orbit: {pusat: [0, 0, 1.2], radius: 7.5, sudut: [-38, -28], elevasi: 18}, lensa: 28, jangkar: true, zona_subjek: [15, 25, 85, 65]},
    jangkar_dekat: {dari: [-2, -2, 1.5], ke: [-2, -2, 1.5], lihat: [0, 0, 1.2], lensa: 48, jangkar: true, zona_subjek: [15, 25, 85, 65]},
    jangkar_meleset: {orbit: {pusat: [0, 0, 1.2], radius: 7.5, sudut: [70, 80], elevasi: 45}, lensa: 28, jangkar: true, zona_subjek: [15, 25, 85, 65]},
    bird_zoomout: {orbit: {pusat: [0, 0, 1.2], radius: [5.5, 11], sudut: -42, elevasi: [20, 48]}, lensa: [30, 22], jangkar: true, zona_subjek: [15, 25, 85, 65]},
    samping_geser: {dari: [6, -1, 1.2], ke: [6, 3, 1.2], lihat: [0, -1, 1.2], lihat_ke: [0, 3, 1.2], lensa: 38, zona_subjek: [15, 25, 85, 65]},
    ots_diam: {dari: [-4, 6, 1.8], ke: [-4, 6, 1.8], lihat: [0, 0, 1.2], lensa: 34, napas: false, zona_subjek: [15, 25, 85, 65]},
    low_push: {dari: [4, -4, -0.5], ke: [2.8, -2.8, -0.3], lihat: [0, 0, 1.2], lensa: 26, zona_subjek: [15, 25, 85, 65]},
  };

  // jangkar tidak boleh ikut masuk rencana.kamera untuk Blender (hash render tetap stabil).
  const ktxMeta = await buatMultiSceneKtx(['h_aktif', 'samping_geser', 'ots_diam', 'bird_zoomout'], {mode: 'seri', kameraExtra: camK});
  const rencMeta = rencanaKlip(ktxMeta, ktxMeta.data.klip[0]);
  assert.equal(rencMeta.kamera.jangkar, undefined);

  // Kasus bermasalah: hook diam (K5c), shot 10 dtk polos (K5a), shot 7 dtk snappy penuh (K5b),
  // jangkar dekat + menyimpang (K6a), roll di solusi biru (K7b), transisi di intra-babak + 0 transisi di batas babak (K7a).
  const ktxMasalah = await buatMultiSceneKtx(
    ['h_diam', 'panjang_polos', 'panjang_snappy', 'roll_solusi', 'jangkar_dekat', 'jangkar_meleset', 'ots_diam', 'samping_geser'],
    {mode: 'seri', kameraExtra: camK},
  );
  ktxMasalah.kataJson['1'] = kataPanjang(10.0);
  ktxMasalah.kataJson['2'] = kataPanjang(7.2);
  ktxMasalah.script.scenes[0].fase = {label: 'MULAI', judul: 'Awal *rakit*', warna: 'biru'};
  ktxMasalah.script.scenes[1].fase = {label: 'MASALAH 1', judul: 'Rakit *lapuk*', warna: 'merah'};
  ktxMasalah.script.scenes[2].fase = {label: 'SOLUSI 1', judul: 'Pasang *ponton*', warna: 'biru'};
  ktxMasalah.script.scenes[3].fase = {label: 'SOLUSI 1', judul: 'Pasang *ponton*', warna: 'biru'};
  ktxMasalah.script.scenes[3].transition = 'whip';
  ktxMasalah.script.scenes[4].fase = {label: 'MASALAH 2', judul: 'Ombak *oleng*', warna: 'merah'};
  ktxMasalah.script.scenes[5].fase = {label: 'SOLUSI 2', judul: 'Pasang *spar*', warna: 'biru'};
  ktxMasalah.script.scenes[6].fase = {label: 'MASALAH 3', judul: 'Tali *putus*', warna: 'merah'};
  ktxMasalah.script.scenes[7].fase = {label: 'SELESAI', judul: 'Rumah *jadi*', warna: 'hijau'};
  const resMasalah = await cek3dKonteks(ktxMasalah);
  assert.ok(resMasalah.warnings.some((w) => w.includes('K5 hook pembuka')), resMasalah.warnings.join('\n'));
  assert.ok(resMasalah.warnings.some((w) => w.includes('K5 shot tunggal berdurasi')), resMasalah.warnings.join('\n'));
  assert.ok(resMasalah.warnings.some((w) => w.includes('K5 gaya_kamera "snappy" penuh')), resMasalah.warnings.join('\n'));
  assert.ok(resMasalah.warnings.some((w) => w.includes('K6 kamera jangkar') && w.includes('terlalu dekat')), resMasalah.warnings.join('\n'));
  assert.ok(resMasalah.warnings.some((w) => w.includes('K6 sudut kamera jangkar menyimpang')), resMasalah.warnings.join('\n'));
  assert.ok(resMasalah.warnings.some((w) => w.includes('K7 transition "whip" dipakai di dalam babak')), resMasalah.warnings.join('\n'));
  assert.ok(resMasalah.warnings.some((w) => w.includes('K7 belum ada transisi ciri khas')), resMasalah.warnings.join('\n'));
  assert.ok(resMasalah.warnings.some((w) => w.includes('K7 Dutch angle (roll) dipakai pada shot solusi')), resMasalah.warnings.join('\n'));

  // Episode 8 shot tanpa jangkar non-berurutan memicu K6b.
  const ktxTanpaJangkar = await buatMultiSceneKtx(
    ['h_aktif', 'samping_geser', 'roll_masalah', 'panjang_multibeat', 'ots_diam', 'low_push', 'samping_geser', 'ots_diam'],
    {mode: 'seri', kameraExtra: camK},
  );
  const resTanpaJangkar = await cek3dKonteks(ktxTanpaJangkar);
  assert.ok(resTanpaJangkar.warnings.some((w) => w.includes('K6 episode seri (8 shot) belum memiliki minimal 2 shot Hero Anchor')), resTanpaJangkar.warnings.join('\n'));

  // Episode 8 shot rapi: multi-beat jalur lolos di 10 dtk (K5), 3 Hero Anchor konsisten (K6),
  // transisi 'whip' di batas babak + roll khusus masalah merah (K7) -> 0 error & 0 warning K1-K7.
  const ktxRapi = await buatMultiSceneKtx(
    ['h_aktif', 'roll_masalah', 'panjang_multibeat', 'ots_diam', 'jangkar_tengah', 'samping_geser', 'low_push', 'bird_zoomout'],
    {mode: 'seri', kameraExtra: camK},
  );
  ktxRapi.kataJson['2'] = kataPanjang(10.0);
  const faseRapi = [
    {label: 'MULAI', judul: 'Awal *rakit*', warna: 'biru'},
    {label: 'MASALAH 1', judul: 'Ombak *oleng*', warna: 'merah'},
    {label: 'SOLUSI 1', judul: 'Pasang *spar*', warna: 'biru'},
    {label: 'SOLUSI 1', judul: 'Pasang *spar*', warna: 'biru'},
    {label: 'CHECKPOINT', judul: 'Struktur *stabil*', warna: 'biru'},
    {label: 'MASALAH 2', judul: 'Air *asin*', warna: 'merah'},
    {label: 'SOLUSI 2', judul: 'Peras *garam*', warna: 'biru'},
    {label: 'SELESAI', judul: 'Rumah *jadi*', warna: 'hijau'},
  ];
  faseRapi.forEach((f, idx) => {
    ktxRapi.script.scenes[idx].fase = f;
  });
  ktxRapi.script.scenes[2].transition = 'whip';
  ktxRapi.script.scenes[5].transition = 'whip';
  ktxRapi.script.scenes[7].transition = 'whip';
  const resRapi = await cek3dKonteks(ktxRapi);
  assert.equal(resRapi.errors.length, 0, resRapi.errors.join('\n'));
  assert.equal(resRapi.warnings.length, 0, resRapi.warnings.join('\n'));

  // Transisi 'fade' (cross-dissolve) di batas babak juga lolos K7 tanpa peringatan.
  ktxRapi.script.scenes[2].transition = 'fade';
  ktxRapi.script.scenes[5].transition = 'fade';
  ktxRapi.script.scenes[7].transition = 'fade';
  const resFade = await cek3dKonteks(ktxRapi);
  assert.equal(resFade.errors.length, 0, resFade.errors.join('\n'));
  assert.equal(resFade.warnings.length, 0, resFade.warnings.join('\n'));
});

test('C8 memvalidasi properti opsional fokus pada gerak katalog dan klip tanpa memasukkannya ke rencanaKlip', async () => {
  const ktxOk = await ktxUji((k) => {
    k.katalog.set.uji.gerak.g1.fokus = 'bohlam-lampu-rumah';
    k.data.klip[0].gerak = [{jenis: 'g1', di: 'maling', fokus: ['bohlam-lampu-rumah', 'rumah-warga']}];
    return k;
  });
  const resOk = await cek3dKonteks(ktxOk);
  assert.deepEqual(resOk.errors, []);
  assert.equal(rencanaKlip(ktxOk, ktxOk.data.klip[0]).gerak[0].fokus, undefined);

  const ktxBadKat = await ktxUji((k) => {
    k.katalog.set.uji.gerak.g1.fokus = [];
    k.data.klip[0].gerak = [{jenis: 'g1', di: 'maling'}];
    return k;
  });
  assert.ok((await cek3dKonteks(ktxBadKat)).errors.some((e) => e.includes('C8 fokus gerak "g1" di katalog')));

  const ktxBadKlip = await ktxUji((k) => {
    k.data.klip[0].gerak = [{jenis: 'g1', di: 'maling', fokus: 123}];
    return k;
  });
  assert.ok((await cek3dKonteks(ktxBadKlip)).errors.some((e) => e.includes('C8 fokus gerak "g1" harus')));
});

const PYTHON_UJI_KAMERA_360 = `
import json, math, os, sys
import bpy

sys.path[:0] = [os.path.abspath("scripts/blender"), os.path.abspath("scripts/blender/aset")]
import inti
from aset.panggung import batas_dunia, panggung_alam, panggung_laut, panggung_ruangan

# 1. Uji kamera orbit (busur lingkaran konstan + clamp elevasi 90->82 + lensa rentang) & roll rig + gaya_kamera.
bpy.ops.wm.read_factory_settings(use_empty=True)
renc = {"lebar": 180, "tinggi": 320, "fps": 30, "frame_akhir": 31, "lookdev": "anime", "suasana": "siang", "transparan": False, "langit": ["#FFF2D4", "#45B8FA"]}
inti.mulai(renc)
inti.kamera(
    {
        "lensa": [24, 36],
        "orbit": {"pusat": (1.0, 2.0, 0.5), "radius": 6.0, "sudut": [-45, 90], "elevasi": [10, 90], "langkah": 9},
        "roll": [0, 6],
        "gaya_kamera": "linear",
    },
    31,
)
cam = inti.kamera_aktif()
rig = cam.parent
assert rig is not None and rig.name == "kamera-rig", "Kamera roll seharusnya memakai kamera-rig"
assert any(c.type == "TRACK_TO" for c in rig.constraints), "TRACK_TO tidak terpasang di kamera-rig"
bpy.context.scene.frame_set(0)
p0 = rig.matrix_world.translation.copy()
dx0, dy0, dz0 = p0.x - 1.0, p0.y - 2.0, p0.z - 0.5
assert abs(math.hypot(dx0, dy0, dz0) - 6.0) < 0.02, f"Radius orbit frame 0 salah: {math.hypot(dx0, dy0, dz0)}"
assert abs(math.degrees(math.atan2(dx0, -dy0)) - (-45.0)) < 0.5, "Sudut orbit awal bukan -45°"
assert abs(cam.data.lens - 24.0) < 0.1, f"Lensa awal bukan 24: {cam.data.lens}"

bpy.context.scene.frame_set(15)
pm = rig.matrix_world.translation.copy()
assert abs(math.hypot(pm.x - 1.0, pm.y - 2.0, pm.z - 0.5) - 6.0) < 0.25, "Lintasan tengah orbit tidak membentuk busur"

bpy.context.scene.frame_set(30)
p1 = rig.matrix_world.translation.copy()
el1 = math.degrees(math.atan2(p1.z - 0.5, math.hypot(p1.x - 1.0, p1.y - 2.0)))
assert abs(el1 - 82.0) < 0.5, f"Clamp elevasi 90->82 gagal: {el1}"
assert abs(cam.rotation_euler.z - math.radians(6.0)) < 0.01, f"Roll akhir bukan 6°: {math.degrees(cam.rotation_euler.z)}"
assert abs(cam.data.lens - 36.0) < 0.1, f"Lensa akhir bukan 36: {cam.data.lens}"

# 1b. Uji orbit + gaya_kamera ("snappy" & "berat") mulus tanpa tersendat per-segmen.
for mode_gaya in ("snappy", "berat"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    inti.mulai({**renc, "frame_akhir": 65})
    inti.kamera(
        {
            "lensa": [24, 34],
            "orbit": {"pusat": (0.0, 0.0, 1.5), "radius": 8.0, "sudut": [-60, 60], "elevasi": [12, 24], "langkah": 9},
            "gaya_kamera": mode_gaya,
        },
        65,
    )
    cam_g = inti.kamera_aktif()
    posisi_f = []
    for f in range(65):
        bpy.context.scene.frame_set(f)
        posisi_f.append(cam_g.matrix_world.translation.copy())
    kecepatan = [(posisi_f[i] - posisi_f[i - 1]).length for i in range(1, 65)]
    if mode_gaya == "snappy":
        # Harus melambat mulus tanpa melonjak lagi di tengah jalan (bug lama: lonjakan >100x antar segmen).
        assert kecepatan[0] > kecepatan[30] > kecepatan[60], f"snappy tidak melambat mulus: {kecepatan[:5]} .. {kecepatan[28:33]} .. {kecepatan[-4:]}"
        for i in range(1, 55):
            assert kecepatan[i] <= kecepatan[i - 1] * 1.15 + 1e-4, f"snappy tersendat di frame {i}: {kecepatan[i-1]:.5f} -> {kecepatan[i]:.5f}"
    else:
        # berat (ease-in-out): puncak kecepatan di sekitar tengah, tanpa drop ke ~0 di kuarter 1/4 atau 3/4.
        assert kecepatan[31] > kecepatan[0] and kecepatan[31] > kecepatan[63], f"berat bukan ease-in-out: {kecepatan[0]}, {kecepatan[31]}, {kecepatan[63]}"
        assert min(kecepatan[12:52]) > kecepatan[31] * 0.35, f"berat tersendat di tengah shot: min={min(kecepatan[12:52]):.5f}, peak={kecepatan[31]:.5f}"

# 1c. Uji still 1 frame (frame_akhir=1) dengan orbit tetap di t=0.0 (tidak tertimpa t=0.5).
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai({**renc, "frame_akhir": 1})
inti.kamera(
    {
        "lensa": [24, 36],
        "orbit": {"pusat": (0.0, 0.0, 1.0), "radius": 8.0, "sudut": [-45, 45], "elevasi": [10, 40], "langkah": 9},
        "roll": [4, 12],
    },
    1,
)
cam_s = inti.kamera_aktif()
rig_s = cam_s.parent
bpy.context.scene.frame_set(0)
ps = rig_s.matrix_world.translation.copy()
az_s = math.degrees(math.atan2(ps.x, -ps.y))
assert abs(az_s - (-45.0)) < 0.5, f"Still frame_akhir=1 tertimpa! az={az_s:.2f}, seharusnya -45.0"
assert abs(cam_s.data.lens - 24.0) < 0.1, f"Lensa still frame_akhir=1 tertimpa: {cam_s.data.lens}"
assert abs(cam_s.rotation_euler.z - math.radians(4.0)) < 0.01, f"Roll still frame_akhir=1 salah: {math.degrees(cam_s.rotation_euler.z)}"

# 2. Uji panggung_alam(keliling=True) dan panggung_laut(keliling=True) punya latar di 4 kuadran (tanpa_garis).
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
alam = panggung_alam(keliling=True, frame_akhir=31, seed=2)
assert any(b.location.y < -10.0 for b in alam["bukit"]), "panggung_alam keliling tanpa bukit belakang (-Y)"
assert any(a.location.y < -10.0 for a in alam["awan"]), "panggung_alam keliling tanpa awan belakang (-Y)"
assert any(k.location.y < -6.0 for k in alam["klaster"]), "panggung_alam keliling tanpa pohon belakang (-Y)"
assert not any(abs(k.location.x) < 5.0 and -17.0 <= k.location.y <= -6.0 for k in alam["klaster"]), "Klaster pohon menghalangi koridor kamera depan"
assert all(b.lineart.usage == "EXCLUDE" for b in alam["bukit"]), "Bukit harus tanpa_garis"

bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
laut = panggung_laut(keliling=True, cutaway=True, frame_akhir=31, seed=3)
assert abs(laut["air"].location.y) < 0.01, f"Air panggung_laut keliling tidak terpusat di y=0: {laut['air'].location.y}"
bx_d = batas_dunia(laut["dasar"])
assert (bx_d[1] - bx_d[0]) >= 90.0 and (bx_d[3] - bx_d[2]) >= 90.0, f"Dasar cutaway keliling terlalu kecil: {bx_d}"
assert any(p.location.y < -15.0 for p in laut["pulau"]) and any(p.location.x > 15.0 for p in laut["pulau"]), "Pulau 360 tidak lengkap"
assert all(p.lineart.usage == "EXCLUDE" for p in laut["pulau"]), "Pulau harus tanpa_garis"

# 3. Uji panggung_ruangan(dinding=3) menambah dinding kanan & lis kanan bebas penetrasi.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
ruang = panggung_ruangan(lebar=8.0, dalam=6.5, dinding=3)
assert ruang["dinding_kanan"] is not None, "dinding_kanan tidak dibuat saat dinding=3"
assert batas_dunia(ruang["dinding_kanan"])[3] <= 3.25 + 0.002, "dinding_kanan menembus dinding belakang"
lis_r = bpy.data.objects["ruangan-lis-r"]
assert batas_dunia(lis_r)[3] <= 3.25 - 0.044, "lis_r bertumpuk dengan lis_b"

# 4. Uji rentang hold-move-hold pada dari/ke (nol overshoot), orbit+rentang, whip curve, napas=False, jalur roll/gaya, & motion_blur.
import shutil, tempfile

# 4a. dari/ke dengan rentang [0.25, 0.75] + lensa + roll + lihat_ke + napas=False.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai({**renc, "frame_akhir": 41})
inti.kamera(
    {
        "dari": (0.0, -8.0, 2.0),
        "ke": (4.0, -5.0, 3.0),
        "lihat": (0.0, 0.0, 1.0),
        "lihat_ke": (2.0, 0.0, 1.5),
        "lensa": [24, 42],
        "roll": [0, 8],
        "rentang": [0.25, 0.75],
        "gaya_kamera": "snappy",
        "napas": False,
    },
    41,
)
cam_r = inti.kamera_aktif()
rig_r = cam_r.parent
tgt_r = inti.target_kamera()
assert not any(m.type == "NOISE" for fc in inti.fcurves_objek(tgt_r) for m in fc.modifiers), "napas=False seharusnya mematikan NOISE breathing"
for f in range(0, 11):
    bpy.context.scene.frame_set(f)
    assert (rig_r.matrix_world.translation - __import__("mathutils").Vector((0.0, -8.0, 2.0))).length < 1e-4, f"Overshoot sebelum rentang di frame {f}"
    assert (tgt_r.location - __import__("mathutils").Vector((0.0, 0.0, 1.0))).length < 1e-4, f"Target bergeser sebelum rentang di frame {f}"
    assert abs(cam_r.data.lens - 24.0) < 1e-3 and abs(cam_r.rotation_euler.z) < 1e-4, f"Lensa/roll bergeser di frame {f}"
bpy.context.scene.frame_set(20)
assert 0.5 < rig_r.matrix_world.translation.x < 3.9, f"Kamera tidak bergerak di tengah rentang: {rig_r.matrix_world.translation}"
for f in range(30, 41):
    bpy.context.scene.frame_set(f)
    assert (rig_r.matrix_world.translation - __import__("mathutils").Vector((4.0, -5.0, 3.0))).length < 1e-4, f"Overshoot sesudah rentang di frame {f}"
    assert (tgt_r.location - __import__("mathutils").Vector((2.0, 0.0, 1.5))).length < 1e-4, f"Target bergeser sesudah rentang di frame {f}"
    assert abs(cam_r.data.lens - 42.0) < 1e-3 and abs(cam_r.rotation_euler.z - math.radians(8.0)) < 1e-4, f"Lensa/roll bergeser di frame {f}"

# 4b. orbit + rentang [0.25, 0.75] + gaya_kamera="halus" tetap terkunci sebelum f=10 dan sesudah f=30.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai({**renc, "frame_akhir": 41})
inti.kamera(
    {
        "lensa": 30,
        "orbit": {"pusat": (0.0, 0.0, 1.0), "radius": 8.0, "sudut": [-40, 40], "elevasi": 15, "langkah": 9},
        "rentang": [0.25, 0.75],
        "gaya_kamera": "halus",
    },
    41,
)
cam_or = inti.kamera_aktif()
for f in range(0, 11):
    bpy.context.scene.frame_set(f)
    az = math.degrees(math.atan2(cam_or.matrix_world.translation.x, -cam_or.matrix_world.translation.y))
    assert abs(az - (-40.0)) < 0.05, f"Orbit+rentang bergerak sebelum f=10 (f={f}, az={az})"
for f in range(30, 41):
    bpy.context.scene.frame_set(f)
    az = math.degrees(math.atan2(cam_or.matrix_world.translation.x, -cam_or.matrix_world.translation.y))
    assert abs(az - 40.0) < 0.05, f"Orbit+rentang bergeser sesudah f=30 (f={f}, az={az})"

# 4c. gaya_kamera="whip" memusatkan kecepatan puncak di tengah kurva.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai({**renc, "frame_akhir": 65})
inti.kamera(
    {
        "lensa": 30,
        "orbit": {"pusat": (0.0, 0.0, 1.5), "radius": 8.0, "sudut": [-50, 50], "elevasi": 15, "langkah": 9},
        "gaya_kamera": "whip",
    },
    65,
)
cam_w = inti.kamera_aktif()
pos_w = []
for f in range(65):
    bpy.context.scene.frame_set(f)
    pos_w.append(cam_w.matrix_world.translation.copy())
kec_w = [(pos_w[i] - pos_w[i - 1]).length for i in range(1, 65)]
assert kec_w[31] > kec_w[4] * 5.0 and kec_w[31] > kec_w[59] * 5.0, f"whip curve tidak memuncak di tengah: {kec_w[4]:.4f}, {kec_w[31]:.4f}, {kec_w[59]:.4f}"

# 4d. jalur dengan roll & gaya per titik + motion_blur per kamera (aktif hanya saat uji=False).
bpy.ops.wm.read_factory_settings(use_empty=True)
tmp_mb = tempfile.mkdtemp(prefix="uji-mb-")
inti.mulai({**renc, "frame_akhir": 41, "kamera": {"motion_blur": True}})
inti.kamera(
    {
        "lensa": 30,
        "jalur": [
            {"fraksi": 0.0, "posisi": (0.0, -8.0, 2.0), "lihat": (0.0, 0.0, 1.0), "roll": 0.0, "gaya": "linear"},
            {"fraksi": 0.25, "posisi": (0.0, -8.0, 2.0), "lihat": (0.0, 0.0, 1.0), "roll": 0.0, "gaya": "whip"},
            {"fraksi": 0.75, "posisi": (5.0, -6.0, 2.5), "lihat": (3.0, 0.0, 1.0), "roll": 6.0, "gaya": "linear"},
            {"fraksi": 1.0, "posisi": (5.0, -6.0, 2.5), "lihat": (3.0, 0.0, 1.0), "roll": 6.0},
        ],
        "motion_blur": True,
    },
    41,
)
cam_j = inti.kamera_aktif()
rig_j = cam_j.parent
assert rig_j is not None and rig_j.name == "kamera-rig", "jalur dengan roll harus membuat kamera-rig"
kps_j = {round(kp.co.x): kp.interpolation for fc in inti.fcurves_objek(rig_j) if fc.data_path == "location" for kp in fc.keyframe_points}
assert kps_j.get(0) == "LINEAR" and kps_j.get(10) == "QUINT" and kps_j.get(30) == "LINEAR", f"gaya per titik jalur salah: {kps_j}"
bpy.context.scene.frame_set(35)
assert abs(cam_j.rotation_euler.z - math.radians(6.0)) < 1e-3, f"roll jalur salah di frame 35: {math.degrees(cam_j.rotation_euler.z)}"
inti.atur_render(tmp_mb, uji=True)
assert bpy.context.scene.render.use_motion_blur is False, "motion_blur seharusnya tetap mati saat uji=True"
inti.atur_render(tmp_mb, uji=False)
assert bpy.context.scene.render.use_motion_blur is True, "motion_blur: true gagal aktif saat uji=False"
shutil.rmtree(tmp_mb, ignore_errors=True)

# 4e. jalur sparse (lihat/lensa/roll hanya di titik tengah) tetap bertahan dari awal & terbawa ke titik akhir tanpa loncat di frame 0.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai({**renc, "frame_akhir": 41})
inti.kamera(
    {
        "lihat": (0.0, 0.0, 1.0),
        "lensa": 30,
        "napas": False,
        "jalur": [
            {"fraksi": 0.0, "posisi": (0.0, -8.0, 2.0), "gaya": "linear"},
            {"fraksi": 0.25, "posisi": (0.0, -8.0, 2.0), "gaya": "whip"},
            {"fraksi": 0.75, "posisi": (5.0, -6.0, 2.5), "lihat": (4.0, 0.0, 1.0), "lensa": 48, "roll": 6.0, "gaya": "linear"},
            {"fraksi": 1.0, "posisi": (5.0, -6.0, 2.5)},
        ],
    },
    41,
)
cam_sp = inti.kamera_aktif()
tgt_sp = inti.target_kamera()
for f in range(0, 11):
    bpy.context.scene.frame_set(f)
    assert (tgt_sp.location - __import__("mathutils").Vector((0.0, 0.0, 1.0))).length < 1e-4, f"jalur sparse lihat loncat di frame {f}: {tgt_sp.location}"
    assert abs(cam_sp.data.lens - 30.0) < 1e-3, f"jalur sparse lensa loncat di frame {f}: {cam_sp.data.lens}"
    assert abs(cam_sp.rotation_euler.z) < 1e-4, f"jalur sparse roll loncat di frame {f}: {math.degrees(cam_sp.rotation_euler.z)}"
for f in range(30, 41):
    bpy.context.scene.frame_set(f)
    assert (tgt_sp.location - __import__("mathutils").Vector((4.0, 0.0, 1.0))).length < 1e-4, f"jalur sparse lihat akhir gagal bertahan di frame {f}"
    assert abs(cam_sp.data.lens - 48.0) < 1e-3, f"jalur sparse lensa akhir gagal bertahan di frame {f}"
    assert abs(cam_sp.rotation_euler.z - math.radians(6.0)) < 1e-4, f"jalur sparse roll akhir gagal bertahan di frame {f}"

# 4f. jalur tanpa lensa per titik tetap menganimasikan root lensa [24, 42].
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai({**renc, "frame_akhir": 41})
inti.kamera(
    {
        "lihat": (0.0, 0.0, 1.0),
        "lensa": [24, 42],
        "gaya_kamera": "linear",
        "jalur": [
            {"fraksi": 0.0, "posisi": (0.0, -8.0, 2.0)},
            {"fraksi": 1.0, "posisi": (3.0, -7.0, 2.0)},
        ],
    },
    41,
)
cam_rl = inti.kamera_aktif()
bpy.context.scene.frame_set(0)
assert abs(cam_rl.data.lens - 24.0) < 1e-3, f"Root lensa awal jalur salah: {cam_rl.data.lens}"
bpy.context.scene.frame_set(20)
assert abs(cam_rl.data.lens - 33.0) < 0.2, f"Root lensa tengah jalur membeku: {cam_rl.data.lens}"
bpy.context.scene.frame_set(40)
assert abs(cam_rl.data.lens - 42.0) < 1e-3, f"Root lensa akhir jalur salah: {cam_rl.data.lens}"

print(json.dumps({"ok": True, "bukit": len(alam["bukit"]), "pulau": len(laut["pulau"])}))
`;

test('kamera orbit/roll/clamp & dunia 360° di Blender headless lolos', (t) => {
  const blender = cariBlender();
  if (!blender) return t.skip('Blender tidak tersedia di lingkungan ini');

  const skrip = path.join(os.tmpdir(), `uji-kamera-360-${process.pid}.py`);
  fs.writeFileSync(skrip, PYTHON_UJI_KAMERA_360, 'utf8');
  try {
    const r = spawnSync(blender, ['-b', '--factory-startup', '--python-exit-code', '1', '-P', skrip], {
      encoding: 'utf8',
      maxBuffer: 32 * 1024 * 1024,
    });
    assert.equal(r.status, 0, `Blender gagal:\n${r.stdout}\n${r.stderr}`);
    const baris = `${r.stdout}`.trim().split(/\r?\n/).reverse().find((b) => b.startsWith('{'));
    assert.ok(baris, `JSON tidak ditemukan:\n${r.stdout}`);
    assert.equal(JSON.parse(baris).ok, true);
  } finally {
    fs.rmSync(skrip, {force: true});
  }
});
