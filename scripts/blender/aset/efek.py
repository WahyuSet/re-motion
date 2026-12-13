# Efek animasi fisika, deformasi, cuaca, dan sorotan 100% deterministik untuk set 3D.

import math
import random

import bmesh
import bpy
from mathutils import Vector

import inti
from aset.lookdev import tanpa_garis
from inti import (
    bahan,
    bola,
    engsel,
    fcurves_objek,
    ke_induk,
    kosong,
    kotak,
    panah,
    rencana,
    sembunyi,
    silinder,
    tampil,
    target_kamera,
    ubah,
    warna,
)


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


def _bahan_streak_gradasi(kunci, hexs, emisi=1.15, alfa_puncak=0.78, vertikal=True):
    nama_mat = f"anime_vfx_{kunci}_{hexs}"
    mat = bpy.data.materials.get(nama_mat)
    if mat is not None:
        return mat
    mat, nt, em, mix_sh = _buat_mat_vfx(f"{kunci}_{hexs}")
    mat.name = nama_mat
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Sumbu panjang & lebar UV: hujan pakai Y (0=ujung jatuh -> 1=ekor atas), angin pakai X (0=ekor -> 1=kepala).
    sumbu_l = sep.outputs["Y"] if vertikal else sep.outputs["X"]
    sumbu_w = sep.outputs["X"] if vertikal else sep.outputs["Y"]

    if vertikal:
        kepala = nt.nodes.new("ShaderNodeMapRange")
        kepala.interpolation_type = "SMOOTHSTEP"
        kepala.clamp = True
        kepala.inputs["From Min"].default_value = 0.0
        kepala.inputs["From Max"].default_value = 0.16
        nt.links.new(sumbu_l, kepala.inputs["Value"])

        ekor = nt.nodes.new("ShaderNodeMapRange")
        ekor.interpolation_type = "SMOOTHSTEP"
        ekor.clamp = True
        ekor.inputs["From Min"].default_value = 0.16
        ekor.inputs["From Max"].default_value = 1.0
        ekor.inputs["To Min"].default_value = 1.0
        ekor.inputs["To Max"].default_value = 0.0
        nt.links.new(sumbu_l, ekor.inputs["Value"])
    else:
        ekor = nt.nodes.new("ShaderNodeMapRange")
        ekor.interpolation_type = "SMOOTHSTEP"
        ekor.clamp = True
        ekor.inputs["From Min"].default_value = 0.0
        ekor.inputs["From Max"].default_value = 0.78
        nt.links.new(sumbu_l, ekor.inputs["Value"])

        kepala = nt.nodes.new("ShaderNodeMapRange")
        kepala.interpolation_type = "SMOOTHSTEP"
        kepala.clamp = True
        kepala.inputs["From Min"].default_value = 0.78
        kepala.inputs["From Max"].default_value = 1.0
        kepala.inputs["To Min"].default_value = 1.0
        kepala.inputs["To Max"].default_value = 0.0
        nt.links.new(sumbu_l, kepala.inputs["Value"])

    grad = nt.nodes.new("ShaderNodeMath")
    grad.operation = "MULTIPLY"
    nt.links.new(kepala.outputs["Result"], grad.inputs[0])
    nt.links.new(ekor.outputs["Result"], grad.inputs[1])

    w_pusat = nt.nodes.new("ShaderNodeMath")
    w_pusat.operation = "MULTIPLY_ADD"
    w_pusat.inputs[1].default_value = 2.0
    w_pusat.inputs[2].default_value = -1.0
    nt.links.new(sumbu_w, w_pusat.inputs[0])
    w_abs = nt.nodes.new("ShaderNodeMath")
    w_abs.operation = "ABSOLUTE"
    nt.links.new(w_pusat.outputs["Value"], w_abs.inputs[0])

    edge = nt.nodes.new("ShaderNodeMapRange")
    edge.interpolation_type = "SMOOTHSTEP"
    edge.clamp = True
    edge.inputs["From Min"].default_value = 0.30
    edge.inputs["From Max"].default_value = 1.0
    edge.inputs["To Min"].default_value = 1.0
    edge.inputs["To Max"].default_value = 0.0
    nt.links.new(w_abs.outputs["Value"], edge.inputs["Value"])

    a1 = nt.nodes.new("ShaderNodeMath")
    a1.operation = "MULTIPLY"
    nt.links.new(grad.outputs["Value"], a1.inputs[0])
    nt.links.new(edge.outputs["Result"], a1.inputs[1])

    a2 = nt.nodes.new("ShaderNodeMath")
    a2.operation = "MULTIPLY"
    a2.inputs[1].default_value = float(alfa_puncak)
    nt.links.new(a1.outputs["Value"], a2.inputs[0])

    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = "RGBA"
    wi = [i for i in mix_w.inputs if i.type == "RGBA"]
    wo = next(o for o in mix_w.outputs if o.type == "RGBA")
    wi[0].default_value = warna(hexs)
    wi[1].default_value = _warna_cerah(hexs, 0.72)
    nt.links.new(grad.outputs["Value"], mix_w.inputs[0])
    nt.links.new(wo, em.inputs["Color"])
    em.inputs["Strength"].default_value = float(emisi)
    nt.links.new(a2.outputs["Value"], mix_sh.inputs["Fac"])
    return mat


