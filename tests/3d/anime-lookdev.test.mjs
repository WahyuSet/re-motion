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
from aset.lookdev import aktifkan_panggung_stylized, bahan_air, bahan_stylized
from aset.properti import awan_gerak, buih_air, pulau_cakrawala

tmp = tempfile.mkdtemp(prefix="uji-anime-")

# 1. Outdoor mode lookdev='anime' (emas): Line Art, World LightPath split, ShaderToRGB, sorot_bahan utuh, air 4D, easing, breathing, Motion Blur.
bpy.ops.wm.read_factory_settings(use_empty=True)
renc = {"lebar": 160, "tinggi": 240, "fps": 30, "frame_akhir": 30, "lookdev": "anime", "suasana": "emas", "transparan": False, "langit": ["#FDE2B8", "#6EA8DC"]}
inti.mulai(renc)
inti.lampu(False, "emas")
inti.dunia(renc["langit"], 1.0)
inti.kamera({"dari": (0, -6, 2), "ke": (0, -5, 2), "lihat": (0, 0, 1), "lensa": 35}, 30)
aktifkan_panggung_stylized("emas")

mat_solid = bahan_stylized("#F59E0B")
mat_sorot = bahan_stylized("#38BDF8", unik=True)
mat_air = bahan_air("#1E88C8", alfa=0.72)
mat_hair = bahan_stylized("#7C2D12", unik=True)
mat_hair.name = "HairMat"
mat_kaca = inti.bahan_tembus("#BFE3F5", alfa=0.35, unik=True)

b_solid = inti.kotak("rumah-uji", (0, 0, 1), (1, 1, 1), "#F59E0B", bahan_obj=mat_solid)
b_sorot = inti.silinder("tiang-sorot", (1.5, 0, 1), 0.3, 1.5, "#38BDF8", sisi=12, bahan_obj=mat_sorot)
b_air = inti.bidang("laut-uji", (0, 0, 0), (10, 10), "#1E88C8", bahan_obj=mat_air)
b_chair = inti.kotak("chair-kayu", (-2, 0, 1), (0.6, 0.6, 0.8), "#7C2D12", bahan_obj=mat_hair)
b_campur = inti.kotak("mobil-kaca", (2.5, 0, 1), (1.2, 0.8, 0.7), "#F59E0B", bahan_obj=mat_solid)
b_campur.data.materials.append(mat_kaca)
awan = awan_gerak("awan-uji", [(0, 8, 4)], 30)
buih = buih_air("buih-uji", (0, 0, 0), radius=0.6)
pulau = pulau_cakrawala("pulau-uji", [(5, 14, 4, 1.5)])

sorot_bahan(mat_sorot, "#4ADE80", 5, 15, emisi=2.2)
inti.ubah(b_solid, "location", (0, 0, 1.5), 2, 18, gaya="membal")
inti.atur_render(tmp, uji=False)

assert bpy.data.objects.get("AnimeLineArt") is not None, "AnimeLineArt tidak terpasang"
assert any(n.type == "LIGHT_PATH" for n in bpy.context.scene.world.node_tree.nodes), "World Light Path hilang"
assert any(n.type == "SHADERTORGB" for n in mat_solid.node_tree.nodes), "Material solid tidak dikonversi ke Soft-Anime"
assert sum(1 for n in mat_solid.node_tree.nodes if n.type == "AMBIENT_OCCLUSION") == 1, "AO terpasang ganda pada bahan_stylized"
assert not any(n.type == "SHADERTORGB" for n in mat_sorot.node_tree.nodes), "Material sorot_bahan ikut tertimpa"
assert any(n.type == "SHADERTORGB" for n in mat_hair.node_tree.nodes), "HairMat salah terdeteksi sebagai air"
assert b_chair.lineart.usage != "EXCLUDE", "chair-kayu salah dikecualikan dari Line Art"
assert b_campur.lineart.usage != "EXCLUDE", "Mesh campuran solid+kaca tidak boleh kehilangan Line Art"
assert not any(n.type == "SHADERTORGB" for n in mat_kaca.node_tree.nodes), "Material kaca ikut dikonversi ke Soft-Anime"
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
assert bpy.context.scene.eevee.taa_render_samples == 6, f"Sampel bawaan anime seharusnya 6, dapat {bpy.context.scene.eevee.taa_render_samples}"
assert bpy.context.scene.eevee.shadow_ray_count == 1, f"Shadow ray count anime seharusnya 1, dapat {bpy.context.scene.eevee.shadow_ray_count}"
ao_node_solid = next(n for n in mat_solid.node_tree.nodes if n.type == "AMBIENT_OCCLUSION")
assert ao_node_solid.samples == 3, f"AO sampel anime penuh seharusnya 3, dapat {ao_node_solid.samples}"
la_mod = bpy.data.objects["AnimeLineArt"].modifiers[0]
assert la_mod.use_contour is True and la_mod.use_crease is True and la_mod.use_intersection is False, "Preset Line Art cepat salah"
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
assert abs(amb_vals[0] - 0.45) < 0.02, f"Ambient interior seharusnya ~0.45, dapat {amb_vals}"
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
assert abs(inti.matahari().data.energy - 2.7) < 0.05, f"Sun awal siang salah: {inti.matahari().data.energy}"
assert lampu_ld["fill"].data.energy <= 20.0, f"Fill awal anime over-fill: {lampu_ld['fill'].data.energy}"
bpy.context.scene.frame_set(20)
assert abs(inti.matahari().data.energy - 0.95) < 0.05, f"Sun akhir malam salah: {inti.matahari().data.energy}"
bg_malam = sorted(n.inputs["Strength"].default_value for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
assert abs(bg_malam[0] - 0.32) < 0.02, f"Ambient malam seharusnya ~0.32, dapat {bg_malam}"

# 4. Opt-in env vars (MOTION_BLUR_3D=1, LINEART_INTERSECTION_3D=1, SAMPLES_3D=12) tetap bekerja saat dibutuhkan.
os.environ["MOTION_BLUR_3D"] = "1"
os.environ["LINEART_INTERSECTION_3D"] = "1"
os.environ["SAMPLES_3D"] = "12"
try:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    inti.mulai(renc)
    inti.lampu(False, "siang")
    inti.dunia(renc["langit"], 1.0)
    inti.kamera({"dari": (0, -5, 2), "ke": (0, -4, 2), "lihat": (0, 0, 1), "lensa": 35}, 20)
    inti.kotak("obj-optin", (0, 0, 1), (1, 1, 1), "#F59E0B")
    inti.atur_render(tmp, uji=False)
    assert bpy.context.scene.render.use_motion_blur is True, "Opt-in MOTION_BLUR_3D=1 gagal aktif"
    assert bpy.data.objects["AnimeLineArt"].modifiers[0].use_intersection is True, "Opt-in LINEART_INTERSECTION_3D=1 gagal aktif"
    assert bpy.context.scene.eevee.taa_render_samples == 12, f"Override SAMPLES_3D=12 gagal: {bpy.context.scene.eevee.taa_render_samples}"
finally:
    for k in ("MOTION_BLUR_3D", "LINEART_INTERSECTION_3D", "SAMPLES_3D"):
        os.environ.pop(k, None)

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
