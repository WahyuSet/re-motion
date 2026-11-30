# Set progresif stylized "Bikin Jembatan dari Nol" (Look-Dev AgX + AO + 3-Point Lighting + Aset .glb).
# Mendukung sudut 3/4 diagonal, close-up analogi penggaris & profil huruf I, serta cutaway 3/4 lumpur.

import math

import bpy

from aset.efek import angin, jatuh_roboh, lentur, puntir, sorot_bahan
from aset.impor import impor_glb
from aset.lookdev import aktifkan_panggung_stylized, bahan_air, bahan_stylized, bukit_organik, permukaan_jalan
from aset.properti import balok_i, rangka_segitiga
from inti import (
    bahan_logam,
    bola,
    gerak,
    ke_induk,
    kosong,
    kotak,
    kotak_lentur,
    lampu_sorot,
    pakai_lingkungan,
    rencana,
    sembunyi,
    silinder,
    silinder_antara,
    tampil_pop,
    ubah,
    ubah_suasana,
)

WARNA_KABUT = "#E8EEF2"
KABUT = (WARNA_KABUT, 24.0, 72.0)
KUNING_SOROT = "#FFD54F"

LEBAR_GAP = {
    "bambu": 2.4,
    "gelagar": 4.2,
    "pilar": 4.8,
    "kabel": 6.8,
    "pengaku": 6.8,
    "selesai": 6.8,
    "analogi": 0.0,
}


def _dunia_permukaan(tahap):
    gap = LEBAR_GAP[tahap]
    z_dek = 2.6 if tahap in ("kabel", "pengaku", "selesai") else 0.25

    mat_rumput = bahan_stylized("#73A942", kasar=0.78, ao=0.38, noise=10.0, bump=0.05, kabut=KABUT)
    mat_tebing = bahan_stylized("#8C6D53", kasar=0.84, ao=0.42, noise=12.0, bump=0.06, kabut=KABUT)
    mat_dasar = bahan_stylized("#2D5670", kasar=0.85, ao=0.30, kabut=KABUT)
    mat_air = bahan_air("#1D84C4", alfa=0.78, riak=14.0, kekuatan=0.075, kabut=KABUT)

    # Dasar sungai/selat luas & permukaan air reflektif memanjang ke depan (-Y) dan belakang (+Y)
    kotak("dasar-air", (0, 6.0, -2.2), (gap * 2 + 12.0, 66.0, 1.2), "#2D5670", bevel=False, bahan_obj=mat_dasar)
    kotak("air-permukaan", (0, 6.0, -0.38), (gap * 2 + 4.0, 66.0, 0.36), "#1D84C4", bevel=False, bahan_obj=mat_air)

    # Daratan kiri & kanan memanjang luas sehingga tidak ada tepi melayang / blok abu-abu kosong di layar 9:16
    tinggi_tepi = z_dek + 1.8
    z_tepi = z_dek - tinggi_tepi * 0.5
    for sisi in (-1, 1):
        x_tepi = sisi * (gap + 11.0)
        kotak(f"daratan-tanah-{sisi}", (x_tepi, 6.0, z_tepi - 0.12), (22.0, 66.0, tinggi_tepi), "#8C6D53", bevel=False, bahan_obj=mat_tebing)
        kotak(f"daratan-rumput-{sisi}", (x_tepi, 6.0, z_dek - 0.14), (22.0, 66.0, 0.28), "#73A942", bevel=False, bahan_obj=mat_rumput)
        # Jalan pendekatan bermarka di kedua tepi daratan
        permukaan_jalan(f"jalan-tepi-{sisi}", 14.0, 2.2, (sisi * (gap + 7.1), 0.0, z_dek + 0.02), segmen=4, pagar=False)

    if pakai_lingkungan():
        # Bukit organik bertingkat dengan kabut jarak jauh
        bukit_organik("bukit-1", (-16.0, 26.0, z_dek - 0.6), radius_x=14.0, radius_y=11.0, tinggi=6.5, hexs="#7CB342", kabut=KABUT, seed=1)
        bukit_organik("bukit-2", (15.0, 30.0, z_dek - 0.6), radius_x=16.0, radius_y=12.0, tinggi=7.4, hexs="#689F38", kabut=KABUT, seed=3)
        bukit_organik("bukit-3", (1.0, 40.0, z_dek - 0.8), radius_x=20.0, radius_y=12.0, tinggi=8.8, hexs="#8BC34A", kabut=KABUT, seed=5)

        # Rumah kampung & rumpun pohon .glb dari assets/3d/
        impor_glb("rumah-kiri-1", "rumah.glb", posisi=(-(gap + 4.4), 5.2, z_dek), skala=0.95, rotasi=(0, 0, -18))
        impor_glb("rumah-kanan-1", "rumah.glb", posisi=(gap + 4.6, 5.8, z_dek), skala=0.90, rotasi=(0, 0, 22))
        for i, (px, py, sc) in enumerate((
            (-(gap + 2.4), 3.6, 0.95),
            (-(gap + 6.6), 3.2, 1.12),
            (-(gap + 3.0), -3.8, 0.88),
            (gap + 2.5, 3.8, 1.05),
            (gap + 6.2, 4.2, 0.92),
            (gap + 3.1, -4.0, 0.85),
        )):
            impor_glb(f"pohon-{i}", "pohon.glb", posisi=(px, py, z_dek), skala=sc, rotasi=(0, 0, i * 47))

    return gap, z_dek


