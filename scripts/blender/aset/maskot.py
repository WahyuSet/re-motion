# Maskot 3D blocky low-poly reusable (@okesini-id) untuk pembanding skala & peragaan analogi.
# Tinggi total ~1.70 unit pada skala 1.0, menghadap -Y (ke arah kamera depan).

import math

import bpy

from aset.lookdev import bahan_stylized
from inti import bahan, ke_induk, kosong, kotak, rencana, ubah


def _bahan_maskot(hexs, kasar=0.65):
    if rencana().get("lookdev") == "stylized":
        return bahan_stylized(hexs, kasar=kasar, ao=0.35)
    return bahan(hexs)


def _bagian(nama, posisi, ukuran, hexs, induk, bevel=True):
    o = kotak(nama, posisi, ukuran, hexs, bevel=bevel, bahan_obj=_bahan_maskot(hexs))
    ke_induk(o, induk)
    return o


def _paket_sendi(induk, badan, kepala, lengan, kaki, tangan):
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


def _buat_poros_sendi(nama, induk):
    """Buat hierarki Empty engsel (pinggul, badan, kepala, bahu, tangan) di ruang lokal induk."""
    badan = kosong((0, 0, 0.68))
    badan.name = f"{nama}-badan"
    ke_induk(badan, induk)

    kepala = kosong((0, 0, 1.24))
    kepala.name = f"{nama}-kepala"
    ke_induk(kepala, badan)

    kaki = {}
    for sisi, sx in (("kiri", -0.105), ("kanan", 0.105)):
        p = kosong((sx, 0, 0.68))
        p.name = f"{nama}-kaki-{sisi}"
        ke_induk(p, induk)
        kaki[sisi] = p

    lengan, tangan = {}, {}
    for sisi, sx in (("kiri", -0.255), ("kanan", 0.255)):
        p = kosong((sx, 0, 1.18))
        p.name = f"{nama}-lengan-{sisi}"
        ke_induk(p, badan)
        pegang = kosong((sx, -0.05, 0.74))
        pegang.name = f"{nama}-pegang-{sisi}"
        ke_induk(pegang, p)
        lengan[sisi] = p
        tangan[sisi] = pegang

    return badan, kepala, lengan, kaki, tangan


