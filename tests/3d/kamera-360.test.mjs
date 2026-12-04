// Pengujian kamera parametrik (orbit, roll, gaya_kamera), dunia 360° di panggung.py, dan validator K1-K3 & C8.
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import {cek3dKonteks} from '../../scripts/3d/cek.mjs';
import {cariBlender} from '../../scripts/3d/lib/blender.mjs';
import {deltaSudut, metrikKamera} from '../../scripts/3d/lib/aturan/kamera.mjs';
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
  assert.ok(!res360.warnings.some((w) => /\bK[13]\b/.test(w)), res360.warnings.join('\n'));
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