def _dunia_cutaway_pilar(gap, z_dek):
    """Penampang cutaway 3/4 khusus tahap pilar & tiang pancang (bidang potong depan di y = -1.35)."""
    mat_rumput = bahan_stylized("#73A942", kasar=0.78, ao=0.38, noise=10.0, bump=0.05)
    mat_tanah = bahan_stylized("#8C6D53", kasar=0.84, ao=0.42, noise=14.0, bump=0.06)
    mat_lumpur = bahan_stylized("#5B3F31", kasar=0.86, ao=0.45, noise=16.0, bump=0.08)
    mat_keras = bahan_stylized("#475863", kasar=0.80, ao=0.40, noise=12.0, bump=0.07)
    mat_air = bahan_air("#1D84C4", alfa=0.70, riak=12.0, kekuatan=0.07)

    # Bidang potong depan di y = -1.35 -> menjorok ke belakang sampai y = 26
    kotak("tanah-keras", (0, 12.0, -7.8), (42.0, 26.7, 10.8), "#475863", bevel=False, bahan_obj=mat_keras)
    kotak("lapisan-lumpur", (0, 12.0, -1.55), (gap * 2 + 1.4, 26.7, 1.75), "#5B3F31", bevel=False, bahan_obj=mat_lumpur)
    kotak("air-cutaway", (0, 12.0, -0.38), (gap * 2 + 0.6, 26.6, 0.60), "#1D84C4", bevel=False, bahan_obj=mat_air)

    tinggi_tepi = z_dek + 2.45
    z_tepi = z_dek - tinggi_tepi * 0.5
    for sisi in (-1, 1):
        x_tepi = sisi * (gap + 6.0)
        kotak(f"tepi-tanah-{sisi}", (x_tepi, 12.0, z_tepi), (12.0, 26.7, tinggi_tepi), "#8C6D53", bevel=False, bahan_obj=mat_tanah)
        kotak(f"tepi-rumput-{sisi}", (x_tepi, 12.0, z_dek - 0.12), (12.0, 26.7, 0.24), "#73A942", bevel=False, bahan_obj=mat_rumput)

    if pakai_lingkungan():
        bukit_organik("bukit-c1", (-11.0, 22.0, z_dek - 0.5), radius_x=11.0, radius_y=8.0, tinggi=4.5, hexs="#7CB342", kabut=KABUT, seed=2)
        bukit_organik("bukit-c2", (10.0, 24.0, z_dek - 0.5), radius_x=12.0, radius_y=9.0, tinggi=5.0, hexs="#689F38", kabut=KABUT, seed=4)
        impor_glb("rumah-c", "rumah.glb", posisi=(-(gap + 3.2), 3.6, z_dek), skala=0.85, rotasi=(0, 0, -14))
        impor_glb("pohon-c1", "pohon.glb", posisi=(gap + 2.4, 2.8, z_dek), skala=0.95)


