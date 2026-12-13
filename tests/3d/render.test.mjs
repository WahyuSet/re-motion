import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {bukaSesiBlender, cariBlender, jalankanBlender} from '../../scripts/3d/lib/blender.mjs';
import {jalankanRender} from '../../scripts/3d/render.mjs';
import {ktxUji} from './bantu.mjs';

const siapkan = async (t = {}) => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'render-3d-'));
  fs.mkdirSync(path.join(root, 'src/explainer/data'), {recursive: true});
  const ktx = await ktxUji((k) => {
    k.data.klip = [
      {scene: 1, set: 'uji', kamera: 'k', isi: {mode: 'b'}, gerak: []},
      {scene: 3, set: 'uji', kamera: 'l', isi: {}, gerak: [{jenis: 'g1', di: 'maling'}]},
    ];
    k.data.gambar = [{nama: 'gbr', set: 'uji', kamera: 'p'}];
    return k;
  });
  const catatan = {render: [], salin: [], encode: [], potong: [], lembar: [], gambarUji: [], tutup: 0};
  const alat = {
    root,
    konteks: async () => ktx,
    cek: async () => ({errors: []}),
    hash: (r) => `hash-${r.frame_akhir}-${r.transparan}`,
    render: (rencanaFile, folder, uji) => {
      catatan.render.push(path.basename(rencanaFile));
      const r = JSON.parse(fs.readFileSync(rencanaFile, 'utf8'));
      fs.mkdirSync(folder, {recursive: true});
      const langkah = uji ? 15 : 1;
      for (let f = 0; f < r.frame_akhir; f += langkah) fs.writeFileSync(path.join(folder, `${String(f).padStart(5, '0')}.png`), 'x');
      return {status: 0, ekor: ''};
    },
    tutup: () => {
      catatan.tutup++;
    },
    encode: (folder, mp4) => {
      catatan.encode.push(path.basename(mp4));
      fs.writeFileSync(mp4, 'baru');
    },
    potongPng: (src, dst) => {
      catatan.potong.push(path.basename(dst));
      fs.mkdirSync(path.dirname(dst), {recursive: true});
      fs.writeFileSync(dst, 'png');
    },
    lembarUji: (folder, jpg, zona) => catatan.lembar.push([path.basename(jpg), zona]),
    gambarUji: (src, dst) => {
      catatan.gambarUji.push(path.basename(dst));
      fs.mkdirSync(path.dirname(dst), {recursive: true});
      fs.copyFileSync(src, dst);
    },
    salin: (src, dst) => {
      catatan.salin.push(path.basename(dst));
      fs.mkdirSync(path.dirname(dst), {recursive: true});
      fs.copyFileSync(src, dst);
    },
    ...t,
  };
  const lock = () => JSON.parse(fs.readFileSync(path.join(root, 'src/explainer/data/uji.3d.lock.json'), 'utf8'));
  return {root, alat, catatan, lock};
};

test('render penuh menyalin klip dan gambar lalu mencatat lock', async () => {
  const {root, alat, catatan, lock} = await siapkan();
  const hasil = await jalankanRender('uji', {}, alat);
  assert.deepEqual(hasil, {dirender: 3, dilewati: 0});
  assert.deepEqual(catatan.salin, ['scene-01.mp4', 'scene-03.mp4']);
  assert.deepEqual(catatan.potong, ['gbr.png']);
  assert.ok(fs.existsSync(path.join(root, 'public/klip/uji/scene-03.mp4')));
  assert.deepEqual(Object.keys(lock().klip), ['1', '3']);
  assert.ok(lock().gambar.gbr);
});

test('render terhenti: klip pertama tercatat, MP4 lama klip kedua utuh, lalu bisa dilanjutkan', async () => {
  const {root, alat, catatan, lock} = await siapkan();
  const lama = path.join(root, 'public/klip/uji/scene-03.mp4');
  fs.mkdirSync(path.dirname(lama), {recursive: true});
  fs.writeFileSync(lama, 'lama');
  const renderAsli = alat.render;
  alat.render = (file, ...sisa) =>
    file.endsWith('scene-03.json') ? {status: 1, ekor: 'Traceback gagal'} : renderAsli(file, ...sisa);
  await assert.rejects(jalankanRender('uji', {}, alat), (e) => {
    for (const t of ['scene-03', 'Traceback gagal', 'npm run 3d:render -- uji']) assert.ok(e.message.includes(t), t);
    return true;
  });
  assert.equal(fs.readFileSync(lama, 'utf8'), 'lama');
  assert.deepEqual(Object.keys(lock().klip), ['1']);

  alat.render = renderAsli;
  catatan.render.length = 0;
  const hasil = await jalankanRender('uji', {}, alat);
  assert.deepEqual(catatan.render, ['scene-03.json', 'gbr.json']);
  assert.deepEqual(hasil, {dirender: 2, dilewati: 1});
  assert.equal(fs.readFileSync(lama, 'utf8'), 'baru');
});

