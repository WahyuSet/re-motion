# Maskot 3D blocky low-poly reusable (@okesini-id) untuk pembanding skala & peragaan analogi.
# Tinggi total ~1.70 unit pada skala 1.0, menghadap -Y (ke arah kamera depan).

import math

import bpy

from inti import bahan, engsel, ke_induk, kosong, kotak, ubah


def _bagian(nama, posisi, ukuran, hexs, induk, bevel=True):
    o = kotak(nama, posisi, ukuran, hexs, bevel=bevel)
    ke_induk(o, induk)
    return o


def bangun_maskot(
    nama="maskot",
    posisi=(0, 0, 0),
    skala=1.0,
    hadap=0.0,
    jaket="#E85D2A",
    celana="#2E5EAA",
    kaos="#FAFAFA",
    kulit="#F2C6A0",
    rambut="#4A2E1B",
    sepatu="#263238",
):
    induk = kosong((0, 0, 0))
    induk.name = nama

    # Kaki kiri & kanan (engsel di pinggul z=0.68)
    kaki = {}
    for sisi, sx in (("kiri", -0.10), ("kanan", 0.10)):
        poros = kosong((sx, 0, 0.68))
        poros.name = f"{nama}-kaki-{sisi}"
        ke_induk(poros, induk)
        _bagian(f"{nama}-paha-{sisi}", (sx, 0, 0.39), (0.14, 0.16, 0.56), celana, poros)
        _bagian(f"{nama}-sepatu-{sisi}", (sx, -0.03, 0.06), (0.15, 0.23, 0.12), sepatu, poros)
        kaki[sisi] = poros

    # Badan (kaos putih + jaket terbuka kiri-kanan-belakang + strip logo dada)
    badan = kosong((0, 0, 0.68))
    badan.name = f"{nama}-badan"
    ke_induk(badan, induk)
    _bagian(f"{nama}-kaos", (0, 0, 0.96), (0.36, 0.22, 0.54), kaos, badan)
    _bagian(f"{nama}-jaket-kiri", (-0.135, -0.01, 0.96), (0.12, 0.245, 0.55), jaket, badan)
    _bagian(f"{nama}-jaket-kanan", (0.135, -0.01, 0.96), (0.12, 0.245, 0.55), jaket, badan)
    _bagian(f"{nama}-jaket-belakang", (0, 0.075, 0.96), (0.39, 0.11, 0.55), jaket, badan)
    _bagian(f"{nama}-logo", (0, -0.116, 1.03), (0.12, 0.012, 0.05), jaket, badan, bevel=False)

    # Kepala (leher + kubus kepala + mata menghadap -Y + rambut + cepol)
    kepala = kosong((0, 0, 1.24))
    kepala.name = f"{nama}-kepala"
    ke_induk(kepala, badan)
    _bagian(f"{nama}-leher", (0, 0, 1.26), (0.11, 0.11, 0.08), kulit, kepala, bevel=False)
    _bagian(f"{nama}-wajah", (0, 0, 1.44), (0.34, 0.32, 0.34), kulit, kepala)
    for sisi, ex in (("kiri", -0.07), ("kanan", 0.07)):
        _bagian(f"{nama}-mata-{sisi}", (ex, -0.162, 1.46), (0.045, 0.015, 0.055), "#1E1E24", kepala, bevel=False)
    _bagian(f"{nama}-rambut-atas", (0, 0.01, 1.61), (0.37, 0.35, 0.10), rambut, kepala)
    _bagian(f"{nama}-rambut-belakang", (0, 0.145, 1.46), (0.36, 0.08, 0.30), rambut, kepala)
    _bagian(f"{nama}-cepol", (0, 0.19, 1.63), (0.14, 0.14, 0.13), rambut, kepala)

    # Lengan kiri & kanan (engsel di bahu z=1.18)
    lengan = {}
    tangan = {}
    for sisi, sx in (("kiri", -0.25), ("kanan", 0.25)):
        poros = kosong((sx, 0, 1.18))
        poros.name = f"{nama}-lengan-{sisi}"
        ke_induk(poros, badan)
        _bagian(f"{nama}-bahu-{sisi}", (sx, 0, 0.99), (0.12, 0.14, 0.38), jaket, poros)
        _bagian(f"{nama}-telapak-{sisi}", (sx, 0, 0.76), (0.10, 0.11, 0.11), kulit, poros)
        pegang = kosong((sx, -0.05, 0.74))
        pegang.name = f"{nama}-pegang-{sisi}"
        ke_induk(pegang, poros)
        lengan[sisi] = poros
        tangan[sisi] = pegang

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    induk.rotation_euler = (0, 0, math.radians(hadap))
    return {
        "induk": induk,
        "badan": badan,
        "kepala": kepala,
        "lengan_kiri": lengan["kiri"],
        "lengan_kanan": lengan["kanan"],
        "kaki_kiri": kaki["kiri"],
        "kaki_kanan": kaki["kanan"],
        "tangan_kiri": tangan["kiri"],
        "tangan_kanan": tangan["kanan"],
    }