def _bangun_bambu(gap, z_dek):
    mat_bambu = bahan_stylized("#689F38", kasar=0.58, ao=0.35, noise=8.0, bump=0.04)
    # Setiap batang bambu dipecah jadi 2 ruas kiri/kanan agar saat patah benar-benar terbelah dua!
    ruas_kiri = []
    ruas_kanan = []
    panjang_sisi = gap + 0.5
    for sy in (-0.36, 0.36):
        kiri = kotak_lentur(f"bambu-kiri-{sy}", (-panjang_sisi * 0.5, sy, z_dek + 0.08), (panjang_sisi, 0.16, 0.15), "#689F38", segmen=8, bahan_obj=mat_bambu)
        kanan = kotak_lentur(f"bambu-kanan-{sy}", (panjang_sisi * 0.5, sy, z_dek + 0.08), (panjang_sisi, 0.16, 0.15), "#689F38", segmen=8, bahan_obj=mat_bambu)
        ruas_kiri.append(kiri)
        ruas_kanan.append(kanan)

    motor = impor_glb("motor-warga", "motor.glb", posisi=(-(gap + 1.8), 0.0, z_dek + 0.10), skala=1.0)
    maskot = impor_glb("maskot", "maskot.glb", posisi=(gap + 0.55, -1.0, z_dek), skala=0.95, rotasi=(0, 0, -28))

    # Partikel cipratan air tersembunyi sampai motor nyemplung
    mat_ciprat = bahan_stylized("#E0F2FE", kasar=0.2, ao=0.1, emisi=0.15)
    ciprat = []
    for i in range(10):
        c = bola(f"ciprat-{i}", (0.2, 0.0, -0.25), 0.11, "#E0F2FE", subdivisi=1, bahan_obj=mat_ciprat)
        sembunyi(c)
        ciprat.append(c)
    return {"ruas_kiri": ruas_kiri, "ruas_kanan": ruas_kanan, "motor": motor, "maskot": maskot, "ciprat": ciprat, "gap": gap, "z_dek": z_dek}


def _bangun_analogi():
    """Shot makro khusus analogi: maskot + penggaris tidur (melengkung) vs berdiri + penampang balok huruf I besar."""
    mat_meja = bahan_stylized("#EFE7D8", kasar=0.72, ao=0.35, noise=6.0, bump=0.02)
    kotak("meja-studio", (0, 1.0, -0.25), (18.0, 16.0, 0.5), "#EFE7D8", bevel=False, bahan_obj=mat_meja)

    # Maskot stylized berdiri di kiri-belakang menghadap kamera
    maskot = impor_glb("maskot-analogi", "maskot.glb", posisi=(-1.15, 0.85, 0.0), skala=1.05, rotasi=(0, 0, 16))

    # Penggaris kuning besar melintang di depan (bisa dilenturkan saat tidur lalu diputar berdiri)
    mat_penggaris = bahan_stylized("#FACC15", kasar=0.38, ao=0.30)
    penggaris = kotak_lentur("penggaris-besar", (-0.85, -0.35, 0.55), (2.2, 0.42, 0.06), "#FACC15", segmen=18, bahan_obj=mat_penggaris)

    # Penampang balok baja huruf I besar di kanan-depan, diputar 68° agar bentuk huruf "I" langsung terbaca jelas!
    balok_besar = balok_i("balok-i-hero", (1.15, -0.30, 0.72), 2.4, 1.05, 0.78, tebal=0.16, hexs="#475569", segmen=10, logam=True)
    balok_besar.rotation_euler = (0, 0, math.radians(74))
    # Ganti material ke stylized logam ber-AO agar bevel/flens huruf I super tajam
    balok_besar.data.materials[0] = bahan_stylized("#475569", kasar=0.32, logam=0.72, ao=0.45)

    # Penopang kecil di bawah penggaris
    mat_tumpu = bahan_stylized("#94A3B8", kasar=0.55, ao=0.4)
    for dx in (-1.75, 0.05):
        kotak(f"tumpu-{dx}", (dx, -0.35, 0.25), (0.22, 0.46, 0.50), "#94A3B8", bahan_obj=mat_tumpu)

    return {"maskot": maskot, "penggaris": penggaris, "balok_besar": balok_besar}