def _mesh_streak_hujan(nama, lebar=0.015, panjang=0.56):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hw, hh = lebar * 0.5, panjang * 0.5
    for bidang in ("XZ", "YZ"):
        pts = (
            ((-hw, 0.0, -hh), (hw, 0.0, -hh), (hw * 0.65, 0.0, hh), (-hw * 0.65, 0.0, hh))
            if bidang == "XZ"
            else ((0.0, -hw, -hh), (0.0, hw, -hh), (0.0, hw * 0.65, hh), (0.0, -hw * 0.65, hh))
        )
        face = bm.faces.new([bm.verts.new(p) for p in pts])
        for loop, uv_co in zip(face.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            loop[uv_layer].uv = uv_co
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def _mesh_pita_angin(nama, panjang, lebar, arah=1, segs=10):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hw = lebar * 0.5
    sgn = 1.0 if arah >= 0 else -1.0
    for bidang in ("XZ", "XY"):
        kiri, kanan = [], []
        for i in range(segs + 1):
            u = i / segs
            x = (-0.5 + u) * panjang * sgn
            z_gel = 0.08 * math.sin(2.0 * math.pi * u)
            sk = 0.45 + 0.55 * math.sin(math.pi * u)
            if bidang == "XZ":
                kiri.append(bm.verts.new((x, 0.0, z_gel - hw * sk)))
                kanan.append(bm.verts.new((x, 0.0, z_gel + hw * sk)))
            else:
                kiri.append(bm.verts.new((x, -hw * sk, z_gel)))
                kanan.append(bm.verts.new((x, hw * sk, z_gel)))
        for i in range(segs):
            u0, u1 = i / segs, (i + 1) / segs
            face = bm.faces.new([kiri[i], kanan[i], kanan[i + 1], kiri[i + 1]])
            for loop, uv_co in zip(face.loops, ((u0, 0.0), (u0, 1.0), (u1, 1.0), (u1, 0.0))):
                loop[uv_layer].uv = uv_co
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def _setel_siklus_reset_konstan(o, frame_reset_set):
    for fc in fcurves_objek(o):
        if fc.data_path != "location":
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if round(kp.co.x) in frame_reset_set else "LINEAR"


def hujan(
    nama,
    pusat,
    lebar,
    dalam,
    z_atas,
    z_bawah,
    mulai,
    frame_akhir,
    jumlah=40,
    seed=7,
    hexs="#BAE6FD",
    miring_x=0.14,
    percik_bawah=False,
):
    """Streak hujan tipis transparan bergradasi ekor-ke-kepala dengan kemiringan angin & bebas bayangan."""
    acak = random.Random(seed)
    mat = _bahan_streak_gradasi("hujan", hexs, emisi=1.15, alfa_puncak=0.76, vertikal=True)
    cx, cy, _ = pusat
    tinggi_jatuh = max(0.5, float(z_atas) - float(z_bawah))
    dx_total = float(miring_x) * tinggi_jatuh
    sudut_miring = math.atan(float(miring_x))

    for i in range(jumlah):
        o = _mesh_streak_hujan(f"{nama}-{i}", lebar=acak.uniform(0.012, 0.018), panjang=acak.uniform(0.45, 0.72))
        o.data.materials.append(mat)
        o.rotation_euler = (0.0, -sudut_miring, 0.0)
        _tandai_vfx(o, bayangan=False)
        sembunyi(o)
        x = cx + acak.uniform(-lebar / 2, lebar / 2)
        y = cy + acak.uniform(-dalam / 2, dalam / 2)
        siklus = acak.randint(14, 24)
        f = int(mulai) + acak.randint(0, siklus)
        tampil(o, f)
        resets = set()
        while f < frame_akhir + siklus:
            f_bawah = f + siklus - 1
            o.location = (x - dx_total * 0.5, y, z_atas)
            o.keyframe_insert("location", frame=f)
            o.location = (x + dx_total * 0.5, y, z_bawah)
            o.keyframe_insert("location", frame=f_bawah)
            resets.add(f_bawah)
            f += siklus
        _setel_siklus_reset_konstan(o, resets)

    if percik_bawah:
        n_percik = min(8, max(3, jumlah // 8))
        for k in range(n_percik):
            px = cx + acak.uniform(-lebar * 0.42, lebar * 0.42)
            py = cy + acak.uniform(-dalam * 0.42, dalam * 0.42)
            f0 = int(mulai) + acak.randint(2, 16)
            jeda = acak.randint(18, 28)
            ulang = max(1, (int(frame_akhir) - f0) // jeda)
            cincin_denyut(
                f"{nama}-percik-{k}",
                (px, py, float(z_bawah) + 0.03),
                f0,
                radius_awal=0.05,
                radius_akhir=0.28,
                durasi=10,
                arah=(0, 0, 1),
                hexs="#E0F7FF",
                tebal=0.035,
                emisi=1.1,
                ulang=ulang,
                jeda=jeda,
            )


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
    """Pita-pita angin melengkung transparan bergradasi yang menyapu lembut melintasi adegan."""
    acak = random.Random(seed)
    mat = _bahan_streak_gradasi("angin", hexs, emisi=1.25, alfa_puncak=0.72, vertikal=False)
    cx, cy, cz = pusat
    x_awal = cx - arah * (panjang / 2)
    x_akhir = cx + arah * (panjang / 2)
    for i in range(jumlah):
        o = _mesh_pita_angin(f"{nama}-{i}", acak.uniform(1.4, 2.5), acak.uniform(0.055, 0.088), arah=arah)
        o.data.materials.append(mat)
        _tandai_vfx(o, bayangan=False)
        sembunyi(o)
        y = cy + acak.uniform(-1.3, 1.3)
        z = cz + acak.uniform(-lebar_z / 2, lebar_z / 2)
        siklus = acak.randint(18, 30)
        f = int(mulai) + acak.randint(0, siklus)
        tampil(o, f)
        resets = set()
        while f < frame_akhir + siklus:
            f_ujung = f + siklus - 1
            o.location = (x_awal, y, z)
            o.keyframe_insert("location", frame=f)
            o.location = (x_akhir, y, z + acak.uniform(-0.18, 0.18))
            o.keyframe_insert("location", frame=f_ujung)
            resets.add(f_ujung)
            f += siklus
        _setel_siklus_reset_konstan(o, resets)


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
    """Lontarkan objek melengkung parabolik lalu mendarat di `tujuan_jatuh` agar serpihan/cipratan tidak membeku di udara.

    `putar_derajat`: tuple `(x, y, z)` derajat, atau satu angka = jungkir di sumbu X saja."""
    if selesai <= mulai:
        return
    if isinstance(putar_derajat, (int, float)):
        putar_derajat = (float(putar_derajat), 0.0, 0.0)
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


# ---------- fondasi VFX prosedural EEVEE ----------


def _atur_transparan_vfx(mat):
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    elif hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    if hasattr(mat, "shadow_method"):
        mat.shadow_method = "NONE"
    mat.use_backface_culling = False
    return mat


def _anak_lokal(o, induk):
    """Parent objek yang koordinatnya sudah berada di ruang lokal `induk` (tanpa inverse offset)."""
    o.parent = induk
    return o


def _tandai_vfx(o, bayangan=False):
    tanpa_garis(o)
    for target in (o, *getattr(o, "children_recursive", ())):
        if hasattr(target, "visible_shadow"):
            target.visible_shadow = bayangan
    return o


def _animasi_linear_nt(nt):
    for fc in fcurves_objek(nt):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def _buat_mat_vfx(nama):
    mat = bpy.data.materials.new(f"anime_vfx_{nama}")
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    _atur_transparan_vfx(mat)
    return mat, nt, em, mix_sh


def _pasang_gerbang_tampil(nt, alfa_sock, mulai, selesai=None, fade_in=4, fade_out=5):
    """Gerbang alpha masuk/keluar mulus agar VFX tidak pop-in atau tertinggal setelah `selesai`."""
    vis = nt.nodes.new("ShaderNodeValue")
    val = vis.outputs[0]
    m0 = max(0, int(mulai))
    if m0 > 0:
        val.default_value = 0.0
        val.keyframe_insert("default_value", frame=0)
        val.keyframe_insert("default_value", frame=max(0, m0 - 1))
        val.default_value = 1.0
        val.keyframe_insert("default_value", frame=m0 + max(1, int(fade_in)))
    else:
        val.default_value = 1.0
        val.keyframe_insert("default_value", frame=0)
    if selesai is not None:
        f_end = max(m0 + 1, int(selesai))
        val.default_value = 1.0
        val.keyframe_insert("default_value", frame=max(m0, f_end - max(1, int(fade_out))))
        val.default_value = 0.0
        val.keyframe_insert("default_value", frame=f_end)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(alfa_sock, mul.inputs[0])
    nt.links.new(val, mul.inputs[1])
    return mul.outputs["Value"]


def _warna_cerah(hexs, campur_putih=0.55):
    r, g, b, _ = warna(hexs)
    k = max(0.0, min(1.0, float(campur_putih)))
    return (r + (1.0 - r) * k, g + (1.0 - g) * k, b + (1.0 - b) * k, 1.0)


def _basis_ortogonal(arah):
    ax = Vector(arah)
    if ax.length < 1e-6:
        ax = Vector((0.0, 0.0, 1.0))
    else:
        ax.normalize()
    ref = Vector((0.0, 0.0, 1.0)) if abs(ax.z) < 0.92 else Vector((0.0, 1.0, 0.0))
    bx = (ref - ax * ref.dot(ax)).normalized()
    cx = ax.cross(bx).normalized()
    return ax, bx, cx


def _interpolasi_kurva_3d(titik, langkah_per_seg=12):
    """Catmull-Rom 3D dengan resampling panjang busur seragam (UV berjalan konstan)."""
    ctrl = [Vector(p) for p in titik]
    if len(ctrl) < 2:
        raise ValueError("aliran_3d membutuhkan minimal 2 titik 3D")
    if len(ctrl) == 2:
        pts_kasar = [ctrl[0].lerp(ctrl[1], i / langkah_per_seg) for i in range(langkah_per_seg + 1)]
    else:
        ext = [ctrl[0] * 2.0 - ctrl[1], *ctrl, ctrl[-1] * 2.0 - ctrl[-2]]
        pts_kasar = []
        for i in range(len(ctrl) - 1):
            p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
            for s in range(langkah_per_seg):
                t = s / langkah_per_seg
                t2, t3 = t * t, t * t * t
                q = 0.5 * (
                    (2.0 * p1)
                    + (-p0 + p2) * t
                    + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                    + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
                )
                pts_kasar.append(q)
        pts_kasar.append(ctrl[-1].copy())

    kumulatif = [0.0]
    for a, b in zip(pts_kasar, pts_kasar[1:]):
        kumulatif.append(kumulatif[-1] + (b - a).length)
    total = kumulatif[-1]
    if total < 1e-6:
        return [ctrl[0].copy(), ctrl[0] + Vector((0.01, 0.0, 0.0))], 0.01

    jumlah = max(20, (len(ctrl) - 1) * langkah_per_seg)
    hasil = []
    j = 0
    for k in range(jumlah + 1):
        target = total * k / jumlah
        while j < len(kumulatif) - 2 and kumulatif[j + 1] < target:
            j += 1
        seg = max(1e-8, kumulatif[j + 1] - kumulatif[j])
        frac = max(0.0, min(1.0, (target - kumulatif[j]) / seg))
        hasil.append(pts_kasar[j].lerp(pts_kasar[j + 1], frac))
    return hasil, total


def _frame_kurva_3d(pts):
    """Parallel-transport frame bebas twist untuk lintasan horizontal maupun vertikal murni."""
    n = len(pts)
    tangents = []
    for i in range(n):
        d = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)])
        tangents.append(d.normalized() if d.length > 1e-8 else Vector((1.0, 0.0, 0.0)))
    _, n0, b0 = _basis_ortogonal(tangents[0])
    normals, binormals = [n0], [b0]
    for i in range(1, n):
        t = tangents[i]
        cand = normals[-1] - t * normals[-1].dot(t)
        if cand.length < 1e-6:
            _, cand, _ = _basis_ortogonal(t)
        else:
            cand.normalize()
        normals.append(cand)
        binormals.append(t.cross(cand).normalized())
    return tangents, normals, binormals


def _mesh_pita_silang(nama, pts, normals, binormals, lebar, lancip_ujung=True):
    """Pita silang dua bidang ortogonal (`+`) dengan UV (u=0..1 sepanjang jalur, v=0..1 selebar pita)."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    n = len(pts)
    for sumbu in (normals, binormals):
        kiri, kanan = [], []
        for i in range(n):
            u = i / (n - 1)
            faktor = (0.28 + 0.72 * (math.sin(math.pi * u) ** 0.35)) if lancip_ujung else 1.0
            hw = lebar * 0.5 * faktor
            off = sumbu[i] * hw
            kiri.append(bm.verts.new(pts[i] - off))
            kanan.append(bm.verts.new(pts[i] + off))
        for i in range(n - 1):
            u0 = i / (n - 1)
            u1 = (i + 1) / (n - 1)
            face = bm.faces.new([kiri[i], kanan[i], kanan[i + 1], kiri[i + 1]])
            for loop, uv_co in zip(face.loops, ((u0, 0.0), (u0, 1.0), (u1, 1.0), (u1, 0.0))):
                loop[uv_layer].uv = uv_co
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def _mesh_tabung_kurva(nama, pts, normals, binormals, radius, sisi=8):
    """Selubung tabung mulus mengikuti kurva 3D dengan UV seragam (untuk pulsa listrik/sinyal)."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    n = len(pts)
    cincin = []
    for i in range(n):
        ring = []
        for k in range(sisi):
            ang = 2.0 * math.pi * k / sisi
            pos = pts[i] + (normals[i] * math.cos(ang) + binormals[i] * math.sin(ang)) * radius
            ring.append(bm.verts.new(pos))
        cincin.append(ring)
    for i in range(n - 1):
        u0 = i / (n - 1)
        u1 = (i + 1) / (n - 1)
        for k in range(sisi):
            k2 = (k + 1) % sisi
            v0 = k / sisi
            v1 = (k + 1) / sisi
            face = bm.faces.new([cincin[i][k], cincin[i][k2], cincin[i + 1][k2], cincin[i + 1][k]])
            for loop, uv_co in zip(face.loops, ((u0, v0), (u0, v1), (u1, v1), (u1, v0))):
                loop[uv_layer].uv = uv_co
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


# ---------- Tahap 1: VFX inti (pengganti panah 3D, asap lembut, cipratan air) ----------


def _shader_aliran_3d(nama, gaya, hexs, mulai, f_end, detik_siklus, ulang, emisi, alfa, fase_awal=0.0, selesai=None):
    mat, nt, em, mix_sh = _buat_mat_vfx(nama)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Penjaga ujung jalur (fade halus di u = 0..0.10 dan 0.90..1.0).
    u_in = nt.nodes.new("ShaderNodeMapRange")
    u_in.interpolation_type = "SMOOTHSTEP"
    u_in.clamp = True
    u_in.inputs["From Min"].default_value = 0.0
    u_in.inputs["From Max"].default_value = 0.10
    nt.links.new(sep.outputs["X"], u_in.inputs["Value"])

    u_out = nt.nodes.new("ShaderNodeMapRange")
    u_out.interpolation_type = "SMOOTHSTEP"
    u_out.clamp = True
    u_out.inputs["From Min"].default_value = 0.90
    u_out.inputs["From Max"].default_value = 1.0
    u_out.inputs["To Min"].default_value = 1.0
    u_out.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["X"], u_out.inputs["Value"])

    u_mask = nt.nodes.new("ShaderNodeMath")
    u_mask.operation = "MULTIPLY"
    nt.links.new(u_in.outputs["Result"], u_mask.inputs[0])
    nt.links.new(u_out.outputs["Result"], u_mask.inputs[1])

    # Waktu gulir linear along U.
    fps = max(1, int(rencana().get("fps", 30)))
    dur_f = max(1, int(f_end) - int(mulai))
    t_akhir = dur_f / max(1.0, fps * max(0.15, float(detik_siklus)))
    t_val = nt.nodes.new("ShaderNodeValue")
    t_val.outputs[0].default_value = 0.0
    t_val.outputs[0].keyframe_insert("default_value", frame=int(mulai))
    t_val.outputs[0].default_value = t_akhir
    t_val.outputs[0].keyframe_insert("default_value", frame=int(f_end))

    u_ulang = nt.nodes.new("ShaderNodeMath")
    u_ulang.operation = "MULTIPLY_ADD"
    u_ulang.inputs[1].default_value = float(ulang)
    u_ulang.inputs[2].default_value = float(fase_awal)
    nt.links.new(sep.outputs["X"], u_ulang.inputs[0])

    u_geser = nt.nodes.new("ShaderNodeMath")
    u_geser.operation = "SUBTRACT"
    nt.links.new(u_ulang.outputs["Value"], u_geser.inputs[0])
    nt.links.new(t_val.outputs[0], u_geser.inputs[1])

    # Jarak dari tengah lebar pita d = |2v - 1| dalam [0..1].
    v_pusat = nt.nodes.new("ShaderNodeMath")
    v_pusat.operation = "MULTIPLY_ADD"
    v_pusat.inputs[1].default_value = 2.0
    v_pusat.inputs[2].default_value = -1.0
    nt.links.new(sep.outputs["Y"], v_pusat.inputs[0])
    d_abs = nt.nodes.new("ShaderNodeMath")
    d_abs.operation = "ABSOLUTE"
    nt.links.new(v_pusat.outputs["Value"], d_abs.inputs[0])

    w_dasar = warna(hexs)
    w_terang = _warna_cerah(hexs, 0.70)

    if gaya == "chevron":
        # phase = fract(u * ulang - t + d * 0.48) -> panah `>>>` mengarah +u.
        d_condong = nt.nodes.new("ShaderNodeMath")
        d_condong.operation = "MULTIPLY"
        d_condong.inputs[1].default_value = 0.48
        nt.links.new(d_abs.outputs["Value"], d_condong.inputs[0])

        p_raw = nt.nodes.new("ShaderNodeMath")
        p_raw.operation = "ADD"
        nt.links.new(u_geser.outputs["Value"], p_raw.inputs[0])
        nt.links.new(d_condong.outputs["Value"], p_raw.inputs[1])

        phase = nt.nodes.new("ShaderNodeMath")
        phase.operation = "FRACT"
        nt.links.new(p_raw.outputs["Value"], phase.inputs[0])

        c_in = nt.nodes.new("ShaderNodeMapRange")
        c_in.clamp = True
        c_in.inputs["From Min"].default_value = 0.50
        c_in.inputs["From Max"].default_value = 0.58
        nt.links.new(phase.outputs["Value"], c_in.inputs["Value"])

        c_out = nt.nodes.new("ShaderNodeMapRange")
        c_out.clamp = True
        c_out.inputs["From Min"].default_value = 0.78
        c_out.inputs["From Max"].default_value = 0.86
        c_out.inputs["To Min"].default_value = 1.0
        c_out.inputs["To Max"].default_value = 0.0
        nt.links.new(phase.outputs["Value"], c_out.inputs["Value"])

        chev = nt.nodes.new("ShaderNodeMath")
        chev.operation = "MULTIPLY"
        nt.links.new(c_in.outputs["Result"], chev.inputs[0])
        nt.links.new(c_out.outputs["Result"], chev.inputs[1])

        edge = nt.nodes.new("ShaderNodeMapRange")
        edge.interpolation_type = "SMOOTHSTEP"
        edge.clamp = True
        edge.inputs["From Min"].default_value = 0.76
        edge.inputs["From Max"].default_value = 1.0
        edge.inputs["To Min"].default_value = 1.0
        edge.inputs["To Max"].default_value = 0.0
        nt.links.new(d_abs.outputs["Value"], edge.inputs["Value"])

        pola_bg = nt.nodes.new("ShaderNodeMath")
        pola_bg.operation = "MULTIPLY_ADD"
        pola_bg.inputs[1].default_value = 0.84
        pola_bg.inputs[2].default_value = 0.16
        nt.links.new(chev.outputs["Value"], pola_bg.inputs[0])

        pola = nt.nodes.new("ShaderNodeMath")
        pola.operation = "MULTIPLY"
        nt.links.new(pola_bg.outputs["Value"], pola.inputs[0])
        nt.links.new(edge.outputs["Result"], pola.inputs[1])

        em_str = nt.nodes.new("ShaderNodeMath")
        em_str.operation = "MULTIPLY_ADD"
        em_str.inputs[1].default_value = float(emisi) * 0.65
        em_str.inputs[2].default_value = 0.55
        nt.links.new(chev.outputs["Value"], em_str.inputs[0])
        nt.links.new(em_str.outputs["Value"], em.inputs["Strength"])
        w_terang = _warna_cerah(hexs, 0.30)
        faktor_warna = chev.outputs["Value"]
    elif gaya == "pulsa":
        phase = nt.nodes.new("ShaderNodeMath")
        phase.operation = "FRACT"
        nt.links.new(u_geser.outputs["Value"], phase.inputs[0])

        p_in = nt.nodes.new("ShaderNodeMapRange")
        p_in.interpolation_type = "SMOOTHSTEP"
        p_in.clamp = True
        p_in.inputs["From Min"].default_value = 0.42
        p_in.inputs["From Max"].default_value = 0.86
        nt.links.new(phase.outputs["Value"], p_in.inputs["Value"])

        p_out = nt.nodes.new("ShaderNodeMapRange")
        p_out.interpolation_type = "SMOOTHSTEP"
        p_out.clamp = True
        p_out.inputs["From Min"].default_value = 0.86
        p_out.inputs["From Max"].default_value = 0.96
        p_out.inputs["To Min"].default_value = 1.0
        p_out.inputs["To Max"].default_value = 0.0
        nt.links.new(phase.outputs["Value"], p_out.inputs["Value"])

        pulsa = nt.nodes.new("ShaderNodeMath")
        pulsa.operation = "MULTIPLY"
        nt.links.new(p_in.outputs["Result"], pulsa.inputs[0])
        nt.links.new(p_out.outputs["Result"], pulsa.inputs[1])

        pola = nt.nodes.new("ShaderNodeMath")
        pola.operation = "MULTIPLY_ADD"
        pola.inputs[1].default_value = 0.84
        pola.inputs[2].default_value = 0.16
        nt.links.new(pulsa.outputs["Value"], pola.inputs[0])

        em_str = nt.nodes.new("ShaderNodeMath")
        em_str.operation = "MULTIPLY_ADD"
        em_str.inputs[1].default_value = float(emisi)
        em_str.inputs[2].default_value = 0.70
        nt.links.new(pulsa.outputs["Value"], em_str.inputs[0])
        nt.links.new(em_str.outputs["Value"], em.inputs["Strength"])
        w_terang = warna("#FFFBEB")
        faktor_warna = pulsa.outputs["Value"]
    else:
        # Gaya default "pita" (Ghibli wind/water streamline berekor memudar).
        phase = nt.nodes.new("ShaderNodeMath")
        phase.operation = "FRACT"
        nt.links.new(u_geser.outputs["Value"], phase.inputs[0])

        p_in = nt.nodes.new("ShaderNodeMapRange")
        p_in.interpolation_type = "SMOOTHSTEP"
        p_in.clamp = True
        p_in.inputs["From Min"].default_value = 0.14
        p_in.inputs["From Max"].default_value = 0.86
        nt.links.new(phase.outputs["Value"], p_in.inputs["Value"])

        p_out = nt.nodes.new("ShaderNodeMapRange")
        p_out.interpolation_type = "SMOOTHSTEP"
        p_out.clamp = True
        p_out.inputs["From Min"].default_value = 0.86
        p_out.inputs["From Max"].default_value = 0.98
        p_out.inputs["To Min"].default_value = 1.0
        p_out.inputs["To Max"].default_value = 0.0
        nt.links.new(phase.outputs["Value"], p_out.inputs["Value"])

        dash = nt.nodes.new("ShaderNodeMath")
        dash.operation = "MULTIPLY"
        nt.links.new(p_in.outputs["Result"], dash.inputs[0])
        nt.links.new(p_out.outputs["Result"], dash.inputs[1])

        edge = nt.nodes.new("ShaderNodeMapRange")
        edge.interpolation_type = "SMOOTHSTEP"
        edge.clamp = True
        edge.inputs["From Min"].default_value = 0.42
        edge.inputs["From Max"].default_value = 1.0
        edge.inputs["To Min"].default_value = 1.0
        edge.inputs["To Max"].default_value = 0.0
        nt.links.new(d_abs.outputs["Value"], edge.inputs["Value"])

        pola = nt.nodes.new("ShaderNodeMath")
        pola.operation = "MULTIPLY"
        nt.links.new(dash.outputs["Value"], pola.inputs[0])
        nt.links.new(edge.outputs["Result"], pola.inputs[1])
        em.inputs["Strength"].default_value = float(emisi)
        faktor_warna = dash.outputs["Value"]

    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = "RGBA"
    wi = [i for i in mix_w.inputs if i.type == "RGBA"]
    wo = next(o for o in mix_w.outputs if o.type == "RGBA")
    wi[0].default_value = w_dasar
    wi[1].default_value = w_terang
    nt.links.new(faktor_warna, mix_w.inputs[0])
    nt.links.new(wo, em.inputs["Color"])

    a1 = nt.nodes.new("ShaderNodeMath")
    a1.operation = "MULTIPLY"
    nt.links.new(pola.outputs["Value"], a1.inputs[0])
    nt.links.new(u_mask.outputs["Value"], a1.inputs[1])

    a2 = nt.nodes.new("ShaderNodeMath")
    a2.operation = "MULTIPLY"
    a2.inputs[1].default_value = float(alfa)
    nt.links.new(a1.outputs["Value"], a2.inputs[0])

    alfa_gate = _pasang_gerbang_tampil(nt, a2.outputs["Value"], mulai, selesai=selesai)
    nt.links.new(alfa_gate, mix_sh.inputs["Fac"])
    _animasi_linear_nt(nt)
    return mat


