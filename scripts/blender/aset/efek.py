# Efek animasi fisika, deformasi, cuaca, dan sorotan 100% deterministik untuk set 3D.

import math
import random

import bpy

import inti
from inti import bahan, bola, engsel, kotak, panah, rencana, sembunyi, silinder, tampil, target_kamera, ubah, warna


def aliran_panah(nama, titik, hexs, mulai, frame_akhir, jumlah=3, detik_siklus=2.0, skala=1.0):
    """Panah 3D mengalir berulang menyusuri `titik` di bidang XZ."""
    siklus = max(12, round(rencana()["fps"] * detik_siklus))
    seg = len(titik) - 1
    for k in range(jumlah):
        p = panah(f"{nama}-{k}", hexs, skala)
        f = mulai + k * siklus // jumlah
        while f < frame_akhir + siklus:
            for i, q in enumerate(titik):
                fi = f + round((siklus - 2) * i / seg)
                a, b = (titik[i], titik[i + 1]) if i < seg else (titik[i - 1], titik[i])
                p.location = q
                p.rotation_euler = (0, -math.atan2(b[2] - a[2], b[0] - a[0]), 0)
                p.scale = (0.001,) * 3 if i in (0, seg) else (1, 1, 1)
                for jalur in ("location", "rotation_euler", "scale"):
                    p.keyframe_insert(jalur, frame=fi)
                if i in (0, seg):
                    p.scale = (1, 1, 1)
                    p.keyframe_insert("scale", frame=fi + (6 if i == 0 else -6))
            f += siklus


def lentur(o, sudut_derajat, mulai, selesai, sumbu="Z", balik_di=None, bidang_xz=True):
    """Deformasi lengkung (`SIMPLE_DEFORM` BEND) ter-keyframe.
    Jika `bidang_xz=True` (default untuk balok horizontal sepanjang X), memakai origin terputar 90° di X
    dengan sumbu Z agar balok melendut mulus ke bawah/atas di bidang XZ.
    """
    mod = o.modifiers.new(f"lentur-{mulai}", "SIMPLE_DEFORM")
    mod.deform_method = "BEND"
    if bidang_xz:
        bpy.ops.object.empty_add(location=o.location, rotation=(math.radians(90), 0, 0))
        asal = bpy.context.active_object
        asal.name = f"{o.name}-poros-lentur-{mulai}"
        asal.parent = o
        asal.matrix_parent_inverse = o.matrix_world.inverted()
        mod.origin = asal
        mod.deform_axis = "Z"
    else:
        mod.deform_axis = sumbu
    mod.angle = 0.0
    mod.keyframe_insert("angle", frame=mulai)
    mod.angle = math.radians(sudut_derajat)
    mod.keyframe_insert("angle", frame=selesai)
    if balik_di is not None:
        mod.angle = 0.0
        mod.keyframe_insert("angle", frame=balik_di)
    return mod