def _bangun_gelagar(gap, z_dek):
    gelagar = balok_i("gelagar-i", (0, 0, z_dek - 0.10), gap * 2 + 0.9, 0.48, 0.42, tebal=0.07, hexs="#546E7A", segmen=18)
    gelagar.data.materials[0] = bahan_stylized("#546E7A", kasar=0.34, logam=0.72, ao=0.42)
    jalan = permukaan_jalan("jalan-gelagar", gap * 2 + 0.9, 2.1, (0, 0, z_dek + 0.22), segmen=18)
    maskot = impor_glb("maskot", "maskot.glb", posisi=(-(gap + 1.2), -1.65, z_dek), skala=0.95, rotasi=(0, 0, 24))
    mobil = impor_glb("mobil-uji", "mobil.glb", posisi=(-2.0, -0.45, z_dek + 0.34), skala=0.82, warna_bodi="#E53935")
    return {"gelagar": gelagar, "lantai": jalan["dek"], "maskot": maskot, "mobil": mobil}


def _bangun_pilar(gap, z_dek):
    _dunia_cutaway_pilar(gap, z_dek)
    induk_dek = kosong((0, 0.2, z_dek + 0.14))
    induk_dek.name = "induk-dek-pilar"
    gelagar = balok_i("gelagar-pilar", (0, 0.2, z_dek - 0.12), gap * 2 + 1.0, 0.42, 0.40, tebal=0.07, hexs="#546E7A", segmen=12)
    gelagar.data.materials[0] = bahan_stylized("#546E7A", kasar=0.35, logam=0.70, ao=0.42)
    jalan = permukaan_jalan("jalan-pilar", gap * 2 + 1.0, 2.2, (0, 0.2, z_dek + 0.20), segmen=12)
    ke_induk(gelagar, induk_dek)
    ke_induk(jalan["induk"], induk_dek)

    mat_beton = bahan_stylized("#D5DCE2", kasar=0.72, ao=0.45, noise=10.0, bump=0.04)
    induk_pilar = kosong((0, -0.35, -0.70))
    induk_pilar.name = "induk-pilar"
    tiang = kotak("pilar-beton", (0, 0.0, (z_dek - 0.12 - 0.70) * 0.5), (0.85, 1.45, z_dek + 0.62), "#D5DCE2", bahan_obj=mat_beton)
    kepala = kotak("kepala-pilar", (0, 0.0, z_dek - 0.26), (1.35, 1.65, 0.28), "#B8C4CE", bahan_obj=mat_beton)
    ke_induk(tiang, induk_pilar)
    ke_induk(kepala, induk_pilar)

    # 3 tiang pancang besar tepat di bidang cutaway depan (y = -1.30) agar menembus lumpur sampai tanah keras dengan jelas
    pancang = []
    mat_pancang = bahan_stylized("#EEF2F6", kasar=0.42, logam=0.35, ao=0.40)
    for px in (-0.36, 0.0, 0.36):
        p = silinder(f"pancang-{px}", (px, -1.26, -2.20), 0.13, 3.25, "#EEF2F6", sisi=14, bahan_obj=mat_pancang)
        sembunyi(p)
        pancang.append(p)

    impor_glb("mobil-pilar", "mobil.glb", posisi=(-1.6, 0.65, z_dek + 0.32), skala=0.78, warna_bodi="#2563EB")
    return {"induk_dek": induk_dek, "induk_pilar": induk_pilar, "pancang": pancang, "z_dek": z_dek}