def aliran_3d(
    nama,
    titik,
    mulai,
    frame_akhir,
    gaya="pita",
    hexs=None,
    lebar=0.16,
    jumlah_helai=None,
    detik_siklus=1.4,
    ulang=None,
    emisi=None,
    alfa=None,
    selesai=None,
    seed=1,
):
    """Aliran 3D prosedural (pengganti panah silinder): `pita` (angin/arus), `chevron` (`>>>` pipa/X-Ray), `pulsa` (listrik/sinyal)."""
    gaya_norm = str(gaya).lower()
    if gaya_norm not in ("pita", "chevron", "pulsa"):
        raise ValueError(f"Gaya aliran_3d tidak dikenal: {gaya}")
    preset = {
        "pita": {"hexs": "#E0F7FA", "helai": 3, "emisi": 1.35, "alfa": 0.82},
        "chevron": {"hexs": "#38BDF8", "helai": 1, "emisi": 1.65, "alfa": 0.90},
        "pulsa": {"hexs": "#FACC15", "helai": 1, "emisi": 4.2, "alfa": 0.96},
    }[gaya_norm]
    w_hex = hexs or preset["hexs"]
    n_helai = max(1, int(jumlah_helai if jumlah_helai is not None else preset["helai"]))
    em_val = float(emisi if emisi is not None else preset["emisi"])
    al_val = float(alfa if alfa is not None else preset["alfa"])

    pts, total_len = _interpolasi_kurva_3d(titik)
    _, normals, binormals = _frame_kurva_3d(pts)
    if ulang is not None:
        n_ulang = float(ulang)
    elif gaya_norm == "chevron":
        n_ulang = max(3.0, total_len / max(0.35, float(lebar) * 2.4))
    elif gaya_norm == "pulsa":
        n_ulang = max(2.0, total_len / 1.4)
    else:
        n_ulang = max(1.4, total_len / 4.2)

    f_end = int(selesai) if selesai is not None else max(int(mulai) + 1, int(frame_akhir))
    induk = kosong(tuple(pts[0]))
    induk.name = nama
    acak = random.Random(seed)
    p0 = pts[0]

    for idx in range(n_helai):
        fase = (idx / n_helai) + (acak.uniform(-0.08, 0.08) if n_helai > 1 else 0.0)
        if n_helai == 1:
            pts_lokal = [p - p0 for p in pts]
            lebar_h = float(lebar)
        else:
            ang = 2.0 * math.pi * idx / n_helai + acak.uniform(-0.25, 0.25)
            jarak = float(lebar) * acak.uniform(0.9, 1.55)
            gel = float(lebar) * 0.25
            pts_lokal = [
                (pts[i] - p0)
                + (normals[i] * math.cos(ang) + binormals[i] * math.sin(ang)) * jarak
                + normals[i] * (gel * math.sin(2.0 * math.pi * i / (len(pts) - 1) + idx * 1.7))
                for i in range(len(pts))
            ]
            lebar_h = float(lebar) * acak.uniform(0.75, 1.05)

        if gaya_norm == "pulsa":
            o = _mesh_tabung_kurva(f"{nama}-h{idx}", pts_lokal, normals, binormals, max(0.018, lebar_h * 0.30))
        else:
            o = _mesh_pita_silang(
                f"{nama}-h{idx}",
                pts_lokal,
                normals,
                binormals,
                lebar_h,
                lancip_ujung=(gaya_norm == "pita"),
            )
        mat = _shader_aliran_3d(
            f"{nama}_h{idx}",
            gaya_norm,
            w_hex,
            mulai,
            f_end,
            detik_siklus,
            n_ulang,
            em_val,
            al_val,
            fase_awal=fase,
            selesai=selesai,
        )
        o.data.materials.append(mat)
        _anak_lokal(o, induk)
    return _tandai_vfx(induk, bayangan=False)


