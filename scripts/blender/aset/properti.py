# Properti & aset dunia 3D low-poly reusable: struktur teknik sipil, kendaraan blocky,
# konteks lokal Indonesia, teks 3D branding, dan instancing kerumunan ringan.

import math
import random

import bmesh
import bpy

from aset.lookdev import bahan_stylized, tanpa_garis
from inti import (
    bahan,
    bahan_logam,
    bola,
    fcurves_objek,
    ke_induk,
    kerucut,
    kosong,
    kotak,
    pakai_anime,
    pakai_stylized,
    rencana,
    silinder,
    silinder_antara,
    ubah,
    warna,
)


def _bahan_prop(hexs, kasar=0.55, logam=0.0, emisi=0.0):
    if pakai_stylized():
        return bahan_stylized(hexs, kasar=kasar, logam=logam, ao=0.30, emisi=emisi)
    return bahan_logam(hexs, kasar=kasar, logam=logam) if logam > 0 else bahan(hexs, emisi)


# ---------- struktur rekayasa ----------


def balok_i(nama, posisi, panjang, tinggi, lebar, tebal=0.07, hexs="#546E7A", segmen=14, logam=True):
    """Balok baja profil huruf I (`gelagar`) dengan subdivisi sepanjang X agar siap dilenturkan."""
    hw = lebar / 2
    hh = tinggi / 2
    tw = tebal / 2
    tf = tebal
    # 12 titik penampang huruf I di bidang YZ (berlawanan arah jarum jam)
    profil = [
        (-hw, -hh),
        (hw, -hh),
        (hw, -hh + tf),
        (tw, -hh + tf),
        (tw, hh - tf),
        (hw, hh - tf),
        (hw, hh),
        (-hw, hh),
        (-hw, hh - tf),
        (-tw, hh - tf),
        (-tw, -hh + tf),
        (-hw, -hh + tf),
    ]
    bm = bmesh.new()
    cincin = []
    for i in range(segmen + 1):
        x = (-0.5 + i / segmen) * panjang
        cincin.append([bm.verts.new((x, y, z)) for y, z in profil])
    for a, b in zip(cincin, cincin[1:]):
        n = len(profil)
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new([a[k], a[k2], b[k2], b[k]])
    bm.faces.new(list(reversed(cincin[0])))
    bm.faces.new(cincin[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nama)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(nama, mesh)
    o.location = posisi
    o.data.materials.append(bahan_logam(hexs) if logam else bahan(hexs))
    bpy.context.collection.objects.link(o)
    return o


def rangka_segitiga(nama, x0, x1, y, z_bawah, tinggi, segmen, radius=0.04, hexs="#455A64", lebar_y=0.0):
    """Rangka baja segitiga (*truss* / rangka pengaku). Jika `lebar_y > 0`, membuat 2 sisi + palang melintang."""
    induk = kosong(((x0 + x1) * 0.5, y, z_bawah + tinggi * 0.5))
    induk.name = nama
    mat = bahan_logam(hexs)
    sisi_y = [y - lebar_y / 2, y + lebar_y / 2] if lebar_y > 0 else [y]
    langkah = (x1 - x0) / segmen
    z_atas = z_bawah + tinggi

    for sy in sisi_y:
        for z in (z_bawah, z_atas):
            batang = silinder_antara(f"{nama}-chord", (x0, sy, z), (x1, sy, z), radius, hexs, sisi=8, bahan_obj=mat)
            ke_induk(batang, induk)
        for i in range(segmen + 1):
            xi = x0 + i * langkah
            tegak = silinder_antara(f"{nama}-v-{i}", (xi, sy, z_bawah), (xi, sy, z_atas), radius * 0.85, hexs, sisi=8, bahan_obj=mat)
            ke_induk(tegak, induk)
            if i < segmen:
                x_berikut = x0 + (i + 1) * langkah
                a = (xi, sy, z_bawah) if i % 2 == 0 else (xi, sy, z_atas)
                b = (x_berikut, sy, z_atas) if i % 2 == 0 else (x_berikut, sy, z_bawah)
                diag = silinder_antara(f"{nama}-d-{i}", a, b, radius * 0.85, hexs, sisi=8, bahan_obj=mat)
                ke_induk(diag, induk)

    if lebar_y > 0:
        for i in range(segmen + 1):
            xi = x0 + i * langkah
            for z in (z_bawah, z_atas):
                palang = silinder_antara(f"{nama}-c-{i}", (xi, sisi_y[0], z), (xi, sisi_y[1], z), radius * 0.75, hexs, sisi=8, bahan_obj=mat)
                ke_induk(palang, induk)
    return induk


def teks_3d(nama, isi, posisi, ukuran=0.4, hexs="#FFFFFF", emisi=0.5, rotasi=(math.radians(90), 0, 0), tebal=0.02):
    bpy.ops.object.text_add(location=posisi, rotation=rotasi)
    o = bpy.context.active_object
    o.name = nama
    o.data.body = isi
    o.data.size = ukuran
    o.data.extrude = tebal
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    o.data.materials.append(bahan(hexs, emisi))
    return o


def papan_merek(
    nama,
    teks="OKE SINI",
    posisi=(0.0, 0.0, 0.0),
    skala=1.0,
    hadap=0.0,
    tiang=True,
    tinggi_tiang=1.45,
    warna_papan="#1D5CE0",
    warna_bingkai="#F8FAFC",
    warna_teks="#FFFFFF",
):
    """Papan branding organik channel (`DERMAGA OKE SINI`, `KOPI OKE SINI`, dll.) menghadap `-Y`, alas di z=0."""
    induk = kosong((0, 0, 0))
    induk.name = nama
    ukuran_teks = 0.28
    lebar = max(1.6, len(teks) * ukuran_teks * 0.64 + 0.55)
    tinggi = 0.58
    tebal_papan = 0.09
    z_pusat = tinggi_tiang + tinggi * 0.5 if tiang else 0.0

    # Bingkai belakang lebih lebar & sedikit di belakang papan utama (offset 0.02 m, bebas koplanar).
    bingkai = kotak(
        f"{nama}-bingkai",
        (0.0, 0.025, z_pusat),
        (lebar + 0.14, tebal_papan, tinggi + 0.14),
        warna_bingkai,
    )
    ke_induk(bingkai, induk)

    papan = kotak(
        f"{nama}-papan",
        (0.0, -0.015, z_pusat),
        (lebar, tebal_papan, tinggi),
        warna_papan,
    )
    ke_induk(papan, induk)

    # Teks 3D di sisi depan (-Y) papan dengan offset bersih agar tidak pernah Z-fighting.
    t = teks_3d(
        f"{nama}-teks",
        teks,
        (0.0, -tebal_papan * 0.5 - 0.035, z_pusat),
        ukuran=ukuran_teks,
        hexs=warna_teks,
        emisi=0.18,
        tebal=0.016,
    )
    ke_induk(t, induk)

    if tiang:
        mat_tiang = bahan_logam("#475569", kasar=0.42, logam=0.65)
        jarak = lebar * 0.34
        for idx, sx in enumerate((-jarak, jarak), 1):
            p = silinder(
                f"{nama}-tiang-{idx}",
                (sx, 0.03, tinggi_tiang * 0.5),
                0.045,
                tinggi_tiang,
                "#475569",
                sisi=10,
                bahan_obj=mat_tiang,
            )
            ke_induk(p, induk)

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    induk.rotation_euler = (0, 0, math.radians(hadap))
    return induk


# ---------- kendaraan blocky low-poly (menghadap +X, alas di z=0) ----------


def kendaraan(jenis, nama, posisi, hexs="#D84315", skala=1.0, hadap=0.0):
    induk = kosong((0, 0, 0))
    induk.name = nama
    ban = "#263238"
    kaca = "#B3E5FC"
    roda_rot = (math.radians(90), 0, 0)

    def tambah(o):
        ke_induk(o, induk)
        return o

    if jenis == "motor":
        for rx in (-0.42, 0.42):
            tambah(silinder(f"{nama}-roda", (rx, 0, 0.22), 0.22, 0.12, ban, rotasi=roda_rot, sisi=10))
        tambah(kotak(f"{nama}-rangka", (0, 0, 0.40), (0.95, 0.24, 0.24), hexs))
        tambah(kotak(f"{nama}-jok", (-0.18, 0, 0.56), (0.48, 0.22, 0.10), "#37474F"))
        tambah(kotak(f"{nama}-stang", (0.36, 0, 0.68), (0.10, 0.48, 0.08), "#455A64"))
        tambah(kotak(f"{nama}-lampu", (0.48, 0, 0.58), (0.08, 0.14, 0.12), "#FFF176", emisi=0.7))
        # Pengendara sederhana menyatu dengan motor
        tambah(kotak(f"{nama}-badan-p", (-0.10, 0, 0.86), (0.24, 0.28, 0.46), "#2E5EAA"))
        tambah(kotak(f"{nama}-helm", (-0.04, 0, 1.22), (0.24, 0.24, 0.24), "#FAFAFA"))
    elif jenis == "mobil":
        tambah(kotak(f"{nama}-bodi", (0, 0, 0.38), (1.85, 0.92, 0.42), hexs))
        tambah(kotak(f"{nama}-kabin", (-0.08, 0, 0.72), (1.02, 0.82, 0.34), hexs))
        tambah(kotak(f"{nama}-kaca", (-0.08, 0, 0.73), (1.05, 0.74, 0.24), kaca, bevel=False))
        for rx in (-0.58, 0.58):
            for ry in (-0.44, 0.44):
                tambah(silinder(f"{nama}-roda", (rx, ry, 0.18), 0.18, 0.14, ban, rotasi=roda_rot, sisi=10))
    elif jenis == "truk":
        tambah(kotak(f"{nama}-bak", (-0.52, 0, 0.78), (2.10, 1.05, 1.05), "#ECEFF1"))
        tambah(kotak(f"{nama}-kabin", (0.98, 0, 0.62), (0.85, 1.00, 0.76), hexs))
        tambah(kotak(f"{nama}-kaca", (1.28, 0, 0.74), (0.28, 0.86, 0.32), kaca, bevel=False))
        for rx in (-1.10, -0.30, 0.95):
            for ry in (-0.50, 0.50):
                tambah(silinder(f"{nama}-roda", (rx, ry, 0.24), 0.24, 0.18, ban, rotasi=roda_rot, sisi=10))
    elif jenis == "kapal":
        tambah(kotak(f"{nama}-lambung", (0, 0, 0.42), (4.6, 1.45, 0.72), "#C62828"))
        tambah(kotak(f"{nama}-dek", (0, 0, 0.82), (4.4, 1.38, 0.12), "#37474F"))
        tambah(kotak(f"{nama}-kontainer-1", (-0.65, 0, 1.18), (1.15, 0.96, 0.62), "#1E88E5"))
        tambah(kotak(f"{nama}-kontainer-2", (0.62, 0, 1.18), (1.15, 0.96, 0.62), "#F9A825"))
        tambah(kotak(f"{nama}-anjungan", (-1.55, 0, 1.45), (0.75, 1.05, 1.15), "#FAFAFA"))
        tambah(kotak(f"{nama}-kaca-k", (-1.18, 0, 1.72), (0.10, 0.88, 0.24), kaca, bevel=False))
        tambah(silinder(f"{nama}-cerobong", (-1.75, 0, 2.25), 0.14, 0.52, "#D84315", sisi=10))
    else:
        raise ValueError(f"jenis kendaraan tidak dikenal: {jenis}")

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    induk.rotation_euler = (0, 0, math.radians(hadap))
    return induk


# ---------- konteks lokal indonesia & kerumunan ----------


def rumah_kampung(nama, posisi, skala=1.0, dinding="#F3E5D0", atap="#C6543A"):
    induk = kosong((0, 0, 0))
    induk.name = nama
    ke_induk(kotak(f"{nama}-dinding", (0, 0, 0.75), (2.2, 1.8, 1.5), dinding), induk)
    ke_induk(kotak(f"{nama}-pintu", (0, -0.91, 0.48), (0.45, 0.04, 0.96), "#6D4C41", bevel=False), induk)
    for jx in (-0.65, 0.65):
        ke_induk(kotak(f"{nama}-jendela", (jx, -0.91, 0.82), (0.36, 0.04, 0.36), "#90CAF9", bevel=False), induk)
    for sisi in (-1, 1):
        a = kotak(f"{nama}-atap-{sisi}", (0, sisi * 0.54, 1.82), (2.5, 1.25, 0.12), atap, bevel=False)
        a.rotation_euler = (math.radians(-30 * sisi), 0, 0)
        ke_induk(a, induk)
    induk.location = posisi
    induk.scale = (skala, skala, skala)
    return induk


def pohon_lowpoly(nama, posisi, skala=1.0, daun="#5E8C4A", batang="#6D4C41"):
    induk = kosong((0, 0, 0))
    induk.name = nama
    ke_induk(silinder(f"{nama}-batang", (0, 0, 0.55), 0.14, 1.1, batang, sisi=8), induk)
    ke_induk(bola(f"{nama}-tajuk", (0, 0, 1.45), 0.68, daun, subdivisi=1), induk)
    induk.location = posisi
    induk.scale = (skala, skala, skala)
    return induk


def bukit_rendah(nama, posisi, radius=6.0, tinggi=2.4, hexs="#82A85C"):
    o = bola(nama, (posisi[0], posisi[1], posisi[2] - tinggi * 0.25), 1.0, hexs, subdivisi=2)
    o.scale = (radius, radius * 0.75, tinggi)
    return o


def kerumunan(nama, daftar_posisi, palet=("#E53935", "#1E88E5", "#FDD835", "#43A047", "#FB8C00", "#FFFFFF"), seed=1):
    """Instancing kerumunan ringan: semua orang berbagi mesh data-block yang sama."""
    acak = random.Random(seed)
    induk = kosong((0, 0, 0))
    induk.name = nama

    # Buat template mesh badan per warna palet + 1 mesh kepala bersama
    mesh_badan = {}
    for w in palet:
        tmp = kotak(f"{nama}-tpl-b-{w}", (0, 0, 0), (0.28, 0.20, 0.48), w, bevel=False)
        mesh_badan[w] = tmp.data
        bpy.data.objects.remove(tmp, do_unlink=True)
    tmp_k = kotak(f"{nama}-tpl-k", (0, 0, 0), (0.22, 0.22, 0.22), "#F2C6A0", bevel=False)
    mesh_kepala = tmp_k.data
    bpy.data.objects.remove(tmp_k, do_unlink=True)

    koleksi = bpy.context.collection
    orang = []
    for i, (x, y, z) in enumerate(daftar_posisi):
        w = palet[acak.randrange(len(palet))]
        b = bpy.data.objects.new(f"{nama}-b-{i}", mesh_badan[w])
        b.location = (x, y, z + 0.34)
        koleksi.objects.link(b)
        ke_induk(b, induk)
        k = bpy.data.objects.new(f"{nama}-k-{i}", mesh_kepala)
        k.location = (x, y, z + 0.72)
        koleksi.objects.link(k)
        ke_induk(k, induk)
        orang.append((b, k))
    return {"induk": induk, "orang": orang}


# ---------- props lapangan proyek & micro-life ringan ----------


def kerucut_proyek(nama, posisi, skala=1.0):
    """Kerucut lalu lintas oranye-putih low-poly (<40 poli), alas di z=0."""
    induk = kosong((0, 0, 0))
    induk.name = nama
    mat_oranye = _bahan_prop("#F97316", kasar=0.45)
    mat_putih = _bahan_prop("#F8FAFC", kasar=0.40)
    mat_alas = _bahan_prop("#1E293B", kasar=0.65)
    ke_induk(kotak(f"{nama}-alas", (0, 0, 0.03), (0.42, 0.42, 0.06), "#1E293B", bevel=False, bahan_obj=mat_alas), induk)
    ke_induk(kerucut(f"{nama}-badan", (0, 0, 0.36), 0.16, 0.62, "#F97316", bahan_obj=mat_oranye), induk)
    ke_induk(silinder(f"{nama}-strip", (0, 0, 0.39), 0.105, 0.11, "#F8FAFC", sisi=10, bahan_obj=mat_putih), induk)
    induk.location = posisi
    induk.scale = (skala, skala, skala)
    return induk


def pembatas_jalan(nama, posisi, panjang=1.6, hadap=0.0, skala=1.0):
    """Road barrier proyek merah-putih berkaki ringan, alas di z=0."""
    induk = kosong((0, 0, 0))
    induk.name = nama
    mat_merah = _bahan_prop("#DC2626", kasar=0.45)
    mat_putih = _bahan_prop("#F8FAFC", kasar=0.45)
    mat_kaki = _bahan_prop("#334155", kasar=0.55, logam=0.4)
    for idx, sx in enumerate((-panjang * 0.38, panjang * 0.38)):
        ke_induk(kotak(f"{nama}-kaki-{idx}", (sx, 0, 0.38), (0.08, 0.36, 0.76), "#334155", bevel=False, bahan_obj=mat_kaki), induk)
    seg = max(3, int(round(panjang / 0.38)))
    lebar_seg = panjang / seg
    for i in range(seg):
        sx = -panjang * 0.5 + lebar_seg * (i + 0.5)
        mat = mat_merah if i % 2 == 0 else mat_putih
        hexs = "#DC2626" if i % 2 == 0 else "#F8FAFC"
        ke_induk(kotak(f"{nama}-papan-{i}", (sx, 0, 0.62), (lebar_seg - 0.005, 0.08, 0.24), hexs, bevel=False, bahan_obj=mat), induk)
    induk.location = posisi
    induk.scale = (skala, skala, skala)
    induk.rotation_euler = (0, 0, math.radians(hadap))
    return induk


def lampu_kerja(nama, posisi, hadap=0.0, skala=1.0, menyala=True):
    """Tiang tripod lampu kerja proyek low-poly dengan kepala lampu beremisi hangat."""
    induk = kosong((0, 0, 0))
    induk.name = nama
    mat_tiang = _bahan_prop("#F59E0B", kasar=0.42, logam=0.35)
    mat_kepala = _bahan_prop("#1E293B", kasar=0.45, logam=0.5)
    mat_cahaya = _bahan_prop("#FFFBEB", kasar=0.2, emisi=2.2 if menyala else 0.0)
    ke_induk(silinder(f"{nama}-tiang", (0, 0, 0.78), 0.03, 1.56, "#F59E0B", sisi=8, bahan_obj=mat_tiang), induk)
    for k in range(3):
        a = math.radians(k * 120)
        kaki = silinder_antara(f"{nama}-kaki-{k}", (0, 0, 0.42), (math.cos(a) * 0.34, math.sin(a) * 0.34, 0.0), 0.02, "#F59E0B", sisi=6, bahan_obj=mat_tiang)
        ke_induk(kaki, induk)
    ke_induk(kotak(f"{nama}-box", (0, 0, 1.62), (0.34, 0.14, 0.22), "#1E293B", bevel=False, bahan_obj=mat_kepala), induk)
    ke_induk(kotak(f"{nama}-lensa", (0, -0.075, 1.62), (0.28, 0.02, 0.16), "#FFFBEB", bevel=False, bahan_obj=mat_cahaya), induk)
    induk.location = posisi
    induk.scale = (skala, skala, skala)
    induk.rotation_euler = (0, 0, math.radians(hadap))
    return induk


def _bahan_awan_anime():
    mat = bpy.data.materials.get("anime_awan")
    if mat is not None:
        return mat
    mat = bpy.data.materials.new("anime_awan")
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 2.55
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = -0.35
    mr.inputs["From Max"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.74, 0.83, 0.96, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (1.0, 0.99, 0.96, 1.0)
    nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def awan_gerak(nama, daftar_posisi, frame_akhir, geser_x=1.8, skala=1.0):
    """Klaster awan kumulus halus yang melayang pelan kontinu (9-gumpalan smooth subdivisi 3 di mode `anime`)."""
    anime = pakai_anime()
    mat = _bahan_awan_anime() if anime else _bahan_prop("#FFFFFF", kasar=0.92, emisi=0.08)
    puffs = (
        (
            (0.0, 0.0, 0.02, 0.96),
            (-0.88, 0.12, -0.18, 0.74),
            (0.90, 0.08, -0.16, 0.78),
            (0.32, -0.16, 0.44, 0.72),
            (-0.42, -0.14, 0.36, 0.66),
            (1.48, 0.14, -0.30, 0.54),
            (-1.44, 0.10, -0.30, 0.52),
            (-0.08, 0.22, -0.26, 0.76),
            (0.68, -0.10, 0.22, 0.56),
        )
        if anime
        else ((0.0, 0.0, 0.0, 0.65), (-0.55, 0.08, -0.08, 0.48), (0.58, -0.05, -0.06, 0.50))
    )
    awan = []
    for idx, pos in enumerate(daftar_posisi):
        induk = kosong((0, 0, 0))
        induk.name = f"{nama}-{idx}"
        for j, (ox, oy, oz, r) in enumerate(puffs):
            b = bola(f"{nama}-{idx}-b-{j}", (ox, oy, oz), r, "#FFFFFF", subdivisi=3 if anime else 1, bahan_obj=mat, halus=anime)
            b.scale = (1.30, 0.76, 0.74) if anime else (1.35, 0.9, 0.62)
            ke_induk(b, induk)
        if anime:
            tanpa_garis(induk)
        induk.location = pos
        s = skala * (0.88 + (idx % 3) * 0.14)
        induk.scale = (s, s, s)
        ubah(induk, "location", (pos[0] + geser_x, pos[1], pos[2]), 0, max(1, frame_akhir - 1), gaya="linear" if anime else None)
        awan.append(induk)
    return awan


def _bahan_buih_anime():
    mat = bpy.data.materials.get("anime_buih")
    if mat is not None:
        return mat
    mat = bpy.data.materials.new("anime_buih")
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.40
    mix_sh = nt.nodes.new("ShaderNodeMixShader")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep_uv = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep_uv.inputs["Vector"])

    # Profil gradien lembut di tepi dalam (v=0..0.18) dan tepi luar (v=0.45..1.0) agar tidak seperti pita kaku.
    mr_dalam = nt.nodes.new("ShaderNodeMapRange")
    mr_dalam.interpolation_type = "SMOOTHSTEP"
    mr_dalam.clamp = True
    mr_dalam.inputs["From Min"].default_value = 0.0
    mr_dalam.inputs["From Max"].default_value = 0.18
    mr_dalam.inputs["To Min"].default_value = 0.45
    mr_dalam.inputs["To Max"].default_value = 1.0
    nt.links.new(sep_uv.outputs["Y"], mr_dalam.inputs["Value"])

    inv_v = nt.nodes.new("ShaderNodeMath")
    inv_v.operation = "SUBTRACT"
    inv_v.inputs[0].default_value = 1.0
    nt.links.new(sep_uv.outputs["Y"], inv_v.inputs[1])

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 2.8
    noise.inputs["Detail"].default_value = 4.5
    noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])

    noise_halus = nt.nodes.new("ShaderNodeTexNoise")
    noise_halus.noise_dimensions = "4D"
    noise_halus.inputs["Scale"].default_value = 8.5
    noise_halus.inputs["Detail"].default_value = 3.5
    noise_halus.inputs["Roughness"].default_value = 0.65
    nt.links.new(geo.outputs["Position"], noise_halus.inputs["Vector"])

    akhir = max(1, int(rencana().get("frame_akhir", 1)))
    if akhir > 1:
        for nd, div in ((noise, 75.0), (noise_halus, 55.0)):
            w_in = nd.inputs["W"]
            w_in.default_value = 0.0
            w_in.keyframe_insert("default_value", frame=0)
            w_in.default_value = akhir / div
            w_in.keyframe_insert("default_value", frame=akhir)
        for fc in fcurves_objek(nt):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

    # Gabung 2 frekuensi 4D Noise untuk memecah tepi buih menjadi renda buih halus beranimasi.
    n_gabung = nt.nodes.new("ShaderNodeMath")
    n_gabung.operation = "MULTIPLY_ADD"
    n_gabung.inputs[1].default_value = 0.62
    nt.links.new(noise.outputs["Fac"], n_gabung.inputs[0])

    n_h_mul = nt.nodes.new("ShaderNodeMath")
    n_h_mul.operation = "MULTIPLY"
    n_h_mul.inputs[1].default_value = 0.38
    nt.links.new(noise_halus.outputs["Fac"], n_h_mul.inputs[0])
    nt.links.new(n_h_mul.outputs["Value"], n_gabung.inputs[2])

    n_shift = nt.nodes.new("ShaderNodeMath")
    n_shift.operation = "MULTIPLY_ADD"
    n_shift.inputs[1].default_value = 1.15
    n_shift.inputs[2].default_value = -0.62
    nt.links.new(n_gabung.outputs["Value"], n_shift.inputs[0])

    comb = nt.nodes.new("ShaderNodeMath")
    comb.operation = "ADD"
    nt.links.new(inv_v.outputs["Value"], comb.inputs[0])
    nt.links.new(n_shift.outputs["Value"], comb.inputs[1])

    mr_buih = nt.nodes.new("ShaderNodeMapRange")
    mr_buih.interpolation_type = "SMOOTHSTEP"
    mr_buih.clamp = True
    mr_buih.inputs["From Min"].default_value = 0.24
    mr_buih.inputs["From Max"].default_value = 0.68
    mr_buih.inputs["To Min"].default_value = 0.0
    mr_buih.inputs["To Max"].default_value = 0.74
    nt.links.new(comb.outputs["Value"], mr_buih.inputs["Value"])

    # Penjaga tepi luar (v = 0.68..1.0) memastikan buih memudar lembut tanpa potongan poligon keras.
    mr_luar = nt.nodes.new("ShaderNodeMapRange")
    mr_luar.interpolation_type = "SMOOTHSTEP"
    mr_luar.clamp = True
    mr_luar.inputs["From Min"].default_value = 0.68
    mr_luar.inputs["From Max"].default_value = 1.0
    mr_luar.inputs["To Min"].default_value = 1.0
    mr_luar.inputs["To Max"].default_value = 0.0
    nt.links.new(sep_uv.outputs["Y"], mr_luar.inputs["Value"])

    a_mid = nt.nodes.new("ShaderNodeMath")
    a_mid.operation = "MULTIPLY"
    nt.links.new(mr_buih.outputs["Result"], a_mid.inputs[0])
    nt.links.new(mr_luar.outputs["Result"], a_mid.inputs[1])

    alfa_akhir = nt.nodes.new("ShaderNodeMath")
    alfa_akhir.operation = "MULTIPLY"
    nt.links.new(a_mid.outputs["Value"], alfa_akhir.inputs[0])
    nt.links.new(mr_dalam.outputs["Result"], alfa_akhir.inputs[1])

    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = "RGBA"
    wi = [i for i in mix_w.inputs if i.type == "RGBA"]
    wo = next(o for o in mix_w.outputs if o.type == "RGBA")
    wi[0].default_value = (0.78, 0.94, 1.0, 1.0)
    wi[1].default_value = (0.98, 1.0, 1.0, 1.0)
    nt.links.new(inv_v.outputs["Value"], mix_w.inputs[0])
    nt.links.new(wo, em.inputs["Color"])

    nt.links.new(alfa_akhir.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    elif hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    if hasattr(mat, "shadow_method"):
        mat.shadow_method = "NONE"
    mat.use_backface_culling = False
    return mat


def buih_air(nama, posisi=(0.0, 0.0, 0.0), radius=0.65, lebar=0.14, z_offset=0.03, seed=1):
    """Pita buih putih bergelombang organik beranimasi 4D di sekeliling tiang/pelampung/kapal."""
    mat = _bahan_buih_anime()

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 64
    dalam, luar = [], []
    for i in range(segs):
        t = 2.0 * math.pi * i / segs
        w1 = 0.07 * math.sin(5 * t + seed * 0.7) + 0.045 * math.cos(9 * t - seed * 0.5)
        w2 = 0.10 * math.sin(5 * t + seed * 1.1) + 0.055 * math.cos(8 * t + seed * 0.3)
        r_in = max(0.12, radius + w1 * radius)
        r_out = r_in + max(0.04, lebar * 1.45 + w2 * lebar * 2.5)
        dalam.append(bm.verts.new((math.cos(t) * r_in, math.sin(t) * r_in, 0.0)))
        luar.append(bm.verts.new((math.cos(t) * r_out, math.sin(t) * r_out, 0.0)))
    for i in range(segs):
        j = (i + 1) % segs
        u0 = i / segs
        u1 = (i + 1) / segs
        face = bm.faces.new([dalam[i], luar[i], luar[j], dalam[j]])
        for loop, uv_co in zip(face.loops, ((u0, 0.0), (u0, 1.0), (u1, 1.0), (u1, 0.0))):
            loop[uv_layer].uv = uv_co
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    o.location = (posisi[0], posisi[1], posisi[2] + z_offset)
    o.data.materials.append(mat)
    if hasattr(o, "visible_shadow"):
        o.visible_shadow = False
    bpy.context.collection.objects.link(o)
    return tanpa_garis(o)


def pulau_cakrawala(nama, daftar_pulau, hexs="#6694C8", z_dasar=-0.2):
    """Siluet pulau/bukit cakrawala jauh dengan perspektif atmosferik lembut (menghilangkan horizon hampa)."""
    kunci_mat = f"anime_pulau_{hexs}"
    mat = bpy.data.materials.get(kunci_mat)
    if mat is None:
        mat = bpy.data.materials.new(kunci_mat)
        if mat.node_tree is None:
            mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = warna(hexs)
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])

    hasil = []
    for idx, (ix, iy, rx, rz) in enumerate(daftar_pulau):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=1.0, location=(ix, iy, z_dasar))
        o = bpy.context.active_object
        o.name = f"{nama}-{idx}"
        o.scale = (rx, max(2.0, rx * 0.4), rz)
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(mat)
        hasil.append(tanpa_garis(o))
    return hasil