test('paksa merender ulang semua', async () => {
  const {alat} = await siapkan();
  await jalankanRender('uji', {}, alat);
  assert.deepEqual(await jalankanRender('uji', {paksa: true}, alat), {dirender: 3, dilewati: 0});
});

test('klip dirender ulang kalau filenya hilang walau lock cocok', async () => {
  const {root, alat} = await siapkan();
  await jalankanRender('uji', {}, alat);
  fs.rmSync(path.join(root, 'public/klip/uji/scene-01.mp4'));
  assert.deepEqual(await jalankanRender('uji', {}, alat), {dirender: 1, dilewati: 2});
});

test('uji membuat lembar kontak klip dan pratinjau gambar tanpa menyentuh public/lock', async () => {
  const {root, alat, catatan} = await siapkan();
  await jalankanRender('uji', {uji: true}, alat);
  assert.deepEqual(catatan.salin, []);
  assert.deepEqual(catatan.potong, []);
  assert.deepEqual(catatan.lembar, [['scene-01-uji.jpg', [20, 30, 80, 60]], ['scene-03-uji.jpg', [20, 30, 80, 60]]]);
  assert.deepEqual(catatan.gambarUji, ['gbr-uji.png']);
  assert.ok(fs.existsSync(path.join(root, 'out/3d/uji/gbr-uji.png')));
  assert.equal(catatan.tutup, 1);
  assert.ok(!fs.existsSync(path.join(root, 'src/explainer/data/uji.3d.lock.json')));
});

test('render ditolak kalau rencana masih error', async () => {
  const {alat, catatan} = await siapkan({cek: async (slug, opsi) => {
    assert.deepEqual(opsi, {pasang: false});
    return {errors: ['klip scene 1: C1 salah']};
  }});
  await assert.rejects(jalankanRender('uji', {}, alat), /C1 salah/);
  assert.deepEqual(catatan.render, []);
});

test('jumlah frame yang kurang dianggap gagal', async () => {
  const {alat, catatan} = await siapkan({
    render: (file, folder) => {
      fs.mkdirSync(folder, {recursive: true});
      fs.writeFileSync(path.join(folder, '00000.png'), 'x');
      return {status: 0, ekor: ''};
    },
  });
  await assert.rejects(jalankanRender('uji', {}, alat), /frame/);
  assert.deepEqual(catatan.encode, []);
});

test('cariBlender mengikuti urutan env, PATH, lalu Program Files', () => {
  const ada = () => true;
  assert.equal(cariBlender({env: {BLENDER: 'C:/b.exe'}, ada, where: () => 'C:/lain.exe'}), 'C:/b.exe');
  assert.equal(cariBlender({env: {}, ada, where: () => 'C:/lain.exe'}), 'C:/lain.exe');
  const dariProgram = cariBlender({env: {}, ada, where: () => null, daftarVersi: () => ['Blender 4.2', 'Blender 5.3']});
  assert.ok(dariProgram.includes('Blender 5.3') && dariProgram.endsWith('blender.exe'));
  assert.equal(cariBlender({env: {}, ada: () => false, where: () => null, daftarVersi: () => []}), null);
});

const rencanaRuang = (gerak) => ({
  set: 'ruang-primitif',
  file: 'ruang_primitif.py',
  fps: 30,
  lebar: 1080,
  tinggi: 1920,
  frame_akhir: 31,
  transparan: false,
  langit: '#F3EBDD',
  kamera: {dari: [2.6, -3.2, 2.4], ke: [2.0, -2.4, 2.1], lihat: [-0.6, 1.6, 0.9], lensa: 26},
  isi: {},
  gerak,
});