def maskot_jalan(m, dari, ke, mulai, selesai, langkah=8):
    induk = m["induk"]
    induk.location = dari
    induk.keyframe_insert("location", frame=mulai)
    induk.location = ke
    induk.keyframe_insert("location", frame=selesai)

    arah = 1
    f = mulai
    while f <= selesai:
        sudut = math.radians(24 * arah) if f < selesai else 0.0
        for kunci, tanda in (("kaki_kiri", 1), ("kaki_kanan", -1), ("lengan_kiri", -0.7), ("lengan_kanan", 0.7)):
            m[kunci].rotation_euler = (sudut * tanda, 0, 0)
            m[kunci].keyframe_insert("rotation_euler", frame=f)
        f += langkah
        arah = -arah


def maskot_jatuh(m, mulai, selesai, arah=1):
    """Animasi tersandung lalu jatuh miring (*slapstick*)."""
    induk = m["induk"]
    puncak = round(mulai + (selesai - mulai) * 0.35)
    bpy.context.scene.frame_set(mulai)
    x0, y0, z0 = induk.location
    induk.keyframe_insert("location", frame=mulai)
    induk.keyframe_insert("rotation_euler", frame=mulai)
    induk.location = (x0 + 0.15 * arah, y0, z0 + 0.22)
    induk.rotation_euler = (0, math.radians(30 * arah), induk.rotation_euler.z)
    induk.keyframe_insert("location", frame=puncak)
    induk.keyframe_insert("rotation_euler", frame=puncak)
    induk.location = (x0 + 0.45 * arah, y0, z0 + 0.16)
    induk.rotation_euler = (0, math.radians(88 * arah), induk.rotation_euler.z)
    induk.keyframe_insert("location", frame=selesai)
    induk.keyframe_insert("rotation_euler", frame=selesai)
    ubah(m["lengan_kiri"], "rotation_euler", (math.radians(-110), 0, 0), mulai, puncak)
    ubah(m["lengan_kanan"], "rotation_euler", (math.radians(-110), 0, 0), mulai, puncak)


def maskot_lompat(m, mulai, selesai, jumlah=2, tinggi=0.32):
    induk = m["induk"]
    bpy.context.scene.frame_set(mulai)
    x0, y0, z0 = induk.location
    rentang = max(2, (selesai - mulai) // max(1, jumlah))
    ubah(m["lengan_kiri"], "rotation_euler", (math.radians(-135), 0, 0), mulai, mulai + 6)
    ubah(m["lengan_kanan"], "rotation_euler", (math.radians(-135), 0, 0), mulai, mulai + 6)
    for i in range(jumlah):
        f0 = mulai + i * rentang
        f1 = f0 + rentang // 2
        f2 = min(selesai, f0 + rentang)
        induk.location = (x0, y0, z0)
        induk.keyframe_insert("location", frame=f0)
        induk.location = (x0, y0, z0 + tinggi)
        induk.keyframe_insert("location", frame=f1)
        induk.location = (x0, y0, z0)
        induk.keyframe_insert("location", frame=f2)


def maskot_oleng(m, mulai, selesai, frame_akhir, sudut=18, langkah=10):
    """Maskot terhuyung-huyung saat angin kencang atau permukaan bergoyang."""
    badan = m["badan"]
    ubah(m["lengan_kiri"], "rotation_euler", (0, math.radians(55), 0), mulai, min(selesai, mulai + 8))
    ubah(m["lengan_kanan"], "rotation_euler", (0, math.radians(-55), 0), mulai, min(selesai, mulai + 8))
    badan.rotation_euler = (0, 0, 0)
    badan.keyframe_insert("rotation_euler", frame=mulai)
    f, arah = mulai + langkah, 1
    while f <= frame_akhir:
        badan.rotation_euler = (0, math.radians(sudut * arah), 0)
        badan.keyframe_insert("rotation_euler", frame=f)
        f += langkah
        arah = -arah


def maskot_angkat_tangan(m, mulai, selesai, sisi="kanan", sudut=-85, benda=None):
    kunci = f"lengan_{sisi}"
    if benda is not None:
        ke_induk(benda, m[f"tangan_{sisi}"])
    ubah(m[kunci], "rotation_euler", (math.radians(sudut), 0, 0), mulai, selesai)