def pasang_sendi_maskot_glb(objek_baru, induk, nama="maskot"):
    """Pasangkan engsel sendi ke mesh terpisah dari assets/3d/maskot.glb sebelum induk ditransformasi."""
    badan, kepala, lengan, kaki, tangan = _buat_poros_sendi(nama, induk)
    bpy.context.view_layer.update()

    peta = {
        "sol-kiri": kaki["kiri"],
        "sepatu-kiri": kaki["kiri"],
        "kaki-kiri": kaki["kiri"],
        "sol-kanan": kaki["kanan"],
        "sepatu-kanan": kaki["kanan"],
        "kaki-kanan": kaki["kanan"],
        "lengan-kiri": lengan["kiri"],
        "tangan-kiri": lengan["kiri"],
        "lengan-kanan": lengan["kanan"],
        "tangan-kanan": lengan["kanan"],
        "leher": kepala,
        "kepala": kepala,
        "mata-kiri": kepala,
        "mata-kanan": kepala,
        "rambut-atas": kepala,
        "rambut-blkg": kepala,
        "cepol": kepala,
    }
    for o in objek_baru:
        if o.type != "MESH":
            continue
        dasar = o.name.split(".")[0].lower()
        ke_induk(o, peta.get(dasar, badan))

    return _paket_sendi(induk, badan, kepala, lengan, kaki, tangan)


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
    badan, kepala, lengan, kaki, tangan = _buat_poros_sendi(nama, induk)

    for sisi, sx in (("kiri", -0.105), ("kanan", 0.105)):
        _bagian(f"{nama}-paha-{sisi}", (sx, 0, 0.39), (0.14, 0.16, 0.56), celana, kaki[sisi])
        _bagian(f"{nama}-sepatu-{sisi}", (sx, -0.03, 0.06), (0.15, 0.23, 0.12), sepatu, kaki[sisi])

    _bagian(f"{nama}-kaos", (0, 0, 0.96), (0.36, 0.22, 0.54), kaos, badan)
    _bagian(f"{nama}-jaket-kiri", (-0.135, -0.01, 0.96), (0.12, 0.245, 0.55), jaket, badan)
    _bagian(f"{nama}-jaket-kanan", (0.135, -0.01, 0.96), (0.12, 0.245, 0.55), jaket, badan)
    _bagian(f"{nama}-jaket-belakang", (0, 0.075, 0.96), (0.39, 0.11, 0.55), jaket, badan)
    _bagian(f"{nama}-logo", (0, -0.116, 1.03), (0.12, 0.012, 0.05), jaket, badan, bevel=False)

    _bagian(f"{nama}-leher", (0, 0, 1.26), (0.11, 0.11, 0.08), kulit, kepala, bevel=False)
    _bagian(f"{nama}-wajah", (0, 0, 1.44), (0.34, 0.32, 0.34), kulit, kepala)
    for sisi, ex in (("kiri", -0.07), ("kanan", 0.07)):
        _bagian(f"{nama}-mata-{sisi}", (ex, -0.162, 1.46), (0.045, 0.015, 0.055), "#1E1E24", kepala, bevel=False)
    _bagian(f"{nama}-rambut-atas", (0, 0.01, 1.61), (0.37, 0.35, 0.10), rambut, kepala)
    _bagian(f"{nama}-rambut-belakang", (0, 0.145, 1.46), (0.36, 0.08, 0.30), rambut, kepala)
    _bagian(f"{nama}-cepol", (0, 0.19, 1.63), (0.14, 0.14, 0.13), rambut, kepala)

    for sisi, sx in (("kiri", -0.255), ("kanan", 0.255)):
        _bagian(f"{nama}-bahu-{sisi}", (sx, 0, 0.99), (0.12, 0.14, 0.38), jaket, lengan[sisi])
        _bagian(f"{nama}-telapak-{sisi}", (sx, 0, 0.76), (0.10, 0.11, 0.11), kulit, lengan[sisi])

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    induk.rotation_euler = (0, 0, math.radians(hadap))
    return _paket_sendi(induk, badan, kepala, lengan, kaki, tangan)