def _mesh_chevron_silang(nama, skala):
    """Chevron 3D silang (`^` dua bidang ortogonal) yang terbaca jelas dari segala sudut."""
    bm = bmesh.new()
    s = float(skala)
    lengan = 0.24 * s
    tebal = 0.068 * s
    kedalaman = 0.19 * s
    # Bentuk V datar di bidang (X=samping, Z=maju +arah) lalu gandakan di bidang (Y, Z).
    profil = (
        ((-lengan, -kedalaman), (0.0, 0.0), (0.0, tebal), (-lengan, -kedalaman + tebal)),
        ((0.0, 0.0), (lengan, -kedalaman), (lengan, -kedalaman + tebal), (0.0, tebal)),
    )
    for bidang in ("XZ", "YZ"):
        for quad in profil:
            verts = [
                bm.verts.new((u, 0.0, v) if bidang == "XZ" else (0.0, u, v))
                for u, v in quad
            ]
            bm.faces.new(verts)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def _mesh_busur_panah(nama, radius, sudut_derajat, skala, segs=36):
    """Busur datar melengkung di bidang XY (normal +Z) dengan ujung segitiga ramping dan UV u=0..1."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    rad_total = math.radians(float(sudut_derajat))
    s = float(skala)
    w_base = 0.065 * s
    w_kepala = 0.155 * s
    h_sirip = 0.032 * s

    dalam, luar, atas, bawah = [], [], [], []
    for i in range(segs + 1):
        u = i / segs
        ang = rad_total * u
        if u < 0.80:
            hw = w_base
            hh = h_sirip
        else:
            t_k = (u - 0.80) / 0.20
            hw = w_kepala * max(0.0, 1.0 - t_k)
            hh = h_sirip * max(0.0, 1.0 - t_k)
        ca, sa = math.cos(ang), math.sin(ang)
        r_in = max(0.02, radius - hw)
        r_out = radius + hw
        dalam.append(bm.verts.new((ca * r_in, sa * r_in, 0.0)))
        luar.append(bm.verts.new((ca * r_out, sa * r_out, 0.0)))
        atas.append(bm.verts.new((ca * radius, sa * radius, hh)))
        bawah.append(bm.verts.new((ca * radius, sa * radius, -hh)))

    for i in range(segs):
        u0, u1 = i / segs, (i + 1) / segs
        for a0, b0, b1, a1 in (
            (dalam[i], luar[i], luar[i + 1], dalam[i + 1]),
            (bawah[i], atas[i], atas[i + 1], bawah[i + 1]),
        ):
            face = bm.faces.new([a0, b0, b1, a1])
            for loop, uv_co in zip(face.loops, ((u0, 0.0), (u0, 1.0), (u1, 1.0), (u1, 0.0))):
                loop[uv_layer].uv = uv_co
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def panah_gaya(
    nama,
    posisi,
    gaya="chevron",
    arah=(0, 0, 1),
    radius=0.8,
    sudut=210,
    jumlah=3,
    hexs="#38BDF8",
    mulai=0,
    frame_akhir=150,
    detik_siklus=1.1,
    skala=1.0,
    emisi=1.8,
    selesai=None,
):
    """Indikator gaya mekanis: `chevron` (tumpukan `^ ^ ^` berdenyut untuk beban/apung/tekanan) atau `busur` (rotasi/torsi sweep-in)."""
    gaya_norm = str(gaya).lower()
    if gaya_norm not in ("chevron", "busur"):
        raise ValueError(f"Gaya panah_gaya tidak dikenal: {gaya}")
    fps = max(1, int(rencana().get("fps", 30)))
    siklus = max(10, round(fps * max(0.25, float(detik_siklus))))
    f_end = int(selesai) if selesai is not None else max(int(mulai) + 1, int(frame_akhir))
    ax = Vector(arah)
    if ax.length < 1e-6:
        ax = Vector((0.0, 0.0, 1.0))
    else:
        ax.normalize()
    rot_euler = ax.to_track_quat("Z", "Y").to_euler()

    induk = kosong(posisi)
    induk.name = nama
    induk.rotation_euler = rot_euler

    if gaya_norm == "chevron":
        n_ch = max(1, int(jumlah))
        spasi = 0.25 * float(skala)
        offset_dasar = -0.5 * (n_ch - 1) * spasi
        for k in range(n_ch):
            o = _mesh_chevron_silang(f"{nama}-c{k}", skala)
            o.location = (0.0, 0.0, offset_dasar + k * spasi)
            mat, nt, em, mix_sh = _buat_mat_vfx(f"{nama}_c{k}")
            em.inputs["Color"].default_value = warna(hexs)
            em.inputs["Strength"].default_value = float(emisi)

            a_val = nt.nodes.new("ShaderNodeValue")
            v_out = a_val.outputs[0]
            fase_f = round(k * siklus / n_ch)
            f = int(mulai) - siklus + fase_f
            while f < f_end + siklus:
                f_puncak = f + max(2, round(siklus * 0.30))
                f_turun = f + max(4, round(siklus * 0.72))
                for fr, v in ((f, 0.18), (f_puncak, 0.96), (f_turun, 0.18)):
                    if fr >= 0:
                        v_out.default_value = v
                        v_out.keyframe_insert("default_value", frame=fr)
                f += siklus
            alfa_gate = _pasang_gerbang_tampil(nt, v_out, mulai, selesai=selesai, fade_in=3, fade_out=4)
            nt.links.new(alfa_gate, mix_sh.inputs["Fac"])
            o.data.materials.append(mat)
            _anak_lokal(o, induk)
        return _tandai_vfx(induk, bayangan=False)

    # gaya == "busur" (curved sweep arc untuk rotasi/torsi/yaw)
    o = _mesh_busur_panah(f"{nama}-busur", float(radius), float(sudut), skala)
    mat, nt, em, mix_sh = _buat_mat_vfx(f"{nama}_busur")
    em.inputs["Color"].default_value = warna(hexs)
    em.inputs["Strength"].default_value = float(emisi)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    u_mulai = nt.nodes.new("ShaderNodeValue")
    u_akhir = nt.nodes.new("ShaderNodeValue")
    s_in, s_out = u_mulai.outputs[0], u_akhir.outputs[0]
    f = int(mulai)
    while f < f_end + siklus:
        f1 = f + max(3, round(siklus * 0.38))
        f2 = f + max(5, round(siklus * 0.66))
        f3 = f + max(7, round(siklus * 0.94))
        for fr, a0, a1 in ((f, 0.0, 0.0), (f1, 0.0, 1.06), (f2, 0.0, 1.06), (f3, 1.06, 1.06)):
            s_in.default_value = a0
            s_in.keyframe_insert("default_value", frame=fr)
            s_out.default_value = a1
            s_out.keyframe_insert("default_value", frame=fr)
        f += siklus

    # Masker lembut di antara [u_mulai, u_akhir].
    sub_l = nt.nodes.new("ShaderNodeMath")
    sub_l.operation = "SUBTRACT"
    nt.links.new(sep.outputs["X"], sub_l.inputs[0])
    nt.links.new(s_in, sub_l.inputs[1])
    m_l = nt.nodes.new("ShaderNodeMapRange")
    m_l.interpolation_type = "SMOOTHSTEP"
    m_l.clamp = True
    m_l.inputs["From Min"].default_value = -0.02
    m_l.inputs["From Max"].default_value = 0.06
    nt.links.new(sub_l.outputs["Value"], m_l.inputs["Value"])

    sub_r = nt.nodes.new("ShaderNodeMath")
    sub_r.operation = "SUBTRACT"
    nt.links.new(s_out, sub_r.inputs[0])
    nt.links.new(sep.outputs["X"], sub_r.inputs[1])
    m_r = nt.nodes.new("ShaderNodeMapRange")
    m_r.interpolation_type = "SMOOTHSTEP"
    m_r.clamp = True
    m_r.inputs["From Min"].default_value = -0.02
    m_r.inputs["From Max"].default_value = 0.06
    nt.links.new(sub_r.outputs["Value"], m_r.inputs["Value"])

    sweep = nt.nodes.new("ShaderNodeMath")
    sweep.operation = "MULTIPLY"
    nt.links.new(m_l.outputs["Result"], sweep.inputs[0])
    nt.links.new(m_r.outputs["Result"], sweep.inputs[1])

    alfa_base = nt.nodes.new("ShaderNodeMath")
    alfa_base.operation = "MULTIPLY"
    alfa_base.inputs[1].default_value = 0.92
    nt.links.new(sweep.outputs["Value"], alfa_base.inputs[0])

    alfa_gate = _pasang_gerbang_tampil(nt, alfa_base.outputs["Value"], mulai, selesai=selesai, fade_in=2, fade_out=4)
    nt.links.new(alfa_gate, mix_sh.inputs["Fac"])
    _animasi_linear_nt(nt)
    o.data.materials.append(mat)
    _anak_lokal(o, induk)
    return _tandai_vfx(induk, bayangan=False)


def _mesh_gumpalan_asap(nama, radius, seed=1):
    """Gugusan 4 sub-bola organik halus dalam 1 mesh agar asap bervolume alami (bukan bola tunggal keras)."""
    acak = random.Random(seed)
    bm = bmesh.new()
    sub_puffs = (
        ((0.0, 0.0, 0.0), 1.0),
        ((0.52, 0.18, -0.10), 0.72),
        ((-0.48, -0.22, -0.06), 0.68),
        ((0.08, -0.30, 0.44), 0.64),
    )
    for (ox, oy, oz), rf in sub_puffs:
        r = radius * rf * acak.uniform(0.92, 1.08)
        res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        geser = Vector((ox * radius, oy * radius, oz * radius))
        for v in res["verts"]:
            p = v.co
            riple = 1.0 + 0.08 * math.sin(p.x * 9.0 + seed) * math.cos(p.y * 8.0 - seed)
            v.co = p * riple + geser
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def _shader_asap_anime(nama, hexs, warna_bayangan, akhir, densitas):
    mat, nt, em, mix_sh = _buat_mat_vfx(nama)
    mat.use_backface_culling = True
    em.inputs["Strength"].default_value = 1.0

    # Gradasi terang atas / bayangan bawah (gaya Soft-Anime bervolume seperti awan Ghibli).
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep_n.inputs["Vector"])

    mr_n = nt.nodes.new("ShaderNodeMapRange")
    mr_n.clamp = True
    mr_n.inputs["From Min"].default_value = -0.55
    mr_n.inputs["From Max"].default_value = 0.65
    nt.links.new(sep_n.outputs["Z"], mr_n.inputs["Value"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = warna(warna_bayangan)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = warna(hexs)
    nt.links.new(mr_n.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])

    # Pelunakan tepi pakai LayerWeight + Noise 4D agar tidak ada tepian bola keras.
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    inv_f = nt.nodes.new("ShaderNodeMath")
    inv_f.operation = "SUBTRACT"
    inv_f.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv_f.inputs[1])

    mr_rim = nt.nodes.new("ShaderNodeMapRange")
    mr_rim.interpolation_type = "SMOOTHSTEP"
    mr_rim.clamp = True
    mr_rim.inputs["From Min"].default_value = 0.14
    mr_rim.inputs["From Max"].default_value = 0.78
    nt.links.new(inv_f.outputs["Value"], mr_rim.inputs["Value"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 2.4
    noise.inputs["Detail"].default_value = 3.5
    noise.inputs["Roughness"].default_value = 0.55
    nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
    if akhir > 1:
        w_in = noise.inputs["W"]
        w_in.default_value = 0.0
        w_in.keyframe_insert("default_value", frame=0)
        w_in.default_value = akhir / 65.0
        w_in.keyframe_insert("default_value", frame=akhir)

    mr_n4 = nt.nodes.new("ShaderNodeMapRange")
    mr_n4.clamp = True
    mr_n4.inputs["From Min"].default_value = 0.25
    mr_n4.inputs["From Max"].default_value = 0.75
    mr_n4.inputs["To Min"].default_value = 0.45
    mr_n4.inputs["To Max"].default_value = 1.0
    nt.links.new(noise.outputs["Fac"], mr_n4.inputs["Value"])

    tepi = nt.nodes.new("ShaderNodeMath")
    tepi.operation = "MULTIPLY"
    nt.links.new(mr_rim.outputs["Result"], tepi.inputs[0])
    nt.links.new(mr_n4.outputs["Result"], tepi.inputs[1])

    a_hidup = nt.nodes.new("ShaderNodeValue")
    a_hidup.outputs[0].default_value = 0.0

    alfa_akhir = nt.nodes.new("ShaderNodeMath")
    alfa_akhir.operation = "MULTIPLY"
    nt.links.new(tepi.outputs["Value"], alfa_akhir.inputs[0])
    nt.links.new(a_hidup.outputs[0], alfa_akhir.inputs[1])
    nt.links.new(alfa_akhir.outputs["Value"], mix_sh.inputs["Fac"])
    return mat, nt, a_hidup.outputs[0]


def asap_berkepul(
    nama,
    posisi,
    mulai,
    frame_akhir,
    tinggi_naik=2.8,
    hexs="#CBD5E1",
    warna_bayangan="#64748B",
    radius=0.32,
    jumlah=6,
    durasi=34,
    jarak_spawn=8,
    geser_xy=(0.45, 0.15),
    densitas=0.82,
    seed=1,
    selesai=None,
):
    """Kepulan asap Soft-Anime bervolume dengan tepi Fresnel+Noise 4D yang naik, mengembang, dan memudar lembut."""
    acak = random.Random(seed)
    induk = kosong(posisi)
    induk.name = nama
    dur = max(10, int(durasi))
    n_puff = max(2, int(jumlah))
    step = max(2, int(jarak_spawn))
    siklus_pool = max(dur + 2, n_puff * step)
    f_batas = int(selesai) if selesai is not None else int(frame_akhir)
    akhir_global = max(1, int(frame_akhir), f_batas + dur)

    for i in range(n_puff):
        o = _mesh_gumpalan_asap(f"{nama}-p{i}", float(radius) * acak.uniform(0.88, 1.14), seed=seed * 31 + i)
        mat, nt, a_out = _shader_asap_anime(f"{nama}_p{i}", hexs, warna_bayangan, akhir_global, densitas)
        o.data.materials.append(mat)
        _anak_lokal(o, induk)

        a_out.default_value = 0.0
        a_out.keyframe_insert("default_value", frame=0)
        o.location = (0.0, 0.0, 0.0)
        o.scale = (0.001, 0.001, 0.001)
        o.keyframe_insert("location", frame=0)
        o.keyframe_insert("scale", frame=0)

        dx = float(geser_xy[0]) + acak.uniform(-0.22, 0.22)
        dy = float(geser_xy[1]) + acak.uniform(-0.18, 0.18)
        dz = float(tinggi_naik) * acak.uniform(0.88, 1.12)
        r0 = (acak.uniform(0, 6.28), acak.uniform(0, 6.28), acak.uniform(0, 6.28))
        dr = (acak.uniform(-0.65, 0.65), acak.uniform(-0.65, 0.65), acak.uniform(-0.85, 0.85))

        f = int(mulai) + i * step
        while f < f_batas:
            f_in = f + max(3, round(dur * 0.24))
            f_mid = f + max(5, round(dur * 0.62))
            f_out = f + dur
            ox0, oy0 = acak.uniform(-0.08, 0.08), acak.uniform(-0.08, 0.08)

            o.location = (ox0, oy0, 0.0)
            o.scale = (0.35, 0.35, 0.35)
            o.rotation_euler = r0
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

            o.location = (ox0 + dx, oy0 + dy, dz)
            o.scale = (1.62, 1.62, 1.52)
            o.rotation_euler = (r0[0] + dr[0], r0[1] + dr[1], r0[2] + dr[2])
            o.keyframe_insert("location", frame=f_out)
            o.keyframe_insert("scale", frame=f_out)
            o.keyframe_insert("rotation_euler", frame=f_out)

            if f > 1:
                a_out.default_value = 0.0
                a_out.keyframe_insert("default_value", frame=f - 1)
            a_out.default_value = 0.0
            a_out.keyframe_insert("default_value", frame=f)
            a_out.default_value = float(densitas)
            a_out.keyframe_insert("default_value", frame=f_in)
            a_out.default_value = float(densitas) * 0.78
            a_out.keyframe_insert("default_value", frame=f_mid)
            a_out.default_value = 0.0
            a_out.keyframe_insert("default_value", frame=f_out)
            f += siklus_pool
        _animasi_linear_nt(nt)
    return _tandai_vfx(induk, bayangan=False)


def _bahan_tetes_air(hexs="#BAE6FD"):
    kunci = f"anime_vfx_tetes_{hexs}"
    mat = bpy.data.materials.get(kunci)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(kunci)
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    w = warna(hexs)
    bsdf.inputs["Base Color"].default_value = w
    bsdf.inputs["Roughness"].default_value = 0.06
    bsdf.inputs["Alpha"].default_value = 0.74
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.333
    nama_em = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
    bsdf.inputs[nama_em].default_value = _warna_cerah(hexs, 0.50)
    bsdf.inputs["Emission Strength"].default_value = 0.32
    return _atur_transparan_vfx(mat)


def cipratan_air(
    nama,
    posisi,
    mulai,
    jumlah=10,
    radius_sebar=0.85,
    tinggi=1.1,
    durasi=18,
    z_mendarat=None,
    hexs="#BAE6FD",
    skala=1.0,
    seed=1,
):
    """Semburan tetesan air glossy parabolik (`lontar_jatuh`) + cincin riak permukaan."""
    acak = random.Random(seed)
    mat = _bahan_tetes_air(hexs)
    cx, cy, cz = posisi
    z_tujuan = float(cz if z_mendarat is None else z_mendarat)
    induk = kosong((cx, cy, cz))
    induk.name = nama
    dur = max(8, int(durasi))
    n_tetes = max(3, int(jumlah))

    for i in range(n_tetes):
        r = 0.045 * float(skala) * acak.uniform(0.70, 1.35)
        o = bola(f"{nama}-t{i}", (0.0, 0.0, 0.0), r, hexs, subdivisi=1, bahan_obj=mat, halus=True)
        o.scale = (0.78, 0.78, 1.45)
        _anak_lokal(o, induk)
        sembunyi(o)
        f0 = int(mulai) + acak.randint(0, 3)
        f1 = f0 + max(6, round(dur * acak.uniform(0.78, 1.15)))
        tampil(o, f0)
        ang = 2.0 * math.pi * i / n_tetes + acak.uniform(-0.28, 0.28)
        jarak = float(radius_sebar) * acak.uniform(0.45, 1.12)
        tx = math.cos(ang) * jarak
        ty = math.sin(ang) * jarak
        h_puncak = float(tinggi) * acak.uniform(0.55, 1.15)
        lontar_jatuh(
            o,
            (tx, ty, z_tujuan - cz),
            h_puncak,
            f0,
            f1,
            putar_derajat=(acak.uniform(-140, 140), acak.uniform(-140, 140), 0.0),
            sembunyi_akhir=True,
        )

    # Cincin riak tipis putih-aqua yang langsung mengembang di permukaan air.
    cincin = cincin_denyut(
        f"{nama}-riak",
        (0.0, 0.0, z_tujuan - cz + 0.03),
        mulai,
        radius_awal=max(0.10, 0.16 * float(skala)),
        radius_akhir=max(0.45, float(radius_sebar) * 1.18),
        durasi=max(10, round(dur * 0.9)),
        arah=(0, 0, 1),
        hexs="#E0F7FF",
        tebal=0.06 * float(skala),
        emisi=1.25,
    )
    _anak_lokal(cincin, induk)
    return _tandai_vfx(induk, bayangan=False)


# ---------- Tahap 2: api dinamis, percikan listrik & cincin denyut ----------


def _mesh_lidah_api(nama, skala, seed=1):
    """Tiga lidah api organik bertumpuk dalam 1 mesh dengan UV vertikal v=0 (dasar) -> 1 (ujung)."""
    acak = random.Random(seed)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    s = float(skala)
    lapis = (
        (0.0, 0.0, 0.0, 0.30 * s, 1.05 * s, 0.08 * s),
        (0.10 * s, 0.04 * s, 2.1, 0.23 * s, 0.86 * s, 0.11 * s),
        (-0.09 * s, -0.05 * s, 4.2, 0.21 * s, 0.78 * s, 0.10 * s),
    )
    segs_u, segs_v = 14, 12
    for ox, oy, rot_z, r_maks, tinggi, liuk in lapis:
        cincin = []
        for iv in range(segs_v + 1):
            v = iv / segs_v
            # Profil tetesan api: bulat di dasar, mengecil tajam ke ujung.
            profil = math.sin(math.pi * (v ** 0.72)) * (1.0 - 0.30 * v)
            r = max(0.004 * s, r_maks * profil)
            z = v * tinggi
            sway_x = math.sin(v * math.pi * 1.4 + rot_z) * liuk * v
            sway_y = math.cos(v * math.pi * 1.2 - rot_z) * liuk * v * 0.7
            ring = []
            for iu in range(segs_u):
                ang = 2.0 * math.pi * iu / segs_u + rot_z
                lobus = 1.0 + 0.14 * math.sin(3.0 * ang + v * 5.0 + seed) * v
                px = ox + sway_x + math.cos(ang) * r * lobus
                py = oy + sway_y + math.sin(ang) * r * lobus
                ring.append(bm.verts.new((px, py, z)))
            cincin.append(ring)
        for iv in range(segs_v):
            v0, v1 = iv / segs_v, (iv + 1) / segs_v
            for iu in range(segs_u):
                iu2 = (iu + 1) % segs_u
                u0, u1 = iu / segs_u, (iu + 1) / segs_u
                face = bm.faces.new([cincin[iv][iu], cincin[iv][iu2], cincin[iv + 1][iu2], cincin[iv + 1][iu]])
                for loop, uv_co in zip(face.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                    loop[uv_layer].uv = uv_co
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def _shader_api_anime(nama, skala, warna_inti, warna_tengah, warna_ujung, mulai, f_end, selesai=None):
    mat, nt, em, mix_sh = _buat_mat_vfx(nama)
    mat.use_backface_culling = True
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep_uv = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep_uv.inputs["Vector"])

    # Noise 4D bergulir naik sepanjang +Z untuk jilatan api hidup setiap frame.
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    dur_f = max(1, int(f_end) - int(mulai))
    mp.inputs["Location"].default_value = (0.0, 0.0, 0.0)
    mp.inputs["Location"].keyframe_insert("default_value", frame=int(mulai))
    mp.inputs["Location"].default_value = (0.0, 0.0, -dur_f * 0.20)
    mp.inputs["Location"].keyframe_insert("default_value", frame=int(f_end))

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 3.2 / max(0.25, float(skala))
    noise.inputs["Detail"].default_value = 3.5
    noise.inputs["Roughness"].default_value = 0.58
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    w_in = noise.inputs["W"]
    w_in.default_value = 0.0
    w_in.keyframe_insert("default_value", frame=int(mulai))
    w_in.default_value = dur_f / 22.0
    w_in.keyframe_insert("default_value", frame=int(f_end))

    # v_dist = v + (noise - 0.5) * 0.45 * v (dasar tetap putih panas, ujung berkobar dinamis).
    n_cen = nt.nodes.new("ShaderNodeMath")
    n_cen.operation = "MULTIPLY_ADD"
    n_cen.inputs[1].default_value = 0.45
    n_cen.inputs[2].default_value = -0.225
    nt.links.new(noise.outputs["Fac"], n_cen.inputs[0])

    n_v = nt.nodes.new("ShaderNodeMath")
    n_v.operation = "MULTIPLY"
    nt.links.new(n_cen.outputs["Value"], n_v.inputs[0])
    nt.links.new(sep_uv.outputs["Y"], n_v.inputs[1])

    v_dist = nt.nodes.new("ShaderNodeMath")
    v_dist.operation = "ADD"
    nt.links.new(sep_uv.outputs["Y"], v_dist.inputs[0])
    nt.links.new(n_v.outputs["Value"], v_dist.inputs[1])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    e0, e1 = ramp.color_ramp.elements[0], ramp.color_ramp.elements[1]
    e0.position = 0.0
    e0.color = warna(warna_inti)
    e1.position = 0.30
    e1.color = warna(warna_tengah)
    e2 = ramp.color_ramp.elements.new(0.64)
    e2.color = warna(warna_ujung)
    e3 = ramp.color_ramp.elements.new(0.92)
    e3.color = warna("#B91C1C")
    nt.links.new(v_dist.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])

    # Emisi paling terang di inti bawah (3.6) -> hangat di ujung (2.1).
    em_str = nt.nodes.new("ShaderNodeMapRange")
    em_str.clamp = True
    em_str.inputs["From Min"].default_value = 0.0
    em_str.inputs["From Max"].default_value = 1.0
    em_str.inputs["To Min"].default_value = 3.6
    em_str.inputs["To Max"].default_value = 2.1
    nt.links.new(sep_uv.outputs["Y"], em_str.inputs["Value"])
    nt.links.new(em_str.outputs["Result"], em.inputs["Strength"])

    # Erosi ujung api + dasar membulat lembut.
    a_ujung = nt.nodes.new("ShaderNodeMapRange")
    a_ujung.interpolation_type = "SMOOTHSTEP"
    a_ujung.clamp = True
    a_ujung.inputs["From Min"].default_value = 0.56
    a_ujung.inputs["From Max"].default_value = 0.96
    a_ujung.inputs["To Min"].default_value = 1.0
    a_ujung.inputs["To Max"].default_value = 0.0
    nt.links.new(v_dist.outputs["Value"], a_ujung.inputs["Value"])

    a_dasar = nt.nodes.new("ShaderNodeMapRange")
    a_dasar.interpolation_type = "SMOOTHSTEP"
    a_dasar.clamp = True
    a_dasar.inputs["From Min"].default_value = 0.0
    a_dasar.inputs["From Max"].default_value = 0.08
    a_dasar.inputs["To Min"].default_value = 0.82
    a_dasar.inputs["To Max"].default_value = 1.0
    nt.links.new(sep_uv.outputs["Y"], a_dasar.inputs["Value"])

    a_api = nt.nodes.new("ShaderNodeMath")
    a_api.operation = "MULTIPLY"
    nt.links.new(a_ujung.outputs["Result"], a_api.inputs[0])
    nt.links.new(a_dasar.outputs["Result"], a_api.inputs[1])

    alfa_gate = _pasang_gerbang_tampil(nt, a_api.outputs["Value"], mulai, selesai=selesai, fade_in=3, fade_out=5)
    nt.links.new(alfa_gate, mix_sh.inputs["Fac"])
    _animasi_linear_nt(nt)
    return mat


def api_menyala(
    nama,
    posisi,
    mulai,
    frame_akhir,
    skala=1.0,
    warna_inti="#FFFBEB",
    warna_tengah="#FACC15",
    warna_ujung="#EA580C",
    bara=True,
    lampu=True,
    selesai=None,
    seed=1,
):
    """Lidah api berlapis beranimasi 4D Noise (putih->kuning->oranye->merah) + bara naik & lampu titik berkedip."""
    acak = random.Random(seed)
    f_end = int(selesai) if selesai is not None else max(int(mulai) + 1, int(frame_akhir))
    induk = kosong(posisi)
    induk.name = nama

    lidah = _mesh_lidah_api(f"{nama}-lidah", skala, seed=seed)
    mat_api = _shader_api_anime(f"{nama}_api", skala, warna_inti, warna_tengah, warna_ujung, mulai, f_end, selesai=selesai)
    lidah.data.materials.append(mat_api)
    _anak_lokal(lidah, induk)

    # Kedipan skala siluet lidah api tiap 3 frame.
    f = int(mulai)
    while f <= f_end:
        lidah.scale = (acak.uniform(0.93, 1.07), acak.uniform(0.93, 1.07), acak.uniform(0.90, 1.16))
        lidah.keyframe_insert("scale", frame=f)
        f += 3

    if bara:
        mat_bara = _buat_mat_vfx(f"{nama}_bara")[0]
        em_b = next(n for n in mat_bara.node_tree.nodes if n.type == "EMISSION")
        mix_b = next(n for n in mat_bara.node_tree.nodes if n.type == "MIX_SHADER")
        em_b.inputs["Color"].default_value = warna("#FDE047")
        em_b.inputs["Strength"].default_value = 5.0
        mix_b.inputs["Fac"].default_value = 0.95
        for k in range(5):
            b = bola(f"{nama}-bara-{k}", (0.0, 0.0, 0.0), 0.024 * float(skala), "#FDE047", subdivisi=1, bahan_obj=mat_bara)
            _anak_lokal(b, induk)
            b.scale = (0.001, 0.001, 0.001)
            b.keyframe_insert("scale", frame=0)
            dur_b = acak.randint(16, 26)
            fb = int(mulai) + k * 4
            while fb < f_end:
                bx0 = acak.uniform(-0.14, 0.14) * float(skala)
                by0 = acak.uniform(-0.14, 0.14) * float(skala)
                bx1 = bx0 + acak.uniform(-0.28, 0.28) * float(skala)
                by1 = by0 + acak.uniform(-0.28, 0.28) * float(skala)
                b.location = (bx0, by0, 0.22 * float(skala))
                b.scale = (1.0, 1.0, 1.0)
                b.keyframe_insert("location", frame=fb)
                b.keyframe_insert("scale", frame=fb)
                b.location = (bx1, by1, 1.85 * float(skala))
                b.scale = (0.001, 0.001, 0.001)
                b.keyframe_insert("location", frame=fb + dur_b)
                b.keyframe_insert("scale", frame=fb + dur_b)
                fb += dur_b + 4

    if lampu:
        bpy.ops.object.light_add(type="POINT", location=(0.0, 0.0, 0.42 * float(skala)))
        lp = bpy.context.active_object
        lp.name = f"{nama}-lampu"
        lp.data.color = (1.0, 0.55, 0.16)
        lp.data.shadow_soft_size = 0.25 * float(skala)
        _anak_lokal(lp, induk)
        daya_dasar = 36.0 * (float(skala) ** 2)
        if int(mulai) > 0:
            lp.data.energy = 0.0
            lp.data.keyframe_insert("energy", frame=0)
            lp.data.keyframe_insert("energy", frame=max(0, int(mulai) - 1))
        f = int(mulai)
        while f <= f_end:
            lp.data.energy = daya_dasar * acak.uniform(0.76, 1.24)
            lp.data.keyframe_insert("energy", frame=f)
            f += 3
        if selesai is not None:
            lp.data.energy = 0.0
            lp.data.keyframe_insert("energy", frame=f_end + 1)

    return _tandai_vfx(induk, bayangan=False)


def _mesh_percik_zigzag(nama, jumlah, radius, seed=1):
    """Kumpulan garis percikan zig-zag runcing radial (UV u=0 pusat -> u=1 ujung)."""
    acak = random.Random(seed)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for _ in range(max(3, int(jumlah))):
        arah = Vector((acak.uniform(-1, 1), acak.uniform(-1, 1), acak.uniform(-0.35, 1.0)))
        if arah.length < 1e-4:
            arah = Vector((1.0, 0.0, 0.4))
        arah.normalize()
        _, n_vec, b_vec = _basis_ortogonal(arah)
        panjang = float(radius) * acak.uniform(0.55, 1.15)
        seg = 4
        pts = [Vector((0.0, 0.0, 0.0))]
        for s in range(1, seg + 1):
            t = s / seg
            jitter = (n_vec * acak.uniform(-1, 1) + b_vec * acak.uniform(-1, 1)) * (panjang * 0.14 * math.sin(math.pi * t))
            pts.append(arah * (panjang * t) + jitter)
        for sumbu in (n_vec, b_vec):
            kiri, kanan = [], []
            for s, p in enumerate(pts):
                u = s / seg
                hw = max(0.004, float(radius) * 0.042 * (1.0 - 0.85 * u))
                kiri.append(bm.verts.new(p - sumbu * hw))
                kanan.append(bm.verts.new(p + sumbu * hw))
            for s in range(seg):
                u0, u1 = s / seg, (s + 1) / seg
                face = bm.faces.new([kiri[s], kanan[s], kanan[s + 1], kiri[s + 1]])
                for loop, uv_co in zip(face.loops, ((u0, 0.0), (u0, 1.0), (u1, 1.0), (u1, 0.0))):
                    loop[uv_layer].uv = uv_co
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def percikan_listrik(
    nama,
    posisi,
    mulai,
    durasi=10,
    jumlah=8,
    radius=0.65,
    hexs="#FEF08A",
    warna_inti="#FFFFFF",
    ulang=1,
    jeda=14,
    seed=1,
):
    """Percikan listrik / korsleting zig-zag radial bercahaya tajam dengan dukungan letikan berulang."""
    acak = random.Random(seed)
    o = _mesh_percik_zigzag(nama, jumlah, radius, seed=seed)
    o.location = posisi
    mat, nt, em, mix_sh = _buat_mat_vfx(nama)
    em.inputs["Strength"].default_value = 5.5

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = "RGBA"
    wi = [i for i in mix_w.inputs if i.type == "RGBA"]
    wo = next(o_s for o_s in mix_w.outputs if o_s.type == "RGBA")
    wi[0].default_value = warna(warna_inti)
    wi[1].default_value = warna(hexs)
    mr_w = nt.nodes.new("ShaderNodeMapRange")
    mr_w.clamp = True
    mr_w.inputs["From Min"].default_value = 0.20
    mr_w.inputs["From Max"].default_value = 0.72
    nt.links.new(sep.outputs["X"], mr_w.inputs["Value"])
    nt.links.new(mr_w.outputs["Result"], mix_w.inputs[0])
    nt.links.new(wo, em.inputs["Color"])

    a_val = nt.nodes.new("ShaderNodeValue")
    v_out = a_val.outputs[0]
    v_out.default_value = 0.0
    v_out.keyframe_insert("default_value", frame=0)

    o.scale = (0.001, 0.001, 0.001)
    o.keyframe_insert("scale", frame=0)

    dur = max(4, int(durasi))
    jarak = max(dur + 2, int(jeda))
    for r in range(max(1, int(ulang))):
        f0 = int(mulai) + r * jarak
        f_puncak = f0 + min(2, dur // 2)
        f_akhir = f0 + dur
        rot = (acak.uniform(0, 6.28), acak.uniform(0, 6.28), acak.uniform(0, 6.28))

        if f0 > 0:
            o.scale = (0.001, 0.001, 0.001)
            o.keyframe_insert("scale", frame=f0 - 1)
            v_out.default_value = 0.0
            v_out.keyframe_insert("default_value", frame=f0 - 1)
        o.rotation_euler = rot
        o.keyframe_insert("rotation_euler", frame=f0)
        o.scale = (0.55, 0.55, 0.55)
        o.keyframe_insert("scale", frame=f0)
        v_out.default_value = 1.0
        v_out.keyframe_insert("default_value", frame=f0)

        o.scale = (1.12, 1.12, 1.12)
        o.keyframe_insert("scale", frame=f_puncak)
        v_out.default_value = 0.92
        v_out.keyframe_insert("default_value", frame=f_puncak)

        o.scale = (1.28, 1.28, 1.28)
        o.keyframe_insert("scale", frame=max(f_puncak + 1, f_akhir - 1))
        o.scale = (0.001, 0.001, 0.001)
        o.keyframe_insert("scale", frame=f_akhir)
        v_out.default_value = 0.0
        v_out.keyframe_insert("default_value", frame=f_akhir)

    # Ekor tipis di ujung percikan.
    u_fade = nt.nodes.new("ShaderNodeMapRange")
    u_fade.clamp = True
    u_fade.inputs["From Min"].default_value = 0.75
    u_fade.inputs["From Max"].default_value = 1.0
    u_fade.inputs["To Min"].default_value = 1.0
    u_fade.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["X"], u_fade.inputs["Value"])

    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"
    nt.links.new(v_out, mul_a.inputs[0])
    nt.links.new(u_fade.outputs["Result"], mul_a.inputs[1])
    nt.links.new(mul_a.outputs["Value"], mix_sh.inputs["Fac"])
    _animasi_linear_nt(nt)
    o.data.materials.append(mat)
    return _tandai_vfx(o, bayangan=False)


def _mesh_cincin_annulus(nama, lebar_relatif=0.14, segs=48):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    r_in = max(0.35, 1.0 - float(lebar_relatif))
    dalam, luar = [], []
    for i in range(segs):
        t = 2.0 * math.pi * i / segs
        ca, sa = math.cos(t), math.sin(t)
        dalam.append(bm.verts.new((ca * r_in, sa * r_in, 0.0)))
        luar.append(bm.verts.new((ca, sa, 0.0)))
    for i in range(segs):
        j = (i + 1) % segs
        u0, u1 = i / segs, (i + 1) / segs
        face = bm.faces.new([dalam[i], luar[i], luar[j], dalam[j]])
        for loop, uv_co in zip(face.loops, ((u0, 0.0), (u0, 1.0), (u1, 1.0), (u1, 0.0))):
            loop[uv_layer].uv = uv_co
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def cincin_denyut(
    nama,
    posisi,
    mulai,
    radius_awal=0.18,
    radius_akhir=1.35,
    durasi=16,
    arah=(0, 0, 1),
    hexs="#38BDF8",
    tebal=0.08,
    emisi=2.4,
    ulang=1,
    jeda=18,
):
    """Cincin dampak / snap-click / gelombang tekanan yang mengembang snappy lalu memudar transparan."""
    r0 = max(0.02, float(radius_awal))
    r1 = max(r0 + 0.05, float(radius_akhir))
    lebar_rel = min(0.55, max(0.05, float(tebal) / r1))
    o = _mesh_cincin_annulus(nama, lebar_relatif=lebar_rel)
    o.location = posisi
    ax = Vector(arah)
    if ax.length < 1e-6:
        ax = Vector((0.0, 0.0, 1.0))
    else:
        ax.normalize()
    o.rotation_euler = ax.to_track_quat("Z", "Y").to_euler()

    mat, nt, em, mix_sh = _buat_mat_vfx(nama)
    em.inputs["Color"].default_value = warna(hexs)
    em.inputs["Strength"].default_value = float(emisi)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Profil radial lembut di tengah ketebalan cincin (v = 0..1).
    v_pusat = nt.nodes.new("ShaderNodeMath")
    v_pusat.operation = "MULTIPLY_ADD"
    v_pusat.inputs[1].default_value = 2.0
    v_pusat.inputs[2].default_value = -1.0
    nt.links.new(sep.outputs["Y"], v_pusat.inputs[0])
    v_abs = nt.nodes.new("ShaderNodeMath")
    v_abs.operation = "ABSOLUTE"
    nt.links.new(v_pusat.outputs["Value"], v_abs.inputs[0])

    band = nt.nodes.new("ShaderNodeMapRange")
    band.interpolation_type = "SMOOTHSTEP"
    band.clamp = True
    band.inputs["From Min"].default_value = 0.22
    band.inputs["From Max"].default_value = 1.0
    band.inputs["To Min"].default_value = 1.0
    band.inputs["To Max"].default_value = 0.0
    nt.links.new(v_abs.outputs["Value"], band.inputs["Value"])

    a_val = nt.nodes.new("ShaderNodeValue")
    v_out = a_val.outputs[0]
    v_out.default_value = 0.0
    v_out.keyframe_insert("default_value", frame=0)

    o.scale = (0.001, 0.001, 0.001)
    o.keyframe_insert("scale", frame=0)

    dur = max(6, int(durasi))
    jarak = max(dur + 2, int(jeda))
    for r in range(max(1, int(ulang))):
        f0 = int(mulai) + r * jarak
        f_puncak = f0 + max(2, round(dur * 0.20))
        f_akhir = f0 + dur
        if f0 > 0:
            o.scale = (0.001, 0.001, 0.001)
            o.keyframe_insert("scale", frame=f0 - 1)
            v_out.default_value = 0.0
            v_out.keyframe_insert("default_value", frame=f0 - 1)
        o.scale = (r0, r0, r0)
        o.keyframe_insert("scale", frame=f0)
        ubah(o, "scale", (r1, r1, r1), f0, f_akhir, gaya="snappy")
        v_out.default_value = 0.0
        v_out.keyframe_insert("default_value", frame=f0)
        v_out.default_value = 0.95
        v_out.keyframe_insert("default_value", frame=f_puncak)
        v_out.default_value = 0.0
        v_out.keyframe_insert("default_value", frame=f_akhir)
        o.scale = (0.001, 0.001, 0.001)
        o.keyframe_insert("scale", frame=f_akhir + 1)

    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"
    nt.links.new(band.outputs["Result"], mul_a.inputs[0])
    nt.links.new(v_out, mul_a.inputs[1])
    nt.links.new(mul_a.outputs["Value"], mix_sh.inputs["Fac"])
    _animasi_linear_nt(nt)
    o.data.materials.append(mat)
    return _tandai_vfx(o, bayangan=False)


def _mesh_punggungan_ombak(nama, panjang_x, lebar_y, tinggi, arah=1, seed=1, segs_x=22, segs_y=24):
    """Punggungan ombak melengkung asimetris (*cresting wave*) dengan ujung melandai halus ke permukaan air."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    sgn = 1.0 if arah >= 0 else -1.0
    t_crest = 0.72
    grid = []
    for iy in range(segs_y + 1):
        v = iy / segs_y
        y = (v - 0.5) * float(lebar_y)
        env_v = math.sin(math.pi * v) ** 0.55
        x_sway = 0.14 * float(panjang_x) * math.sin(2.0 * math.pi * v + seed * 1.1) * math.sin(math.pi * v)
        h_var = 1.0 + 0.14 * math.sin(3.0 * math.pi * v + seed * 0.7)
        baris = []
        for ix in range(segs_x + 1):
            u = ix / segs_x
            if u <= t_crest:
                h_u = math.sin(0.5 * math.pi * (u / t_crest)) ** 1.35
            else:
                h_u = math.cos(0.5 * math.pi * ((u - t_crest) / (1.0 - t_crest))) ** 0.75
            curl = 0.12 * float(panjang_x) * math.exp(-(((u - 0.72) / 0.17) ** 2))
            x = ((u - 0.5) * float(panjang_x) + curl * env_v + x_sway) * sgn
            z = float(tinggi) * h_u * env_v * h_var - 0.04
            baris.append(bm.verts.new((x, y, z)))
        grid.append(baris)

    for iy in range(segs_y):
        v0, v1 = iy / segs_y, (iy + 1) / segs_y
        for ix in range(segs_x):
            u0, u1 = ix / segs_x, (ix + 1) / segs_x
            face = bm.faces.new([grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]])
            for loop, uv_co in zip(face.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                loop[uv_layer].uv = uv_co
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def _shader_ombak_anime(nama, tinggi, hexs_dalam, hexs_puncak, hexs_buih, mulai, f_end, selesai=None):
    mat, nt, em, mix_sh = _buat_mat_vfx(nama)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep_uv = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep_uv.inputs["Vector"])

    sep_obj = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep_obj.inputs["Vector"])

    h_norm = nt.nodes.new("ShaderNodeMapRange")
    h_norm.clamp = True
    h_norm.inputs["From Min"].default_value = 0.0
    h_norm.inputs["From Max"].default_value = max(0.08, float(tinggi))
    nt.links.new(sep_obj.outputs["Z"], h_norm.inputs["Value"])

    # Noise 4D posisi dunia untuk buih puncak (whitecap) organik yang terus bergerak.
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 4.5
    noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
    dur_f = max(1, int(f_end) - int(mulai))
    w_in = noise.inputs["W"]
    w_in.default_value = 0.0
    w_in.keyframe_insert("default_value", frame=int(mulai))
    w_in.default_value = dur_f / 42.0
    w_in.keyframe_insert("default_value", frame=int(f_end))

    # Gradasi tubuh air ombak: biru dalam -> pirus cerah tembus cahaya -> cyan muda.
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    e0, e1 = ramp.color_ramp.elements[0], ramp.color_ramp.elements[1]
    e0.position = 0.0
    e0.color = warna(hexs_dalam)
    e1.position = 0.56
    e1.color = warna(hexs_puncak)
    e2 = ramp.color_ramp.elements.new(0.86)
    e2.color = warna("#A5F3FC")
    nt.links.new(h_norm.outputs["Result"], ramp.inputs["Fac"])

    # Masker buih putih bergerigi di bibir puncak ombak.
    n_shift = nt.nodes.new("ShaderNodeMath")
    n_shift.operation = "MULTIPLY_ADD"
    n_shift.inputs[1].default_value = 0.52
    n_shift.inputs[2].default_value = -0.24
    nt.links.new(noise.outputs["Fac"], n_shift.inputs[0])

    foam_drive = nt.nodes.new("ShaderNodeMath")
    foam_drive.operation = "ADD"
    nt.links.new(h_norm.outputs["Result"], foam_drive.inputs[0])
    nt.links.new(n_shift.outputs["Value"], foam_drive.inputs[1])

    busa = nt.nodes.new("ShaderNodeMapRange")
    busa.interpolation_type = "SMOOTHSTEP"
    busa.clamp = True
    busa.inputs["From Min"].default_value = 0.66
    busa.inputs["From Max"].default_value = 0.86
    nt.links.new(foam_drive.outputs["Value"], busa.inputs["Value"])

    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = "RGBA"
    wi = [i for i in mix_w.inputs if i.type == "RGBA"]
    wo = next(o for o in mix_w.outputs if o.type == "RGBA")
    wi[1].default_value = warna(hexs_buih)
    nt.links.new(busa.outputs["Result"], mix_w.inputs[0])
    nt.links.new(ramp.outputs["Color"], wi[0])
    nt.links.new(wo, em.inputs["Color"])

    em_str = nt.nodes.new("ShaderNodeMath")
    em_str.operation = "MULTIPLY_ADD"
    em_str.inputs[1].default_value = 0.35
    em_str.inputs[2].default_value = 1.05
    nt.links.new(busa.outputs["Result"], em_str.inputs[0])
    nt.links.new(em_str.outputs["Value"], em.inputs["Strength"])

    # Pemudaran halus pada seluruh tepi (depan, belakang, kiri, kanan, dan dasar) agar menyatu ke bahan_air().
    u_in = nt.nodes.new("ShaderNodeMapRange")
    u_in.interpolation_type = "SMOOTHSTEP"
    u_in.clamp = True
    u_in.inputs["From Min"].default_value = 0.0
    u_in.inputs["From Max"].default_value = 0.18
    nt.links.new(sep_uv.outputs["X"], u_in.inputs["Value"])

    u_out = nt.nodes.new("ShaderNodeMapRange")
    u_out.interpolation_type = "SMOOTHSTEP"
    u_out.clamp = True
    u_out.inputs["From Min"].default_value = 0.90
    u_out.inputs["From Max"].default_value = 1.0
    u_out.inputs["To Min"].default_value = 1.0
    u_out.inputs["To Max"].default_value = 0.0
    nt.links.new(sep_uv.outputs["X"], u_out.inputs["Value"])

    v_in = nt.nodes.new("ShaderNodeMapRange")
    v_in.interpolation_type = "SMOOTHSTEP"
    v_in.clamp = True
    v_in.inputs["From Min"].default_value = 0.0
    v_in.inputs["From Max"].default_value = 0.16
    nt.links.new(sep_uv.outputs["Y"], v_in.inputs["Value"])

    v_out = nt.nodes.new("ShaderNodeMapRange")
    v_out.interpolation_type = "SMOOTHSTEP"
    v_out.clamp = True
    v_out.inputs["From Min"].default_value = 0.84
    v_out.inputs["From Max"].default_value = 1.0
    v_out.inputs["To Min"].default_value = 1.0
    v_out.inputs["To Max"].default_value = 0.0
    nt.links.new(sep_uv.outputs["Y"], v_out.inputs["Value"])

    h_fade = nt.nodes.new("ShaderNodeMapRange")
    h_fade.interpolation_type = "SMOOTHSTEP"
    h_fade.clamp = True
    h_fade.inputs["From Min"].default_value = 0.0
    h_fade.inputs["From Max"].default_value = 0.18
    h_fade.inputs["To Min"].default_value = 0.0
    h_fade.inputs["To Max"].default_value = 0.92
    nt.links.new(h_norm.outputs["Result"], h_fade.inputs["Value"])

    m_uv1 = nt.nodes.new("ShaderNodeMath")
    m_uv1.operation = "MULTIPLY"
    nt.links.new(u_in.outputs["Result"], m_uv1.inputs[0])
    nt.links.new(u_out.outputs["Result"], m_uv1.inputs[1])

    m_uv2 = nt.nodes.new("ShaderNodeMath")
    m_uv2.operation = "MULTIPLY"
    nt.links.new(v_in.outputs["Result"], m_uv2.inputs[0])
    nt.links.new(v_out.outputs["Result"], m_uv2.inputs[1])

    m_uv = nt.nodes.new("ShaderNodeMath")
    m_uv.operation = "MULTIPLY"
    nt.links.new(m_uv1.outputs["Value"], m_uv.inputs[0])
    nt.links.new(m_uv2.outputs["Value"], m_uv.inputs[1])

    a_badan = nt.nodes.new("ShaderNodeMath")
    a_badan.operation = "MULTIPLY"
    nt.links.new(m_uv.outputs["Value"], a_badan.inputs[0])
    nt.links.new(h_fade.outputs["Result"], a_badan.inputs[1])

    a_siklus = nt.nodes.new("ShaderNodeValue")
    a_siklus.outputs[0].default_value = 1.0

    a_total = nt.nodes.new("ShaderNodeMath")
    a_total.operation = "MULTIPLY"
    nt.links.new(a_badan.outputs["Value"], a_total.inputs[0])
    nt.links.new(a_siklus.outputs[0], a_total.inputs[1])

    alfa_gate = _pasang_gerbang_tampil(nt, a_total.outputs["Value"], mulai, selesai=selesai, fade_in=4, fade_out=6)
    nt.links.new(alfa_gate, mix_sh.inputs["Fac"])
    return mat, nt, a_siklus.outputs[0]