def _bangun_menara(nama, x, z_dek, tinggi_menara=5.2):
    mat_menara = bahan_stylized("#EEF2F6", kasar=0.60, ao=0.42, noise=8.0, bump=0.03)
    mat_aksen = bahan_stylized("#CBD5E1", kasar=0.58, ao=0.45)
    induk = kosong((x, 0, z_dek - 0.1))
    induk.name = nama
    z_bawah = -1.2
    tinggi_total = (z_dek + tinggi_menara) - z_bawah
    zc = (z_bawah + z_dek + tinggi_menara) * 0.5
    # Pondasi kaki menara di air
    ke_induk(kotak(f"{nama}-pier", (x, 0, -0.35), (1.35, 2.75, 1.25), "#94A3B8", bahan_obj=mat_aksen), induk)
    for sy in (-1.12, 1.12):
        ke_induk(kotak(f"{nama}-kaki-{sy}", (x, sy, zc), (0.58, 0.44, tinggi_total), "#EEF2F6", bahan_obj=mat_menara), induk)
    for zp in (z_dek + 1.8, z_dek + tinggi_menara - 0.45):
        ke_induk(kotak(f"{nama}-palang-{zp}", (x, 0, zp), (0.48, 2.45, 0.36), "#CBD5E1", bahan_obj=mat_aksen), induk)
    return induk


def _bangun_kabel(gap, z_dek, tahap):
    x_menara = 4.2
    z_puncak = z_dek + 4.85
    jalan = permukaan_jalan("jalan-kabel", gap * 2 + 1.8, 2.35, (0, 0, z_dek + 0.10), segmen=20, pagar=True)
    lantai = jalan["dek"]

    menara_kiri = _bangun_menara("menara-kiri", -x_menara, z_dek)
    menara_kanan = _bangun_menara("menara-kanan", x_menara, z_dek)

    mat_kabel_dalam = bahan_logam("#CBD5E1", kasar=0.28, logam=0.72, unik=True)
    kabel_dalam = []
    for sisi, induk_m in ((-1, menara_kiri), (1, menara_kanan)):
        xm = sisi * x_menara
        for sy in (-1.05, 1.05):
            for idx, dx in enumerate((1.0, 2.0, 3.0, 3.9)):
                zp = z_puncak - idx * 0.28
                k = silinder_antara(f"kabel-d-{sisi}-{sy}-{dx}", (xm, sy, zp), (xm - sisi * dx, sy, z_dek + 0.25), 0.036, "#CBD5E1", sisi=8, bahan_obj=mat_kabel_dalam)
                ke_induk(k, induk_m)
                kabel_dalam.append(k)

    mat_kabel_luar = bahan_logam("#E2E8F0", kasar=0.28, logam=0.72)
    kabel_luar = []
    for sisi, induk_m in ((-1, menara_kiri), (1, menara_kanan)):
        xm = sisi * x_menara
        for sy in (-1.05, 1.05):
            for idx, dx in enumerate((1.0, 2.0, 3.0)):
                zp = z_puncak - idx * 0.30
                k = silinder_antara(f"kabel-l-{sisi}-{sy}-{dx}", (xm, sy, zp), (xm + sisi * dx, sy, z_dek + 0.25), 0.036, "#E2E8F0", sisi=8, bahan_obj=mat_kabel_luar)
                if tahap == "kabel":
                    sembunyi(k)
                kabel_luar.append(k)

    # Kendaraan .glb beraneka warna yang melaju nyata di atas 2 jalur jalan!
    mobil = [
        impor_glb("mobil-1", "mobil.glb", posisi=(-4.8, -0.48, z_dek + 0.22), skala=0.68, warna_bodi="#E53935"),
        impor_glb("mobil-2", "mobil.glb", posisi=(-0.8, -0.48, z_dek + 0.22), skala=0.68, warna_bodi="#F59E0B"),
        impor_glb("truk-1", "truk.glb", posisi=(3.8, 0.48, z_dek + 0.22), skala=0.64, rotasi=(0, 0, 180), warna_bodi="#2563EB"),
        impor_glb("mobil-3", "mobil.glb", posisi=(-1.6, 0.48, z_dek + 0.22), skala=0.68, rotasi=(0, 0, 180), warna_bodi="#16A34A"),
    ]
    # Kapal kontainer .glb melaju menyusuri selat di bawah jembatan (sepanjang Y, melintasi X=0.4)
    kapal = impor_glb("kapal-kargo", "kapal.glb", posisi=(0.4, -5.4, -0.52), skala=0.92, rotasi=(0, 0, 90))

    rangka = None
    maskot = None
    sorot = []
    if tahap in ("pengaku", "selesai"):
        rangka = rangka_segitiga("rangka-pengaku", -(gap + 0.4), gap + 0.4, 0.0, z_dek - 0.85, 0.82, segmen=12, radius=0.048, hexs="#475569", lebar_y=1.9)
        if tahap == "pengaku":
            sembunyi(rangka)
        maskot = impor_glb("maskot-dek", "maskot.glb", posisi=(0.8, -0.96, z_dek + 0.34), skala=0.78, rotasi=(0, 0, -24))
        for sisi in (-1, 1):
            l = lampu_sorot(f"sorot-{sisi}", (sisi * x_menara, -1.8, z_puncak + 0.3), (0, 0, z_dek + 0.3), energi=0.0, hexs="#FFF59D", sudut=70)
            sorot.append(l)

    return {
        "lantai": lantai,
        "menara_kiri": menara_kiri,
        "menara_kanan": menara_kanan,
        "mat_kabel_dalam": mat_kabel_dalam,
        "kabel_luar": kabel_luar,
        "mobil": mobil,
        "kapal": kapal,
        "rangka": rangka,
        "maskot": maskot,
        "sorot": sorot,
        "z_dek": z_dek,
    }


