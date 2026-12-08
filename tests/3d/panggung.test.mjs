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
from aset.lookdev import (
    aktifkan_panggung_stylized,
    bahan_beton,
    bahan_dinding_plaster,
    bahan_kain,
    bahan_kayu_papan,
    bahan_keramik_kilap,
    bahan_logam_brushed,
    bahan_rumput,
    bahan_stylized,
)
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

# H2: duduk_di harus akurat pada objek dengan parent berskala & berotasi.
induk_skala = inti.kosong((1.0, 0.0, 2.0))
induk_skala.scale = (2.0, 2.0, 2.0)
induk_skala.rotation_euler = (0.0, 0.0, math.radians(35))
anak_kubus = inti.kotak("anak-skala", (1.0, 0.0, 4.5), (0.5, 0.5, 0.5), "#F59E0B")
inti.ke_induk(anak_kubus, induk_skala)
duduk_di(anak_kubus, 1.0)
assert abs(batas_dunia(anak_kubus)[4] - 1.0) < 0.01, f"duduk_di parent berskala salah: {batas_dunia(anak_kubus)[4]}"

# M1: cache instancing GLB statis berbagi mesh data-block tanpa duplikasi.
rmp1 = impor_glb("rmp-cache-1", "rumput.glb", posisi=(12.0, 0.0, 0.0))
rmp2 = impor_glb("rmp-cache-2", "rumput.glb", posisi=(13.5, 0.0, 0.0))
m1 = [o for o in rmp1.children_recursive if o.type == "MESH"]
m2 = [o for o in rmp2.children_recursive if o.type == "MESH"]
assert m1 and m2 and m1[0].data is m2[0].data, "Cache GLB statis tidak berbagi mesh data-block"

# L3: aset legacy kapal/batu ikut terkalibrasi oleh skala_nyata=True.
perahu_nyata = impor_glb("perahu-nyata", "perahu.glb", skala_nyata=True)
assert abs(tinggi(perahu_nyata) - 1.35) < 0.06, f"perahu skala_nyata salah: {tinggi(perahu_nyata)}"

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

