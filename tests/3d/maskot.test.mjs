// Pengujian rig & adaptor maskot 45-tulang serta fallback blocky di Blender headless.
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import {cariBlender} from '../../scripts/3d/lib/blender.mjs';

const PYTHON_UJI = `
import json, math, os, sys
import bpy
from mathutils import Vector

sys.path[:0] = [os.path.abspath("scripts/blender"), os.path.abspath("scripts/blender/aset")]
from aset.impor import impor_glb, impor_maskot
from aset.maskot import (
    _solusi_pose_armature,
    bangun_maskot,
    maskot_angguk,
    maskot_angkat_tangan,
    maskot_dorong,
    maskot_idle,
    maskot_jalan,
    maskot_jatuh,
    maskot_kaget,
    maskot_lihat,
    maskot_lompat,
    maskot_oleng,
    maskot_pegang_benda,
    maskot_sorak,
    maskot_tarik,
    maskot_tunjuk,
)
from inti import kotak

bpy.ops.wm.read_factory_settings(use_empty=True)

# 1. Uji impor_glb statis ("maskot.glb"): Idle aktif (bukan T-pose), tinggi ~1.74m, alas z~0.
statis = impor_glb("maskot-statis", "maskot.glb", posisi=(0, 0, 0), skala=1.0)
arm_s = next(c for c in statis.children if c.type == "ARMATURE")
mesh_s = next(c for c in statis.children_recursive if c.type == "MESH")
bpy.context.scene.frame_set(10)
deps = bpy.context.evaluated_depsgraph_get()
me = mesh_s.evaluated_get(deps)
pts = [me.matrix_world @ v.co for v in me.data.vertices]
dx_s = max(p.x for p in pts) - min(p.x for p in pts)
dz_s = max(p.z for p in pts) - min(p.z for p in pts)
min_z_s = min(p.z for p in pts)
has_tex = any(n.type == "TEX_IMAGE" and n.image for n in mesh_s.data.materials[0].node_tree.nodes)
assert len(arm_s.data.bones) == 45, f"bone={len(arm_s.data.bones)}"
assert has_tex, "Tekstur kulit maskot tidak terpasang"
assert abs(dz_s - 1.74) < 0.08, f"Tinggi Idle {dz_s}"
assert dx_s < 1.0, f"Terjebak T-pose lebar={dx_s}"
assert abs(min_z_s) < 0.06, f"Alas z={min_z_s}"

# 2. Uji multi-instance impor_maskot + seluruh 14 helper + hand CHILD_OF tracking.
m1 = impor_maskot("maskot-1", posisi=(-2.0, 0, 0), skala=1.0, hadap=0)
m2 = impor_maskot("maskot-2", posisi=(2.0, 0, 0), skala=0.9, hadap=90)
for kunci in ("induk", "badan", "kepala", "lengan_kiri", "lengan_kanan", "kaki_kiri", "kaki_kanan", "tangan_kiri", "tangan_kanan", "armature"):
    assert kunci in m1 and m1[kunci] is not None, kunci
assert all(k in m1["aksi"] for k in ("idle", "walk", "run", "jump", "crouch", "death")), list(m1["aksi"].keys())

maskot_jalan(m1, (-2.0, 0, 0), (-1.4, 0, 0), 5, 25)
maskot_dorong(m1, (-1.4, 0, 0), (-1.4, -0.4, 0), 30, 60)
# Panggil maskot_idle SETELAH helper lain: tidak boleh me-mute track aksi sebelumnya.
maskot_idle(m1, 1, 220)
assert not any(t.mute for t in m1["armature"].animation_data.nla_tracks if t.name.startswith("Dorong")), "maskot_idle me-mute Dorong"
bpy.context.scene.frame_set(45)
bpy.context.view_layer.update()
push_rh = (m1["tangan_kanan"].matrix_world.translation - m1["induk"].matrix_world.translation)
assert push_rh.y < -0.45, f"Jangkauan tangan dorong kurang maju: {tuple(push_rh)}"

maskot_tarik(m1, (-1.4, -0.4, 0), (-1.4, 0, 0), 65, 90)
maskot_tunjuk(m1, 95, 130, sisi="kanan", sudut_x=-76, sudut_z=34)
bpy.context.scene.frame_set(112)
bpy.context.view_layer.update()
tunjuk_rh = m1["tangan_kanan"].matrix_world.translation - m1["induk"].matrix_world.translation
assert tunjuk_rh.y < -0.35 and tunjuk_rh.x > 0.0, f"Arah tunjuk salah: {tuple(tunjuk_rh)}"

maskot_lihat(m1, 25, 12, 95, 120, balik_di=132)
maskot_angguk(m1, 135, 155, jumlah=2)
maskot_angkat_tangan(m1, 160, 180, sisi="kiri", sudut=-125)
maskot_oleng(m1, 182, 200, 210)

benda = kotak("baterai-uji", (m2["tangan_kanan"].matrix_world.translation.x, m2["tangan_kanan"].matrix_world.translation.y, 1.0), (0.2, 0.2, 0.2), "#38BDF8")
maskot_pegang_benda(m2, benda, 15, sisi="kanan", sudut_lengan=-80, lepas_di=45, posisi_lepas=(2.8, 0, 0.2))
bpy.context.scene.frame_set(15)
bpy.context.view_layer.update()
pegang_dist_15 = (m2["tangan_kanan"].matrix_world.translation - benda.matrix_world.translation).length
bpy.context.scene.frame_set(30)
bpy.context.view_layer.update()
t_pos_30 = m2["tangan_kanan"].matrix_world.translation.copy()
b_pos_30 = benda.matrix_world.translation.copy()
pegang_dist_30 = (t_pos_30 - b_pos_30).length
assert abs(pegang_dist_30 - pegang_dist_15) < 0.01, f"Offset CHILD_OF bergeser: {pegang_dist_15} vs {pegang_dist_30}"
bpy.context.scene.frame_set(55)
bpy.context.view_layer.update()
b_pos_55 = benda.matrix_world.translation.copy()
assert (b_pos_55 - Vector((2.8, 0, 0.2))).length < 0.02, f"Posisi lepas meleset: {tuple(b_pos_55)}"

maskot_kaget(m2, 50, 70)
maskot_sorak(m2, 75, 100)
maskot_lompat(m2, 105, 130, jumlah=2)
bpy.context.scene.frame_set(135)
bpy.context.view_layer.update()
j_awal = m2["induk"].location.copy()
maskot_jatuh(m2, 135, 165, arah=1)
bpy.context.scene.frame_set(165)
bpy.context.view_layer.update()
j_akhir = m2["induk"].location.copy()
# hadap=90 -> lateral lokal (+X lokal) mengarah ke +Y dunia.
assert (j_akhir.y - j_awal.y) > 0.20 and abs(j_akhir.x - j_awal.x) < 0.02, f"Geser jatuh tidak ikut hadap: {tuple(j_akhir - j_awal)}"

# 3. Uji semantik hold (HOLD_FORWARD), asymmetric blend_out, dan propagasi ancestor solver.
m3 = impor_maskot("maskot-3", posisi=(0.0, -3.0, 0), skala=1.0, hadap=0)
maskot_lihat(m3, 30, 15, 10, 30, balik_di=None)
maskot_angkat_tangan(m3, 10, 22, sisi="kiri", sudut=-125)
benda_hold = kotak("benda-hold", (0.0, -3.4, 1.0), (0.15, 0.15, 0.15), "#F59E0B")
maskot_pegang_benda(m3, benda_hold, 15, sisi="kanan", sudut_lengan=-80, lepas_di=None)
bpy.context.scene.frame_set(20)
bpy.context.view_layer.update()
lh_20 = m3["tangan_kiri"].matrix_world.translation - m3["induk"].matrix_world.translation
bpy.context.scene.frame_set(42)
bpy.context.view_layer.update()
arm3 = m3["armature"]
head_z_42 = (arm3.matrix_world @ arm3.pose.bones["Head"].matrix).to_3x3() @ Vector((0, 0, 1))
assert head_z_42.x > 0.12, f"maskot_lihat(balik_di=None) tidak menahan pose di f42: {tuple(head_z_42)}"
lh_42 = m3["tangan_kiri"].matrix_world.translation - m3["induk"].matrix_world.translation
assert lh_42.z > 1.15 and abs(lh_42.z - lh_20.z) < 0.08, f"maskot_angkat_tangan turun di f42: f20={lh_20.z:.3f} f42={lh_42.z:.3f}"
bpy.context.scene.frame_set(520)
bpy.context.view_layer.update()
rh_520 = m3["tangan_kanan"].matrix_world.translation - m3["induk"].matrix_world.translation
assert rh_520.y < -0.35, f"maskot_pegang_benda(lepas_di=None) turun lewat f450: {tuple(rh_520)}"

# Uji asymmetric blend_out pada maskot_lihat dengan balik_di.
maskot_lihat(m3, -25, 10, 100, 105, balik_di=130)
st_lihat_asym = next(t for t in arm3.animation_data.nla_tracks if t.name == "Lihat_100").strips[0]
assert abs(st_lihat_asym.blend_out - 25.0) < 0.01, f"blend_out terpotong: {st_lihat_asym.blend_out}"

# Uji propagasi ancestor: Chest diputar (UpperChest dilewati), LeftArm harus tetap mengarah ke target.
target_dir = Vector((0.0, -1.0, 0.0))
q_anc = _solusi_pose_armature(arm3, [("Chest", "euler", (math.radians(25), 0.0, 0.0)), ("LeftArm", "arah", target_dir)])
bones3 = arm3.data.bones
r_chest_rest = bones3["Chest"].matrix_local.to_3x3()
r_larm_rest = bones3["LeftArm"].matrix_local.to_3x3()
r_chest_pose = r_chest_rest @ q_anc["Chest"].to_matrix()
r_larm_pose = r_chest_pose @ (r_chest_rest.inverted() @ r_larm_rest) @ q_anc["LeftArm"].to_matrix()
actual_dir = (r_larm_pose @ Vector((0, 1, 0))).normalized()
assert actual_dir.dot(target_dir) > 0.99, f"Propagasi ancestor meleset: {tuple(actual_dir)}"

# 4. Uji fallback blocky bangun_maskot() tetap jalan.
blok = bangun_maskot("maskot-blok", posisi=(0, 3, 0))
assert "armature" not in blok
maskot_dorong(blok, (0, 3, 0), (0, 2.5, 0), 1, 20)
maskot_idle(blok, 1, 40)

print(json.dumps({
    "dz": round(dz_s, 3),
    "dx": round(dx_s, 3),
    "min_z": round(min_z_s, 4),
    "push_y": round(push_rh.y, 3),
    "tunjuk_xy": [round(tunjuk_rh.x, 3), round(tunjuk_rh.y, 3)],
    "pegang_dist": round(pegang_dist_30, 4),
    "hold_f520_y": round(rh_520.y, 3),
}))
`;

