// Pengujian 24 aset lingkungan 1:1, skala_nyata/tinggi_target, Anime Depth Fog, dan aset/panggung.py.
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import {cariBlender} from '../../scripts/3d/lib/blender.mjs';

const DAFTAR_24_GLB = [
  'rumput.glb',
  'rumput-daun.glb',
  'semak.glb',
  'semak-besar.glb',
  'bunga.glb',
  'teratai.glb',
  'batu-kecil.glb',
  'batu-besar.glb',
  'batu-tinggi.glb',
  'kayu-gelondong.glb',
  'tebing-batu.glb',
  'pohon-rindang.glb',
  'pohon-pinus.glb',
  'pohon-palem-miring.glb',
  'rumah-modern.glb',
  'rumah-tingkat.glb',
  'pagar-kayu.glb',
  'pot-tanaman.glb',
  'kanopi-toko.glb',
  'pelampung.glb',
  'pelampung-bendera.glb',
  'kontainer.glb',
  'perahu-nelayan.glb',
  'kapal-tunda.glb',
];

test('seluruh 24 aset lingkungan 1:1 tersedia di assets/3d/', () => {
  for (const berkas of DAFTAR_24_GLB) {
    const jalur = path.resolve('assets/3d', berkas);
    assert.ok(fs.existsSync(jalur), `Aset hilang: ${berkas}`);
    assert.ok(fs.statSync(jalur).size > 500, `Aset terlalu kecil/korup: ${berkas}`);
  }
});

