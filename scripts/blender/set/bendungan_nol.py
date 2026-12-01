# Set progresif stylized "Bikin Bendungan dari Nol" (Look-Dev AgX + AO + 3-Point Lighting + Aset .glb).
# Arah aliran sungai sepanjang sumbu +X (hulu/waduk di -X, bendungan di x=0, hilir/desa di +X).

import math

import bmesh
import bpy

from aset.efek import aliran_panah, hujan, jatuh_roboh, sorot_bahan, tetes_meresap
from aset.impor import impor_glb, impor_maskot
from aset.lookdev import aktifkan_panggung_stylized, bahan_air, bahan_stylized, blok_tebing, bukit_organik, permukaan_jalan
from aset.maskot import maskot_dorong, maskot_oleng, maskot_tunjuk
from inti import (
    bahan_logam,
    bola,
    engsel,
    gerak,
    ke_induk,
    kosong,
    kotak,
    lampu_sorot,
    pakai_lingkungan,
    panah,
    rencana,
    sembunyi,
    silinder,
    tampil_pop,
    ubah,
    ubah_suasana,
)

WARNA_KABUT = "#E8EEF2"
KABUT = (WARNA_KABUT, 24.0, 74.0)


def _trapesium(nama, posisi, x_bawah, x_atas, panjang_y, tinggi_z, bahan_obj, miring_hulu=0.18):
    """Prisma trapesium sepanjang Y untuk dinding bendungan gravitasi (alas lebar di bawah, puncak sempit di atas)."""
    xb0 = -x_bawah * miring_hulu
    xb1 = x_bawah * (1.0 - miring_hulu)
    xa0 = -x_atas * 0.25
    xa1 = x_atas * 0.75
    hy = panjang_y * 0.5
    profil = [(xb0, 0.0), (xb1, 0.0), (xa1, tinggi_z), (xa0, tinggi_z)]
    bm = bmesh.new()
    v_depan = [bm.verts.new((px, -hy, pz)) for px, pz in profil]
    v_belakang = [bm.verts.new((px, hy, pz)) for px, pz in profil]
    bm.faces.new(list(reversed(v_depan)))
    bm.faces.new(v_belakang)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([v_depan[i], v_depan[j], v_belakang[j], v_belakang[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nama)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(nama, mesh)
    o.location = posisi
    o.data.materials.append(bahan_obj)
    bpy.context.collection.objects.link(o)
    return o


def _dunia_lembah(z_hulu, z_hilir, lebar_sungai=5.6, z_tebing=3.4, buka_hilir=False):
    """Lembah sungai menyusuri sumbu X: waduk di -X, hilir & desa di +X, tebing hijau mengapit kiri/kanan (Y).
    Jika `buka_hilir=True`, tebing kanan/kiri membuka ke dataran rendah hilir (z=0.55) selepas x=0.8 agar tubuh bendungan, pelimpah, & PLTA terlihat utuh.
    """
    mat_rumput = bahan_stylized("#73A942", kasar=0.78, ao=0.38, noise=10.0, bump=0.05, kabut=KABUT)
    mat_tebing = bahan_stylized("#8C6D53", kasar=0.84, ao=0.42, noise=12.0, bump=0.06, kabut=KABUT)
    mat_dasar = bahan_stylized("#2D5670", kasar=0.85, ao=0.30, kabut=KABUT)
    mat_air = bahan_air("#1D84C4", alfa=0.78, riak=14.0, kekuatan=0.075, kabut=KABUT)

    kotak("dasar-lembah", (0.0, 2.0, -2.1), (62.0, 48.0, 1.2), "#2D5670", bevel=False, bahan_obj=mat_dasar)
    air_hulu = kotak("air-hulu", (-14.52, 0.0, z_hulu - 0.8), (28.96, lebar_sungai + 0.8, 1.6), "#1D84C4", bevel=False, bahan_obj=mat_air)
    air_hilir = kotak("air-hilir", (14.52, 0.0, z_hilir - 0.8), (28.96, lebar_sungai + 0.8, 1.6), "#1D84C4", bevel=False, bahan_obj=mat_air)

    z_hilir_tebing = 0.55 if buka_hilir else z_tebing
    segmen_tebing = (
        [
            ("hulu", -15.0, 31.8, z_tebing),
            ("hilir", 16.0, 30.2, z_hilir_tebing),
        ]
        if buka_hilir
        else [("tepi", 0.0, 62.0, z_tebing)]
    )
    for sisi in (-1, 1):
        yt = sisi * (lebar_sungai * 0.5 + 11.0)
        for nama_seg, x_seg, panjang_seg, z_atas in segmen_tebing:
            blok_tebing(f"tebing-{nama_seg}-{sisi}", x_seg, yt, panjang_seg, 22.0, z_atas, z_bawah=-2.0, tebal_rumput=0.28, mat_tanah=mat_tebing, mat_rumput=mat_rumput)

    if pakai_lingkungan():
        bukit_organik("bukit-1", (-16.0, 22.0, z_tebing - 0.4), radius_x=14.0, radius_y=10.0, tinggi=6.2, hexs="#7CB342", kabut=KABUT, seed=1)
        bukit_organik("bukit-2", (14.0, 25.0, z_hilir_tebing - 0.4), radius_x=16.0, radius_y=11.0, tinggi=7.4, hexs="#689F38", kabut=KABUT, seed=3)
        bukit_organik("bukit-3", (0.0, 34.0, z_tebing - 0.6), radius_x=22.0, radius_y=12.0, tinggi=8.4, hexs="#8BC34A", kabut=KABUT, seed=5)
        for i, (px, py, pz, sc) in enumerate((
            (-5.4, -3.9, z_tebing, 0.92),
            (-9.5, 4.6, z_tebing, 1.05),
            (-2.6, 5.4, z_tebing, 0.88),
            (4.8, 4.8, z_hilir_tebing, 0.98),
            (8.6, 5.0, z_hilir_tebing, 0.92),
            (13.0, 5.2, z_hilir_tebing, 1.08),
        )):
            impor_glb(f"pohon-{i}", "pohon.glb", posisi=(px, py, pz), skala=sc, rotasi=(0, 0, i * 43))
        mat_batu = bahan_stylized("#788591", kasar=0.85, ao=0.42, noise=14.0, bump=0.06, kabut=KABUT)
        for i, (bx, by, bz, br) in enumerate((
            (-2.8, -3.1, z_tebing, 0.42),
            (-2.2, -3.4, z_tebing, 0.28),
            (2.8, 3.2, z_hilir_tebing, 0.38),
            (3.8, -3.4, z_hilir_tebing, 0.35),
        )):
            b = bola(f"batu-tepi-{i}", (bx, by, bz - 0.05), br, "#788591", subdivisi=1, bahan_obj=mat_batu)
            b.scale = (1.3, 1.0, 0.65)

    return {"air_hulu": air_hulu, "air_hilir": air_hilir}


def _bangun_tanggul():
    # Lebar sungai 5.0m agar maskot bisa berdiri langsung di tepian dangkal aliran sungai saat menumpuk kayu
    dunia = _dunia_lembah(z_hulu=0.68, z_hilir=-0.10, lebar_sungai=5.0, z_tebing=1.10)
    mat_kayu = bahan_stylized("#7C5338", kasar=0.78, ao=0.40, noise=14.0, bump=0.06)
    mat_tali = bahan_stylized("#D7C49E", kasar=0.75, ao=0.35)
    mat_batu = bahan_stylized("#788591", kasar=0.85, ao=0.42, noise=14.0, bump=0.06)

    batang_kayu = []
    for k in range(5):
        z = 0.16 + k * 0.22
        b = silinder(f"kayu-{k}", (0.0, 0.0, z), 0.15, 5.1, "#7C5338", rotasi=(math.radians(90), 0, 0), sisi=10, bahan_obj=mat_kayu)
        batang_kayu.append(b)
    for sy in (-1.45, 1.45):
        kotak(f"ikat-{sy}", (0.0, sy, 0.58), (0.36, 0.14, 1.10), "#D7C49E", bahan_obj=mat_tali)

    # Batu pijakan dangkal di tepian aliran sungai tempat maskot menumpuk kayu langsung di arus
    pijakan = bola("batu-pijakan-maskot", (-0.95, 1.92, -0.06), 0.52, "#788591", subdivisi=1, bahan_obj=mat_batu)
    pijakan.scale = (1.35, 1.15, 0.45)
    maskot = impor_maskot("maskot", posisi=(-0.95, 1.92, 0.12), skala=0.96, hadap=56)
    if pakai_lingkungan():
        impor_glb("rumah-awal", "rumah.glb", posisi=(3.4, 4.7, 1.10), skala=0.90, rotasi=(0, 0, 12))

    mat_ciprat = bahan_stylized("#E0F2FE", kasar=0.2, ao=0.1, emisi=0.15)
    ciprat = []
    for i in range(12):
        c = bola(f"ciprat-tanggul-{i}", (0.4, -1.8 + i * 0.32, 0.1), 0.14, "#E0F2FE", subdivisi=1, bahan_obj=mat_ciprat)
        sembunyi(c)
        ciprat.append(c)

    return {**dunia, "kayu": batang_kayu, "maskot": maskot, "ciprat": ciprat}


def _bangun_analogi():
    """Shot makro: maskot + tangki air transparan dengan 3 lubang pancuran + panah tekanan bertingkat."""
    mat_meja = bahan_stylized("#EFE7D8", kasar=0.72, ao=0.35, noise=6.0, bump=0.02)
    kotak("meja-studio", (0.0, 1.0, -0.25), (18.0, 16.0, 0.5), "#EFE7D8", bevel=False, bahan_obj=mat_meja)

    maskot = impor_maskot("maskot-analogi", posisi=(-1.10, 0.35, 0.0), skala=1.02, hadap=24)

    mat_rangka = bahan_stylized("#334155", kasar=0.45, logam=0.5, ao=0.4)
    mat_kaca = bahan_stylized("#E2F1F8", kasar=0.12, ao=0.1)
    mat_kaca_t = mat_kaca.copy()
    mat_kaca_t.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.25
    if hasattr(mat_kaca_t, "surface_render_method"):
        mat_kaca_t.surface_render_method = "BLENDED"
    elif hasattr(mat_kaca_t, "blend_method"):
        mat_kaca_t.blend_method = "BLEND"

    mat_air = bahan_air("#29B6F6", alfa=0.82, riak=8.0, kekuatan=0.03)

    tx = 0.05
    kotak("tangki-alas", (tx, 0.0, 0.08), (1.35, 1.15, 0.16), "#334155", bahan_obj=mat_rangka)
    kotak("tangki-air", (tx, 0.0, 1.25), (1.16, 0.96, 2.18), "#29B6F6", bevel=False, bahan_obj=mat_air)
    kotak("tangki-kaca", (tx, 0.0, 1.32), (1.24, 1.04, 2.34), "#E2F1F8", bevel=False, bahan_obj=mat_kaca_t)

    mat_nozel = bahan_logam("#F59E0B", kasar=0.3, logam=0.75)
    mat_pancur = bahan_stylized("#38BDF8", kasar=0.18, ao=0.1, emisi=0.22)
    pancuran = []
    panah_tekan = []
    # 3 ketinggian: atas (z=2.05, pendek), tengah (z=1.25, sedang), bawah (z=0.48, terjauh!)
    for idx, (z0, jangkau, sk_p) in enumerate(((2.05, 0.38, 0.55), (1.25, 0.92, 0.85), (0.48, 1.55, 1.18))):
        silinder(f"nozel-{idx}", (tx + 0.65, 0.0, z0), 0.065, 0.18, "#F59E0B", rotasi=(0, math.radians(90), 0), sisi=10, bahan_obj=mat_nozel)
        p_ind = panah(f"panah-tangki-{idx}", "#2563EB", skala=sk_p, emisi=0.35)
        p_ind.location = (tx + 0.18, -0.56, z0)
        panah_tekan.append(p_ind)
        butir = []
        for s in range(9):
            t = (s + 1) / 9.0
            px = tx + 0.72 + jangkau * t
            pz = max(0.06, z0 - (z0 - 0.06) * (t ** 1.75))
            b = bola(f"pancur-{idx}-{s}", (px, 0.0, pz), 0.062, "#38BDF8", subdivisi=1, bahan_obj=mat_pancur)
            sembunyi(b)
            butir.append(b)
        pancuran.append(butir)

    return {"maskot": maskot, "pancuran": pancuran, "panah_tekan": panah_tekan}


def _bangun_dinding():
    dunia = _dunia_lembah(z_hulu=2.35, z_hilir=0.10, lebar_sungai=5.6, z_tebing=3.2, buka_hilir=True)
    mat_beton = bahan_stylized("#CBD5E1", kasar=0.68, ao=0.42, noise=10.0, bump=0.04)
    mat_kaki = bahan_stylized("#94A3B8", kasar=0.72, ao=0.45, noise=12.0, bump=0.05)

    dinding_tipis = kotak("dinding-tipis", (0.0, 0.0, 1.55), (0.52, 6.2, 3.2), "#CBD5E1", bahan_obj=mat_beton)
    dinding_tipis.rotation_euler = (0, math.radians(7), 0)
    kaki_lebar = _trapesium("kaki-gravitasi", (0.0, 0.0, -0.05), 2.85, 0.68, 6.2, 3.25, mat_kaki, miring_hulu=0.15)
    sembunyi(kaki_lebar)

    maskot = impor_maskot("maskot-dinding", posisi=(-0.45, 3.15, 3.2), skala=0.92, hadap=42)
    return {**dunia, "dinding_tipis": dinding_tipis, "kaki_lebar": kaki_lebar, "maskot": maskot}


def _bangun_cutaway(tahap):
    """Penampang cutaway 3/4 di y = -1.55: memperlihatkan waduk, pasir berpori, batuan keras, & tirai kedap."""
    mat_rumput = bahan_stylized("#73A942", kasar=0.78, ao=0.38, noise=10.0, bump=0.05)
    mat_pasir = bahan_stylized("#D6B88D", kasar=0.86, ao=0.42, noise=16.0, bump=0.06)
    mat_keras = bahan_stylized("#475863", kasar=0.82, ao=0.40, noise=14.0, bump=0.07)
    mat_air = bahan_air("#1D84C4", alfa=0.72, riak=10.0, kekuatan=0.05)
    mat_beton = bahan_stylized("#CBD5E1", kasar=0.70, ao=0.44, noise=10.0, bump=0.04)

    # Bidang potong depan y = -1.55 -> sungai/waduk & bendungan diberi offset y kecil agar bebas koplanar saat ambles
    kotak("batu-keras", (0.0, 11.2, -4.6), (42.0, 25.5, 5.6), "#475863", bevel=False, bahan_obj=mat_keras)
    kotak("lapisan-pasir", (0.0, 11.2, -0.9), (42.0, 25.5, 1.8), "#D6B88D", bevel=False, bahan_obj=mat_pasir)
    kotak("waduk-cutaway", (-7.6, 1.66, 1.27), (14.4, 6.38, 2.50), "#1D84C4", bevel=False, bahan_obj=mat_air)
    kotak("hilir-cutaway", (8.8, 1.66, 0.23), (14.0, 6.38, 0.42), "#1D84C4", bevel=False, bahan_obj=mat_air)

    if pakai_lingkungan():
        kotak("tebing-belakang", (0.0, 14.47, 1.7), (42.0, 19.2, 3.4), "#73A942", bevel=False, bahan_obj=mat_rumput)
        bukit_organik("bukit-c1", (-9.0, 20.0, 3.2), radius_x=11.0, radius_y=7.0, tinggi=4.5, hexs="#7CB342", kabut=KABUT, seed=2)
        bukit_organik("bukit-c2", (9.0, 21.0, 3.2), radius_x=12.0, radius_y=8.0, tinggi=5.0, hexs="#689F38", kabut=KABUT, seed=4)
        impor_glb("pohon-c", "pohon.glb", posisi=(4.6, 5.8, 3.4), skala=0.95)

    bendungan = _trapesium("bendungan-cut", (0.0, 1.68, 0.0), 2.75, 0.68, 6.34, 3.15, mat_beton, miring_hulu=0.15)
    if tahap == "fondasi":
        bendungan.location.z = -0.35
        bendungan.rotation_euler = (0, math.radians(8), 0)

    mat_tirai = bahan_stylized("#64748B", kasar=0.52, logam=0.25, ao=0.45)
    tirai = kotak("tirai-kedap", (-0.15, -0.35, -1.05), (0.42, 2.55, 2.35), "#64748B", bahan_obj=mat_tirai)
    sembunyi(tirai)

    mat_erosi = bahan_stylized("#2D4A5E", kasar=0.9, ao=0.3)
    kantong_erosi = bola("kantong-erosi", (0.65, -1.48, -0.18), 0.42, "#2D4A5E", subdivisi=1, bahan_obj=mat_erosi)
    sembunyi(kantong_erosi)

    return {"bendungan": bendungan, "tirai": tirai, "kantong_erosi": kantong_erosi}


def _bangun_luap_atau_pelimpah(tahap):
    dunia = _dunia_lembah(z_hulu=2.95, z_hilir=0.20, lebar_sungai=5.6, z_tebing=3.4, buka_hilir=True)
    mat_beton = bahan_stylized("#CBD5E1", kasar=0.68, ao=0.44, noise=10.0, bump=0.04)
    mat_pelimpah = bahan_stylized("#94A3B8", kasar=0.62, ao=0.42)
    mat_baja = bahan_logam("#334155", kasar=0.35, logam=0.72)
    mat_air_luap = bahan_air("#38BDF8", alfa=0.82, riak=14.0, kekuatan=0.06)

    _trapesium("bendungan-utama", (0.0, 0.0, 0.0), 2.85, 0.70, 6.4, 3.20, mat_beton, miring_hulu=0.15)

    pintu = None
    air_pelimpah = []
    if tahap == "pelimpah":
        # Saluran pelimpah bertangga di sisi kanan (+Y = 1.95) hanya muncul saat tahap pelimpah (anti-spoiler di luap)
        y_pel = 1.95
        for k in range(5):
            zk = 2.25 - k * 0.48
            xk = 0.45 + k * 0.78
            kotak(f"tangga-{k}", (xk, y_pel, zk), (0.86, 1.35, 0.42), "#94A3B8", bahan_obj=mat_pelimpah)
            kotak(f"curb-l-{k}", (xk, y_pel - 0.74, zk + 0.35), (0.86, 0.18, 0.55), "#CBD5E1", bahan_obj=mat_beton)
            kotak(f"curb-r-{k}", (xk, y_pel + 0.74, zk + 0.45), (0.86, 0.18, 0.75), "#CBD5E1", bahan_obj=mat_beton)

        pintu = kotak("pintu-air", (-0.15, y_pel, 2.55), (0.18, 1.25, 1.25), "#334155", bahan_obj=mat_baja)
        for sy in (-0.74, 0.74):
            kotak(f"tiang-pintu-{sy}", (-0.15, y_pel + sy, 3.45), (0.28, 0.18, 1.65), "#475569", bahan_obj=mat_baja)
        kotak("palang-pintu", (-0.15, y_pel, 4.25), (0.32, 1.66, 0.24), "#475569", bahan_obj=mat_baja)

        for k in range(5):
            a = kotak(f"air-pel-{k}", (0.45 + k * 0.78, y_pel, 2.54 - k * 0.48), (0.90, 1.18, 0.24), "#38BDF8", bevel=False, bahan_obj=mat_air_luap)
            sembunyi(a)
            air_pelimpah.append(a)
        a_pintu = kotak("air-pel-pintu", (-0.15, y_pel, 2.75), (0.65, 1.18, 0.28), "#38BDF8", bevel=False, bahan_obj=mat_air_luap)
        sembunyi(a_pintu)
        air_pelimpah.insert(0, a_pintu)

    # Lembaran air meluap puncak untuk tahap 'luap' berporos di puncak (z=3.20) agar mengalir turun mulus
    terjun_mesh = kotak("air-meluap", (1.20, -0.2, 1.65), (1.45, 5.2, 3.1), "#38BDF8", bevel=False, bahan_obj=mat_air_luap)
    air_terjun = engsel(terjun_mesh, (1.20, -0.2, 3.20))
    sembunyi(air_terjun)
    mat_ciprat = bahan_stylized("#E0F2FE", kasar=0.2, ao=0.1, emisi=0.18)
    ciprat = []
    for i in range(12):
        c = bola(f"ciprat-luap-{i}", (1.85, -2.0 + i * 0.36, 0.35), 0.16, "#E0F2FE", subdivisi=1, bahan_obj=mat_ciprat)
        sembunyi(c)
        ciprat.append(c)

    if pakai_lingkungan():
        impor_glb("rumah-luap", "rumah.glb", posisi=(5.8, 4.6, 0.55), skala=0.92, rotasi=(0, 0, 12))

    return {**dunia, "pintu": pintu, "air_pelimpah": air_pelimpah, "air_terjun": air_terjun, "ciprat": ciprat}


def _bangun_selesai():
    """Bendungan lengkap: jalan puncak + mobil, saluran pelimpah aktif, powerhouse PLTA, & desa menyala di malam hari."""
    dunia = _dunia_lembah(z_hulu=2.85, z_hilir=0.18, lebar_sungai=5.8, z_tebing=3.4, buka_hilir=True)
    mat_beton = bahan_stylized("#E2E8F0", kasar=0.64, ao=0.42, noise=8.0, bump=0.03)
    mat_pelimpah = bahan_stylized("#94A3B8", kasar=0.60, ao=0.42)
    mat_air_aktif = bahan_air("#38BDF8", alfa=0.82, riak=14.0, kekuatan=0.06)

    _trapesium("bendungan-final", (0.0, 0.0, 0.0), 3.05, 1.35, 6.8, 3.38, mat_beton, miring_hulu=0.12)

    # Jalan puncak bermarka melintang sepanjang Y (diputar 90° terhadap sumbu X)
    jalan = permukaan_jalan("jalan-bendungan", 8.2, 1.35, (0.32, 0.0, 3.38), segmen=8, pagar=True)
    jalan["induk"].rotation_euler = (0, 0, math.radians(90))
    mobil = impor_glb("mobil-puncak", "mobil.glb", posisi=(0.32, -2.6, 3.50), skala=0.65, rotasi=(0, 0, 90), warna_bodi="#E53935")

    # Saluran pelimpah aktif bertangga dengan bibir rendah agar alirannya jelas terlihat
    y_pel = 2.15
    for k in range(5):
        zk = 2.25 - k * 0.48
        xk = 0.45 + k * 0.78
        kotak(f"pel-t-{k}", (xk, y_pel, zk), (0.86, 1.20, 0.42), "#94A3B8", bahan_obj=mat_pelimpah)
        kotak(f"pel-curb-l-{k}", (xk, y_pel - 0.66, zk + 0.35), (0.86, 0.16, 0.55), "#E2E8F0", bahan_obj=mat_beton)
        kotak(f"pel-curb-r-{k}", (xk, y_pel + 0.66, zk + 0.42), (0.86, 0.16, 0.68), "#E2E8F0", bahan_obj=mat_beton)
        kotak(f"pel-a-{k}", (xk, y_pel, zk + 0.27), (0.90, 1.08, 0.22), "#38BDF8", bevel=False, bahan_obj=mat_air_aktif)

    # Powerhouse PLTA di kaki hilir + cincin generator bercahaya
    mat_ph = bahan_stylized("#F1F5F9", kasar=0.58, ao=0.40)
    kotak("powerhouse", (2.45, -1.25, 0.95), (1.85, 2.15, 1.65), "#F1F5F9", bahan_obj=mat_ph)
    mat_turbin = bahan_logam("#38BDF8", kasar=0.25, logam=0.6, unik=True)
    turbin_roda = silinder("turbin-indikator", (3.38, -1.25, 1.10), 0.45, 0.18, "#38BDF8", rotasi=(0, math.radians(90), 0), sisi=12, bahan_obj=mat_turbin)
    turbin = engsel(turbin_roda, (3.38, -1.25, 1.10))

    # Jendela desa & lampu jalan yang menyala kuning hangat saat malam (di dataran hilir z=0.55)
    mat_jendela_desa = bahan_logam("#334155", kasar=0.25, logam=0.2, unik=True)
    if pakai_lingkungan():
        for idx, (rx, ry, rot) in enumerate(((5.8, 4.6, 15), (9.2, 4.8, -12), (4.6, -4.6, 20))):
            impor_glb(f"rumah-hilir-{idx}", "rumah.glb", posisi=(rx, ry, 0.55), skala=0.92, rotasi=(0, 0, rot))
            rad = math.radians(rot)
            jendela = kotak(
                f"cahaya-jendela-{idx}",
                (rx + 0.72 * math.sin(rad), ry - 0.72 * math.cos(rad), 1.30),
                (0.85, 0.14, 0.45),
                "#334155",
                bevel=False,
                bahan_obj=mat_jendela_desa,
            )
            jendela.rotation_euler = (0, 0, rad)

    # Tiang lampu puncak bendungan + lampu sorot malam
    sorot = []
    for sy in (-1.8, 0.0, 1.8):
        silinder(f"tiang-lampu-{sy}", (0.95, sy, 3.95), 0.045, 1.15, "#475569", sisi=8)
        kotak(f"kap-lampu-{sy}", (0.95, sy, 4.54), (0.26, 0.16, 0.10), "#FFF59D", bahan_obj=mat_jendela_desa)
    for sisi in (-1, 1):
        sorot.append(lampu_sorot(f"sorot-bendungan-{sisi}", (1.0, sisi * 2.1, 4.6), (3.2, sisi * 0.8, 1.2), energi=0.0, hexs="#FFF59D", sudut=75))

    return {**dunia, "mobil": mobil, "turbin": turbin, "mat_turbin": mat_turbin, "mat_jendela_desa": mat_jendela_desa, "sorot": sorot}


def bangun(isi):
    tahap = isi["tahap"]
    suasana = rencana().get("suasana", "siang")
    aktifkan_panggung_stylized(suasana)

    if tahap == "tanggul":
        data = _bangun_tanggul()
    elif tahap == "analogi":
        data = _bangun_analogi()
    elif tahap == "dinding":
        data = _bangun_dinding()
    elif tahap in ("rembes", "fondasi"):
        data = _bangun_cutaway(tahap)
    elif tahap in ("luap", "pelimpah"):
        data = _bangun_luap_atau_pelimpah(tahap)
    else:
        data = _bangun_selesai()
    data["tahap"] = tahap
    return data


@gerak("tumpuk-kayu")
def tumpuk_kayu(obj, mulai, selesai, frame_akhir):
    """Frame 0 dimulai dengan 2 batang dasar dan 3 batang di tepi; saat dipicu, maskot menumpuknya ke sungai dan air hulu naik."""
    kayu = obj.get("kayu", [])
    air_hulu = obj.get("air_hulu")
    maskot = obj.get("maskot")

    # Set kondisi awal (frame 0..mulai-1): air masih rendah, 3 batang atas tertumpuk rapi di tepian dekat maskot (sejajar X agar tidak melayang)
    bpy.context.scene.frame_set(0)
    if air_hulu is not None:
        air_hulu.location = (-14.52, 0.0, -0.52)
        air_hulu.keyframe_insert("location", frame=0)
    for k_idx in (2, 3, 4):
        if k_idx < len(kayu):
            b = kayu[k_idx]
            b.location = (-2.6, 3.15 + (k_idx - 2) * 0.34, 1.25)
            b.rotation_euler = (math.radians(90), 0, math.radians(82))
            b.keyframe_insert("location", frame=0)
            b.keyframe_insert("rotation_euler", frame=0)

    dur = max(12, selesai - mulai)
    step = max(3, dur // 3)
    for idx, k_idx in enumerate((2, 3, 4)):
        if k_idx >= len(kayu):
            continue
        b = kayu[k_idx]
        m_i = mulai + idx * step
        s_i = selesai if idx == 2 else min(selesai, m_i + step + 2)
        z_tujuan = 0.16 + k_idx * 0.22
        ubah(b, "location", (0.0, 0.0, z_tujuan), m_i, s_i)
        ubah(b, "rotation_euler", (math.radians(90), 0, 0), m_i, s_i)

    if air_hulu is not None:
        ubah(air_hulu, "location", (-14.52, 0.0, -0.12), min(selesai - 2, mulai + 4), selesai)
    if maskot is not None:
        maskot_dorong(maskot, (-0.95, 1.92, 0.12), (-0.68, 1.72, 0.12), mulai, selesai, condong=18)
        ubah(maskot["induk"], "rotation_euler", (0, 0, math.radians(22)), mulai, selesai)
    aliran_panah("panah-sungai-awal", [(-4.2, -0.6, 0.45), (-2.2, -0.4, 0.45), (-0.8, -0.2, 0.45)], "#38BDF8", 0, frame_akhir, jumlah=2, detik_siklus=1.8, skala=0.75)


@gerak("tanggul-jebol")
def tanggul_jebol(obj, mulai, selesai, frame_akhir):
    tengah = round(mulai + (selesai - mulai) * 0.42)
    aliran_panah("panah-banjir", [(-5.0, 0.0, 0.72), (-2.4, 0.0, 0.72), (-0.4, 0.0, 0.72)], "#38BDF8", max(0, mulai - 12), selesai + 6, jumlah=3, detik_siklus=1.2, skala=1.05)
    air_hulu = obj.get("air_hulu")
    air_hilir = obj.get("air_hilir")
    maskot = obj.get("maskot")
    if maskot is not None:
        maskot_oleng(maskot, mulai, selesai, frame_akhir, sudut=16, langkah=10)
        ubah(maskot["induk"], "rotation_euler", (0, 0, math.radians(48)), mulai, selesai)
    if air_hulu is not None:
        ubah(air_hulu, "location", (-14.52, 0.0, -0.35), mulai, selesai)
    if air_hilir is not None:
        ubah(air_hilir, "location", (14.52, 0.0, -0.45), mulai, selesai)
    for i, k in enumerate(obj.get("kayu", [])):
        arah_z = (i - 2) * 16
        jatuh_roboh(k, None, 18 if i % 2 == 0 else -16, "Y", mulai + i, tengah)
        ubah(k, "location", (1.2 + i * 0.42, (i - 2) * 0.45, 0.24 + (i % 2) * 0.10), tengah, selesai)
        ubah(k, "rotation_euler", (math.radians(80 if i % 2 == 0 else 100), math.radians(14), math.radians(arah_z)), tengah, selesai)
    for i, c in enumerate(obj.get("ciprat", [])):
        tampil_pop(c, tengah, durasi=4)
        dy = (i - 5.5) * 0.34
        ubah(c, "location", (1.5 + (i % 3) * 0.35, dy, 0.95), tengah, tengah + 10)
        ubah(c, "location", (2.4 + (i % 3) * 0.45, dy * 1.15, -0.05), tengah + 10, min(frame_akhir - 1, tengah + 22))


@gerak("tekanan-tangki")
def tekanan_tangki(obj, mulai, selesai, frame_akhir):
    maskot = obj.get("maskot")
    if maskot is not None:
        ubah(maskot["induk"], "rotation_euler", (0, 0, math.radians(52)), mulai, min(frame_akhir - 1, mulai + 12))
        maskot_tunjuk(maskot, mulai, selesai, sisi="kanan", sudut_x=-78, sudut_z=10)
    pancuran = obj.get("pancuran", [])
    for idx, butir in enumerate(pancuran):
        jeda = idx * 4
        for s, b in enumerate(butir):
            tampil_pop(b, min(frame_akhir - 4, mulai + jeda + s * 2), durasi=4)


@gerak("dinding-lebar")
def dinding_lebar(obj, mulai, selesai, frame_akhir):
    kaki = obj.get("kaki_lebar")
    dinding = obj.get("dinding_tipis")
    maskot = obj.get("maskot")
    if kaki is not None:
        tampil_pop(kaki, mulai, durasi=10)
    if dinding is not None:
        ubah(dinding, "rotation_euler", (0, 0, 0), mulai, selesai)
    if maskot is not None:
        maskot_tunjuk(maskot, mulai, selesai, sisi="kanan", sudut_x=-72)


@gerak("rembes-ambles")
def rembes_ambles(obj, mulai, selesai, frame_akhir):
    tetes_meresap("rembes-air", (-1.6, 1.4), -1.52, -0.08, -1.55, mulai, frame_akhir, jumlah=18)
    aliran_panah(
        "panah-rembes",
        [(-2.4, -1.52, 0.55), (-1.2, -1.52, -0.85), (0.3, -1.52, -1.05), (1.8, -1.52, -0.25)],
        "#38BDF8",
        mulai,
        frame_akhir,
        jumlah=3,
        detik_siklus=1.8,
        skala=0.85,
    )
    kantong = obj.get("kantong_erosi")
    if kantong is not None:
        tampil_pop(kantong, mulai + 4, durasi=10)
    b = obj.get("bendungan")
    if b is not None:
        ubah(b, "location", (0.0, 1.68, -0.35), mulai + 4, selesai)
        jatuh_roboh(b, None, 8, "Y", mulai + 4, selesai)


@gerak("tancap-tirai")
def tancap_tirai(obj, mulai, selesai, frame_akhir):
    tirai = obj.get("tirai")
    if tirai is not None:
        bpy.context.scene.frame_set(0)
        tirai.location = (-0.15, -0.35, 1.35)
        tirai.keyframe_insert("location", frame=0)
        tampil_pop(tirai, mulai, durasi=5)
        ubah(tirai, "location", (-0.15, -0.35, -1.05), mulai + 3, selesai)
    b = obj.get("bendungan")
    if b is not None:
        ubah(b, "location", (0.0, 1.68, 0.0), mulai + 6, selesai)
        ubah(b, "rotation_euler", (0, 0, 0), mulai + 6, selesai)
    aliran_panah(
        "panah-tertahan",
        [(-2.6, -1.52, 0.45), (-1.4, -1.52, -0.70), (-0.55, -1.52, -0.85)],
        "#38BDF8",
        mulai,
        frame_akhir,
        jumlah=2,
        detik_siklus=1.6,
        skala=0.8,
    )


@gerak("luap-banjir")
def luap_banjir(obj, mulai, selesai, frame_akhir):
    hujan("hujan-waduk", (0.0, 0.0, 0.0), 14.0, 10.0, 7.2, 0.2, mulai, frame_akhir, jumlah=42)
    air_hulu = obj.get("air_hulu")
    if air_hulu is not None:
        ubah(air_hulu, "location", (-14.52, 0.0, 2.58), mulai, selesai)
    terjun = obj.get("air_terjun")
    if terjun is not None:
        bpy.context.scene.frame_set(mulai)
        terjun.keyframe_insert("scale", frame=mulai)
        bpy.context.scene.frame_set(mulai + 1)
        terjun.scale = (1.0, 1.0, 0.06)
        terjun.keyframe_insert("scale", frame=mulai + 1)
        ubah(terjun, "scale", (1.0, 1.0, 1.0), mulai + 2, selesai)
    for i, c in enumerate(obj.get("ciprat", [])):
        tampil_pop(c, mulai + 10 + (i % 4) * 2, durasi=5)
        ubah(c, "location", (2.4 + (i % 3) * 0.35, -2.0 + i * 0.36, 0.95), mulai + 12, min(frame_akhir - 1, mulai + 26))


@gerak("pintu-buka")
def pintu_buka(obj, mulai, selesai, frame_akhir):
    pintu = obj.get("pintu")
    if pintu is not None:
        ubah(pintu, "location", (-0.15, 1.95, 3.45), mulai, selesai)
    for i, a in enumerate(obj.get("air_pelimpah", [])):
        tampil_pop(a, min(frame_akhir - 5, mulai + 4 + i * 3), durasi=5)
    aliran_panah(
        "panah-pelimpah",
        [(-0.8, 1.95, 2.95), (0.6, 1.95, 2.65), (2.2, 1.95, 1.55), (3.8, 1.95, 0.55)],
        "#38BDF8",
        mulai + 4,
        frame_akhir,
        jumlah=3,
        detik_siklus=1.7,
        skala=0.85,
    )


@gerak("turbin-listrik")
def turbin_listrik(obj, mulai, selesai, frame_akhir):
    mobil = obj.get("mobil")
    if mobil is not None:
        ubah(mobil, "location", (0.32, 2.4, 3.50), mulai, min(frame_akhir - 1, selesai + 30))
    mat_t = obj.get("mat_turbin")
    if mat_t is not None:
        sorot_bahan(mat_t, "#38BDF8", mulai, selesai, emisi=2.2)
    turbin = obj.get("turbin")
    if turbin is not None:
        ubah(turbin, "rotation_euler", (math.radians(720), 0, 0), mulai, frame_akhir - 1)


@gerak("malam-nyala")
def malam_nyala(obj, mulai, selesai, frame_akhir):
    ubah_suasana("malam", mulai, selesai, langit_akhir=["#1B2A4A", "#0A1128"])
    mat_j = obj.get("mat_jendela_desa")
    if mat_j is not None:
        sorot_bahan(mat_j, "#FFE082", mulai, selesai, emisi=2.8)
    for l in obj.get("sorot", []):
        l.data.keyframe_insert("energy", frame=mulai)
        l.data.energy = 3200.0
        l.data.keyframe_insert("energy", frame=selesai)