test('rig maskot 45-tulang, NLA layering, seluruh 14 helper, dan fallback blocky lolos di Blender', (t) => {
  const blender = cariBlender();
  if (!blender) return t.skip('Blender tidak tersedia di lingkungan ini');
  assert.ok(fs.existsSync('assets/3d/maskot.glb'));

  const skrip = path.join(os.tmpdir(), `uji-maskot-${process.pid}.py`);
  fs.writeFileSync(skrip, PYTHON_UJI, 'utf8');
  try {
    const r = spawnSync(blender, ['-b', '--factory-startup', '--python-exit-code', '1', '-P', skrip], {
      encoding: 'utf8',
      maxBuffer: 32 * 1024 * 1024,
    });
    assert.equal(r.status, 0, `Blender gagal:\n${r.stdout}\n${r.stderr}`);
    const barisJson = `${r.stdout}`.trim().split(/\r?\n/).reverse().find((b) => b.startsWith('{'));
    assert.ok(barisJson, `Output JSON tidak ditemukan:\n${r.stdout}`);
    const hasil = JSON.parse(barisJson);
    assert.ok(hasil.dz >= 1.68 && hasil.dz <= 1.80, JSON.stringify(hasil));
    assert.ok(hasil.push_y < -0.45, JSON.stringify(hasil));
    assert.ok(hasil.hold_f520_y < -0.35, JSON.stringify(hasil));
  } finally {
    fs.rmSync(skrip, {force: true});
  }
});
