// Pengujian mode lookdev Soft-Anime, Motion v2 (easing/breathing/motion blur), air 4D, dan isolasi sesi batch.
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import {bukaSesiBlender, cariBlender} from '../../scripts/3d/lib/blender.mjs';

const PYTHON_UJI_ANIME = `
import json, os, sys, tempfile
import bpy

sys.path[:0] = [os.path.abspath("scripts/blender"), os.path.abspath("scripts/blender/aset")]
import inti
from aset.efek import sorot_bahan
from aset.lookdev import aktifkan_panggung_stylized, bahan_air, bahan_kain, bahan_keramik_kilap, bahan_stylized
from aset.properti import awan_gerak, buih_air, pulau_cakrawala

tmp = tempfile.mkdtemp(prefix="uji-anime-")

# 1. Outdoor mode lookdev='anime' (emas): Diorama Soft-PBR (Principled BSDF + AgX Punchy + Glossy Sky + GPU Compositor), sorot_bahan utuh, air 4D, easing, breathing, Motion Blur, & harmonisasi GLB.
bpy.ops.wm.read_factory_settings(use_empty=True)
renc = {"lebar": 160, "tinggi": 240, "fps": 30, "frame_akhir": 30, "lookdev": "anime", "suasana": "emas", "transparan": False, "langit": ["#FDE2B8", "#6EA8DC"]}
inti.mulai(renc)
inti.lampu(False, "emas")
inti.dunia(renc["langit"], 1.0)
inti.kamera({"dari": (0, -6, 2), "ke": (0, -5, 2), "lihat": (0, 0, 1), "lensa": 35}, 30)
lampu_emas = aktifkan_panggung_stylized("emas")

from aset.impor import impor_glb, impor_maskot

mat_solid = bahan_stylized("#F59E0B")
mat_logam = inti.bahan_logam("#94A3B8", kasar=0.35, logam=0.8)
mat_sorot = bahan_stylized("#38BDF8", unik=True)
mat_air = bahan_air("#1E88C8", alfa=0.72)
mat_hair = bahan_stylized("#7C2D12", unik=True)
mat_hair.name = "HairMat"
mat_kaca = inti.bahan_tembus("#BFE3F5", alfa=0.35, unik=True)

b_solid = inti.kotak("rumah-uji", (0, 0, 1), (1, 1, 1), "#F59E0B", bahan_obj=mat_solid)
b_logam = inti.kotak("baja-uji", (-1.5, 0, 1), (0.6, 0.6, 0.6), "#94A3B8", bahan_obj=mat_logam)
b_sorot = inti.silinder("tiang-sorot", (1.5, 0, 1), 0.3, 1.5, "#38BDF8", sisi=12, bahan_obj=mat_sorot)
b_air = inti.bidang("laut-uji", (0, 0, 0), (10, 10), "#1E88C8", bahan_obj=mat_air)
b_chair = inti.kotak("chair-kayu", (-2, 0, 1), (0.6, 0.6, 0.8), "#7C2D12", bahan_obj=mat_hair)
b_campur = inti.kotak("mobil-kaca", (2.5, 0, 1), (1.2, 0.8, 0.7), "#F59E0B", bahan_obj=mat_solid)
b_campur.data.materials.append(mat_kaca)
awan = awan_gerak("awan-uji", [(0, 8, 4)], 30)
buih = buih_air("buih-uji", (0, 0, 0), radius=0.6)
pulau = pulau_cakrawala("pulau-uji", [(5, 14, 4, 1.5)])

# Cek harmonisasi GLB otomatis (Nature Kit, Batu, Kendaraan, & pengecualian Maskot)
o_pohon = impor_glb("pohon-harmoni", "pohon-rindang.glb", posisi=(-4, 4, 0))
o_batu = impor_glb("batu-harmoni", "batu-besar.glb", posisi=(4, 4, 0))
o_mobil = impor_glb("mobil-harmoni", "mobil.glb", posisi=(0, 4, 0))
o_maskot = impor_maskot("maskot-harmoni", posisi=(0, -1, 0))

sorot_bahan(mat_sorot, "#4ADE80", 5, 15, emisi=2.2)
inti.ubah(b_solid, "location", (0, 0, 1.5), 2, 18, gaya="membal")
inti.atur_render(tmp, uji=False)

assert bpy.data.objects.get("AnimeLineArt") is None, "AnimeLineArt seharusnya nonaktif secara bawaan (opt-in LINEART_3D=1)"
assert bpy.context.scene.view_settings.view_transform == "AgX", f"View transform seharusnya AgX, dapat {bpy.context.scene.view_settings.view_transform}"
assert bpy.context.scene.view_settings.look.startswith("AgX - "), f"Look AgX tidak aktif: {bpy.context.scene.view_settings.look}"
assert lampu_emas["fill"].data.use_shadow is False and lampu_emas["rim"].data.use_shadow is False, "Fill/Rim seharusnya tanpa shadow"
assert any(n.type == "LIGHT_PATH" for n in bpy.context.scene.world.node_tree.nodes), "World Light Path hilang"
assert any(l.from_node.type == "LIGHT_PATH" and l.from_socket.name == "Is Glossy Ray" for l in bpy.context.scene.world.node_tree.links), "World Glossy Sky reflection hilang"
assert mat_solid.get("diorama_pbr") is True and not any(n.type == "SHADERTORGB" for n in mat_solid.node_tree.nodes), "Material solid harus memakai Soft-PBR Principled BSDF"
assert any(n.type == "BSDF_PRINCIPLED" for n in mat_logam.node_tree.nodes) and mat_logam.get("diorama_pbr") is True, "Material logam kehilangan Principled BSDF"
assert sum(1 for n in mat_solid.node_tree.nodes if n.type == "AMBIENT_OCCLUSION") == 1, "AO terpasang ganda pada bahan_stylized"
assert not mat_sorot.get("diorama_pbr"), "Material sorot_bahan ikut tertimpa"
assert mat_hair.get("diorama_pbr") is True, "HairMat salah terdeteksi sebagai air"
assert b_chair.lineart.usage != "EXCLUDE", "chair-kayu salah dikecualikan dari Line Art"
assert b_campur.lineart.usage != "EXCLUDE", "Mesh campuran solid+kaca tidak boleh kehilangan Line Art"
assert not mat_kaca.get("diorama_pbr"), "Material kaca ikut dikonversi ke Soft-PBR solid"

# Verifikasi harmonisasi material GLB
mat_daun = next(m for o in o_pohon.children_recursive if o.type == "MESH" for m in o.data.materials if m and "leafsgreen" in m.name.lower())
mix_ao_daun = next(n for n in mat_daun.node_tree.nodes if n.type == "MIX" and n.blend_type == "MULTIPLY")
daun_rgb = next(i for i in mix_ao_daun.inputs if i.type == "RGBA").default_value
assert daun_rgb[2] < daun_rgb[1] * 0.5, f"leafsGreen masih cyan-mint: {tuple(daun_rgb)}"

mat_batu = next(m for o in o_batu.children_recursive if o.type == "MESH" for m in o.data.materials if m and m.name.split(".")[0].lower() == "dirt")
mix_ao_batu = next(n for n in mat_batu.node_tree.nodes if n.type == "MIX" and n.blend_type == "MULTIPLY")
batu_rgb = next(i for i in mix_ao_batu.inputs if i.type == "RGBA").default_value
assert abs(batu_rgb[0] - batu_rgb[2]) < 0.12, f"batu-besar masih berwarna salmon: {tuple(batu_rgb)}"

mat_mobil = next(m for o in o_mobil.children_recursive if o.type == "MESH" for m in o.data.materials if m)
assert any(n.type == "HUE_SAT" for n in mat_mobil.node_tree.nodes), "colormap mobil tidak dikalibrasi Hue/Sat"
bsdf_mobil = mat_mobil.node_tree.nodes.get("Principled BSDF")
assert bsdf_mobil.inputs["Roughness"].default_value <= 0.40, f"Roughness mobil terlalu matte: {bsdf_mobil.inputs['Roughness'].default_value}"

mat_maskot = next(m for o in o_maskot["induk"].children_recursive if o.type == "MESH" for m in o.data.materials if m and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes))
assert not any(n.type == "HUE_SAT" for n in mat_maskot.node_tree.nodes), "Skin maskot tidak boleh didesaturasi"
assert mat_maskot.node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value == 0.0, "Skin maskot harus non-logam (metallic=0.0)"

# Verifikasi GPU Compositor aktif pada full render non-transparan
comp = getattr(bpy.context.scene, "compositing_node_group", None)
assert comp is not None and any(n.type == "GLARE" for n in comp.nodes) and any(n.type == "COLORBALANCE" for n in comp.nodes), "GPU Compositor Diorama tidak terpasang"

mat_awan = bpy.data.materials.get("anime_awan")
mr_awan = next((n for n in mat_awan.node_tree.nodes if n.type == "MAP_RANGE"), None)
assert mr_awan is not None and abs(mr_awan.inputs["From Min"].default_value - (-0.35)) < 1e-4, "MapRange awan -0.35 hilang"
noise_air = next(n for n in mat_air.node_tree.nodes if n.type == "TEX_NOISE")
vor_air = next((n for n in mat_air.node_tree.nodes if n.type == "TEX_VORONOI"), None)
geom_air = next((n for n in mat_air.node_tree.nodes if n.type == "NEW_GEOMETRY"), None)
assert noise_air.noise_dimensions == "4D" and len(inti.fcurves_objek(mat_air.node_tree)) > 0, "Air 4D tidak beranimasi"
assert vor_air is not None and vor_air.voronoi_dimensions == "4D" and geom_air is not None, "Shader air stylized Voronoi 4D + posisi dunia hilang"
mat_buih = bpy.data.materials.get("anime_buih")
assert mat_buih is not None and getattr(mat_buih, "surface_render_method", "") == "BLENDED", "Material anime_buih harus BLENDED"
noise_buih = next((n for n in mat_buih.node_tree.nodes if n.type == "TEX_NOISE"), None)
assert noise_buih is not None and noise_buih.noise_dimensions == "4D" and len(inti.fcurves_objek(mat_buih.node_tree)) > 0, "buih_air tidak memakai 4D Noise beranimasi"
assert buih.data.uv_layers and len(buih.data.uv_layers) > 0, "buih_air tidak memiliki UVMap"
assert bpy.context.scene.render.use_motion_blur is False, "Motion Blur seharusnya opt-in (mati secara bawaan)"
assert bpy.context.scene.eevee.use_raytracing is False, "Raytracing EEVEE seharusnya mati pada mode anime"
assert bpy.context.scene.eevee.taa_render_samples == 8, f"Sampel bawaan anime seharusnya 8, dapat {bpy.context.scene.eevee.taa_render_samples}"
assert bpy.context.scene.eevee.shadow_ray_count == 1, f"Shadow ray count anime seharusnya 1, dapat {bpy.context.scene.eevee.shadow_ray_count}"
ao_node_solid = next(n for n in mat_solid.node_tree.nodes if n.type == "AMBIENT_OCCLUSION")
assert ao_node_solid.samples == 4, f"AO sampel diorama penuh seharusnya 4, dapat {ao_node_solid.samples}"
assert b_air.lineart.usage == "EXCLUDE" and buih.lineart.usage == "EXCLUDE" and pulau[0].lineart.usage == "EXCLUDE", "Objek tanpa_garis tidak dikecualikan"
assert any(m.type == "NOISE" for fc in inti.fcurves_objek(inti.target_kamera()) for m in fc.modifiers), "Camera breathing NOISE hilang"
kps = [kp for fc in inti.fcurves_objek(b_solid) if fc.data_path == "location" for kp in fc.keyframe_points if abs(kp.co.x - 2) < 0.5]
assert kps and kps[0].interpolation == "BACK", f"Easing membal gagal: {[k.interpolation for k in kps]}"
assert any(p.use_smooth for p in b_sorot.data.polygons) and any(not p.use_smooth for p in b_sorot.data.polygons), "Smooth cylinder cap/side salah"

# 2. Interior + reset lookdev._cache tanpa aktifkan_panggung_stylized().
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
inti.lampu(True, "studio")
inti.dunia(renc["langit"], 0.6)
inti.kamera({"dari": (0, -4, 1.5), "ke": (0, -4, 1.5), "lihat": (0, 0, 1), "lensa": 35}, 10)
mat_ulang = bahan_stylized("#F59E0B")
mat_air_ulang = bahan_air("#1E88C8", alfa=0.72)
assert mat_ulang.name and mat_air_ulang.name, "Cache lookdev basi setelah read_factory_settings"
inti.kotak("dinding-int", (0, 0, 1), (2, 2, 2), "#EAEFF5", bahan_obj=mat_ulang)
inti.atur_render(tmp, uji=True)
bg_nodes = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND"]
amb_vals = sorted(n.inputs["Strength"].default_value for n in bg_nodes)
assert abs(amb_vals[0] - 0.56) < 0.02, f"Ambient interior seharusnya ~0.56, dapat {amb_vals}"
assert getattr(bpy.context.scene, "compositing_node_group", None) is None, "Compositor seharusnya mati saat mode uji"
assert bpy.context.scene.render.use_motion_blur is False, "Motion Blur seharusnya mati saat mode uji"

# 3. ubah_suasana() pada mode anime menjaga World Light Path split dan skala lampu PALET_ANIME.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
inti.lampu(False, "siang")
inti.dunia(renc["langit"], 1.0)
inti.kamera({"dari": (0, -5, 2), "ke": (0, -5, 2), "lihat": (0, 0, 1), "lensa": 35}, 25)
lampu_ld = aktifkan_panggung_stylized("siang")
inti.kotak("obj-transisi", (0, 0, 1), (1, 1, 1), "#F59E0B")
inti.ubah_suasana("malam", 5, 20)
inti.atur_render(tmp, uji=True)
assert any(n.type == "LIGHT_PATH" for n in bpy.context.scene.world.node_tree.nodes), "World Light Path hilang saat ubah_suasana"
bpy.context.scene.frame_set(5)
assert abs(inti.matahari().data.energy - 6.2) < 0.05, f"Sun awal siang salah: {inti.matahari().data.energy}"
assert lampu_ld["fill"].data.energy <= 55.0, f"Fill awal diorama over-fill: {lampu_ld['fill'].data.energy}"
bpy.context.scene.frame_set(20)
assert abs(inti.matahari().data.energy - 1.80) < 0.05, f"Sun akhir malam salah: {inti.matahari().data.energy}"
bg_malam = sorted(n.inputs["Strength"].default_value for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
assert abs(bg_malam[0] - 0.30) < 0.02, f"Ambient malam seharusnya ~0.30, dapat {bg_malam}"

# 4. Opt-in env vars (MOTION_BLUR_3D=1, LINEART_INTERSECTION_3D=1, SAMPLES_3D=12) + prop transparan bebas Compositor.
os.environ["MOTION_BLUR_3D"] = "1"
os.environ["LINEART_INTERSECTION_3D"] = "1"
os.environ["SAMPLES_3D"] = "12"
try:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    inti.mulai({**renc, "transparan": True})
    inti.lampu(False, "siang")
    inti.dunia(renc["langit"], 1.0)
    inti.kamera({"dari": (0, -5, 2), "ke": (0, -4, 2), "lihat": (0, 0, 1), "lensa": 35}, 20)
    inti.kotak("obj-optin", (0, 0, 1), (1, 1, 1), "#F59E0B")
    inti.atur_render(tmp, uji=False)
    assert bpy.context.scene.render.use_motion_blur is True, "Opt-in MOTION_BLUR_3D=1 gagal aktif"
    assert bpy.data.objects["AnimeLineArt"].modifiers[0].use_intersection is True, "Opt-in LINEART_INTERSECTION_3D=1 gagal aktif"
    assert getattr(bpy.context.scene, "compositing_node_group", None) is None, "Compositor seharusnya mati saat transparan=True"
    assert bpy.context.scene.eevee.taa_render_samples == 12, f"Override SAMPLES_3D=12 gagal: {bpy.context.scene.eevee.taa_render_samples}"
finally:
    for k in ("MOTION_BLUR_3D", "LINEART_INTERSECTION_3D", "SAMPLES_3D"):
        os.environ.pop(k, None)

# 5. Regresi: Specular kustom & tex_* bebas noise tambahan + compositor dibersihkan saat beralih ke uji=True.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
inti.lampu(False, "siang")
inti.dunia(renc["langit"], 1.0)
inti.kamera({"dari": (0, -5, 2), "ke": (0, -5, 2), "lihat": (0, 0, 1), "lensa": 35}, 20)
m_kain = bahan_kain("regresi-kain", "#3B82F6")
m_ker = bahan_keramik_kilap("regresi-ker")
inti.kotak("reg-kain", (0, 0, 1), (1, 1, 1), "#3B82F6", bahan_obj=m_kain)
inti.kotak("reg-ker", (2, 0, 1), (1, 1, 1), "#F5EFE4", bahan_obj=m_ker)
inti.atur_render(tmp, uji=False)
bsdf_kain = m_kain.node_tree.nodes.get("Principled BSDF")
bsdf_ker = m_ker.node_tree.nodes.get("Principled BSDF")
assert abs(bsdf_kain.inputs["Specular IOR Level"].default_value - 0.22) < 1e-3, f"Specular bahan_kain tertimpa: {bsdf_kain.inputs['Specular IOR Level'].default_value}"
assert not any(n.type == "TEX_NOISE" for n in m_kain.node_tree.nodes), "bahan_kain tidak seharusnya ditambah TEX_NOISE"
assert abs(bsdf_ker.inputs["Specular IOR Level"].default_value - 0.58) < 1e-3, f"Specular bahan_keramik tertimpa: {bsdf_ker.inputs['Specular IOR Level'].default_value}"
assert abs(bsdf_ker.inputs["Coat Roughness"].default_value - 0.14) < 1e-3, f"Coat Roughness bahan_keramik tertimpa: {bsdf_ker.inputs['Coat Roughness'].default_value}"
assert not any(n.type == "TEX_NOISE" for n in m_ker.node_tree.nodes), "bahan_keramik tidak seharusnya ditambah TEX_NOISE"
assert getattr(bpy.context.scene, "compositing_node_group", None) is not None, "Compositor seharusnya aktif di render penuh"
inti.atur_render(tmp, uji=True)
assert getattr(bpy.context.scene, "compositing_node_group", None) is None, "Compositor seharusnya dibersihkan saat beralih ke uji=True"

print(json.dumps({"ok": True, "amb_interior": round(amb_vals[0], 3), "clouds": len(awan)}))
`;