def puntir(o, sudut_derajat, mulai, selesai, frame_akhir, sumbu="X", siklus=24, berhenti_di=None):
    """Deformasi puntir (`SIMPLE_DEFORM` TWIST) bolak-balik, mis. lantai jembatan kena angin samping."""
    mod = o.modifiers.new(f"puntir-{mulai}", "SIMPLE_DEFORM")
    mod.deform_method = "TWIST"
    mod.deform_axis = sumbu
    mod.angle = 0.0
    mod.keyframe_insert("angle", frame=mulai)
    batas = berhenti_di if berhenti_di is not None else frame_akhir
    setengah = max(4, siklus // 2)
    f, arah = mulai + setengah, 1
    while f < batas:
        mod.angle = math.radians(sudut_derajat * arah)
        mod.keyframe_insert("angle", frame=f)
        f += setengah
        arah = -arah
    if berhenti_di is not None:
        mod.angle = 0.0
        mod.keyframe_insert("angle", frame=berhenti_di)
    return mod


def getar(o, mulai, selesai, amplitudo=0.06, langkah=3, seed=1):
    acak = random.Random(seed)
    bpy.context.scene.frame_set(mulai)
    x0, y0, z0 = o.location
    o.keyframe_insert("location", frame=mulai)
    f = mulai + langkah
    while f < selesai:
        o.location = (
            x0 + acak.uniform(-amplitudo, amplitudo),
            y0 + acak.uniform(-amplitudo * 0.5, amplitudo * 0.5),
            z0 + acak.uniform(-amplitudo, amplitudo),
        )
        o.keyframe_insert("location", frame=f)
        f += langkah
    o.location = (x0, y0, z0)
    o.keyframe_insert("location", frame=selesai)


def getar_kamera(mulai, selesai, amplitudo=0.08, langkah=2, seed=3):
    """Getarkan `target_kamera()` dengan peluruhan linear agar benturan/runtuh terasa tanpa merusak jalur kamera."""
    target = target_kamera()
    if target is None or selesai <= mulai:
        return
    step = max(1, langkah)
    bingkai = list(range(mulai, selesai, step))
    if bingkai[-1] != selesai:
        bingkai.append(selesai)
    posisi_asli = {}
    for f in bingkai:
        bpy.context.scene.frame_set(f)
        posisi_asli[f] = tuple(target.location)
    acak = random.Random(seed)
    rentang = max(1, selesai - mulai)
    for f in bingkai:
        x0, y0, z0 = posisi_asli[f]
        if f in (mulai, selesai):
            target.location = (x0, y0, z0)
        else:
            amp = amplitudo * (1.0 - (f - mulai) / rentang)
            target.location = (
                x0 + acak.uniform(-amp, amp),
                y0 + acak.uniform(-amp * 0.4, amp * 0.4),
                z0 + acak.uniform(-amp, amp),
            )
        target.keyframe_insert("location", frame=f)


def jatuh_roboh(o, pivot, sudut_derajat, sumbu, mulai, selesai):
    """Roboh/miring pada poros engsel dengan pantulan pendek di akhir."""
    target = engsel(o, pivot) if pivot is not None else o
    idx = "XYZ".index(sumbu.upper())
    bpy.context.scene.frame_set(mulai)
    awal = list(target.rotation_euler)
    target.keyframe_insert("rotation_euler", frame=mulai)
    lewat = list(awal)
    lewat[idx] += math.radians(sudut_derajat * 1.06)
    akhir = list(awal)
    akhir[idx] += math.radians(sudut_derajat)
    t_lewat = round(mulai + (selesai - mulai) * 0.8)
    target.rotation_euler = tuple(lewat)
    target.keyframe_insert("rotation_euler", frame=t_lewat)
    target.rotation_euler = tuple(akhir)
    target.keyframe_insert("rotation_euler", frame=selesai)
    return target


def terbang_isap(o, geser, putar_derajat, mulai, selesai):
    """Objek tercabut ke atas sambil berputar (mis. atap terisap angin kencang)."""
    bpy.context.scene.frame_set(mulai)
    x0, y0, z0 = o.location
    r0 = tuple(o.rotation_euler)
    ubah(o, "location", (x0 + geser[0], y0 + geser[1], z0 + geser[2]), mulai, selesai)
    ubah(
        o,
        "rotation_euler",
        (
            r0[0] + math.radians(putar_derajat[0]),
            r0[1] + math.radians(putar_derajat[1]),
            r0[2] + math.radians(putar_derajat[2]),
        ),
        mulai,
        selesai,
    )


def hujan(nama, pusat, lebar, dalam, z_atas, z_bawah, mulai, frame_akhir, jumlah=40, seed=7, hexs="#81D4FA"):
    acak = random.Random(seed)
    mat = bahan(hexs, 0.2)
    cx, cy, _ = pusat
    for i in range(jumlah):
        o = silinder(f"{nama}-{i}", (cx, cy, z_atas), 0.018, 0.38, hexs, sisi=6, bahan_obj=mat)
        sembunyi(o)
        x = cx + acak.uniform(-lebar / 2, lebar / 2)
        y = cy + acak.uniform(-dalam / 2, dalam / 2)
        siklus = acak.randint(14, 24)
        f = mulai + acak.randint(0, siklus)
        tampil(o, f)
        while f < frame_akhir + siklus:
            o.location = (x, y, z_atas)
            o.keyframe_insert("location", frame=f)
            o.location = (x, y, z_bawah)
            o.keyframe_insert("location", frame=f + siklus - 2)
            f += siklus


def tetes_meresap(nama, x_rentang, y, z_atas, z_bawah, mulai, frame_akhir, jumlah=22, seed=11, hexs="#29B6F6"):
    acak = random.Random(seed)
    mat = bahan(hexs, 0.25)
    for i in range(jumlah):
        o = bola(f"{nama}-{i}", (0, y, z_atas), 0.055, hexs, subdivisi=1, bahan_obj=mat)
        sembunyi(o)
        x = acak.uniform(x_rentang[0], x_rentang[1])
        siklus = acak.randint(24, 40)
        f = mulai + acak.randint(0, siklus)
        tampil(o, f)
        while f < frame_akhir + siklus:
            o.location = (x, y, z_atas)
            o.keyframe_insert("location", frame=f)
            o.location = (x + acak.uniform(-0.15, 0.15), y, z_bawah)
            o.keyframe_insert("location", frame=f + siklus - 2)
            f += siklus


def angin(nama, pusat, panjang, lebar_z, mulai, frame_akhir, arah=1, jumlah=10, hexs="#E3F2FD", seed=5):
    """Pita-pita angin horizontal cepat yang menyapu melintasi adegan."""
    acak = random.Random(seed)
    mat = bahan(hexs, 0.45)
    cx, cy, cz = pusat
    x_awal = cx - arah * (panjang / 2)
    x_akhir = cx + arah * (panjang / 2)
    for i in range(jumlah):
        o = kotak(f"{nama}-{i}", (x_awal, cy, cz), (acak.uniform(0.9, 1.8), 0.04, 0.05), hexs, bevel=False, bahan_obj=mat)
        sembunyi(o)
        y = cy + acak.uniform(-1.2, 1.2)
        z = cz + acak.uniform(-lebar_z / 2, lebar_z / 2)
        siklus = acak.randint(18, 30)
        f = mulai + acak.randint(0, siklus)
        tampil(o, f)
        while f < frame_akhir + siklus:
            o.location = (x_awal, y, z)
            o.keyframe_insert("location", frame=f)
            o.location = (x_akhir, y, z + acak.uniform(-0.12, 0.12))
            o.keyframe_insert("location", frame=f + siklus - 2)
            f += siklus


def sorot_bahan(mat, warna_sorot, mulai, selesai, emisi=1.6):
    """Sorot material (mis. kabel jembatan berpendar kuning saat menahan beban)."""
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    nama_emisi = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
    em_col = bsdf.inputs[nama_emisi]
    em_str = bsdf.inputs["Emission Strength"]
    base = bsdf.inputs["Base Color"]
    w_baru = warna(warna_sorot)
    base.keyframe_insert("default_value", frame=mulai)
    em_col.keyframe_insert("default_value", frame=mulai)
    em_str.keyframe_insert("default_value", frame=mulai)
    base.default_value = w_baru
    em_col.default_value = w_baru
    em_str.default_value = emisi
    base.keyframe_insert("default_value", frame=selesai)
    em_col.keyframe_insert("default_value", frame=selesai)
    em_str.keyframe_insert("default_value", frame=selesai)


def lontar_jatuh(o, tujuan_jatuh, tinggi_puncak, mulai, selesai, putar_derajat=None, sembunyi_akhir=False):
    """Lontarkan objek melengkung parabolik lalu mendarat di `tujuan_jatuh` agar serpihan/cipratan tidak membeku di udara."""
    if selesai <= mulai:
        return
    bpy.context.scene.frame_set(mulai)
    x0, y0, z0 = o.location
    tx, ty, tz = tujuan_jatuh
    r0 = tuple(o.rotation_euler)
    f_puncak = mulai + max(2, round((selesai - mulai) * 0.45))
    z_puncak = max(z0, tz) + float(tinggi_puncak)
    ubah(o, "location", ((x0 + tx) * 0.5, (y0 + ty) * 0.5, z_puncak), mulai, f_puncak, gaya="snappy")
    ubah(o, "location", (tx, ty, tz), f_puncak, selesai, gaya="berat")
    if putar_derajat is not None:
        ubah(
            o,
            "rotation_euler",
            (
                r0[0] + math.radians(putar_derajat[0]),
                r0[1] + math.radians(putar_derajat[1]),
                r0[2] + math.radians(putar_derajat[2]),
            ),
            mulai,
            selesai,
            gaya="linear",
        )
    if sembunyi_akhir:
        f_kecil = max(f_puncak, selesai - 3)
        bpy.context.scene.frame_set(f_kecil)
        o.keyframe_insert("scale", frame=f_kecil)
        ubah(o, "scale", (0.001, 0.001, 0.001), f_kecil, selesai, gaya="linear")


def kepul_asap(o, tinggi_naik, mulai, durasi=28, geser_xy=(0.25, 0.0), skala_puncak=1.35):
    """Munculkan gumpalan asap yang naik lembut, membesar, lalu mengecil dan menghilang alami."""
    dur = max(8, int(durasi))
    bpy.context.scene.frame_set(mulai)
    x0, y0, z0 = o.location
    sx, sy, sz = inti._skala_asli.get(o.name, tuple(o.scale))
    f_mid = mulai + max(4, round(dur * 0.45))
    f_akhir = mulai + dur
    o.location = (x0, y0, z0)
    o.scale = (0.001, 0.001, 0.001)
    if mulai > 0 and o.name not in inti._skala_asli:
        o.keyframe_insert("scale", frame=0)
    o.keyframe_insert("location", frame=mulai)
    o.keyframe_insert("scale", frame=mulai)
    ubah(o, "location", (x0 + geser_xy[0], y0 + geser_xy[1], z0 + tinggi_naik), mulai, f_akhir, gaya="linear")
    ubah(o, "scale", (sx * skala_puncak, sy * skala_puncak, sz * skala_puncak), mulai, f_mid, gaya="halus")
    ubah(o, "scale", (0.001, 0.001, 0.001), f_mid, f_akhir, gaya="halus")
