"""Generator aset diorama organik 1:1 (pot-tanaman.glb, pohon-rindang.glb, pohon.glb) -> assets/3d/.

Setiap berkas dinormalkan tepat alas z = 0.0, pusat XY = (0, 0), skala = 1.0 (dibakar ke mesh),
dengan material bernama standar (`leafsGreen`, `leafsDark`, `woodBark`, dll.) agar harmonis penuh
dengan pipeline Soft-PBR Diorama.

Jalankan:
    blender -b --factory-startup --python-exit-code 1 -P scripts/blender/bangun-aset-diorama.py
"""

import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

AKAR = Path(__file__).resolve().parents[2]
FOLDER_TUJUAN = AKAR / "assets" / "3d"


def _linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _warna(hexs):
    h = hexs.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (_linear(r), _linear(g), _linear(b), 1.0)


def _mat(nama, hexs, kasar=0.80, logam=0.0, spec=0.42):
    m = bpy.data.materials.new(nama)
    if m.node_tree is None:
        m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = _warna(hexs)
    bsdf.inputs["Roughness"].default_value = kasar
    bsdf.inputs["Metallic"].default_value = logam
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    return m


def _reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _link_bm(nama, bm, mat, halus=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    if halus:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    o.data.materials.append(mat)
    bpy.context.collection.objects.link(o)
    return o


def _tabung_kurva(bm, titik_r, sisi=12):
    """Buat tabung meruncing mengikuti daftar `(Vector(x,y,z), radius)` dengan tutup ujung rapi."""
    cincin = []
    n = len(titik_r)
    for i, (pos, rad) in enumerate(titik_r):
        if i == 0:
            tan = (titik_r[1][0] - pos).normalized()
        elif i == n - 1:
            tan = (pos - titik_r[i - 1][0]).normalized()
        else:
            tan = (titik_r[i + 1][0] - titik_r[i - 1][0]).normalized()
        ref = Vector((1.0, 0.0, 0.0)) if abs(tan.x) < 0.85 else Vector((0.0, 1.0, 0.0))
        u = (ref - tan * ref.dot(tan)).normalized()
        v = tan.cross(u).normalized()
        ring = []
        for k in range(sisi):
            a = 2.0 * math.pi * k / sisi
            ring.append(bm.verts.new(pos + (u * math.cos(a) + v * math.sin(a)) * rad))
        cincin.append(ring)
    for a, b in zip(cincin, cincin[1:]):
        for k in range(sisi):
            k2 = (k + 1) % sisi
            bm.faces.new([a[k], a[k2], b[k2], b[k]])
    bm.faces.new(list(reversed(cincin[0])))
    bm.faces.new(cincin[-1])


def _ekspor_ternormal(nama_file, tinggi_target):
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    mins = Vector((float("inf"), float("inf"), float("inf")))
    maxs = Vector((float("-inf"), float("-inf"), float("-inf")))
    for o in meshes:
        mw = o.matrix_world.copy()
        o.data.transform(mw)
        o.matrix_world = Matrix.Identity(4)
        for v in o.data.vertices:
            mins.x = min(mins.x, v.co.x)
            mins.y = min(mins.y, v.co.y)
            mins.z = min(mins.z, v.co.z)
            maxs.x = max(maxs.x, v.co.x)
            maxs.y = max(maxs.y, v.co.y)
            maxs.z = max(maxs.z, v.co.z)

    dz = max(1e-5, maxs.z - mins.z)
    faktor = float(tinggi_target) / dz
    geser = Vector((-(mins.x + maxs.x) * 0.5, -(mins.y + maxs.y) * 0.5, -mins.z))
    mat_norm = Matrix.Scale(faktor, 4) @ Matrix.Translation(geser)
    for o in meshes:
        o.data.transform(mat_norm)
        o.data.update()

    FOLDER_TUJUAN.mkdir(parents=True, exist_ok=True)
    jalur = FOLDER_TUJUAN / nama_file
    bpy.ops.export_scene.gltf(
        filepath=str(jalur),
        export_format="GLB",
        export_materials="EXPORT",
        export_normals=True,
        export_yup=True,
    )
    dx = (maxs.x - mins.x) * faktor
    dy = (maxs.y - mins.y) * faktor
    print(f"  [OK] assets/3d/{nama_file:20s} -> {dx:.2f} x {dy:.2f} x {tinggi_target:.2f} m ({jalur.stat().st_size / 1024:.1f} KB)")


def _tambah_daun_hias(bm, sudut_deg, panjang, lebar, naik, lengkung, z_pangkal):
    """Bangun 1 tangkai + helai daun tropis melengkung (V-fold halus di tulang daun)."""
    ang = math.radians(sudut_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    radial = Vector((ca, sa, 0.0))
    samping = Vector((-sa, ca, 0.0))

    # Tangkai ramping dari tanah menuju pangkal daun.
    p0 = Vector((ca * 0.025, sa * 0.025, z_pangkal))
    p1 = p0 + radial * (panjang * 0.28) + Vector((0, 0, naik * 0.55))
    p2 = p0 + radial * (panjang * 0.55) + Vector((0, 0, naik * 0.92))
    _tabung_kurva(bm, [(p0, 0.009), (p1, 0.007), (p2, 0.005)], sisi=6)

    # Helai daun 6 segmen (pangkal runcing -> melebar di tengah -> ujung runcing melengkung ke bawah).
    segs = 6
    tebal = 0.004
    cincin = []
    for i in range(segs + 1):
        t = i / segs
        w = lebar * math.sin(math.pi * (t ** 0.82))
        jarak = panjang * (0.45 + 0.85 * t)
        tinggi = z_pangkal + naik * (0.85 + 0.35 * math.sin(math.pi * t * 0.85)) - lengkung * (t * t)
        pusat = radial * jarak + Vector((0, 0, tinggi))
        v_lipat = Vector((0, 0, 0.016 * math.sin(math.pi * t)))
        if i in (0, segs):
            cincin.append([bm.verts.new(pusat)])
        else:
            kiri = bm.verts.new(pusat - samping * (w * 0.5) + v_lipat)
            tengah_atas = bm.verts.new(pusat + Vector((0, 0, tebal)))
            kanan = bm.verts.new(pusat + samping * (w * 0.5) + v_lipat)
            tengah_bawah = bm.verts.new(pusat - Vector((0, 0, tebal)))
            cincin.append([kiri, tengah_atas, kanan, tengah_bawah])

    # Sambungkan pangkal -> segmen -> ujung
    v_start = cincin[0][0]
    r1 = cincin[1]
    for k in range(4):
        bm.faces.new([v_start, r1[k], r1[(k + 1) % 4]])
    for i in range(1, len(cincin) - 2):
        ra, rb = cincin[i], cincin[i + 1]
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new([ra[k], rb[k], rb[k2], ra[k2]])
    rl = cincin[-2]
    v_end = cincin[-1][0]
    for k in range(4):
        bm.faces.new([rl[k], v_end, rl[(k + 1) % 4]])


def buat_pot_tanaman():
    """Pot keramik terakota halus + tanah gelap + 9 daun tanaman hias tropis organik (0.68 m)."""
    _reset()
    m_pot = _mat("potKeramik", "#C46E47", kasar=0.56, spec=0.48)
    m_tanah = _mat("tanahPot", "#4B3729", kasar=0.92, spec=0.22)
    m_daun_cerah = _mat("leafsGreen", "#4B8938", kasar=0.62, spec=0.44)
    m_daun_gelap = _mat("leafsDark", "#2E6437", kasar=0.66, spec=0.40)

    # Pot keramik bertirus + bibir pot melingkar lembut.
    bm_pot = bmesh.new()
    profil = [
        (0.0, 0.00),
        (0.105, 0.00),
        (0.112, 0.018),
        (0.148, 0.215),
        (0.162, 0.226),
        (0.164, 0.258),
        (0.156, 0.268),
        (0.138, 0.266),
        (0.132, 0.232),
    ]
    sisi = 24
    rings = []
    for r, z in profil:
        if r <= 1e-4:
            rings.append([bm_pot.verts.new((0.0, 0.0, z))])
        else:
            rings.append([bm_pot.verts.new((math.cos(2 * math.pi * k / sisi) * r, math.sin(2 * math.pi * k / sisi) * r, z)) for k in range(sisi)])
    v0 = rings[0][0]
    for k in range(sisi):
        bm_pot.faces.new([v0, rings[1][(k + 1) % sisi], rings[1][k]])
    for ra, rb in zip(rings[1:], rings[2:]):
        for k in range(sisi):
            k2 = (k + 1) % sisi
            bm_pot.faces.new([ra[k], ra[k2], rb[k2], rb[k]])
    _link_bm("pot-keramik", bm_pot, m_pot, halus=True)

    # Piringan tanah sedikit cembung di dalam pot.
    bm_t = bmesh.new()
    res = bmesh.ops.create_uvsphere(bm_t, u_segments=18, v_segments=8, radius=1.0)
    for v in res["verts"]:
        v.co = Vector((v.co.x * 0.136, v.co.y * 0.136, 0.232 + max(0.0, v.co.z) * 0.025))
    _link_bm("pot-tanah", bm_t, m_tanah, halus=True)

    # 2 lapis daun hias tropis (lapis luar agak melebar gelap, lapis dalam lebih tegak cerah).
    bm_d1 = bmesh.new()
    for idx in range(5):
        _tambah_daun_hias(bm_d1, idx * 72.0 + 14.0, panjang=0.22, lebar=0.115, naik=0.26, lengkung=0.11, z_pangkal=0.235)
    _link_bm("pot-daun-luar", bm_d1, m_daun_gelap, halus=True)

    bm_d2 = bmesh.new()
    for idx in range(4):
        _tambah_daun_hias(bm_d2, idx * 90.0 + 48.0, panjang=0.19, lebar=0.105, naik=0.38, lengkung=0.07, z_pangkal=0.240)
    _link_bm("pot-daun-dalam", bm_d2, m_daun_cerah, halus=True)

    _ekspor_ternormal("pot-tanaman.glb", 0.68)


def _tambah_gumpal_tajuk(bm, pusat, rx, ry, rz, seed):
    """Tambah 1 klaster tajuk bulat-organik (bukan kubus) dengan modulasi halus deterministik."""
    res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    cx, cy, cz = pusat
    for v in res["verts"]:
        x, y, z = v.co.x, v.co.y, v.co.z
        gel = 1.0 + 0.11 * math.sin(x * 3.7 + seed) * math.cos(y * 3.1 - seed * 0.7) + 0.07 * math.sin(z * 4.3 + seed * 1.3)
        # Bawah klaster sedikit rata agar terasa seperti gugusan daun nyata.
        sz = rz * (0.76 if z < 0 else 1.02)
        v.co = Vector((cx + x * rx * gel, cy + y * ry * gel, cz + z * sz * gel))


def buat_pohon_organik(nama_file, tinggi_target, seed=1):
    """Pohon rindang diorama: batang meruncing bercabang + 11 gugusan daun bulat organik berlapis."""
    _reset()
    m_batang = _mat("woodBark", "#6D4A35", kasar=0.88, spec=0.30)
    m_cerah = _mat("leafsGreen", "#4B8938", kasar=0.80, spec=0.36)
    m_gelap = _mat("leafsDark", "#2E6437", kasar=0.84, spec=0.34)

    # Batang utama sedikit melengkung + akar melebar + 3 cabang utama.
    bm_b = bmesh.new()
    _tabung_kurva(
        bm_b,
        [
            (Vector((0.0, 0.0, 0.0)), 0.36),
            (Vector((0.03, -0.02, 0.45)), 0.25),
            (Vector((0.08, 0.03, 1.35)), 0.20),
            (Vector((0.04, 0.06, 2.35)), 0.16),
            (Vector((0.0, 0.02, 3.10)), 0.11),
        ],
        sisi=12,
    )
    cabang_specs = [
        [(Vector((0.06, 0.04, 2.05)), 0.13), (Vector((0.58, -0.22, 2.65)), 0.09), (Vector((1.02, -0.40, 3.05)), 0.06)],
        [(Vector((0.04, 0.05, 2.20)), 0.12), (Vector((-0.55, 0.28, 2.78)), 0.09), (Vector((-0.98, 0.48, 3.15)), 0.06)],
        [(Vector((0.05, 0.04, 2.35)), 0.11), (Vector((-0.18, -0.58, 2.95)), 0.08), (Vector((-0.34, -0.95, 3.30)), 0.05)],
    ]
    for jalur in cabang_specs:
        _tabung_kurva(bm_b, jalur, sisi=9)
    _link_bm("batang-pohon", bm_b, m_batang, halus=True)

    # Tajuk bawah lebih rimbun & sedikit gelap (memberi kedalaman volume alami).
    bm_g = bmesh.new()
    klaster_gelap = [
        ((0.92, -0.35, 3.15), 0.92, 0.88, 0.72),
        ((-0.88, 0.42, 3.22), 0.95, 0.90, 0.74),
        ((-0.28, -0.88, 3.28), 0.88, 0.84, 0.70),
        ((0.35, 0.82, 3.24), 0.86, 0.88, 0.68),
        ((0.02, 0.04, 3.20), 1.05, 1.02, 0.78),
    ]
    for idx, (pos, rx, ry, rz) in enumerate(klaster_gelap):
        _tambah_gumpal_tajuk(bm_g, pos, rx, ry, rz, seed=seed * 17 + idx)
    _link_bm("tajuk-bawah", bm_g, m_gelap, halus=True)

    # Tajuk atas bermandikan cahaya (lebih cerah & menjulang membentuk siluet mahkota organik).
    bm_c = bmesh.new()
    klaster_cerah = [
        ((0.0, 0.0, 4.35), 1.02, 0.98, 0.86),
        ((0.72, -0.22, 3.82), 0.86, 0.82, 0.76),
        ((-0.74, 0.26, 3.88), 0.88, 0.84, 0.76),
        ((-0.22, -0.68, 3.92), 0.80, 0.78, 0.72),
        ((0.26, 0.68, 3.86), 0.82, 0.80, 0.72),
        ((0.32, -0.18, 4.62), 0.68, 0.66, 0.58),
    ]
    for idx, (pos, rx, ry, rz) in enumerate(klaster_cerah):
        _tambah_gumpal_tajuk(bm_c, pos, rx, ry, rz, seed=seed * 31 + idx + 5)
    _link_bm("tajuk-atas", bm_c, m_cerah, halus=True)

    _ekspor_ternormal(nama_file, tinggi_target)


def main():
    print("Membangun aset diorama organik -> assets/3d/ ...")
    buat_pot_tanaman()
    buat_pohon_organik("pohon-rindang.glb", 5.20, seed=1)
    buat_pohon_organik("pohon.glb", 2.80, seed=3)
    print("Selesai.")


if __name__ == "__main__":
    main()
