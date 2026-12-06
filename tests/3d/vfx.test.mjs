// Pengujian kit VFX prosedural EEVEE (Tahap 1 & Tahap 2) di Blender headless pada mode lookdev='anime'.
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import {cariBlender} from '../../scripts/3d/lib/blender.mjs';

const PYTHON_UJI_VFX = `
import json, math, os, sys, tempfile
import bpy
from mathutils import Vector

sys.path[:0] = [os.path.abspath("scripts/blender"), os.path.abspath("scripts/blender/aset")]
import inti
from aset.efek import (
    aliran_3d,
    angin,
    api_menyala,
    asap_berkepul,
    cincin_denyut,
    cipratan_air,
    gelombang_ombak,
    hujan,
    panah_gaya,
    percikan_listrik,
)
from aset.lookdev import aktifkan_panggung_stylized, bahan_air
from aset.properti import buih_air

tmp = tempfile.mkdtemp(prefix="uji-vfx-")
bpy.ops.wm.read_factory_settings(use_empty=True)
renc = {
    "lebar": 180,
    "tinggi": 320,
    "fps": 30,
    "frame_akhir": 45,
    "lookdev": "anime",
    "suasana": "siang",
    "transparan": False,
    "langit": ["#FFF2D4", "#45B8FA"],
}
inti.mulai(renc)
inti.lampu(False, "siang")
inti.dunia(renc["langit"], 1.0)
inti.kamera({"dari": (0, -9.5, 3.2), "ke": (0, -9.5, 3.2), "lihat": (0, 0, 1.2), "lensa": 32}, 45)
aktifkan_panggung_stylized("siang")

# Air & buih 4D
mat_air = bahan_air("#1E88C8", alfa=0.74)
inti.bidang("laut-vfx", (0, 0, 0), (14, 14), "#1E88C8", bahan_obj=mat_air)
buih = buih_air("buih-vfx", (0, 0, 0), radius=0.8, lebar=0.16)

# Tahap 1: aliran_3d (pita, chevron vertikal murni, pulsa dengan selesai)
pita = aliran_3d("alir-pita", [(-3.0, 0.0, 1.5), (-1.5, 0.3, 1.9), (0.0, 0.0, 1.6)], 2, 45, gaya="pita", lebar=0.16)
chev = aliran_3d("alir-chev", [(1.2, 0.0, 0.2), (1.2, 0.0, 1.4), (1.2, 0.0, 2.8)], 0, 45, gaya="chevron", lebar=0.22)
pulsa = aliran_3d("alir-pulsa", [(-2.5, -0.5, 0.4), (0.0, -0.5, 0.8), (2.5, -0.5, 0.4)], 4, 45, gaya="pulsa", selesai=32)

# Tahap 1: panah_gaya (chevron & busur) + asap_berkepul + cipratan_air + panah ramping
pg_ch = panah_gaya("gaya-apung", (-2.2, 0.0, 0.8), gaya="chevron", arah=(0, 0, 1), mulai=2, frame_akhir=45)
pg_bs = panah_gaya("gaya-rotasi", (2.2, 0.0, 1.4), gaya="busur", arah=(0, 1, 0), radius=0.65, sudut=220, mulai=2, frame_akhir=45)
asap = asap_berkepul("asap-uji", (-1.0, 0.5, 0.5), 4, 45, tinggi_naik=2.4, jumlah=4, durasi=24, jarak_spawn=6)
ciprat = cipratan_air("ciprat-uji", (0.2, -0.4, 0.05), 6, jumlah=8, radius_sebar=0.75, tinggi=0.9, durasi=16, z_mendarat=0.02)
ombak = gelombang_ombak("ombak-uji", x_rentang=(-4.0, 4.0), y=-1.0, z_air=0.0, mulai=0, frame_akhir=45, lebar_y=2.8, tinggi=0.58, jumlah=3)
p_lama = inti.panah("panah-ramping", "#38BDF8", skala=0.9)
p_lama.location = (0.0, 0.0, 2.5)

# Tahap 2: api_menyala, hujan, angin, percikan_listrik, cincin_denyut
api = api_menyala("api-uji", (1.8, 0.5, 0.4), 2, 45, skala=0.85, bara=True, lampu=True, selesai=38)
hujan("hujan-uji", (0.0, 0.0, 2.0), 6.0, 4.0, 4.5, 0.05, 0, 45, jumlah=12, miring_x=0.15, percik_bawah=True)
angin("angin-uji", (0.0, 0.0, 2.0), 6.0, 2.0, 0, 45, arah=1, jumlah=6)
percik = percikan_listrik("percik-uji", (0.0, -0.8, 1.4), 10, durasi=8, jumlah=7, radius=0.55, ulang=2, jeda=12)
cincin = cincin_denyut("cincin-uji", (-0.8, -0.6, 0.6), 8, radius_awal=0.12, radius_akhir=0.95, durasi=14, arah=(0, -1, 0), ulang=2, jeda=16)

inti.atur_render(tmp, uji=True)
bpy.context.scene.frame_set(16)
bpy.context.view_layer.update()

# 1. Verifikasi posisi dunia anak lokal tidak bergeser ke origin (0,0,0).
def pusat_dunia(o):
    pts = [o.matrix_world @ Vector(v.co) for v in o.data.vertices]
    return sum(pts, Vector((0, 0, 0))) / max(1, len(pts))

assert len(pita.children) == 3, f"aliran_3d pita harus punya 3 helai, dapat {len(pita.children)}"
assert abs(pusat_dunia(chev.children[0]).x - 1.2) < 0.05, "aliran_3d vertikal salah posisi X"
assert all(not math.isnan(v.co.x) and not math.isnan(v.co.z) for v in chev.children[0].data.vertices), "NaN pada aliran_3d vertikal"
assert abs(pusat_dunia(pg_ch.children[1]).x - (-2.2)) < 0.05, "panah_gaya chevron salah posisi X"
assert abs(pusat_dunia(pg_bs.children[0]).x - 2.2) < 0.2, "panah_gaya busur salah posisi X"
lidah_api = next(c for c in api.children if c.name.endswith("-lidah"))
lampu_api = next((c for c in api.children if c.type == "LIGHT"), None)
assert lampu_api is not None and lampu_api.data.type == "POINT", "Lampu titik api_menyala hilang"
assert abs(pusat_dunia(lidah_api).x - 1.8) < 0.15, "api_menyala lidah salah posisi X"

# 2. Verifikasi seluruh objek VFX aman dari Line Art, bebas bayangan, dan tidak tertimpa ShaderToRGB.
vfx_roots = (buih, pita, chev, pulsa, pg_ch, pg_bs, asap, ciprat, ombak, api, percik, cincin)
for root in vfx_roots:
    for obj in (root, *root.children_recursive):
        if obj.type != "MESH":
            continue
        assert obj.lineart.usage == "EXCLUDE", f"VFX {obj.name} tidak dikecualikan dari Line Art"
        if hasattr(obj, "visible_shadow"):
            assert obj.visible_shadow is False, f"VFX {obj.name} masih menjatuhkan bayangan"
        for mat in obj.data.materials:
            assert mat is not None and mat.name.startswith("anime_"), f"Material VFX {obj.name} tidak berprefiks anime_: {mat}"
            assert getattr(mat, "surface_render_method", "") == "BLENDED", f"Material VFX {mat.name} tidak BLENDED"
            assert not any(n.type == "SHADERTORGB" for n in mat.node_tree.nodes), f"Material VFX {mat.name} tertimpa ShaderToRGB"

# 3. Verifikasi hujan & angin upgrade memakai BLENDED dan tidak menjatuhkan bayangan.
h0 = bpy.data.objects["hujan-uji-0"]
a0 = bpy.data.objects["angin-uji-0"]
for o in (h0, a0):
    assert o.lineart.usage == "EXCLUDE" and o.visible_shadow is False, f"{o.name} gagal aturan VFX"
    assert getattr(o.data.materials[0], "surface_render_method", "") == "BLENDED", f"{o.name} tidak BLENDED"

# 4. Verifikasi render 1 frame penuh EEVEE tanpa error.
bpy.context.scene.render.filepath = os.path.join(tmp, "vfx_f16.png")
bpy.ops.render.render(write_still=True)
assert os.path.exists(os.path.join(tmp, "vfx_f16.png")), "Render frame uji VFX gagal menulis PNG"

print(json.dumps({"ok": True, "pita_helai": len(pita.children), "asap_puff": len(asap.children), "api_anak": len(api.children)}))
`;

test('kit VFX prosedural Tahap 1 & Tahap 2 lolos di Blender headless (Soft-Anime + render)', (t) => {
  const blender = cariBlender();
  if (!blender) return t.skip('Blender tidak tersedia di lingkungan ini');

  const skrip = path.join(os.tmpdir(), `uji-vfx-${process.pid}.py`);
  fs.writeFileSync(skrip, PYTHON_UJI_VFX, 'utf8');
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