def _ayun_anggota(m, pasangan, mulai, selesai, langkah=8, amplitudo=20):
    for kunci, _ in pasangan:
        m[kunci].rotation_euler = (0.0, 0.0, 0.0)
        m[kunci].keyframe_insert("rotation_euler", frame=mulai)
    step = min(langkah, max(2, (selesai - mulai) // 2)) if selesai > mulai + 2 else langkah
    f, arah = mulai + step, 1
    while f < selesai:
        sudut = math.radians(amplitudo * arah)
        for kunci, tanda in pasangan:
            m[kunci].rotation_euler = (sudut * tanda, 0, 0)
            m[kunci].keyframe_insert("rotation_euler", frame=f)
        f += step
        arah = -arah
    for kunci, _ in pasangan:
        m[kunci].rotation_euler = (0.0, 0.0, 0.0)
        m[kunci].keyframe_insert("rotation_euler", frame=selesai)


def maskot_jalan(m, dari, ke, mulai, selesai, langkah=8):
    m["induk"].location = dari
    m["induk"].keyframe_insert("location", frame=mulai)
    ubah(m["induk"], "location", ke, mulai, selesai)
    _ayun_anggota(
        m,
        (("kaki_kiri", 1), ("kaki_kanan", -1), ("lengan_kiri", -0.7), ("lengan_kanan", 0.7)),
        mulai,
        selesai,
        langkah=langkah,
        amplitudo=24,
    )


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


def _gerak_dorong_tarik(m, dari, ke, mulai, selesai, condong, sudut_lengan, langkah=8, target=None, ke_target=None):
    """Animasi badan condong, dua lengan ke depan, langkah kaki, dan perpindahan sinkron dengan objek."""
    induk = m["induk"]
    siap = min(selesai, mulai + 6)
    induk.location = dari
    induk.keyframe_insert("location", frame=mulai)
    ubah(induk, "location", ke, mulai, selesai)
    if target is not None and ke_target is not None:
        ubah(target, "location", ke_target, mulai, selesai)

    rad_lengan = math.radians(sudut_lengan)
    for sendi, sudut in (
        (m["badan"], math.radians(condong)),
        (m["lengan_kiri"], rad_lengan),
        (m["lengan_kanan"], rad_lengan),
    ):
        ubah(sendi, "rotation_euler", (sudut, 0, 0), mulai, siap)
        sendi.rotation_euler = (sudut, 0, 0)
        sendi.keyframe_insert("rotation_euler", frame=selesai)
    _ayun_anggota(m, (("kaki_kiri", 1), ("kaki_kanan", -1)), mulai, selesai, langkah=langkah, amplitudo=20)


def maskot_dorong(m, dari, ke, mulai, selesai, langkah=8, condong=22, target=None, ke_target=None):
    """Maskot mencondongkan badan ke depan dan mendorong target dengan kedua tangan secara sinkron."""
    _gerak_dorong_tarik(m, dari, ke, mulai, selesai, condong, -90 - condong, langkah, target, ke_target)


def maskot_tarik(m, dari, ke, mulai, selesai, langkah=8, condong=-18, target=None, ke_target=None):
    """Maskot mencondongkan badan ke belakang dan menarik target secara sinkron."""
    _gerak_dorong_tarik(m, dari, ke, mulai, selesai, condong, -85 - condong, langkah, target, ke_target)


def maskot_tunjuk(m, mulai, selesai, sisi="kanan", sudut_x=-78, sudut_z=0):
    """Maskot mengangkat satu lengan menunjuk objek yang sedang dijelaskan."""
    siap = min(selesai, mulai + 8)
    ubah(m[f"lengan_{sisi}"], "rotation_euler", (math.radians(sudut_x), 0, math.radians(sudut_z)), mulai, siap)
    m[f"lengan_{sisi}"].keyframe_insert("rotation_euler", frame=selesai)


def maskot_lihat(m, yaw_derajat, pitch_derajat, mulai, selesai, balik_di=None):
    """Putar poros kepala maskot untuk menoleh/mendongak (pitch positif = mendongak, yaw positif = menoleh ke +X)."""
    kepala = m["kepala"]
    siap = min(selesai, mulai + 6)
    ubah(kepala, "rotation_euler", (math.radians(-pitch_derajat), 0.0, math.radians(yaw_derajat)), mulai, siap)
    kepala.keyframe_insert("rotation_euler", frame=selesai)
    if balik_di is not None and balik_di > selesai:
        ubah(kepala, "rotation_euler", (0.0, 0.0, 0.0), selesai, balik_di)


def maskot_angguk(m, mulai, selesai, jumlah=2, sudut=16):
    """Maskot menganggukkan kepala dengan ritme natural."""
    kepala = m["kepala"]
    bpy.context.scene.frame_set(mulai)
    r0 = tuple(kepala.rotation_euler)
    kepala.keyframe_insert("rotation_euler", frame=mulai)
    rentang = max(4, (selesai - mulai) // max(1, jumlah))
    for i in range(jumlah):
        f0 = mulai + i * rentang
        f1 = f0 + rentang // 2
        f2 = min(selesai, f0 + rentang)
        kepala.rotation_euler = r0
        kepala.keyframe_insert("rotation_euler", frame=f0)
        kepala.rotation_euler = (r0[0] + math.radians(sudut), r0[1], r0[2])
        kepala.keyframe_insert("rotation_euler", frame=f1)
        kepala.rotation_euler = r0
        kepala.keyframe_insert("rotation_euler", frame=f2)


def maskot_kaget(m, mulai, selesai, mundur=0.35):
    """Reaksi terkejut: lengan naik defensif, badan condong mundur, kepala mendongak, langkah mundur pendek."""
    siap = min(selesai, mulai + 7)
    induk = m["induk"]
    bpy.context.scene.frame_set(mulai)
    x0, y0, z0 = induk.location
    hadap = induk.rotation_euler.z
    # Arah hadap lokal maskot adalah -Y, jadi mundur sepanjang +Y lokal = (-sin(z), cos(z)).
    bx = x0 - math.sin(hadap) * mundur
    by = y0 + math.cos(hadap) * mundur
    ubah(induk, "location", (bx, by, z0), mulai, selesai)
    ubah(m["badan"], "rotation_euler", (math.radians(-10), 0.0, 0.0), mulai, siap)
    ubah(m["kepala"], "rotation_euler", (math.radians(-12), 0.0, 0.0), mulai, siap)
    ubah(m["lengan_kiri"], "rotation_euler", (math.radians(-115), math.radians(18), 0.0), mulai, siap)
    ubah(m["lengan_kanan"], "rotation_euler", (math.radians(-115), math.radians(-18), 0.0), mulai, siap)


def maskot_sorak(m, mulai, selesai):
    """Pose selebrasi kedua lengan terangkat tinggi dan kepala mendongak senang."""
    siap = min(selesai, mulai + 8)
    ubah(m["lengan_kiri"], "rotation_euler", (math.radians(-152), math.radians(14), 0.0), mulai, siap)
    ubah(m["lengan_kanan"], "rotation_euler", (math.radians(-152), math.radians(-14), 0.0), mulai, siap)
    ubah(m["kepala"], "rotation_euler", (math.radians(-10), 0.0, 0.0), mulai, siap)
    m["lengan_kiri"].keyframe_insert("rotation_euler", frame=selesai)
    m["lengan_kanan"].keyframe_insert("rotation_euler", frame=selesai)


def maskot_idle(m, mulai, frame_akhir, siklus=45, sudut=1.8):
    """Gerak napas/ayun badan super halus agar maskot tidak membeku seperti patung."""
    badan = m["badan"]
    setengah = max(8, siklus // 2)
    bpy.context.scene.frame_set(mulai)
    r0 = tuple(badan.rotation_euler)
    badan.keyframe_insert("rotation_euler", frame=mulai)
    f, arah = mulai + setengah, 1
    while f <= frame_akhir:
        badan.rotation_euler = (r0[0] + math.radians(sudut * arah), r0[1], r0[2])
        badan.keyframe_insert("rotation_euler", frame=f)
        f += setengah
        arah = -arah


def maskot_pegang_benda(m, benda, mulai, sisi="kanan", sudut_lengan=-75, lepas_di=None, posisi_lepas=None, durasi_lepas=6):
    """Menempelkan benda ke tangan maskot memakai constraint CHILD_OF agar tidak melayang sendiri.

    Catatan: `CHILD_OF` mempertahankan offset saat frame `mulai`, jadi pastikan `benda`
    sudah berada di dekat tangan maskot pada frame `mulai`.
    """
    tangan = m[f"tangan_{sisi}"]
    lengan = m[f"lengan_{sisi}"]
    ubah(lengan, "rotation_euler", (math.radians(sudut_lengan), 0, 0), max(0, mulai - 6), mulai)

    bpy.context.scene.frame_set(mulai)
    bpy.context.view_layer.update()
    c = benda.constraints.new("CHILD_OF")
    c.target = tangan
    c.inverse_matrix = tangan.matrix_world.inverted()
    if mulai > 0:
        c.influence = 0.0
        c.keyframe_insert("influence", frame=mulai - 1)
    c.influence = 1.0
    c.keyframe_insert("influence", frame=mulai)
    if lepas_di is not None:
        f_tahan = max(mulai, lepas_di - 1)
        c.influence = 1.0
        c.keyframe_insert("influence", frame=f_tahan)
        bpy.context.scene.frame_set(f_tahan)
        bpy.context.view_layer.update()
        loc_lepas, rot_lepas, _ = benda.matrix_world.copy().decompose()
        mode_rot = benda.rotation_mode if benda.rotation_mode != "QUATERNION" else "XYZ"
        euler_lepas = rot_lepas.to_euler(mode_rot)

        c.influence = 0.0
        c.keyframe_insert("influence", frame=lepas_di)
        benda.keyframe_insert("location", frame=f_tahan)
        benda.keyframe_insert("rotation_euler", frame=f_tahan)
        benda.location = loc_lepas
        benda.rotation_euler = euler_lepas
        benda.keyframe_insert("location", frame=lepas_di)
        benda.keyframe_insert("rotation_euler", frame=lepas_di)
        if posisi_lepas is not None:
            akhir_lepas = lepas_di + max(1, durasi_lepas)
            benda.location = posisi_lepas
            benda.keyframe_insert("location", frame=akhir_lepas)