def bangun(isi):
    tahap = isi["tahap"]
    suasana = rencana().get("suasana", "siang")
    aktifkan_panggung_stylized(suasana)

    if tahap == "analogi":
        data = _bangun_analogi()
    elif tahap == "pilar":
        data = _bangun_pilar(LEBAR_GAP[tahap], 0.25)
    else:
        gap, z_dek = _dunia_permukaan(tahap)
        if tahap == "bambu":
            data = _bangun_bambu(gap, z_dek)
        elif tahap == "gelagar":
            data = _bangun_gelagar(gap, z_dek)
        else:
            data = _bangun_kabel(gap, z_dek, tahap)
    data["tahap"] = tahap
    return data


@gerak("bambu-patah")
def bambu_patah(obj, mulai, selesai, frame_akhir):
    tengah = round(mulai + (selesai - mulai) * 0.45)
    motor = obj["motor"]
    z0 = obj["z_dek"] + 0.10
    ubah(motor, "location", (0.0, 0.0, z0), mulai, tengah)
    # Dua ruas bambu patah mengayun ke bawah di tengah!
    gap = obj["gap"]
    for b in obj["ruas_kiri"]:
        jatuh_roboh(b, (-gap, b.location.y, z0), 34, "Y", tengah - 2, selesai)
    for b in obj["ruas_kanan"]:
        jatuh_roboh(b, (gap, b.location.y, z0), -34, "Y", tengah - 2, selesai)
    ubah(motor, "location", (0.25, 0.0, -0.58), tengah, selesai)
    ubah(motor, "rotation_euler", (0, math.radians(55), 0), tengah, selesai)
    # Cipratan air menyembur saat motor masuk air
    for i, c in enumerate(obj["ciprat"]):
        sudut = (i / len(obj["ciprat"])) * math.tau
        tampil_pop(c, tengah + 4, durasi=4)
        ubah(c, "location", (0.2 + math.cos(sudut) * 0.9, math.sin(sudut) * 0.9, 0.55), tengah + 4, tengah + 14)
        ubah(c, "location", (0.2 + math.cos(sudut) * 1.3, math.sin(sudut) * 1.3, -0.35), tengah + 14, min(frame_akhir - 1, tengah + 26))


@gerak("penggaris-tekuk")
def penggaris_tekuk(obj, mulai, selesai, frame_akhir):
    tengah = round(mulai + (selesai - mulai) * 0.55)
    p = obj["penggaris"]
    lentur(p, 36, mulai, tengah, balik_di=selesai)
    ubah(p, "rotation_euler", (math.radians(90), 0, 0), tengah + 2, selesai)