# 2. Uji panggung_alam (rawa=True, M2 bebas tergenang, L4 ukuran kecil) + H1 Depth Fog ikut ubah_suasana().
bpy.ops.wm.read_factory_settings(use_empty=True)
renc_trans = {**renc, "frame_akhir": 25}
inti.mulai(renc_trans)
inti.lampu(False, "siang")
inti.dunia(renc_trans["langit"], 1.0)
inti.kamera({"dari": (0, -10, 2.5), "ke": (0, -9, 2.5), "lihat": (0, 2, 1.5), "lensa": 32}, 25)
aktifkan_panggung_stylized("siang")
alam = panggung_alam(rawa=True, frame_akhir=25, seed=2)
mat_uji_out = bahan_stylized("#E59866", unik=True)
inti.kotak("hero-out", (0, 0, 1.0), (1.0, 1.0, 2.0), "#E59866", bahan_obj=mat_uji_out)
inti.ubah_suasana("malam", 5, 20)
inti.atur_render(tmp, uji=True)
assert alam["air"] is not None and len(alam["bukit"]) >= 3 and len(alam["props"]) > 0
assert any(n.type == "BUMP" for n in alam["tanah"].data.materials[0].node_tree.nodes), "Tekstur rumput alam kehilangan bump"
assert alam["tanah"].data.materials[0].get("diorama_pbr") is True, "Material rumput alam tidak ditingkatkan ke Soft-PBR Diorama"
bsdf_tanah = next(n for n in alam["tanah"].data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
assert bsdf_tanah.inputs["Normal"].is_linked, "Normal/Bump tidak tersambung ke Principled BSDF pada mode diorama"
for p in alam["props"]:
    assert p.location.z >= -0.08 + 0.015, f"Prop darat tergenang air rawa: {p.name} z={p.location.z}"
cam_nodes = [n for n in mat_uji_out.node_tree.nodes if n.type == "CAMERA"]
assert cam_nodes, "Depth Fog tidak terpasang di outdoor diorama"
fog_em = next(n for n in mat_uji_out.node_tree.nodes if n.type == "EMISSION")
fog_col_in = fog_em.inputs["Color"]
bpy.context.scene.frame_set(5)
c_siang = tuple(fog_col_in.default_value[:3])
bpy.context.scene.frame_set(20)
c_malam = tuple(fog_col_in.default_value[:3])
assert c_siang[0] > 0.7 and c_malam[0] < 0.05, f"Warna Depth Fog tidak ikut ubah_suasana: siang={c_siang}, malam={c_malam}"

# L4: panggung_alam ukuran kecil (20x20) menjaga sebaran tetap di dalam bidang tanah.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
alam_kecil = panggung_alam(nama="kecil", lebar=20.0, dalam=20.0, zona_larang=((0.0, 0.0, 3.0),), awan=False, seed=3)
for p in alam_kecil["props"]:
    assert abs(p.location.x) <= 10.0 and abs(p.location.y) <= 10.0, f"Prop keluar bidang 20x20: {p.location}"

# 3. Uji panggung_laut (H3: z_air != 0 -> pulau ikut z_air, batu_dasar mengikuti elevasi kontur).
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
inti.lampu(False, "siang")
inti.dunia(renc["langit"], 1.0)
inti.kamera({"dari": (0, -12, 5.0), "ke": (0, -11, 5.0), "lihat": (0, 4, 2.0), "lensa": 30}, 12)
aktifkan_panggung_stylized("siang")
laut = panggung_laut(z_air=2.0, z_dasar=-2.5, cutaway=True, frame_akhir=12, seed=4)
inti.atur_render(tmp, uji=True)
assert len(laut["pulau"]) >= 3 and len(laut["buih"]) >= 3 and len(laut["batu_dasar"]) > 0
assert abs(laut["pulau"][0].location.z - 1.8) < 0.01, f"Pulau tidak mengikuti z_air=2.0: {laut['pulau'][0].location.z}"
assert any(b.location.z > -2.5 + 0.02 for b in laut["batu_dasar"]), "batu_dasar masih datar di z_dasar"

# 4. Uji panggung_ruangan (interior=True -> Depth Fog nonaktif; H4 bebas penetrasi/koplanar; L1 skala lantai baked).
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
inti.lampu(True, "studio")
inti.dunia(renc["langit"], 0.6)
inti.kamera({"dari": (1.5, -5.2, 1.5), "ke": (1.5, -5.2, 1.5), "lihat": (0, 1.0, 1.0), "lensa": 35}, 12)
aktifkan_panggung_stylized("studio")
ruang = panggung_ruangan(lebar=12.0, dalam=5.0, gaya="dapur")
mat_uji_int = bahan_stylized("#38BDF8", unik=True)
kubus_meja = inti.kotak("gelas-uji", (2.2, 2.0, 5.0), (0.2, 0.2, 0.3), "#38BDF8", bahan_obj=mat_uji_int)
duduk_di(kubus_meja, ruang["meja"])
inti.atur_render(tmp, uji=True)
hd = 2.5
assert abs(batas_dunia(kubus_meja)[4] - batas_dunia(ruang["meja"])[5]) < 0.01, "Prop tidak menapak meja ruangan"
assert not any(n.type == "CAMERA" for n in mat_uji_int.node_tree.nodes), "Depth Fog seharusnya nonaktif di interior"
assert batas_dunia(ruang["dinding_kiri"])[3] <= hd + 0.002, f"dinding_kiri menembus dinding belakang: {batas_dunia(ruang['dinding_kiri'])[3]}"
lis_k = bpy.data.objects["ruangan-lis-k"]
assert batas_dunia(lis_k)[3] <= hd - 0.044, f"lis_k bertumpuk dengan lis_b: {batas_dunia(lis_k)[3]}"
pv = bpy.data.objects["ruangan-jendela-palang-v"]
ph = bpy.data.objects["ruangan-jendela-palang-h"]
assert abs(pv.scale.y - ph.scale.y) > 0.002, "palang-v dan palang-h koplanar"
assert tuple(round(v, 3) for v in ruang["lantai"].scale) == (1.0, 1.0, 1.0), f"Scale lantai belum dibakar: {ruang['lantai'].scale}"
mat_db = ruang["dinding_belakang"].data.materials[0]
mat_meja = bpy.data.objects["ruangan-meja-atas"].data.materials[0]
assert mat_db.get("diorama_pbr") is True and any(n.type == "BSDF_PRINCIPLED" for n in mat_db.node_tree.nodes), "Dinding plaster tidak ditingkatkan ke Soft-PBR Diorama"
assert any(n.type == "TEX_BRICK" for n in mat_meja.node_tree.nodes) and any(n.type == "TEX_WAVE" for n in mat_meja.node_tree.nodes), "Tekstur papan/serat kayu meja hilang"

# M1: painterly wash pada _konversi_bahan_soft_anime memakai TexCoord -> Object (anti-swimming saat objek bergerak).
assert any(
    l.from_node.type == "TEX_COORD" and l.from_socket.name == "Object" and l.to_node.type == "TEX_NOISE"
    for l in mat_uji_int.node_tree.links
), "Painterly wash tidak memakai TexCoord.Object"

# M2: nat bahan_kayu_papan dibalik agar celah cekung ke dalam (MULTIPLY_ADD bertanda negatif pada brick.Fac).
inv_node = next(
    (
        l.to_node
        for l in mat_meja.node_tree.links
        if l.from_node.type == "TEX_BRICK" and l.from_socket.name in ("Fac", "Factor") and l.to_node.type == "MATH"
    ),
    None,
)
assert inv_node is not None and inv_node.operation == "MULTIPLY_ADD" and inv_node.inputs[1].default_value < 0, "Bump nat papan kayu masih terbalik"

# M3, L1, L2: panggung_ruangan z_lantai != 0 meneruskan z_dasar plaster, menjaga AO di mode stylized, & mewarnai papan sesuai tema.
bengkel = panggung_ruangan(nama="bengkel-z", gaya="bengkel", z_lantai=3.0)
mat_bk_db = bengkel["dinding_belakang"].data.materials[0]
mr_z = next(n for n in mat_bk_db.node_tree.nodes if n.type == "MAP_RANGE")
assert abs(mr_z.inputs["From Min"].default_value - 3.0) < 0.01, f"z_dasar plaster ter-clamp saat z_lantai=3.0: {mr_z.inputs['From Min'].default_value}"
assert mr_z.inputs["From Max"].default_value > 3.5, "From Max plaster tidak bergeser mengikuti z_lantai"
assert any(n.type == "AMBIENT_OCCLUSION" for n in mat_bk_db.node_tree.nodes), "Dinding plaster tanpa AO untuk mode stylized"
mat_bk_kayu = bpy.data.objects["bengkel-z-meja-atas"].data.materials[0]
assert any(n.type == "AMBIENT_OCCLUSION" for n in mat_bk_kayu.node_tree.nodes), "Kayu papan tanpa AO untuk mode stylized"
brick_bk = next(n for n in mat_bk_kayu.node_tree.nodes if n.type == "TEX_BRICK")
c1, c2 = tuple(brick_bk.inputs["Color1"].default_value[:3]), tuple(brick_bk.inputs["Color2"].default_value[:3])
assert c2[0] < c1[0] and c2[1] < c1[1], f"Color2 papan bengkel tidak mengikuti tema warna_a: {c1} vs {c2}"

mat_r_raw = bahan_rumput("cek")
assert any(n.type == "AMBIENT_OCCLUSION" for n in mat_r_raw.node_tree.nodes), "bahan_rumput tanpa AO untuk mode stylized"
assert mat_r_raw is bahan_rumput("cek"), "Cache bahan_rumput tidak aktif"
assert bahan_kayu_papan("cek") is bahan_kayu_papan("cek"), "Cache bahan_kayu_papan tidak aktif"
assert bahan_dinding_plaster("cek") is bahan_dinding_plaster("cek"), "Cache bahan_dinding_plaster tidak aktif"

# Tahap 3: pustaka 4 tekstur Soft-PBR (beton, logam brushed, kain, keramik kilap) + integrasi panggung_ruangan.
m_beton = bahan_beton("uji-b")
m_logam = bahan_logam_brushed("uji-l")
m_kain = bahan_kain("uji-k")
m_keramik = bahan_keramik_kilap("uji-kr")
assert m_beton is bahan_beton("uji-b") and any(n.type == "BUMP" for n in m_beton.node_tree.nodes) and any(n.type == "AMBIENT_OCCLUSION" for n in m_beton.node_tree.nodes), "bahan_beton rusak"
assert m_logam is bahan_logam_brushed("uji-l") and m_logam.node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value >= 0.8 and any(n.type == "MAPPING" for n in m_logam.node_tree.nodes), "bahan_logam_brushed rusak"
assert m_kain is bahan_kain("uji-k") and sum(1 for n in m_kain.node_tree.nodes if n.type == "TEX_WAVE") == 2, "bahan_kain rusak"
assert m_keramik is bahan_keramik_kilap("uji-kr") and any(n.type == "TEX_BRICK" for n in m_keramik.node_tree.nodes) and any(n.type == "BUMP" for n in m_keramik.node_tree.nodes), "bahan_keramik_kilap rusak"
assert any(n.type == "TEX_BRICK" for n in ruang["lantai"].data.materials[0].node_tree.nodes) and any(n.type == "BUMP" for n in ruang["lantai"].data.materials[0].node_tree.nodes), "Lantai dapur tidak memakai bahan_keramik_kilap"
assert any(n.type == "TEX_NOISE" for n in bengkel["lantai"].data.materials[0].node_tree.nodes) and any(n.type == "BUMP" for n in bengkel["lantai"].data.materials[0].node_tree.nodes), "Lantai bengkel tidak memakai bahan_beton"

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
