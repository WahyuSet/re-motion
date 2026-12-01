# Properti & aset dunia 3D low-poly reusable: struktur teknik sipil, kendaraan blocky,
# konteks lokal Indonesia, teks 3D branding, dan instancing kerumunan ringan.

import math
import random

import bmesh
import bpy

from inti import bahan, bahan_logam, bola, ke_induk, kerucut, kosong, kotak, silinder, silinder_antara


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