@gerak("gelagar-lentur")
def gelagar_lentur(obj, mulai, selesai, frame_akhir):
    lentur(obj["gelagar"], 22, mulai, selesai)
    lentur(obj["lantai"], 22, mulai, selesai)
    if "mobil" in obj:
        ubah(obj["mobil"], "location", (2.4, -0.45, obj["mobil"].location.z), mulai, selesai)


@gerak("pilar-ambles")
def pilar_ambles(obj, mulai, selesai, frame_akhir):
    pilar = obj["induk_pilar"]
    ubah(pilar, "location", (0, -0.35, -1.45), mulai, selesai)
    jatuh_roboh(pilar, None, 15, "Y", mulai, selesai)
    ubah(obj["induk_dek"], "rotation_euler", (0, math.radians(8), 0), mulai, selesai)


@gerak("pasang-pancang")
def pasang_pancang(obj, mulai, selesai, frame_akhir):
    for i, p in enumerate(obj["pancang"]):
        tampil_pop(p, mulai + i * 3, durasi=8)
    ubah(obj["induk_pilar"], "location", (0, -0.35, -0.70), mulai, selesai)
    ubah(obj["induk_pilar"], "rotation_euler", (0, 0, 0), mulai, selesai)
    ubah(obj["induk_dek"], "rotation_euler", (0, 0, 0), mulai, selesai)


@gerak("kapal-lewat")
def kapal_lewat(obj, mulai, selesai, frame_akhir):
    ubah(obj["kapal"], "location", (0.4, 7.5, -0.52), mulai, selesai)
    # Mobil di atas jembatan ikut melaju aktif
    for i, m in enumerate(obj["mobil"]):
        arah = 1 if i < 2 else -1
        ubah(m, "location", (m.location.x + arah * 5.2, m.location.y, m.location.z), mulai, selesai)


@gerak("menara-ketarik")
def menara_ketarik(obj, mulai, selesai, frame_akhir):
    sorot_bahan(obj["mat_kabel_dalam"], KUNING_SOROT, mulai, selesai, emisi=1.8)
    ubah(obj["menara_kiri"], "rotation_euler", (0, math.radians(9), 0), mulai, selesai)
    ubah(obj["menara_kanan"], "rotation_euler", (0, math.radians(-9), 0), mulai, selesai)
    lentur(obj["lantai"], 16, mulai, selesai)


@gerak("kabel-seimbang")
def kabel_seimbang(obj, mulai, selesai, frame_akhir):
    for i, k in enumerate(obj["kabel_luar"]):
        tampil_pop(k, mulai + (i % 3) * 3, durasi=8)
    ubah(obj["menara_kiri"], "rotation_euler", (0, 0, 0), mulai, selesai)
    ubah(obj["menara_kanan"], "rotation_euler", (0, 0, 0), mulai, selesai)


@gerak("angin-puntir")
def angin_puntir(obj, mulai, selesai, frame_akhir):
    angin("hembusan-angin", (0, -0.6, obj["z_dek"] + 1.2), 16.0, 3.0, mulai, frame_akhir, arah=1, jumlah=12)
    puntir(obj["lantai"], 14, mulai, selesai, frame_akhir, sumbu="X", siklus=24)
    if obj["maskot"] is not None:
        m = obj["maskot"]
        f, arah = mulai, 1
        while f <= frame_akhir:
            m.rotation_euler = (0, math.radians(16 * arah), math.radians(-24))
            m.keyframe_insert("rotation_euler", frame=f)
            f += 10
            arah = -arah


@gerak("pasang-rangka")
def pasang_rangka(obj, mulai, selesai, frame_akhir):
    if obj["rangka"] is not None:
        tampil_pop(obj["rangka"], mulai, durasi=10)


@gerak("malam-nyala")
def malam_nyala(obj, mulai, selesai, frame_akhir):
    ubah_suasana("malam", mulai, selesai, langit_akhir=["#1B2A4A", "#0A1128"])
    for l in obj["sorot"]:
        l.data.keyframe_insert("energy", frame=mulai)
        l.data.energy = 3200.0
        l.data.keyframe_insert("energy", frame=selesai)