const blenderNyata = (nama, gerak, cekHasil) =>
  test(nama, {timeout: 180000}, (t) => {
    const blender = cariBlender();
    if (!blender) return t.skip('Blender tidak ditemukan');
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'blender-3d-'));
    const rencanaFile = path.join(dir, 'r.json');
    const folderFrame = path.join(dir, 'frame');
    fs.writeFileSync(rencanaFile, JSON.stringify(rencanaRuang(gerak)));
    cekHasil(jalankanBlender({blender, rencanaFile, folderFrame, uji: true}), folderFrame);
  });

blenderNyata(
  'Blender merender set ruang-primitif dari frame 0',
  [{jenis: 'bola-gelinding', mulai: 0, selesai: 15, terus: false}, {jenis: 'kardus-jatuh', mulai: 10, selesai: 25, terus: false}],
  (hasil, folder) => {
    assert.equal(hasil.status, 0, hasil.ekor);
    assert.ok(fs.existsSync(path.join(folder, '00000.png')));
  },
);

blenderNyata('error Python membuat Blender keluar dengan kode bukan 0', [{jenis: 'tidak-ada', mulai: 0, selesai: 5, terus: false}], (hasil) => {
  assert.notEqual(hasil.status, 0);
  assert.match(hasil.ekor, /tidak-ada/);
});

test('bukaSesiBlender merender 2 pekerjaan berurutan dalam satu proses Blender', {timeout: 180000}, async (t) => {
  const blender = cariBlender();
  if (!blender) return t.skip('Blender tidak ditemukan');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sesi-3d-'));
  const r1 = path.join(dir, 'r1.json');
  const r2 = path.join(dir, 'r2.json');
  fs.writeFileSync(r1, JSON.stringify(rencanaRuang([{jenis: 'bola-gelinding', mulai: 0, selesai: 15, terus: false}])));
  fs.writeFileSync(r2, JSON.stringify(rencanaRuang([{jenis: 'kardus-jatuh', mulai: 0, selesai: 15, terus: false}])));
  const sesi = bukaSesiBlender({blender});
  try {
    const h1 = await sesi.render(r1, path.join(dir, 'f1'), true);
    const h2 = await sesi.render(r2, path.join(dir, 'f2'), true);
    assert.equal(h1.status, 0, h1.ekor);
    assert.equal(h2.status, 0, h2.ekor);
    assert.ok(fs.existsSync(path.join(dir, 'f1', '00000.png')));
    assert.ok(fs.existsSync(path.join(dir, 'f2', '00000.png')));
  } finally {
    await sesi.tutup();
  }
});

test('jalankanRender uji meneruskan peringatan halangan lensa ke hasil.peringatan', async () => {
  const {alat} = await siapkan();
  const renderAsli = alat.render;
  alat.render = (file, folder, uji) => {
    const r = renderAsli(file, folder, uji);
    return file.endsWith('scene-03.json') ? {...r, peringatan: ['halangan dekat lensa: "kabel" pada frame 15']} : r;
  };
  const hasil = await jalankanRender('uji', {uji: true}, alat);
  assert.deepEqual(hasil.peringatan, ['scene-03: halangan dekat lensa: "kabel" pada frame 15']);
});

test('jalankanRender uji meneruskan fokus gerak dan zona_subjek ke JSON uji tanpa mengubah rencana/hash render penuh', async () => {
  const {root, alat} = await siapkan();
  const ktxAsli = await alat.konteks();
  ktxAsli.katalog.set.uji.gerak.g1.fokus = 'bohlam-uji';
  const ditulisUji = {};
  const ditulisPenuh = {};
  const renderAsli = alat.render;
  alat.render = (file, folder, uji) => {
    (uji ? ditulisUji : ditulisPenuh)[path.basename(file)] = JSON.parse(fs.readFileSync(file, 'utf8'));
    return renderAsli(file, folder, uji);
  };
  await jalankanRender('uji', {uji: true}, alat);
  assert.deepEqual(ditulisUji['scene-03.json'].zona_subjek, [20, 30, 80, 60]);
  assert.deepEqual(ditulisUji['scene-03.json'].gerak[0].fokus, ['bohlam-uji']);

  await jalankanRender('uji', {uji: false}, alat);
  assert.equal(ditulisPenuh['scene-03.json'].zona_subjek, undefined);
  assert.equal(ditulisPenuh['scene-03.json'].gerak[0].fokus, undefined);
  assert.ok(fs.existsSync(path.join(root, 'src/explainer/data/uji.3d.lock.json')));
});