test('engine Soft-Anime, Motion v2, air 4D, dan mode interior lolos di Blender headless', (t) => {
  const blender = cariBlender();
  if (!blender) return t.skip('Blender tidak tersedia di lingkungan ini');

  const skrip = path.join(os.tmpdir(), `uji-anime-${process.pid}.py`);
  fs.writeFileSync(skrip, PYTHON_UJI_ANIME, 'utf8');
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

test('sesi batch Blender mengisolasi job anime dan non-anime tanpa kebocoran state', async (t) => {
  const blender = cariBlender();
  if (!blender) return t.skip('Blender tidak tersedia di lingkungan ini');

  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sesi-anime-'));
  const buatRencana = (nama, lookdev) => {
    const file = path.join(dir, `${nama}.json`);
    fs.writeFileSync(
      file,
      JSON.stringify({
        set: 'ruang-primitif',
        file: 'ruang_primitif.py',
        fps: 30,
        lebar: 180,
        tinggi: 320,
        langit: ['#FDE2B8', '#6EA8DC'],
        suasana: 'siang',
        ...(lookdev ? {lookdev} : {}),
        kamera: {dari: [0, -4, 1.5], ke: [0, -4, 1.5], lihat: [0, 0, 0.5], lensa: 35},
        isi: {},
        frame_akhir: 2,
        transparan: false,
        gerak: [],
      }),
    );
    return file;
  };

  const sesi = bukaSesiBlender({blender});
  try {
    const r1 = await sesi.render(buatRencana('job-anime', 'anime'), path.join(dir, 'f1'), true);
    assert.equal(r1.status, 0, r1.ekor);
    const r2 = await sesi.render(buatRencana('job-biasa', null), path.join(dir, 'f2'), true);
    assert.equal(r2.status, 0, r2.ekor);
    assert.ok(fs.existsSync(path.join(dir, 'f1', '00000.png')));
    assert.ok(fs.existsSync(path.join(dir, 'f2', '00000.png')));
  } finally {
    await sesi.tutup();
    fs.rmSync(dir, {recursive: true, force: true});
  }
});