const PYTHON_UJI_PANGGUNG = `
import json, math, os, sys, tempfile
import bpy

sys.path[:0] = [os.path.abspath("scripts/blender"), os.path.abspath("scripts/blender/aset")]
import inti
from aset.impor import impor_glb
from aset.lookdev import aktifkan_panggung_stylized, bahan_stylized
from aset.panggung import (
    batas_dunia,
    duduk_di,
    klaster_props,
    panggung_alam,
    panggung_laut,
    panggung_ruangan,
    sebar_props,
)

tmp = tempfile.mkdtemp(prefix="uji-panggung-")

# 1. Uji skala 1:1 aset lingkungan baru + skala_nyata/tinggi_target aset legacy + duduk_di + sebar_props + klaster_props.
bpy.ops.wm.read_factory_settings(use_empty=True)
renc = {"lebar": 160, "tinggi": 240, "fps": 30, "frame_akhir": 12, "lookdev": "anime", "suasana": "siang", "transparan": False, "langit": ["#FFF2D4", "#45B8FA"]}
inti.mulai(renc)

cek_baru = {
    "pohon-rindang.glb": ("z", 5.20),
    "rumah-modern.glb": ("z", 5.40),
    "semak.glb": ("z", 0.78),
    "perahu-nelayan.glb": ("xy", 4.80),
}
for berkas, (sumbu, target) in cek_baru.items():
    o = impor_glb(f"cek-{berkas}", berkas)
    x0, x1, y0, y1, z0, z1 = batas_dunia(o)
    ukur = (z1 - z0) if sumbu == "z" else max(x1 - x0, y1 - y0)
    assert abs(ukur - target) < 0.08, f"{berkas} ukuran {ukur:.3f} != {target}"
    assert abs(z0) < 0.02, f"{berkas} min_z tidak 0: {z0:.3f}"

r_legacy = impor_glb("r-legacy", "rumah.glb")
r_nyata = impor_glb("r-nyata", "rumah.glb", skala_nyata=True)
k_legacy = impor_glb("k-legacy", "kucing.glb")
k_nyata = impor_glb("k-nyata", "kucing.glb", skala_nyata=True)
p_custom = impor_glb("p-custom", "batu-kecil.glb", tinggi_target=2.50)

def tinggi(obj):
    b = batas_dunia(obj)
    return b[5] - b[4]

assert abs(tinggi(r_legacy) - 1.93) < 0.15, f"rumah legacy berubah: {tinggi(r_legacy)}"
assert abs(tinggi(r_nyata) - 4.40) < 0.08, f"rumah skala_nyata salah: {tinggi(r_nyata)}"
assert abs(tinggi(k_legacy) - 0.66) < 0.12, f"kucing legacy berubah: {tinggi(k_legacy)}"
assert abs(tinggi(k_nyata) - 0.35) < 0.05, f"kucing skala_nyata salah: {tinggi(k_nyata)}"
assert abs(tinggi(p_custom) - 2.50) < 0.05, f"tinggi_target gagal: {tinggi(p_custom)}"

meja = inti.kotak("meja-uji", (5.0, 0.0, 0.45), (1.4, 0.8, 0.90), "#C68B59")
pot = impor_glb("pot-uji", "pot-tanaman.glb", posisi=(5.0, 0.0, 4.0), tinggi_target=0.50)
duduk_di(pot, meja)
assert abs(batas_dunia(pot)[4] - batas_dunia(meja)[5]) < 0.01, "duduk_di(obj, target) meleset"
duduk_di(pot, 1.35)
assert abs(batas_dunia(pot)[4] - 1.35) < 0.01, "duduk_di(obj, float) meleset"

sebaran = sebar_props(
    "sebar-uji",
    ("rumput.glb", "batu-kecil.glb"),
    area_x=(-8.0, 8.0),
    area_y=(-8.0, 8.0),
    jumlah=10,
    jarak_min=1.0,
    zona_larang=((0.0, 0.0, 3.0),),
    seed=7,
)
assert len(sebaran) == 10, f"Jumlah sebaran kurang: {len(sebaran)}"
pos_sebar = [(o.location.x, o.location.y) for o in sebaran]
for i, (px, py) in enumerate(pos_sebar):
    assert math.hypot(px, py) >= 3.0 - 1e-6, f"Prop masuk zona larang: {(px, py)}"
    for j in range(i + 1, len(pos_sebar)):
        qx, qy = pos_sebar[j]
        assert math.hypot(px - qx, py - qy) >= 1.0 - 1e-6, f"Prop terlalu dekat: {(px, py)} vs {(qx, qy)}"

kl = klaster_props("kl-uji", (-10.0, 5.0), seed=3)
assert len(kl) >= 3, f"klaster_props minimal 3 objek, dapat {len(kl)}"

# 2. Uji panggung_alam (rawa=True) + Anime Depth Fog aktif di outdoor.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
inti.lampu(False, "siang")
inti.dunia(renc["langit"], 1.0)
inti.kamera({"dari": (0, -10, 2.5), "ke": (0, -9, 2.5), "lihat": (0, 2, 1.5), "lensa": 32}, 12)
aktifkan_panggung_stylized("siang")
alam = panggung_alam(rawa=True, frame_akhir=12, seed=2)
mat_uji_out = bahan_stylized("#E59866", unik=True)
inti.kotak("hero-out", (0, 0, 1.0), (1.0, 1.0, 2.0), "#E59866", bahan_obj=mat_uji_out)
inti.atur_render(tmp, uji=True)
assert alam["air"] is not None and len(alam["bukit"]) >= 3 and len(alam["props"]) > 0
assert any(n.type == "CAMERA" for n in mat_uji_out.node_tree.nodes), "Depth Fog tidak terpasang di outdoor anime"

# 3. Uji panggung_laut (cutaway=True).
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
inti.lampu(False, "siang")
inti.dunia(renc["langit"], 1.0)
inti.kamera({"dari": (0, -12, 3.0), "ke": (0, -11, 3.0), "lihat": (0, 4, 0.0), "lensa": 30}, 12)
aktifkan_panggung_stylized("siang")
laut = panggung_laut(cutaway=True, frame_akhir=12, seed=4)
inti.atur_render(tmp, uji=True)
assert len(laut["pulau"]) >= 3 and len(laut["buih"]) >= 3 and len(laut["batu_dasar"]) > 0

# 4. Uji panggung_ruangan (interior=True -> Depth Fog HARUS nonaktif).
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
inti.lampu(True, "studio")
inti.dunia(renc["langit"], 0.6)
inti.kamera({"dari": (1.5, -5.2, 1.5), "ke": (1.5, -5.2, 1.5), "lihat": (0, 1.0, 1.0), "lensa": 35}, 12)
aktifkan_panggung_stylized("studio")
ruang = panggung_ruangan(gaya="dapur")
mat_uji_int = bahan_stylized("#38BDF8", unik=True)
kubus_meja = inti.kotak("gelas-uji", (2.2, 2.6, 5.0), (0.2, 0.2, 0.3), "#38BDF8", bahan_obj=mat_uji_int)
duduk_di(kubus_meja, ruang["meja"])
inti.atur_render(tmp, uji=True)
assert abs(batas_dunia(kubus_meja)[4] - batas_dunia(ruang["meja"])[5]) < 0.01, "Prop tidak menapak meja ruangan"
assert not any(n.type == "CAMERA" for n in mat_uji_int.node_tree.nodes), "Depth Fog seharusnya nonaktif di interior"

print(json.dumps({"ok": True, "alam_props": len(alam["props"]), "laut_buih": len(laut["buih"])}))
`;

test('skala_nyata, duduk_di, sebar_props, Depth Fog, dan 3 template panggung lolos di Blender headless', (t) => {
  const blender = cariBlender();
  if (!blender) return t.skip('Blender tidak tersedia di lingkungan ini');

  const skrip = path.join(os.tmpdir(), `uji-panggung-${process.pid}.py`);
  fs.writeFileSync(skrip, PYTHON_UJI_PANGGUNG, 'utf8');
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
