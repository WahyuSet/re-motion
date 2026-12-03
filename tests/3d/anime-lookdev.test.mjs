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

mat_solid = bahan_stylized("#F59E0B", unik=True)
mat_sorot = bahan_stylized("#38BDF8", unik=True)
mat_air = bahan_air("#1E88C8", alfa=0.72)

b_solid = inti.kotak("rumah-uji", (0, 0, 1), (1, 1, 1), "#F59E0B", bahan_obj=mat_solid)
b_sorot = inti.silinder("tiang-sorot", (1.5, 0, 1), 0.3, 1.5, "#38BDF8", sisi=12, bahan_obj=mat_sorot)
b_air = inti.bidang("laut-uji", (0, 0, 0), (10, 10), "#1E88C8", bahan_obj=mat_air)
awan = awan_gerak("awan-uji", [(0, 8, 4)], 30)
buih = buih_air("buih-uji", (0, 0, 0), radius=0.6)
pulau = pulau_cakrawala("pulau-uji", [(5, 14, 4, 1.5)])

sorot_bahan(mat_sorot, "#4ADE80", 5, 15, emisi=2.2)
inti.ubah(b_solid, "location", (0, 0, 1.5), 2, 18, gaya="membal")
inti.atur_render(tmp, uji=False)

assert bpy.data.objects.get("AnimeLineArt") is not None, "AnimeLineArt tidak terpasang"
assert any(n.type == "LIGHT_PATH" for n in bpy.context.scene.world.node_tree.nodes), "World Light Path hilang"
assert any(n.type == "SHADERTORGB" for n in mat_solid.node_tree.nodes), "Material solid tidak dikonversi ke Soft-Anime"
assert not any(n.type == "SHADERTORGB" for n in mat_sorot.node_tree.nodes), "Material sorot_bahan ikut tertimpa"
noise_air = next(n for n in mat_air.node_tree.nodes if n.type == "TEX_NOISE")
assert noise_air.noise_dimensions == "4D" and len(inti.fcurves_objek(mat_air.node_tree)) > 0, "Air 4D tidak beranimasi"
assert bpy.context.scene.render.use_motion_blur is True, "Motion Blur tidak aktif"
assert b_air.lineart.usage == "EXCLUDE" and buih.lineart.usage == "EXCLUDE" and pulau[0].lineart.usage == "EXCLUDE", "Objek tanpa_garis tidak dikecualikan"
assert any(m.type == "NOISE" for fc in inti.fcurves_objek(inti.target_kamera()) for m in fc.modifiers), "Camera breathing NOISE hilang"
kps = [kp for fc in inti.fcurves_objek(b_solid) if fc.data_path == "location" for kp in fc.keyframe_points if abs(kp.co.x - 2) < 0.5]
assert kps and kps[0].interpolation == "BACK", f"Easing membal gagal: {[k.interpolation for k in kps]}"
assert any(p.use_smooth for p in b_sorot.data.polygons) and any(not p.use_smooth for p in b_sorot.data.polygons), "Smooth cylinder cap/side salah"

# 2. Interior mode lookdev='anime': ambient otomatis terangkat ke 0.45.
bpy.ops.wm.read_factory_settings(use_empty=True)
inti.mulai(renc)
inti.lampu(True, "studio")
inti.dunia(renc["langit"], 0.6)
inti.kamera({"dari": (0, -4, 1.5), "ke": (0, -4, 1.5), "lihat": (0, 0, 1), "lensa": 35}, 10)
inti.kotak("dinding-int", (0, 0, 1), (2, 2, 2), "#EAEFF5")
inti.atur_render(tmp, uji=True)
bg_nodes = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND"]
amb_vals = sorted(n.inputs["Strength"].default_value for n in bg_nodes)
assert abs(amb_vals[0] - 0.45) < 0.02, f"Ambient interior seharusnya ~0.45, dapat {amb_vals}"
assert bpy.context.scene.render.use_motion_blur is False, "Motion Blur seharusnya mati saat mode uji"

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