test('cek_fokus_gerak mendeteksi objek keluar frame, keluar zona aman, terlalu kecil, tersembunyi, grup Empty, dan hilang; objek panjang yang melintasi zona lolos', {timeout: 180000}, (t) => {
  const blender = cariBlender();
  if (!blender) return t.skip('Blender tidak ditemukan');
  const kode = `
import json, os, sys
import bpy
sys.path[:0] = [os.path.abspath("scripts/blender"), os.path.abspath("scripts/blender/aset")]
import inti, sesi

bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai({"lebar": 180, "tinggi": 320, "fps": 30, "frame_akhir": 40, "transparan": False, "langit": "#FFFFFF"})
bpy.context.scene.render.resolution_x = 180
bpy.context.scene.render.resolution_y = 320
inti.kamera({"dari": (0, -8, 2), "ke": (0, -8, 2), "lihat": (0, 0, 2), "lensa": 30}, 40)

# 1. Objek jelas di tengah zona aman -> 0 peringatan
inti.kotak("hero-tengah", (0, 0, 2.0), (1.2, 1.2, 1.2), "#F59E0B")
# 2. Grup Empty dengan origin jauh di bawah (z=0) tapi anak mesh di tengah zona aman -> tetap lolos
grup = inti.kosong((0, 0, 0))
grup.name = "grup-hero"
anak = inti.kotak("grup-anak", (0, 0, 2.0), (1.0, 1.0, 1.0), "#38BDF8")
inti.ke_induk(anak, grup)
# 3. Objek di luar frame (jauh ke bawah / kanan)
inti.kotak("luar-frame", (0, 0, -6.0), (0.5, 0.5, 0.5), "#EF4444")
# 4. Objek di tepi kanan tertutup tombol Shorts (x > 88%)
inti.kotak("tepi-kanan", (2.4, 0, 2.0), (0.35, 0.35, 0.35), "#22C55E")
# 5. Objek terlalu kecil (< 2.5% layar)
inti.bola("titik-kecil", (0, 8, 2.0), 0.04, "#FACC15")
# 6. Objek tersembunyi
semb = inti.kotak("masih-sembunyi", (0, 0, 2.0), (1.0, 1.0, 1.0), "#94A3B8")
inti.sembunyi(semb)
# 7. Objek panjang (rel 26 m) yang ujungnya jauh di luar frame, tapi bagian tampaknya melintasi zona aman -> lolos
inti.kotak("rel-panjang", (12.0, 0, 1.6), (26.0, 0.2, 0.15), "#64748B")

gerak = [
    {"jenis": "g-ok", "mulai": 5, "selesai": 25, "fokus": ["hero-tengah", "grup-hero"]},
    {"jenis": "g-luar", "mulai": 5, "selesai": 25, "fokus": ["luar-frame"]},
    {"jenis": "g-zona", "mulai": 5, "selesai": 25, "fokus": ["tepi-kanan"]},
    {"jenis": "g-kecil", "mulai": 5, "selesai": 25, "fokus": ["titik-kecil"]},
    {"jenis": "g-semb", "mulai": 5, "selesai": 25, "fokus": ["masih-sembunyi"]},
    {"jenis": "g-hilang", "mulai": 5, "selesai": 25, "fokus": ["tidak-ada-obj"]},
    {"jenis": "g-panjang", "mulai": 5, "selesai": 25, "fokus": ["rel-panjang"]},
]
hasil = sesi.cek_fokus_gerak(gerak, 40, [10, 24, 86, 74])
assert not any("g-ok" in p for p in hasil), f"g-ok seharusnya lolos: {hasil}"
assert any("g-luar" in p and "di luar frame" in p for p in hasil), f"g-luar tidak tertangkap: {hasil}"
assert any("g-zona" in p and "keluar zona aman" in p for p in hasil), f"g-zona tidak tertangkap: {hasil}"
assert any("g-kecil" in p and "terlalu kecil" in p for p in hasil), f"g-kecil tidak tertangkap: {hasil}"
assert any("g-semb" in p and "tersembunyi" in p for p in hasil), f"g-semb tidak tertangkap: {hasil}"
assert any("g-hilang" in p and "tidak ditemukan" in p for p in hasil), f"g-hilang tidak tertangkap: {hasil}"
assert not any("g-panjang" in p for p in hasil), f"objek panjang yang melintasi zona seharusnya lolos: {hasil}"
print(json.dumps({"ok": True, "hasil": hasil}))
`;
  const skrip = path.join(os.tmpdir(), `uji-fokus-${process.pid}.py`);
  fs.writeFileSync(skrip, kode, 'utf8');
  try {
    const r = spawnSync(blender, ['-b', '--factory-startup', '--python-exit-code', '1', '-P', skrip], {
      encoding: 'utf8',
      maxBuffer: 32 * 1024 * 1024,
    });
    assert.equal(r.status, 0, `Blender gagal:\n${r.stdout}\n${r.stderr}`);
    assert.ok(r.stdout.includes('"ok": true'), r.stdout);
  } finally {
    fs.rmSync(skrip, {force: true});
  }
});