def gelombang_ombak(
    nama,
    x_rentang=(-7.0, 7.0),
    y=0.0,
    z_air=0.0,
    mulai=0,
    frame_akhir=150,
    lebar_y=3.2,
    tinggi=0.62,
    panjang_x=1.85,
    jumlah=3,
    arah=1,
    detik_siklus=2.6,
    hexs_dalam="#0E6BA8",
    hexs_puncak="#38BDF8",
    hexs_buih="#F0FBFF",
    selesai=None,
    seed=1,
):
    """Deretan punggungan ombak melengkung berbusa 4D Noise yang bergulung menyatu dengan `bahan_air()`."""
    acak = random.Random(seed)
    fps = max(1, int(rencana().get("fps", 30)))
    siklus = max(20, round(fps * max(0.6, float(detik_siklus))))
    f_end = int(selesai) if selesai is not None else max(int(mulai) + 1, int(frame_akhir))
    x0, x1 = (float(x_rentang[0]), float(x_rentang[1])) if arah >= 0 else (float(x_rentang[1]), float(x_rentang[0]))
    induk = kosong((0.0, float(y), float(z_air)))
    induk.name = nama

    n_gel = max(1, int(jumlah))
    for k in range(n_gel):
        w_y = float(lebar_y) * acak.uniform(0.86, 1.16)
        h_k = float(tinggi) * acak.uniform(0.85, 1.15)
        p_x = float(panjang_x) * acak.uniform(0.90, 1.12)
        o = _mesh_punggungan_ombak(f"{nama}-g{k}", p_x, w_y, h_k, arah=arah, seed=seed * 19 + k)
        mat, nt, a_out = _shader_ombak_anime(
            f"{nama}_g{k}",
            h_k,
            hexs_dalam,
            hexs_puncak,
            hexs_buih,
            mulai,
            f_end,
            selesai=selesai,
        )
        o.data.materials.append(mat)
        _anak_lokal(o, induk)

        y_off = acak.uniform(-0.35, 0.35)
        f = int(mulai) - siklus + round(k * siklus / n_gel)
        resets = set()
        while f < f_end + siklus:
            f_in = f + max(3, round(siklus * 0.16))
            f_puncak = f + max(6, round(siklus * 0.55))
            f_turun = f + max(8, round(siklus * 0.80))
            f_out = f + siklus - 1
            if f_out >= 0:
                o.location = (x0, y_off, 0.0)
                o.scale = (1.0, 1.0, 0.72)
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("scale", frame=f)

                o.scale = (1.0, 1.0, 1.14)
                o.keyframe_insert("scale", frame=f_puncak)

                o.location = (x1, y_off, 0.0)
                o.scale = (1.0, 1.0, 0.68)
                o.keyframe_insert("location", frame=f_out)
                o.keyframe_insert("scale", frame=f_out)
                resets.add(f_out)

                for fr, val in ((f, 0.0), (f_in, 1.0), (f_turun, 0.92), (f_out, 0.0)):
                    a_out.default_value = val
                    a_out.keyframe_insert("default_value", frame=fr)
            f += siklus
        _setel_siklus_reset_konstan(o, resets)
        _animasi_linear_nt(nt)

    return _tandai_vfx(induk, bayangan=False)


# ---------- Fase C: cutaway mekanis, animasi teknik, & VFX fluida/termal cepat ----------


def _kumpul_mesh(target):
    daftar = target if isinstance(target, (list, tuple, set)) else (target,)
    hasil = []
    terlihat = set()
    for item in daftar:
        if item is None:
            continue
        for o in (item, *getattr(item, "children_recursive", ())):
            if o.type == "MESH" and o.data is not None and o not in terlihat:
                terlihat.add(o)
                hasil.append(o)
    return hasil


def potong_cutaway(
    target,
    nama="cutaway",
    posisi=(0.0, -0.5, 0.0),
    ukuran=(2.0, 1.0, 2.0),
    geser_dari=None,
    mulai=0,
    selesai=15,
    warna_penampang="#E5C07B",
):
    """Potongan Boolean `DIFFERENCE` dinamis dengan warna penampang solid (ala cutaway keran/mesin)."""
    from aset.lookdev import bahan_stylized

    mat_potong = (
        bahan_stylized(warna_penampang, kasar=0.45, ao=0.18)
        if inti.pakai_stylized()
        else bahan(warna_penampang)
    )
    pos_awal = geser_dari if geser_dari is not None else posisi
    pemotong = kotak(f"{nama}-pemotong", pos_awal, ukuran, warna_penampang, bevel=False, bahan_obj=mat_potong)
    pemotong.hide_render = True
    pemotong.display_type = "WIRE"
    if hasattr(pemotong, "visible_shadow"):
        pemotong.visible_shadow = False
    tanpa_garis(pemotong)

    for o in _kumpul_mesh(target):
        if mat_potong.name not in [m.name for m in o.data.materials if m is not None]:
            o.data.materials.append(mat_potong)
        mod = o.modifiers.new(f"cutaway-{nama}", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = pemotong
        solver_items = [it.identifier for it in mod.bl_rna.properties["solver"].enum_items]
        for pilihan in ("FLOAT", "FAST", "EXACT"):
            if pilihan in solver_items:
                mod.solver = pilihan
                break

    if geser_dari is not None and selesai > mulai:
        pemotong.location = geser_dari
        pemotong.keyframe_insert("location", frame=int(mulai))
        ubah(pemotong, "location", posisi, int(mulai), int(selesai), gaya="halus")
    return pemotong


def tukar_exploded(obj_lama, obj_baru, vektor_angkat=(0.0, 0.0, 0.75), mulai=0, durasi=24):
    """Animasi bongkar-pasang *exploded-view*: angkat `obj_lama` keluar, lalu jatuhkan `obj_baru` ke posisinya."""
    f0 = int(mulai)
    dur = max(6, int(durasi))
    f_mid = f0 + dur // 2
    f_end = f0 + dur
    v_off = Vector(vektor_angkat)

    bpy.context.scene.frame_set(f0)
    p0 = obj_lama.location.copy()
    p_atas = p0 + v_off
    s_lama = tuple(obj_lama.scale)
    s_baru = tuple(obj_baru.scale)

    # 1. Angkat obj_lama lalu sembunyikan di tengah durasi
    obj_lama.location = p0
    obj_lama.scale = s_lama
    obj_lama.keyframe_insert("location", frame=f0)
    obj_lama.keyframe_insert("scale", frame=f0)
    ubah(obj_lama, "location", tuple(p_atas), f0, f_mid, gaya="snappy")
    obj_lama.scale = s_lama
    obj_lama.keyframe_insert("scale", frame=max(f0, f_mid - 2))
    obj_lama.scale = (0.001, 0.001, 0.001)
    obj_lama.keyframe_insert("scale", frame=f_mid)

    # 2. Munculkan obj_baru di atas pada f_mid lalu jatuhkan tepat ke p0
    obj_baru.location = p_atas
    obj_baru.scale = (0.001, 0.001, 0.001)
    obj_baru.keyframe_insert("location", frame=0)
    obj_baru.keyframe_insert("scale", frame=0)
    obj_baru.keyframe_insert("scale", frame=max(0, f_mid - 1))
    obj_baru.location = p_atas
    obj_baru.scale = s_baru
    obj_baru.keyframe_insert("location", frame=f_mid)
    obj_baru.keyframe_insert("scale", frame=f_mid)
    ubah(obj_baru, "location", tuple(p0), f_mid, f_end, gaya="berat")
    return {"lama": obj_lama, "baru": obj_baru, "frame_tukar": f_mid}


def geser_elastomer(target, amplitudo=0.12, mulai=0, selesai=60, sumbu="X", siklus=24):
    """Deformasi geser (*shear*) horizontal berbasis Lattice 2x2x2 (atas bergeser, alas diam — ala bantalan karet)."""
    meshes = _kumpul_mesh(target)
    if not meshes:
        return None
    bpy.context.view_layer.update()
    xs, ys, zs = [], [], []
    for o in meshes:
        for b in o.bound_box:
            v = o.matrix_world @ Vector(b)
            xs.append(v.x)
            ys.append(v.y)
            zs.append(v.z)
    cx, cy, cz = (min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5, (min(zs) + max(zs)) * 0.5
    sx = max(0.08, max(xs) - min(xs) + 0.04)
    sy = max(0.08, max(ys) - min(ys) + 0.04)
    sz = max(0.08, max(zs) - min(zs) + 0.02)

    lat_data = bpy.data.lattices.new(f"geser-lat-{mulai}")
    lat_data.points_u = 2
    lat_data.points_v = 2
    lat_data.points_w = 2
    lat_obj = bpy.data.objects.new(f"geser-lat-{mulai}", lat_data)
    lat_obj.location = (cx, cy, cz)
    lat_obj.scale = (sx, sy, sz)
    lat_obj.hide_render = True
    bpy.context.collection.objects.link(lat_obj)

    lat_obj.shape_key_add(name="Basis", from_mix=False)
    sk = lat_obj.shape_key_add(name="Geser", from_mix=False)
    sk.slider_min = -1.5
    sk.slider_max = 1.5
    idx_s = 0 if sumbu.upper() == "X" else 1
    skala_s = sx if idx_s == 0 else sy
    delta_lokal = float(amplitudo) / skala_s
    for pt_basis, pt_geser in zip(lat_data.points, sk.data):
        if pt_basis.co.z > 0.0:
            co = pt_geser.co.copy()
            co[idx_s] += delta_lokal
            pt_geser.co = co

    for o in meshes:
        mod = o.modifiers.new(f"geser-{mulai}", "LATTICE")
        mod.object = lat_obj

    sk.value = 0.0
    sk.keyframe_insert("value", frame=int(mulai))
    setengah = max(4, int(siklus) // 2)
    f, arah = int(mulai) + setengah, 1
    while f < int(selesai):
        sk.value = float(arah)
        sk.keyframe_insert("value", frame=f)
        f += setengah
        arah = -arah
    sk.value = 0.0
    sk.keyframe_insert("value", frame=int(selesai))
    return lat_obj


def sorot_kontur(target, warna_sorot="#F59E0B", tebal=0.014, mulai=0, selesai=None, emisi=3.2):
    """Outline kontur menyala (*inverted-hull Solidify*) tanpa raytracing (ala sorotan huruf I pada gelagar)."""
    mat = bpy.data.materials.new(f"anime_vfx_kontur_{warna_sorot}_{mulai}")
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = warna(warna_sorot)
    em.inputs["Strength"].default_value = float(emisi)
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    mat.use_backface_culling = True
    if hasattr(mat, "shadow_method"):
        mat.shadow_method = "NONE"

    st_in = em.inputs["Strength"]
    m0 = max(0, int(mulai))
    if m0 > 0:
        st_in.default_value = 0.0
        st_in.keyframe_insert("default_value", frame=0)
        st_in.keyframe_insert("default_value", frame=max(0, m0 - 1))
        st_in.default_value = float(emisi)
        st_in.keyframe_insert("default_value", frame=m0 + 4)
    else:
        st_in.default_value = float(emisi)
        st_in.keyframe_insert("default_value", frame=0)
    if selesai is not None:
        f_end = max(m0 + 2, int(selesai))
        st_in.default_value = float(emisi)
        st_in.keyframe_insert("default_value", frame=max(m0, f_end - 4))
        st_in.default_value = 0.0
        st_in.keyframe_insert("default_value", frame=f_end)

    mods = []
    for o in _kumpul_mesh(target):
        slot_idx = len(o.data.materials)
        o.data.materials.append(mat)
        mod = o.modifiers.new(f"kontur-{mulai}", "SOLIDIFY")
        mod.thickness = -abs(float(tebal))
        mod.offset = 1.0
        mod.use_flip_normals = True
        mod.use_rim = False
        mod.material_offset = slot_idx
        mods.append(mod)
    return {"bahan": mat, "modifiers": mods}


def ayun_teredam(o, sumbu="X", sudut_awal=28.0, mulai=0, selesai=60, ayunan=3, redaman=0.55):
    """Ayunan pegas teredam eksponensial (mis. papan gantung pintu 'LAGI MANDI' yang berayun lalu diam)."""
    idx = "XYZ".index(sumbu.upper())
    f0, f1 = int(mulai), max(int(mulai) + 4, int(selesai))
    bpy.context.scene.frame_set(f0)
    r0 = list(o.rotation_euler)
    o.keyframe_insert("rotation_euler", frame=f0)

    puncak = max(2, int(ayunan) * 2)
    langkah = (f1 - f0) / (puncak + 1)
    for k in range(puncak):
        fk = round(f0 + (k + 1) * langkah)
        amp = float(sudut_awal) * ((-float(redaman)) ** k)
        rk = list(r0)
        rk[idx] += math.radians(amp)
        o.rotation_euler = tuple(rk)
        o.keyframe_insert("rotation_euler", frame=fk)

    o.rotation_euler = tuple(r0)
    o.keyframe_insert("rotation_euler", frame=f1)
    return o


def fluida_pipa(
    nama,
    titik,
    radius=0.055,
    mulai=0,
    frame_akhir=150,
    warna_a="#38BDF8",
    warna_b=None,
    warna_tengah="#FB923C",
    faktor_campur=None,
    detik_siklus=0.9,
    sisi=12,
    selesai=None,
):
    """Fluida mengalir dalam pipa/kurva 3D lengkap dengan gelembung bergerak & pencampuran 2 warna secara live."""
    pts, _ = _interpolasi_kurva_3d(titik, langkah_per_seg=12)
    _, normals, binormals = _frame_kurva_3d(pts)
    o = _mesh_tabung_kurva(nama, pts, normals, binormals, float(radius), sisi=sisi)

    mat = bpy.data.materials.new(f"anime_vfx_fluida_{nama}")
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.08
    bsdf.inputs["Alpha"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.85
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    _atur_transparan_vfx(mat)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Gulir gelembung sepanjang sumbu U (arah aliran)
    fps = max(1, int(rencana().get("fps", 30)))
    f_end = int(selesai) if selesai is not None else max(int(mulai) + 1, int(frame_akhir))
    t_akhir = max(1, f_end - int(mulai)) / max(1.0, fps * max(0.15, float(detik_siklus)))
    t_val = nt.nodes.new("ShaderNodeValue")
    t_val.outputs[0].default_value = 0.0
    t_val.outputs[0].keyframe_insert("default_value", frame=int(mulai))
    t_val.outputs[0].default_value = t_akhir * 3.0
    t_val.outputs[0].keyframe_insert("default_value", frame=f_end)

    u_scroll = nt.nodes.new("ShaderNodeMath")
    u_scroll.operation = "SUBTRACT"
    nt.links.new(sep.outputs["X"], u_scroll.inputs[0])
    nt.links.new(t_val.outputs[0], u_scroll.inputs[1])

    comb_uv = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u_scroll.outputs["Value"], comb_uv.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb_uv.inputs["Y"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.voronoi_dimensions = "2D"
    vor.feature = "F1"
    vor.inputs["Scale"].default_value = 9.0
    vor.inputs["Randomness"].default_value = 0.90
    nt.links.new(comb_uv.outputs["Vector"], vor.inputs["Vector"])

    mr_bub = nt.nodes.new("ShaderNodeMapRange")
    mr_bub.interpolation_type = "SMOOTHSTEP"
    mr_bub.clamp = True
    mr_bub.inputs["From Min"].default_value = 0.04
    mr_bub.inputs["From Max"].default_value = 0.16
    mr_bub.inputs["To Min"].default_value = 0.78
    mr_bub.inputs["To Max"].default_value = 0.0
    nt.links.new(vor.outputs["Distance"], mr_bub.inputs["Value"])

    # Warna dasar atau pencampuran 2 warna (0=warna_a -> 0.5=warna_tengah -> 1.0=warna_b)
    val_campur = nt.nodes.new("ShaderNodeValue")
    val_campur.name = "campur_warna"
    val_campur.outputs[0].default_value = 0.0

    if warna_b is not None:
        mr_c1 = nt.nodes.new("ShaderNodeMapRange")
        mr_c1.clamp = True
        mr_c1.inputs["From Min"].default_value = 0.0
        mr_c1.inputs["From Max"].default_value = 0.5
        nt.links.new(val_campur.outputs[0], mr_c1.inputs["Value"])

        mix_c1 = nt.nodes.new("ShaderNodeMix")
        mix_c1.data_type = "RGBA"
        c1i = [i for i in mix_c1.inputs if i.type == "RGBA"]
        c1o = next(s for s in mix_c1.outputs if s.type == "RGBA")
        c1i[0].default_value = warna(warna_a)
        c1i[1].default_value = warna(warna_tengah)
        nt.links.new(mr_c1.outputs["Result"], mix_c1.inputs[0])

        mr_c2 = nt.nodes.new("ShaderNodeMapRange")
        mr_c2.clamp = True
        mr_c2.inputs["From Min"].default_value = 0.5
        mr_c2.inputs["From Max"].default_value = 1.0
        nt.links.new(val_campur.outputs[0], mr_c2.inputs["Value"])

        mix_c2 = nt.nodes.new("ShaderNodeMix")
        mix_c2.data_type = "RGBA"
        c2i = [i for i in mix_c2.inputs if i.type == "RGBA"]
        c2o = next(s for s in mix_c2.outputs if s.type == "RGBA")
        c2i[1].default_value = warna(warna_b)
        nt.links.new(mr_c2.outputs["Result"], mix_c2.inputs[0])
        nt.links.new(c1o, c2i[0])
        warna_fluida = c2o

        if isinstance(faktor_campur, (int, float)):
            val_campur.outputs[0].default_value = float(faktor_campur)
        elif faktor_campur:
            for fr, nilai in faktor_campur:
                val_campur.outputs[0].default_value = float(nilai)
                val_campur.outputs[0].keyframe_insert("default_value", frame=int(fr))
    else:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = warna(warna_a)
        warna_fluida = rgb.outputs[0]

    # Gabungkan bintik gelembung putih terang di atas warna fluida
    mix_bub = nt.nodes.new("ShaderNodeMix")
    mix_bub.data_type = "RGBA"
    bi = [i for i in mix_bub.inputs if i.type == "RGBA"]
    bo = next(s for s in mix_bub.outputs if s.type == "RGBA")
    bi[1].default_value = (0.96, 0.99, 1.0, 1.0)
    nt.links.new(mr_bub.outputs["Result"], mix_bub.inputs[0])
    nt.links.new(warna_fluida, bi[0])

    nt.links.new(bo, bsdf.inputs["Base Color"])
    nama_em = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
    nt.links.new(bo, bsdf.inputs[nama_em])
    bsdf.inputs["Emission Strength"].default_value = 0.22

    alfa_gate = _pasang_gerbang_tampil(nt, bsdf.inputs["Alpha"].default_value if False else _const_val(nt, 0.88), mulai, selesai=selesai, fade_in=3, fade_out=4)
    nt.links.new(alfa_gate, bsdf.inputs["Alpha"])
    _animasi_linear_nt(nt)

    o.data.materials.append(mat)
    _tandai_vfx(o, bayangan=False)
    return {"objek": o, "bahan": mat, "campur": val_campur.outputs[0]}


def _const_val(nt, nilai):
    v = nt.nodes.new("ShaderNodeValue")
    v.outputs[0].default_value = float(nilai)
    return v.outputs[0]


def semprotan_shower(
    nama,
    asal,
    arah=(0.0, 0.0, -1.0),
    panjang=1.35,
    sudut_derajat=18.0,
    jumlah=12,
    mulai=0,
    frame_akhir=150,
    hexs="#7DD3FC",
    selesai=None,
):
    """Kerucut semprotan shower multi-pancuran ringan (memakai ulang pita silang & aliran gulir cepat)."""
    ax, bx, cx = _basis_ortogonal(arah)
    p0 = Vector(asal)
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    f_end = int(selesai) if selesai is not None else max(int(mulai) + 1, int(frame_akhir))
    mat = _shader_aliran_3d(
        f"shower_{nama}",
        "pita",
        hexs,
        mulai,
        f_end,
        detik_siklus=0.45,
        ulang=3.5,
        emisi=1.15,
        alfa=0.86,
        selesai=selesai,
    )
    _animasi_linear_nt(mat.node_tree)

    n_total = max(4, int(jumlah))
    rad_maks = math.radians(float(sudut_derajat))
    for i in range(n_total):
        cincin = 0.45 if i < n_total // 3 else 1.0
        ang = math.tau * i / max(1, n_total)
        dir_i = (ax + (bx * math.cos(ang) + cx * math.sin(ang)) * math.tan(rad_maks * cincin)).normalized()
        p_tengah = p0 + dir_i * (float(panjang) * 0.5) + Vector((0.0, 0.0, -0.04 * float(panjang)))
        p_ujung = p0 + dir_i * float(panjang) + Vector((0.0, 0.0, -0.14 * float(panjang)))
        pts, _ = _interpolasi_kurva_3d((p0, p_tengah, p_ujung), langkah_per_seg=8)
        _, norms, binorms = _frame_kurva_3d(pts)
        o = _mesh_pita_silang(f"{nama}-j{i}", pts, norms, binorms, lebar=0.028, lancip_ujung=False)
        o.data.materials.append(mat)
        ke_induk(o, induk)
    return _tandai_vfx(induk, bayangan=False)


def _mesh_tetes_makro(nama, radius=0.045):
    bm = bmesh.new()
    res = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=1.0)
    for v in res["verts"]:
        x, y, z = v.co.x, v.co.y, v.co.z
        if z > 0.0:
            t = min(1.0, z)
            r_t = max(0.06, (1.0 - t) ** 0.55)
            v.co = Vector((x * radius * r_t, y * radius * r_t, z * radius * 1.65))
        else:
            v.co = Vector((x * radius, y * radius, z * radius * 1.05))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    return o


def tetes_air_makro(
    nama,
    asal,
    z_jatuh=-0.75,
    mulai=0,
    frame_akhir=150,
    interval=36,
    radius=0.045,
    hexs="#BAE6FD",
    riak=True,
):
    """Tetes air makro glossy (membesar di mulut keran -> memanjang jatuh gravitasi -> riak di lantai)."""
    o = _mesh_tetes_makro(nama, radius=float(radius))
    mat = bpy.data.materials.new(f"anime_vfx_tetes_makro_{nama}")
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = warna(hexs)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["Alpha"].default_value = 0.80
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.95
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.60
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.03
    nama_em = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
    bsdf.inputs[nama_em].default_value = _warna_cerah(hexs, 0.55)
    bsdf.inputs["Emission Strength"].default_value = 0.25
    _atur_transparan_vfx(mat)
    o.data.materials.append(mat)
    _tandai_vfx(o, bayangan=False)

    ax, ay, az = float(asal[0]), float(asal[1]), float(asal[2])
    siklus = max(14, int(interval))
    f = int(mulai)
    resets = set()
    while f < int(frame_akhir) + siklus:
        f_tumbuh = f + round(siklus * 0.44)
        f_lepas = f + round(siklus * 0.56)
        f_sampai = f + siklus - 1

        o.location = (ax, ay, az)
        o.scale = (0.25, 0.25, 0.25)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("scale", frame=f)

        o.location = (ax, ay, az - float(radius) * 0.6)
        o.scale = (1.0, 1.0, 1.08)
        o.keyframe_insert("location", frame=f_tumbuh)
        o.keyframe_insert("scale", frame=f_tumbuh)

        o.location = (ax, ay, az - float(radius) * 1.4)
        o.scale = (0.86, 0.86, 1.38)
        o.keyframe_insert("location", frame=f_lepas)
        o.keyframe_insert("scale", frame=f_lepas)

        o.location = (ax, ay, float(z_jatuh))
        o.scale = (0.92, 0.92, 1.25)
        o.keyframe_insert("location", frame=f_sampai)
        o.keyframe_insert("scale", frame=f_sampai)
        resets.add(f_sampai)

        if riak and f_sampai <= int(frame_akhir):
            cincin_denyut(
                f"{nama}-riak-{f}",
                (ax, ay, float(z_jatuh) + 0.01),
                f_sampai,
                radius_awal=float(radius) * 0.8,
                radius_akhir=float(radius) * 4.5,
                durasi=10,
                arah=(0, 0, 1),
                hexs="#E0F7FF",
                tebal=0.015,
                emisi=1.0,
            )
        f += siklus
    _setel_siklus_reset_konstan(o, resets)
    return o


def air_banjir_naik(
    nama,
    pusat,
    ukuran_xy,
    z_awal,
    z_akhir,
    mulai,
    selesai,
    benda_apung=(),
    hexs="#2EA8E0",
    alfa=0.78,
):
    """Permukaan air banjir naik mulus dengan daftar `benda_apung` yang ikut terangkat & bergoyang lembut."""
    from aset.lookdev import bahan_air

    cx, cy = float(pusat[0]), float(pusat[1])
    tebal = max(0.08, abs(float(z_akhir) - float(z_awal)) + 0.12)
    mat = bahan_air(hexs, alfa=alfa, riak=11.0, kekuatan=0.07)
    pelat = kotak(
        nama,
        (cx, cy, float(z_awal) - tebal * 0.5),
        (float(ukuran_xy[0]), float(ukuran_xy[1]), tebal),
        hexs,
        bevel=False,
        bahan_obj=mat,
    )
    tanpa_garis(pelat)
    pelat.keyframe_insert("location", frame=int(mulai))
    ubah(pelat, "location", (cx, cy, float(z_akhir) - tebal * 0.5), int(mulai), int(selesai), gaya="linear")

    dz_total = float(z_akhir) - float(z_awal)
    for idx, b in enumerate(benda_apung):
        bpy.context.scene.frame_set(int(mulai))
        bx, by, bz = b.location
        r0 = tuple(b.rotation_euler)
        b.keyframe_insert("location", frame=int(mulai))
        b.keyframe_insert("rotation_euler", frame=int(mulai))
        langkah = max(6, (int(selesai) - int(mulai)) // 5)
        f, tanda = int(mulai) + langkah, 1
        while f < int(selesai):
            frac = (f - int(mulai)) / max(1, int(selesai) - int(mulai))
            b.location = (bx + 0.03 * tanda, by, bz + dz_total * frac + 0.018 * tanda)
            b.rotation_euler = (r0[0] + math.radians(4.5 * tanda), r0[1] + math.radians(3.5 * (1 if idx % 2 == 0 else -1) * tanda), r0[2])
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("rotation_euler", frame=f)
            f += langkah
            tanda = -tanda
        b.location = (bx, by, bz + dz_total)
        b.rotation_euler = r0
        b.keyframe_insert("location", frame=int(selesai))
        b.keyframe_insert("rotation_euler", frame=int(selesai))
    return pelat


def napas_dingin(nama, posisi, arah=(0.0, -1.0, 0.0), mulai=0, frame_akhir=150, interval=26, selesai=None):
    """Embusan uap napas dingin mungil saat maskot menggigil (wrapper ringan di atas `asap_berkepul`)."""
    v = Vector(arah)
    if v.length < 1e-5:
        v = Vector((0.0, -1.0, 0.0))
    else:
        v.normalize()
    return asap_berkepul(
        nama=nama,
        posisi=posisi,
        mulai=mulai,
        frame_akhir=frame_akhir,
        tinggi_naik=0.14 + v.z * 0.25,
        hexs="#E0F2FE",
        warna_bayangan="#BAE6FD",
        radius=0.075,
        jumlah=4,
        durasi=18,
        jarak_spawn=max(10, int(interval)),
        geser_xy=(v.x * 0.45, v.y * 0.45),
        densitas=0.68,
        seed=17,
        selesai=selesai,
    )


def gelombang_panas(
    nama,
    pusat,
    lebar=1.2,
    tinggi=1.5,
    mulai=0,
    frame_akhir=150,
    jumlah=5,
    hexs="#FB7185",
    selesai=None,
):
    """Pita-pita vertikal bergelombang merah-oranye yang mengalir naik (efek terik matahari ala jembatan #28)."""
    cx, cy, cz = float(pusat[0]), float(pusat[1]), float(pusat[2])
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    f_end = int(selesai) if selesai is not None else max(int(mulai) + 1, int(frame_akhir))
    mat = _shader_aliran_3d(
        f"panas_{nama}",
        "pita",
        hexs,
        mulai,
        f_end,
        detik_siklus=1.1,
        ulang=2.2,
        emisi=1.85,
        alfa=0.86,
        selesai=selesai,
    )
    _animasi_linear_nt(mat.node_tree)

    n_pita = max(2, int(jumlah))
    for i in range(n_pita):
        frac = (i / max(1, n_pita - 1)) - 0.5
        px = cx + frac * float(lebar)
        py = cy + (0.12 if i % 2 == 0 else -0.12)
        pts_ctrl = [
            (px + 0.08 * math.sin(k * 1.9 + i), py, cz + (k / 5.0) * float(tinggi))
            for k in range(6)
        ]
        pts, _ = _interpolasi_kurva_3d(pts_ctrl, langkah_per_seg=8)
        _, norms, binorms = _frame_kurva_3d(pts)
        o = _mesh_pita_silang(f"{nama}-w{i}", pts, norms, binorms, lebar=0.065, lancip_ujung=True)
        o.data.materials.append(mat)
        ke_induk(o, induk)
    return _tandai_vfx(induk, bayangan=False)