test('cek_halangan_kamera, lontar_jatuh, kepul_asap, dan skala_nyata rumput-daun/pot-tanaman bekerja di Blender headless', {timeout: 180000}, (t) => {
  const blender = cariBlender();
  if (!blender) return t.skip('Blender tidak ditemukan');
  const kode = `
import json, math, os, sys
import bpy
sys.path[:0] = [os.path.abspath("scripts/blender"), os.path.abspath("scripts/blender/aset")]
import inti, sesi
from aset.efek import kepul_asap, lontar_jatuh
from aset.impor import impor_glb
from aset.panggung import batas_dunia

# 1. Near-plane occlusion: tangkap benda padat dekat lensa, abaikan dinding X-Ray transparan.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai({"lebar": 180, "tinggi": 320, "fps": 30, "frame_akhir": 30, "transparan": False, "langit": "#FFFFFF"})
inti.kamera({"dari": (0, -6, 2), "ke": (0, -6, 2), "lihat": (0, 0, 2), "lensa": 30}, 30)
inti.kotak("kaca-xray", (0, -5.4, 2), (2.0, 0.05, 2.0), "#CBEFFF", bevel=False, bahan_obj=inti.bahan_tembus("#CBEFFF", alfa=0.2))
assert sesi.cek_halangan_kamera(30, 15) == [], "Kaca X-Ray tidak boleh memicu halangan lensa"

inti.kotak("kabel-halang", (0, -5.3, 2), (2.0, 0.12, 0.12), "#F59E0B")
peringatan = sesi.cek_halangan_kamera(30, 15)
assert any("kabel-halang" in p for p in peringatan), f"Halangan padat tidak terdeteksi: {peringatan}"

# 2. lontar_jatuh mendarat di tujuan & kepul_asap menghilang setelah selesai.
serpih = inti.kotak("serpih", (0, 0, 1.5), (0.2, 0.2, 0.2), "#B47B48")
lontar_jatuh(serpih, (2.0, 0.0, 0.2), 1.2, 5, 25, putar_derajat=(90, 0, 0), sembunyi_akhir=True)
bpy.context.scene.frame_set(14)
assert serpih.location.z > 2.2, f"Puncak lontaran terlalu rendah: {serpih.location.z}"
bpy.context.scene.frame_set(25)
assert abs(serpih.location.z - 0.2) < 0.05, f"Serpih gagal mendarat: {serpih.location.z}"
assert serpih.scale.x < 0.01, f"Serpih tidak menyusut hilang setelah mendarat: {serpih.scale}"

# putar_derajat boleh satu angka (= jungkir sumbu X), tidak crash seperti dulu.
batu = inti.kotak("batu-lontar", (0, 0, 1.0), (0.2, 0.2, 0.2), "#94A3B8")
lontar_jatuh(batu, (1.0, 0.0, 0.2), 0.8, 30, 50, putar_derajat=180)
bpy.context.scene.frame_set(50)
assert abs(math.degrees(batu.rotation_euler.x) - 180) < 1.0 and abs(batu.rotation_euler.y) < 1e-4, f"Putaran angka tunggal salah: {tuple(batu.rotation_euler)}"

asap = inti.bola("asap", (0, 0, 1.0), 0.3, "#94A3B8")
inti.sembunyi(asap)
kepul_asap(asap, 1.5, 4, durasi=16)
bpy.context.scene.frame_set(2)
assert asap.scale.x < 0.01, f"Asap muncul terlalu awal: {asap.scale}"
bpy.context.scene.frame_set(11)
assert asap.scale.x > 1.0, f"Asap tidak mengembang: {asap.scale}"
bpy.context.scene.frame_set(20)
assert asap.scale.x < 0.01, f"Asap membeku di udara, tidak hilang: {asap.scale}"

# 3. Kalibrasi skala_nyata rumput-daun & pot-tanaman.
rd = impor_glb("rd", "rumput-daun.glb", skala_nyata=True)
pt = impor_glb("pt", "pot-tanaman.glb", skala_nyata=True)
b_rd, b_pt = batas_dunia(rd), batas_dunia(pt)
assert abs((b_rd[5] - b_rd[4]) - 0.34) < 0.05, f"rumput-daun tinggi salah: {b_rd}"
assert abs((b_pt[5] - b_pt[4]) - 0.58) < 0.05, f"pot-tanaman tinggi salah: {b_pt}"
print(json.dumps({"ok": True}))
`;
  const skrip = path.join(os.tmpdir(), `uji-halangan-${process.pid}.py`);
  fs.writeFileSync(skrip, kode, 'utf8');
  try {
    const r = spawnSync(blender, ['-b', '--factory-startup', '--python-exit-code', '1', '-P', skrip], {
      encoding: 'utf8',
      maxBuffer: 32 * 1024 * 1024,
    });
    assert.equal(r.status, 0, `Blender gagal:\n${r.stdout}\n${r.stderr}`);
    assert.ok(r.stdout.includes('"ok": true'), r.stdout);
  } finally {
    fs.rmSync(skrip, {force: true});
  }
});

test('uji melewati scene yang tidak berubah, menyimpan peringatannya, dan --paksa merender ulang', async () => {
  const {root, alat, catatan} = await siapkan({lembarUji: (folder, jpg) => fs.writeFileSync(jpg, 'jpg')});
  const renderAsli = alat.render;
  alat.render = (file, folder, uji) => {
    const r = renderAsli(file, folder, uji);
    return file.endsWith('scene-03.json') ? {...r, peringatan: ['fokus gerak "g1" terlalu kecil']} : r;
  };
  const pertama = await jalankanRender('uji', {uji: true}, alat);
  assert.equal(pertama.dirender, 3);
  catatan.render.length = 0;
  const kedua = await jalankanRender('uji', {uji: true}, alat);
  assert.deepEqual(catatan.render, ['gbr.json']);
  assert.equal(kedua.dilewati, 2);
  assert.deepEqual(kedua.peringatan, ['scene-03: fokus gerak "g1" terlalu kecil']);
  assert.ok(fs.existsSync(path.join(root, 'out/3d/uji/uji.lock.json')));
  catatan.render.length = 0;
  await jalankanRender('uji', {uji: true, paksa: true}, alat);
  assert.deepEqual(catatan.render, ['scene-01.json', 'scene-03.json', 'gbr.json']);
});

test('--scene hanya merender scene terpilih dan melewati gambar; scene tak dikenal ditolak', async () => {
  const {alat, catatan, lock} = await siapkan();
  const hasil = await jalankanRender('uji', {scene: [3]}, alat);
  assert.deepEqual(catatan.render, ['scene-03.json']);
  assert.deepEqual(hasil, {dirender: 1, dilewati: 0});
  assert.deepEqual(Object.keys(lock().klip), ['3']);
  await assert.rejects(jalankanRender('uji', {scene: [7]}, alat), /Scene 7 tidak ada/);
});

test('--sekilas menandai rencana uji tanpa mengubah rencana render penuh', async () => {
  const {alat} = await siapkan();
  const ditulis = {};
  const renderAsli = alat.render;
  alat.render = (file, folder, uji) => {
    ditulis[`${uji}-${path.basename(file)}`] = JSON.parse(fs.readFileSync(file, 'utf8'));
    return renderAsli(file, folder, uji);
  };
  await jalankanRender('uji', {uji: true, sekilas: true, scene: [1]}, alat);
  await jalankanRender('uji', {scene: [1]}, alat);
  assert.equal(ditulis['true-scene-01.json'].sekilas, true);
  assert.equal(ditulis['false-scene-01.json'].sekilas, undefined);
});
