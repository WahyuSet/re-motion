# Properti & aset dunia 3D low-poly reusable: struktur teknik sipil, kendaraan blocky,
# konteks lokal Indonesia, teks 3D branding, dan instancing kerumunan ringan.

import math
import random

import bmesh
import bpy

from aset.lookdev import (
    bahan_batu_lumut,
    bahan_beton,
    bahan_daun,
    bahan_dinding_plaster,
    bahan_keramik_kilap,
    bahan_krom_cermin,
    bahan_kuningan,
    bahan_logam_brushed,
    bahan_stylized,
    tanpa_garis,
)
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


def balok_i(nama, posisi, panjang, tinggi, lebar, tebal=0.07, hexs="#546E7A", segmen=14, logam=True, bevel=True):
    """Balok baja profil huruf I (`gelagar`) dengan subdivisi sepanjang X dan bevel halus siap dilenturkan."""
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
    if logam and pakai_stylized():
        mat_i = bahan_logam_brushed(f"balok_{hexs}", warna_dasar=hexs, kasar=0.30, logam=0.84)
    else:
        mat_i = bahan_logam(hexs) if logam else bahan(hexs)
    o.data.materials.append(mat_i)
    if bevel and pakai_stylized():
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width = min(0.012, tebal * 0.22)
        mod.segments = 2
        mod.limit_method = "ANGLE"
    bpy.context.collection.objects.link(o)
    return o


def bambu_beruas(nama, a, b, radius=0.065, ruas=6, hexs="#D8C378", warna_ruas="#B39852", sisi=14):
    """Batang bambu smooth dengan cincin ruas menonjol di tiap segmen (menghubungkan titik 3D `a` ke `b`)."""
    from mathutils import Vector

    va, vb = Vector(a), Vector(b)
    d = vb - va
    panjang = d.length
    if panjang < 1e-4:
        return kosong(a)
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama

    mat_batang = _bahan_prop(hexs, kasar=0.52)
    mat_cincin = _bahan_prop(warna_ruas, kasar=0.58)
    n_ruas = max(2, int(ruas))
    seg_h = panjang / n_ruas

    # Buat 1 mesh batang beruas mulus dengan sedikit cembungan halus di tiap buku ruas
    bm = bmesh.new()
    rings = []
    # Susun profil Z sepanjang [-panjang/2 .. +panjang/2]
    z_profil = []
    for i in range(n_ruas):
        z0 = -panjang * 0.5 + i * seg_h
        z1 = z0 + seg_h
        if i == 0:
            z_profil.append((z0, radius * 0.96))
        z_profil.append((z0 + seg_h * 0.10, radius * 0.99))
        z_profil.append((z0 + seg_h * 0.50, radius * 0.96))
        z_profil.append((z1 - seg_h * 0.10, radius * 0.99))
        if i < n_ruas - 1:
            z_profil.append((z1 - seg_h * 0.03, radius * 1.11))
            z_profil.append((z1, radius * 1.04))
            z_profil.append((z1 + seg_h * 0.03, radius * 1.11))
        else:
            z_profil.append((z1, radius * 0.96))

    for z_val, r_val in z_profil:
        ring = []
        for s in range(sisi):
            ang = 2.0 * math.pi * s / sisi
            ring.append(bm.verts.new((math.cos(ang) * r_val, math.sin(ang) * r_val, z_val)))
        rings.append(ring)

    bm.faces.new(list(reversed(rings[0])))
    for ra, rb in zip(rings, rings[1:]):
        for s in range(sisi):
            sn = (s + 1) % sisi
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            f.smooth = True
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"{nama}-mesh")
    bm.to_mesh(me)
    bm.free()

    batang = bpy.data.objects.new(f"{nama}-batang", me)
    batang.data.materials.append(mat_batang)
    bpy.context.collection.objects.link(batang)
    ke_induk(batang, induk)

    # Cincin gelap tipis tepat di tiap sambungan ruas agar terbaca jelas dari jauh
    for i in range(1, n_ruas):
        z_n = -panjang * 0.5 + i * seg_h
        c = silinder(f"{nama}-ruas-{i}", (0.0, 0.0, z_n), radius * 1.12, max(0.012, seg_h * 0.045), warna_ruas, sisi=sisi, bahan_obj=mat_cincin, halus=True)
        ke_induk(c, induk)

    induk.location = tuple((va + vb) * 0.5)
    induk.rotation_euler = tuple(d.to_track_quat("Z", "Y").to_euler())
    return induk


def rumput_padang(
    nama,
    area_x,
    area_y,
    z_perm=0.0,
    jumlah=140,
    zona_larang=(),
    skala_rentang=(0.78, 1.28),
    tinggi=0.28,
    hexs="#8BC84B",
    warna_pangkal="#457830",
    helai_per_rumpun=6,
    bunga=False,
    seed=1,
):
    """Hamparan rumpun rumput pipih melengkung bergradasi pangkal->ujung (1 mesh tunggal + tanpa bayangan tajam)."""
    from mathutils import Euler, Vector

    acak = random.Random(seed)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    n_helai = max(3, int(helai_per_rumpun))

    # Bangun sebaran organik berkelompok (klaster 2-3 rumpun berdekatan + rumpun lepas)
    titik_rumpun = []
    batas = max(jumlah * 5, 120)
    for _ in range(batas):
        if len(titik_rumpun) >= jumlah:
            break
        if titik_rumpun and acak.random() < 0.45:
            px, py = titik_rumpun[acak.randrange(len(titik_rumpun))]
            x = max(area_x[0], min(area_x[1], px + acak.uniform(-0.34, 0.34)))
            y = max(area_y[0], min(area_y[1], py + acak.uniform(-0.34, 0.34)))
        else:
            x = acak.uniform(area_x[0], area_x[1])
            y = acak.uniform(area_y[0], area_y[1])
        if any(math.hypot(x - cx, y - cy) < r for cx, cy, r in zona_larang):
            continue
        titik_rumpun.append((x, y))

    for x, y in titik_rumpun:
        z = z_perm(x, y) if callable(z_perm) else float(z_perm)
        sk = acak.uniform(skala_rentang[0], skala_rentang[1])
        asal = Vector((x, y, z - 0.015))
        sudut_dasar = acak.uniform(0.0, math.tau)

        for h_i in range(n_helai):
            ang = sudut_dasar + (math.tau * h_i / n_helai) + acak.uniform(-0.32, 0.32)
            ca, sa = math.cos(ang), math.sin(ang)
            dir_out = Vector((ca, sa, 0.0))
            dir_side = Vector((-sa, ca, 0.0))
            off_r = acak.uniform(0.012, 0.048) * sk
            p0 = asal + dir_out * off_r
            h_blade = float(tinggi) * sk * acak.uniform(0.62, 1.18)
            w0 = 0.032 * sk * acak.uniform(0.82, 1.18)
            lengkung = h_blade * acak.uniform(0.32, 0.62)

            # 3 ruas melengkung keluar: pangkal (v=0) -> tengah-bawah -> tengah-atas -> ujung lancip (v=1)
            c0 = p0
            c1 = p0 + dir_out * (lengkung * 0.22) + Vector((0.0, 0.0, h_blade * 0.38))
            c2 = p0 + dir_out * (lengkung * 0.62) + Vector((0.0, 0.0, h_blade * 0.76))
            c3 = p0 + dir_out * lengkung + Vector((0.0, 0.0, h_blade))

            v0l = bm.verts.new(c0 - dir_side * (w0 * 0.50))
            v0r = bm.verts.new(c0 + dir_side * (w0 * 0.50))
            v1l = bm.verts.new(c1 - dir_side * (w0 * 0.42))
            v1r = bm.verts.new(c1 + dir_side * (w0 * 0.42))
            v2l = bm.verts.new(c2 - dir_side * (w0 * 0.24))
            v2r = bm.verts.new(c2 + dir_side * (w0 * 0.24))
            v3 = bm.verts.new(c3)

            f1 = bm.faces.new((v0l, v0r, v1r, v1l))
            f2 = bm.faces.new((v1l, v1r, v2r, v2l))
            f3 = bm.faces.new((v2l, v2r, v3))
            for f, uvs in (
                (f1, ((0.0, 0.0), (1.0, 0.0), (1.0, 0.38), (0.0, 0.38))),
                (f2, ((0.0, 0.38), (1.0, 0.38), (1.0, 0.76), (0.0, 0.76))),
                (f3, ((0.0, 0.76), (1.0, 0.76), (0.5, 1.0))),
            ):
                f.smooth = True
                for lp, uv_co in zip(f.loops, uvs):
                    lp[uv_layer].uv = uv_co

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    mat_rumput = (
        bahan_daun(f"padang_{nama}", warna_bawah=warna_pangkal, warna_atas=hexs, pakai_uv=True, kasar=0.78)
        if pakai_stylized()
        else _bahan_prop(hexs, kasar=0.82)
    )
    me.materials.append(mat_rumput)
    o = bpy.data.objects.new(nama, me)
    if hasattr(o, "visible_shadow"):
        o.visible_shadow = False
    bpy.context.collection.objects.link(o)
    tanpa_garis(o)

    if bunga and titik_rumpun:
        # Taburkan bunga liar kecil di 15% rumpun untuk aksen visual hangat
        bm_b = bmesh.new()
        for bx, by in titik_rumpun[:: max(4, len(titik_rumpun) // 18)]:
            bz = (z_perm(bx, by) if callable(z_perm) else float(z_perm)) + float(tinggi) * acak.uniform(0.45, 0.72)
            res = bmesh.ops.create_icosphere(bm_b, subdivisions=2, radius=0.022 * acak.uniform(0.85, 1.15))
            for v in res["verts"]:
                v.co += Vector((bx + acak.uniform(-0.06, 0.06), by + acak.uniform(-0.06, 0.06), bz))
            for f in set(f for v in res["verts"] for f in v.link_faces):
                f.smooth = True
        bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
        me_b = bpy.data.meshes.new(f"{nama}-bunga")
        bm_b.to_mesh(me_b)
        bm_b.free()
        me_b.materials.append(_bahan_prop("#FDE047", kasar=0.65, emisi=0.12))
        ob = bpy.data.objects.new(f"{nama}-bunga", me_b)
        if hasattr(ob, "visible_shadow"):
            ob.visible_shadow = False
        bpy.context.collection.objects.link(ob)
        tanpa_garis(ob)
        ke_induk(ob, o)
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


def rumah_kampung(nama, posisi, skala=1.0, dinding="#F5EBDC", atap="#C6543A", hadap=0.0):
    """Rumah kampung Indonesia stylized skala 1:1 terhadap maskot 1.74 m (lebar 5.4 m, dinding 2.94 m, pintu 2.08 m, atap pelana 25°)."""
    induk = kosong((0, 0, 0))
    induk.name = nama
    mat_dinding = bahan_dinding_plaster(f"{nama}_plaster", warna_bawah="#E3D5C0", warna_atas=dinding, tinggi_grad=3.2, z_dasar=0.28) if pakai_stylized() else _bahan_prop(dinding, kasar=0.84)
    mat_plint = bahan_beton(f"{nama}_plint", warna_dasar="#B8B2A6", kasar=0.86, skala=5.0) if pakai_stylized() else _bahan_prop("#B8B2A6", kasar=0.86)
    mat_pondasi = bahan_beton(f"{nama}_pondasi", warna_dasar="#94A3B8", kasar=0.86, skala=4.5) if pakai_stylized() else _bahan_prop("#94A3B8", kasar=0.86)
    mat_kayu = _bahan_prop("#7A5236", kasar=0.72)
    mat_kayu_panel = _bahan_prop("#6A452C", kasar=0.72)
    mat_kayu_gelap = _bahan_prop("#5C3B24", kasar=0.74)
    mat_lis = _bahan_prop("#F8FAFC", kasar=0.52)
    mat_kaca = _bahan_prop("#7DD3FC", kasar=0.14, emisi=0.10)
    mat_gagang = bahan_kuningan(f"{nama}_gagang") if pakai_stylized() else bahan_logam("#D4AF37")

    # Material genteng terakota bergaris lembut (fast procedural Brick + Bump di mode stylized)
    if pakai_stylized():
        mat_atap = bpy.data.materials.new(f"{nama}_genteng")
        mat_atap.use_nodes = True
        nt = mat_atap.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.68
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.38
        tc = nt.nodes.new("ShaderNodeTexCoord")
        brick = nt.nodes.new("ShaderNodeTexBrick")
        brick.offset = 0.5
        brick.inputs["Scale"].default_value = 2.2
        brick.inputs["Mortar Size"].default_value = 0.04
        brick.inputs["Mortar Smooth"].default_value = 0.35
        brick.inputs["Brick Width"].default_value = 0.45
        brick.inputs["Row Height"].default_value = 0.28
        r, g, b, _ = warna(atap)
        brick.inputs["Color1"].default_value = (r, g, b, 1.0)
        brick.inputs["Color2"].default_value = (max(0.0, r * 0.84), max(0.0, g * 0.82), max(0.0, b * 0.80), 1.0)
        brick.inputs["Mortar"].default_value = (max(0.0, r * 0.62), max(0.0, g * 0.60), max(0.0, b * 0.58), 1.0)
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.16
        bump.inputs["Distance"].default_value = 0.025
        nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
        nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    else:
        mat_atap = _bahan_prop(atap, kasar=0.68)

    # 1. Pondasi utama + lantai teras (-Y) & anak tangga masuk (z = 0..0.28)
    ke_induk(kotak(f"{nama}-pondasi", (0.0, -0.05, 0.14), (5.76, 5.54, 0.28), "#94A3B8", bevel=True, bahan_obj=mat_pondasi), induk)
    ke_induk(kotak(f"{nama}-tangga", (0.0, -2.98, 0.07), (1.46, 0.34, 0.14), "#94A3B8", bevel=True, bahan_obj=mat_pondasi), induk)

    # 2. Badan dinding utama (5.40 x 4.20 x 2.94 m, z = 0.28..3.22) + plint bawah + gable segitiga
    ke_induk(kotak(f"{nama}-dinding", (0.0, 0.45, 1.75), (5.40, 4.20, 2.94), dinding, bevel=True, bahan_obj=mat_dinding), induk)
    ke_induk(kotak(f"{nama}-plint", (0.0, 0.45, 0.40), (5.44, 4.24, 0.24), "#B8B2A6", bevel=False, bahan_obj=mat_plint), induk)
    sudut_atap = 25.0
    tan_a = math.tan(math.radians(sudut_atap))
    cos_a = math.cos(math.radians(sudut_atap))
    y_nok = 0.45
    z_nok = 3.22 + 2.10 * tan_a  # ~4.20 m
    bm_g = bmesh.new()
    for sx in (-2.69, 2.69):
        v1 = bm_g.verts.new((sx, -1.64, 3.21))
        v2 = bm_g.verts.new((sx, 2.54, 3.21))
        v3 = bm_g.verts.new((sx, y_nok, z_nok))
        bm_g.faces.new((v1, v2, v3) if sx > 0 else (v2, v1, v3))
    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    me_g = bpy.data.meshes.new(f"{nama}-gable")
    bm_g.to_mesh(me_g)
    bm_g.free()
    gable = bpy.data.objects.new(f"{nama}-gable", me_g)
    gable.data.materials.append(mat_dinding)
    bpy.context.collection.objects.link(gable)
    ke_induk(gable, induk)

    # 3. Pintu kayu proporsional (0.90 x 2.08 m, sejajar tepi atas jendela z = 2.42) + kusen 3 sisi + gagang kuningan
    ke_induk(kotak(f"{nama}-kusen-p-kiri", (-0.49, -1.66, 1.35), (0.08, 0.09, 2.14), "#5C3B24", bevel=True, bahan_obj=mat_kayu_gelap), induk)
    ke_induk(kotak(f"{nama}-kusen-p-kanan", (0.49, -1.66, 1.35), (0.08, 0.09, 2.14), "#5C3B24", bevel=True, bahan_obj=mat_kayu_gelap), induk)
    ke_induk(kotak(f"{nama}-kusen-p-atas", (0.0, -1.66, 2.40), (1.06, 0.09, 0.08), "#5C3B24", bevel=True, bahan_obj=mat_kayu_gelap), induk)
    ke_induk(kotak(f"{nama}-pintu", (0.0, -1.665, 1.32), (0.90, 0.05, 2.08), "#7A5236", bevel=True, bahan_obj=mat_kayu), induk)
    ke_induk(kotak(f"{nama}-panel-p-atas", (0.0, -1.692, 1.76), (0.60, 0.015, 0.68), "#6A452C", bevel=True, bahan_obj=mat_kayu_panel), induk)
    ke_induk(kotak(f"{nama}-panel-p-bawah", (0.0, -1.692, 0.86), (0.60, 0.015, 0.68), "#6A452C", bevel=True, bahan_obj=mat_kayu_panel), induk)
    ke_induk(bola(f"{nama}-gagang", (0.34, -1.715, 1.24), 0.032, "#D4AF37", subdivisi=2, bahan_obj=mat_gagang, halus=True), induk)

    # 4. Dua jendela depan (1.14 x 1.24 m, tepi atas sejajar kusen pintu z = 2.42) + ambang putih + palang silang
    for jx in (-1.62, 1.62):
        ke_induk(kotak(f"{nama}-kusen-j-{jx}", (jx, -1.66, 1.80), (1.14, 0.08, 1.24), "#5C3B24", bevel=True, bahan_obj=mat_kayu_gelap), induk)
        ke_induk(kotak(f"{nama}-kaca-j-{jx}", (jx, -1.685, 1.80), (1.00, 0.04, 1.10), "#7DD3FC", bevel=False, bahan_obj=mat_kaca), induk)
        ke_induk(kotak(f"{nama}-palang-v-{jx}", (jx, -1.705, 1.80), (0.04, 0.025, 1.10), "#5C3B24", bevel=False, bahan_obj=mat_kayu_gelap), induk)
        ke_induk(kotak(f"{nama}-palang-h-{jx}", (jx, -1.705, 1.80), (1.00, 0.025, 0.04), "#5C3B24", bevel=False, bahan_obj=mat_kayu_gelap), induk)
        ke_induk(kotak(f"{nama}-ambang-j-{jx}", (jx, -1.70, 1.16), (1.26, 0.14, 0.06), "#F8FAFC", bevel=True, bahan_obj=mat_lis), induk)

    # 5. Dua tiang teras ber-umpak beton + balok penyangga horizontal di bawah atap teras
    y_tiang = -2.64
    z_atap_tiang = z_nok - (y_nok - y_tiang) * tan_a  # ~2.76 m
    z_balok = z_atap_tiang - 0.11
    ke_induk(kotak(f"{nama}-balok-teras", (0.0, y_tiang, z_balok), (5.32, 0.12, 0.12), "#5C3B24", bevel=True, bahan_obj=mat_kayu_gelap), induk)
    tinggi_tiang = (z_balok - 0.06) - 0.52
    for tx in (-2.52, 2.52):
        ke_induk(kotak(f"{nama}-umpak-{tx}", (tx, y_tiang, 0.40), (0.22, 0.22, 0.24), "#94A3B8", bevel=True, bahan_obj=mat_pondasi), induk)
        ke_induk(kotak(f"{nama}-tiang-{tx}", (tx, y_tiang, 0.52 + tinggi_tiang * 0.5), (0.13, 0.13, tinggi_tiang), "#7A5236", bevel=True, bahan_obj=mat_kayu), induk)

    # 6. Atap pelana 25° proporsional (overstek teras depan & belakang) + nok ramping + lisplang putih
    y_eave_depan = -2.92
    y_eave_belakang = 3.00
    dy_depan = y_nok - y_eave_depan
    dy_belakang = y_eave_belakang - y_nok
    z_eave_depan = z_nok - dy_depan * tan_a
    z_eave_belakang = z_nok - dy_belakang * tan_a
    tebal_atap = 0.12
    for tag, y_mid, z_mid, panjang_y, sudut in (
        ("depan", (y_nok + y_eave_depan) * 0.5, (z_nok + z_eave_depan) * 0.5 + tebal_atap * 0.5 * cos_a, dy_depan / cos_a + 0.06, sudut_atap),
        ("belakang", (y_nok + y_eave_belakang) * 0.5, (z_nok + z_eave_belakang) * 0.5 + tebal_atap * 0.5 * cos_a, dy_belakang / cos_a + 0.06, -sudut_atap),
    ):
        a = kotak(f"{nama}-atap-{tag}", (0.0, y_mid, z_mid), (6.16, panjang_y, tebal_atap), atap, bevel=True, bahan_obj=mat_atap)
        a.rotation_euler = (math.radians(sudut), 0.0, 0.0)
        ke_induk(a, induk)
    ke_induk(silinder(f"{nama}-nok", (0.0, y_nok, z_nok + 0.08), 0.095, 6.22, atap, rotasi=(0.0, math.radians(90), 0.0), sisi=12, bahan_obj=mat_atap, halus=True), induk)
    ke_induk(kotak(f"{nama}-lis-depan", (0.0, y_eave_depan - 0.02, z_eave_depan + 0.03), (6.18, 0.05, 0.16), "#F8FAFC", bevel=True, bahan_obj=mat_lis), induk)
    ke_induk(kotak(f"{nama}-lis-belakang", (0.0, y_eave_belakang + 0.02, z_eave_belakang + 0.03), (6.18, 0.05, 0.16), "#F8FAFC", bevel=True, bahan_obj=mat_lis), induk)

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    induk.rotation_euler = (0.0, 0.0, math.radians(hadap))
    return induk


def batu_organik(nama, posisi=(0.0, 0.0, 0.0), skala=1.0, rasio=(1.18, 0.92, 0.72), lumut=True, seed=1):
    """Batu alam stylized smooth-sculpted dengan tekstur Noise+Voronoi & lumut hijau alami di sisi atas (alas di z=0)."""
    from mathutils import Vector

    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.52)
    rx, ry, rz = rasio
    for v in bm.verts:
        nx, ny, nz = v.co.x / 0.52, v.co.y / 0.52, v.co.z / 0.52
        # Bidang faset alami lembut + tonjolan organik batu sungai/gunung
        f1 = 0.14 * math.sin(nx * 3.1 + seed * 1.7) * math.cos(ny * 2.9 - seed)
        f2 = 0.09 * math.cos(nz * 4.4 + nx * 2.2 + seed * 0.6)
        gel = 1.0 + f1 + f2
        zf = 0.42 if nz < -0.15 else 1.0
        v.co = Vector((nx * 0.52 * rx * gel, ny * 0.52 * ry * gel, nz * 0.52 * rz * gel * zf))
    min_z = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= min_z
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    mat = bahan_batu_lumut(f"{nama}_mat", kadar_lumut=0.55 if lumut else 0.0) if pakai_stylized() else _bahan_prop("#7F827D", kasar=0.88)
    me.materials.append(mat)
    o = bpy.data.objects.new(nama, me)
    o.location = posisi
    o.scale = (skala, skala, skala) if isinstance(skala, (int, float)) else skala
    bpy.context.collection.objects.link(o)
    return o


def semak_organik(nama, posisi=(0.0, 0.0, 0.0), skala=1.0, warna_bawah="#326429", warna_atas="#7EC043", seed=1):
    """Semak stylized halus (4 gumpalan daun lembut bergradasi matahari, alas di z=0)."""
    bm = bmesh.new()
    gumpal = (
        ((0.0, 0.0, 0.30), (0.44, 0.40, 0.34)),
        ((-0.30, -0.10, 0.22), (0.30, 0.28, 0.25)),
        ((0.32, 0.08, 0.24), (0.32, 0.30, 0.26)),
        ((0.05, 0.24, 0.23), (0.28, 0.26, 0.24)),
    )
    for idx, (pg, rg) in enumerate(gumpal):
        _buat_gumpal_daun(bm, pg, rg, seed=seed * 17 + idx * 2.3, subdivisi=2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    mat = bahan_daun(f"semak_{warna_bawah}_{warna_atas}", warna_bawah=warna_bawah, warna_atas=warna_atas, pakai_uv=False) if pakai_stylized() else _bahan_prop(warna_atas, kasar=0.82)
    me.materials.append(mat)
    o = bpy.data.objects.new(nama, me)
    o.location = posisi
    o.scale = (skala, skala, skala) if isinstance(skala, (int, float)) else skala
    bpy.context.collection.objects.link(o)
    return tanpa_garis(o)


def _buat_gumpal_daun(bm, pusat, radius_xyz, seed=1, subdivisi=3):
    from mathutils import Vector

    res = bmesh.ops.create_icosphere(bm, subdivisions=subdivisi, radius=1.0)
    cx, cy, cz = pusat
    rx, ry, rz = radius_xyz
    for v in res["verts"]:
        nx, ny, nz = v.co.x, v.co.y, v.co.z
        # Gelombang organik multi-frekuensi agar gumpalan tajuk terasa lembut berdaun, bukan bola mulus kaku.
        gel = 1.0 + 0.12 * math.sin(nx * 4.2 + seed) * math.cos(ny * 3.8 - seed * 0.7) + 0.07 * math.sin(nz * 5.5 + seed * 1.3)
        # Sedikit lebih datar di sisi bawah tajuk (gaya ilustrasi/diorama)
        z_faktor = 0.78 if nz < 0.0 else 1.05
        v.co = Vector((cx + nx * rx * gel, cy + ny * ry * gel, cz + nz * rz * gel * z_faktor))
    for f in set(f for v in res["verts"] for f in v.link_faces):
        f.smooth = True


def _buat_batang_lengkung(nama, titik_r, mat_obj, sisi=12):
    """Batang pohon organik meruncing dengan pangkal akar melebar."""
    from mathutils import Vector

    bm = bmesh.new()
    cincin = []
    for pos, rad in titik_r:
        pv = Vector(pos)
        ring = [bm.verts.new(pv + Vector((math.cos(math.tau * s / sisi) * rad, math.sin(math.tau * s / sisi) * rad, 0.0))) for s in range(sisi)]
        cincin.append(ring)
    bm.faces.new(list(reversed(cincin[0])))
    for ra, rb in zip(cincin, cincin[1:]):
        for s in range(sisi):
            f = bm.faces.new((ra[s], ra[(s + 1) % sisi], rb[(s + 1) % sisi], rb[s]))
            f.smooth = True
    bm.faces.new(cincin[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    o.data.materials.append(mat_obj)
    bpy.context.collection.objects.link(o)
    return o


def pohon_stylized(
    nama,
    posisi=(0.0, 0.0, 0.0),
    jenis="rindang",
    skala=1.0,
    hadap=0.0,
    warna_daun_bawah=None,
    warna_daun_atas=None,
    warna_batang="#82593B",
    seed=1,
):
    """Pohon diorama stylized bervolume organik (`rindang`, `cemara`, `tropis`) dengan gradasi daun & batang hangat."""
    from mathutils import Vector

    acak = random.Random(seed)
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    mat_batang = _bahan_prop(warna_batang, kasar=0.84)

    if jenis == "cemara":
        wb = warna_daun_bawah or "#2A5C35"
        wa = warna_daun_atas or "#66AD4B"
        mat_daun = bahan_daun(f"cemara_{wb}_{wa}", warna_bawah=wb, warna_atas=wa, pakai_uv=False) if pakai_stylized() else _bahan_prop(wa, kasar=0.80)
        batang = _buat_batang_lengkung(
            f"{nama}-batang",
            (((0.0, 0.0, -0.08), 0.24), ((0.0, 0.0, 0.25), 0.17), ((0.03, 0.01, 1.35), 0.12), ((0.0, 0.0, 3.60), 0.05)),
            mat_batang,
            sisi=12,
        )
        ke_induk(batang, induk)

        # 5 tingkat tajuk cemara berkelopak bergelombang smooth (bukan piramida kaku)
        bm = bmesh.new()
        tingkat = (
            (1.10, 1.35, 0.95, 7),
            (1.80, 1.12, 0.88, 7),
            (2.48, 0.88, 0.80, 6),
            (3.10, 0.62, 0.72, 6),
            (3.65, 0.36, 0.62, 5),
        )
        segs = 28
        for idx, (z0, rad, tg, kelopak) in enumerate(tingkat):
            fasa = seed * 0.7 + idx * 1.15
            ring_bawah = []
            ring_mid = []
            for s in range(segs):
                ang = math.tau * s / segs
                gel = 1.0 + 0.14 * math.sin(kelopak * ang + fasa)
                drop = -0.09 * math.sin(kelopak * ang + fasa)
                rb = rad * gel
                rm = rad * 0.56 * (1.0 + 0.08 * math.sin(kelopak * ang + fasa))
                ring_bawah.append(bm.verts.new((math.cos(ang) * rb, math.sin(ang) * rb, z0 + drop)))
                ring_mid.append(bm.verts.new((math.cos(ang) * rm, math.sin(ang) * rm, z0 + tg * 0.56)))
            v_pusat_b = bm.verts.new((0.0, 0.0, z0 + 0.16))
            v_puncak = bm.verts.new((0.0, 0.0, z0 + tg))
            for s in range(segs):
                sn = (s + 1) % segs
                bm.faces.new((v_pusat_b, ring_bawah[sn], ring_bawah[s]))
                f1 = bm.faces.new((ring_bawah[s], ring_bawah[sn], ring_mid[sn], ring_mid[s]))
                f2 = bm.faces.new((ring_mid[s], ring_mid[sn], v_puncak))
                f1.smooth = True
                f2.smooth = True
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"{nama}-tajuk")
        bm.to_mesh(me)
        bm.free()
        tajuk = bpy.data.objects.new(f"{nama}-tajuk", me)
        tajuk.data.materials.append(mat_daun)
        bpy.context.collection.objects.link(tajuk)
        ke_induk(tajuk, induk)

    elif jenis == "tropis":
        wb = warna_daun_bawah or "#3B7A2E"
        wa = warna_daun_atas or "#91CC4B"
        mat_daun = bahan_daun(f"tropis_{wb}_{wa}", warna_bawah=wb, warna_atas=wa, pakai_uv=False) if pakai_stylized() else _bahan_prop(wa, kasar=0.76)
        # Batang kelapa melengkung elegan
        titik_batang = [
            ((0.0, 0.0, -0.10), 0.24),
            ((0.04, 0.0, 0.65), 0.17),
            ((0.16, 0.02, 1.55), 0.145),
            ((0.36, 0.05, 2.55), 0.125),
            ((0.62, 0.08, 3.55), 0.105),
            ((0.82, 0.10, 4.25), 0.095),
        ]
        batang = _buat_batang_lengkung(f"{nama}-batang", titik_batang, mat_batang, sisi=12)
        ke_induk(batang, induk)

        puncak = Vector((0.82, 0.10, 4.25))
        mat_kelapa = _bahan_prop("#6B4423", kasar=0.72)
        for k in range(3):
            a_k = math.tau * k / 3.0 + 0.4
            kel = bola(f"{nama}-kelapa-{k}", tuple(puncak + Vector((math.cos(a_k) * 0.13, math.sin(a_k) * 0.13, -0.08))), 0.095, "#6B4423", subdivisi=2, bahan_obj=mat_kelapa, halus=True)
            ke_induk(kel, induk)

        # 8 pelepah daun melengkung radial
        bm = bmesh.new()
        n_pel = 8
        for k in range(n_pel):
            ang = math.tau * k / n_pel + acak.uniform(-0.14, 0.14)
            d_out = Vector((math.cos(ang), math.sin(ang), 0.0))
            d_side = Vector((-math.sin(ang), math.cos(ang), 0.0))
            panjang = acak.uniform(1.45, 1.85)
            naik = acak.uniform(0.32, 0.56)
            turun = acak.uniform(0.68, 1.05)
            segs_p = 7
            kiri, tengah, kanan = [], [], []
            for s in range(segs_p + 1):
                t = s / segs_p
                dist = t * panjang
                z_arc = naik * math.sin(t * math.pi * 0.72) - turun * (t ** 2.1)
                w_p = 0.28 * math.sin(max(0.06, t) * math.pi * 0.92) * (1.0 - 0.15 * t)
                c = puncak + d_out * dist + Vector((0.0, 0.0, z_arc))
                tengah.append(bm.verts.new(c + Vector((0.0, 0.0, 0.045 * (1.0 - t)))))
                kiri.append(bm.verts.new(c - d_side * w_p - Vector((0.0, 0.0, 0.05 * w_p))))
                kanan.append(bm.verts.new(c + d_side * w_p - Vector((0.0, 0.0, 0.05 * w_p))))
            for s in range(segs_p):
                f1 = bm.faces.new((kiri[s], tengah[s], tengah[s + 1], kiri[s + 1]))
                f2 = bm.faces.new((tengah[s], kanan[s], kanan[s + 1], tengah[s + 1]))
                f1.smooth = True
                f2.smooth = True
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"{nama}-pelepah")
        bm.to_mesh(me)
        bm.free()
        pelepah = bpy.data.objects.new(f"{nama}-pelepah", me)
        pelepah.data.materials.append(mat_daun)
        bpy.context.collection.objects.link(pelepah)
        ke_induk(pelepah, induk)

    else:
        # Default "rindang": batang bercabang hangat + 7 gumpalan tajuk organik lembut bergradasi matahari
        wb = warna_daun_bawah or "#356B2B"
        wa = warna_daun_atas or "#8BC848"
        mat_daun = bahan_daun(f"rindang_{wb}_{wa}", warna_bawah=wb, warna_atas=wa, pakai_uv=False) if pakai_stylized() else _bahan_prop(wa, kasar=0.80)
        batang = _buat_batang_lengkung(
            f"{nama}-batang",
            (((0.0, 0.0, -0.08), 0.28), ((0.0, 0.0, 0.35), 0.19), ((0.05, -0.02, 1.25), 0.15), ((0.02, 0.01, 2.15), 0.11)),
            mat_batang,
            sisi=12,
        )
        ke_induk(batang, induk)
        for idx_c, (p_end, r_c) in enumerate((((-0.52, -0.18, 2.25), 0.075), ((0.48, 0.22, 2.35), 0.070))):
            cab = silinder_antara(f"{nama}-cabang-{idx_c}", (0.04, 0.0, 1.48), p_end, r_c, warna_batang, sisi=10, bahan_obj=mat_batang)
            ke_induk(cab, induk)

        bm = bmesh.new()
        gumpalan = (
            ((0.0, 0.0, 2.95), (1.05, 1.00, 0.88)),
            ((-0.72, -0.25, 2.48), (0.78, 0.74, 0.66)),
            ((0.70, 0.22, 2.55), (0.80, 0.76, 0.68)),
            ((0.15, -0.68, 2.52), (0.72, 0.70, 0.62)),
            ((-0.22, 0.68, 2.60), (0.74, 0.72, 0.64)),
            ((0.35, -0.18, 3.35), (0.68, 0.64, 0.56)),
            ((-0.38, 0.20, 3.25), (0.64, 0.62, 0.54)),
        )
        for idx_g, (pos_g, rad_g) in enumerate(gumpalan):
            _buat_gumpal_daun(bm, pos_g, rad_g, seed=seed * 13 + idx_g * 3.1, subdivisi=3)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"{nama}-tajuk")
        bm.to_mesh(me)
        bm.free()
        tajuk = bpy.data.objects.new(f"{nama}-tajuk", me)
        tajuk.data.materials.append(mat_daun)
        bpy.context.collection.objects.link(tajuk)
        ke_induk(tajuk, induk)

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    induk.rotation_euler = (0.0, 0.0, math.radians(hadap))
    return induk


def pohon_lowpoly(nama, posisi, skala=1.0, daun="#5E8C4A", batang="#82593B"):
    if pakai_stylized():
        return pohon_stylized(nama, posisi=posisi, jenis="rindang", skala=skala * 0.55, warna_daun_atas=daun, warna_batang=batang)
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
    ke_induk(kotak(f"{nama}-alas", (0, 0, 0.03), (0.42, 0.42, 0.06), "#1E293B", bevel=True, bahan_obj=mat_alas), induk)
    ke_induk(kerucut(f"{nama}-badan", (0, 0, 0.36), 0.16, 0.62, "#F97316", bahan_obj=mat_oranye, sisi=16, halus=True), induk)
    ke_induk(silinder(f"{nama}-strip", (0, 0, 0.39), 0.105, 0.11, "#F8FAFC", sisi=16, bahan_obj=mat_putih, halus=True), induk)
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
    ke_induk(silinder(f"{nama}-tiang", (0, 0, 0.78), 0.03, 1.56, "#F59E0B", sisi=14, bahan_obj=mat_tiang, halus=True), induk)
    for k in range(3):
        a = math.radians(k * 120)
        kaki = silinder_antara(f"{nama}-kaki-{k}", (0, 0, 0.42), (math.cos(a) * 0.34, math.sin(a) * 0.34, 0.0), 0.02, "#F59E0B", sisi=10, bahan_obj=mat_tiang)
        ke_induk(kaki, induk)
    ke_induk(kotak(f"{nama}-box", (0, 0, 1.62), (0.34, 0.14, 0.22), "#1E293B", bevel=True, bahan_obj=mat_kepala), induk)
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


# ---------- Fase C: katalog props plumbing, rumah tangga Indonesia, & struktur teknik ----------


def _buat_wadah_berongga(nama, r_bawah, r_atas, tinggi, tebal=0.012, sisi=24, bahan_obj=None):
    """Wadah silinder meruncing berongga (alas tertutup + dinding + bibir atas rapi) untuk gayung/ember/panci."""
    bm = bmesh.new()
    # Profil 2D (radius, z) memutar 360 derajat: pusat alas luar -> dinding luar -> bibir -> dinding dalam -> pusat alas dalam
    profil = [
        (r_bawah, 0.0),
        (r_atas, tinggi),
        (r_atas + tebal * 0.6, tinggi + tebal * 0.4),
        (r_atas - tebal, tinggi + tebal * 0.4),
        (r_bawah - tebal, tebal),
    ]
    cincin = []
    for rad, zv in profil:
        ring = []
        for s in range(sisi):
            ang = math.tau * s / sisi
            ring.append(bm.verts.new((math.cos(ang) * rad, math.sin(ang) * rad, zv)))
        cincin.append(ring)

    v_bawah = bm.verts.new((0.0, 0.0, 0.0))
    v_dalam = bm.verts.new((0.0, 0.0, tebal))
    for s in range(sisi):
        sn = (s + 1) % sisi
        bm.faces.new((v_bawah, cincin[0][sn], cincin[0][s]))
        bm.faces.new((v_dalam, cincin[-1][s], cincin[-1][sn]))
    for ra, rb in zip(cincin, cincin[1:]):
        for s in range(sisi):
            sn = (s + 1) % sisi
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nama, me)
    if bahan_obj is not None:
        o.data.materials.append(bahan_obj)
    bpy.context.collection.objects.link(o)
    return o


def pipa_pvc(nama, titik, radius=0.055, hexs="#CBD5E1", warna_sambungan="#94A3B8", sisi=16):
    """Pipa PVC lengkung mulus mengikuti daftar titik 3D lengkap dengan cincin soket sambungan di ujung/belokan."""
    from aset.efek import _frame_kurva_3d, _interpolasi_kurva_3d, _mesh_tabung_kurva
    from mathutils import Vector

    pts, _ = _interpolasi_kurva_3d(titik, langkah_per_seg=10)
    tangents, normals, binormals = _frame_kurva_3d(pts)
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama

    mat_pipa = _bahan_prop(hexs, kasar=0.38)
    mat_soket = _bahan_prop(warna_sambungan, kasar=0.42)
    tabung = _mesh_tabung_kurva(f"{nama}-pipa", pts, normals, binormals, float(radius), sisi=sisi)
    tabung.data.materials.append(mat_pipa)
    ke_induk(tabung, induk)

    # Pasang cincin soket sambungan di pangkal, ujung, dan tiap titik belokan dalam
    titik_vec = [Vector(p) for p in titik]
    for idx, p in enumerate(titik_vec):
        if idx == 0:
            arah = (titik_vec[1] - titik_vec[0]).normalized()
        elif idx == len(titik_vec) - 1:
            arah = (titik_vec[-1] - titik_vec[-2]).normalized()
        else:
            arah = (titik_vec[idx + 1] - titik_vec[idx - 1]).normalized()
        rot = arah.to_track_quat("Z", "Y").to_euler()
        sok = silinder(
            f"{nama}-soket-{idx}",
            tuple(p),
            float(radius) * 1.18,
            float(radius) * 1.45,
            warna_sambungan,
            rotasi=tuple(rot),
            sisi=sisi,
            bahan_obj=mat_soket,
            halus=True,
        )
        ke_induk(sok, induk)
    return induk


def keran_ulir(nama, posisi=(0.0, 0.0, 0.0), skala=1.0, hadap=0.0):
    """Keran ulir kuningan detail (bodi berongga + mur heksagonal + batang ulir + karet seal + gagang silang).

    Mengembalikan dict `{"induk", "bodi", "tuas", "batang", "karet"}` siap dibelah dengan `potong_cutaway(k["bodi"])`.
    """
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    bodi = kosong((0.0, 0.0, 0.0))
    bodi.name = f"{nama}-bodi"
    ke_induk(bodi, induk)

    mat_kun = bahan_kuningan(f"{nama}_kun") if pakai_stylized() else bahan_logam("#D4AF37", kasar=0.22, logam=0.92)
    mat_karet = _bahan_prop("#1E293B", kasar=0.78)
    mat_batang = bahan_logam_brushed(f"{nama}_stem", "#B4943E", kasar=0.24, logam=0.92) if pakai_stylized() else mat_kun

    # Pipa masuk belakang (-X), ruang katup tengah, dan moncong keluar (+X turun)
    masuk = silinder(f"{nama}-masuk", (-0.28, 0.0, 0.0), 0.11, 0.34, "#D4AF37", rotasi=(0.0, math.radians(90), 0.0), sisi=20, bahan_obj=mat_kun, halus=True)
    mur = silinder(f"{nama}-mur", (-0.42, 0.0, 0.0), 0.155, 0.11, "#D4AF37", rotasi=(0.0, math.radians(90), 0.0), sisi=6, bahan_obj=mat_kun, halus=False)
    ruang = silinder(f"{nama}-ruang", (0.0, 0.0, 0.03), 0.145, 0.34, "#D4AF37", sisi=24, bahan_obj=mat_kun, halus=True)
    leher = silinder(f"{nama}-leher", (0.0, 0.0, 0.25), 0.095, 0.14, "#D4AF37", sisi=20, bahan_obj=mat_kun, halus=True)
    moncong_h = silinder(f"{nama}-moncong-h", (0.24, 0.0, 0.0), 0.095, 0.28, "#D4AF37", rotasi=(0.0, math.radians(90), 0.0), sisi=20, bahan_obj=mat_kun, halus=True)
    moncong_v = silinder(f"{nama}-moncong-v", (0.34, 0.0, -0.10), 0.088, 0.22, "#D4AF37", sisi=20, bahan_obj=mat_kun, halus=True)
    for part in (masuk, mur, ruang, leher, moncong_h, moncong_v):
        ke_induk(part, bodi)

    # Batang ulir vertikal + cincin ulir + seal karet hitam + gagang putar (satu poros Z)
    tuas = kosong((0.0, 0.0, 0.0))
    tuas.name = f"{nama}-tuas"
    ke_induk(tuas, induk)
    batang = silinder(f"{nama}-batang", (0.0, 0.0, 0.18), 0.036, 0.42, "#B4943E", sisi=16, bahan_obj=mat_batang, halus=True)
    ke_induk(batang, tuas)
    for k in range(5):
        ulir = silinder(f"{nama}-ulir-{k}", (0.0, 0.0, 0.06 + k * 0.042), 0.052, 0.016, "#B4943E", sisi=16, bahan_obj=mat_batang, halus=True)
        ke_induk(ulir, tuas)
    karet = silinder(f"{nama}-karet", (0.0, 0.0, -0.02), 0.072, 0.048, "#1E293B", sisi=20, bahan_obj=mat_karet, halus=True)
    ke_induk(karet, tuas)

    # Gagang silang (cross handle) di puncak batang
    hub = silinder(f"{nama}-hub", (0.0, 0.0, 0.42), 0.065, 0.065, "#D4AF37", sisi=16, bahan_obj=mat_kun, halus=True)
    palang_x = silinder(f"{nama}-gx", (0.0, 0.0, 0.43), 0.026, 0.36, "#D4AF37", rotasi=(0.0, math.radians(90), 0.0), sisi=14, bahan_obj=mat_kun, halus=True)
    palang_y = silinder(f"{nama}-gy", (0.0, 0.0, 0.43), 0.026, 0.36, "#D4AF37", rotasi=(math.radians(90), 0.0, 0.0), sisi=14, bahan_obj=mat_kun, halus=True)
    for part in (hub, palang_x, palang_y):
        ke_induk(part, tuas)

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    induk.rotation_euler = (0.0, 0.0, math.radians(hadap))
    return {"induk": induk, "bodi": bodi, "tuas": tuas, "batang": batang, "karet": karet}


def katup_bola_mixer(nama, posisi=(0.0, 0.0, 0.0), skala=1.0, hadap=0.0):
    """Keran mixer tuas tunggal krom + bodi kuningan + bola krom berlubang + 2 seal karet O-ring (ala keran #26–#32)."""
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    bodi = kosong((0.0, 0.0, 0.0))
    bodi.name = f"{nama}-bodi"
    ke_induk(bodi, induk)

    mat_krom = bahan_krom_cermin(f"{nama}_krom") if pakai_stylized() else bahan_logam("#E8EDF2", kasar=0.10, logam=0.95)
    mat_kun = bahan_kuningan(f"{nama}_kun") if pakai_stylized() else bahan_logam("#D4AF37", kasar=0.22, logam=0.92)
    mat_karet = _bahan_prop("#1E293B", kasar=0.76)

    # Bodi silinder krom luar + housing kuningan dalam + dua port masuk kiri/kanan + moncong bawah
    selubung = silinder(f"{nama}-selubung", (0.0, 0.0, 0.06), 0.21, 0.38, "#E8EDF2", sisi=28, bahan_obj=mat_krom, halus=True)
    housing = silinder(f"{nama}-housing", (0.0, 0.0, 0.02), 0.175, 0.26, "#D4AF37", sisi=24, bahan_obj=mat_kun, halus=True)
    port_kiri = silinder(f"{nama}-port-kiri", (-0.28, 0.0, -0.05), 0.075, 0.26, "#D4AF37", rotasi=(0.0, math.radians(90), 0.0), sisi=18, bahan_obj=mat_kun, halus=True)
    port_kanan = silinder(f"{nama}-port-kanan", (0.28, 0.0, -0.05), 0.075, 0.26, "#D4AF37", rotasi=(0.0, math.radians(90), 0.0), sisi=18, bahan_obj=mat_kun, halus=True)
    keluar = silinder(f"{nama}-keluar", (0.0, 0.0, -0.22), 0.082, 0.26, "#E8EDF2", sisi=20, bahan_obj=mat_krom, halus=True)
    for part in (selubung, housing, port_kiri, port_kanan, keluar):
        ke_induk(part, bodi)

    # Dua karet O-ring penjepit bola
    karet_kiri = silinder(f"{nama}-karet-kiri", (-0.115, 0.0, -0.04), 0.052, 0.045, "#1E293B", rotasi=(0.0, math.radians(52), 0.0), sisi=18, bahan_obj=mat_karet, halus=True)
    karet_kanan = silinder(f"{nama}-karet-kanan", (0.115, 0.0, -0.04), 0.052, 0.045, "#1E293B", rotasi=(0.0, math.radians(-52), 0.0), sisi=18, bahan_obj=mat_karet, halus=True)
    ke_induk(karet_kiri, induk)
    ke_induk(karet_kanan, induk)

    # Poros tuas + bola katup krom di pusat (0, 0, 0.02)
    tuas = kosong((0.0, 0.0, 0.02))
    tuas.name = f"{nama}-tuas"
    ke_induk(tuas, induk)
    bola_katup = bola(f"{nama}-bola", (0.0, 0.0, 0.02), 0.115, "#E8EDF2", subdivisi=3, bahan_obj=mat_krom, halus=True)
    leher_t = silinder(f"{nama}-leher-t", (0.0, 0.0, 0.19), 0.032, 0.20, "#E8EDF2", sisi=16, bahan_obj=mat_krom, halus=True)
    pegangan = kotak(f"{nama}-pegangan", (0.0, -0.10, 0.30), (0.095, 0.28, 0.045), "#E8EDF2", bevel=True, bahan_obj=mat_krom)
    ind_merah = kotak(f"{nama}-ind-panas", (-0.022, -0.242, 0.30), (0.028, 0.012, 0.018), "#EF4444", bevel=False)
    ind_biru = kotak(f"{nama}-ind-dingin", (0.022, -0.242, 0.30), (0.028, 0.012, 0.018), "#3B82F6", bevel=False)
    for part in (bola_katup, leher_t, pegangan, ind_merah, ind_biru):
        ke_induk(part, tuas)

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    induk.rotation_euler = (0.0, 0.0, math.radians(hadap))
    return {
        "induk": induk,
        "bodi": bodi,
        "tuas": tuas,
        "bola": bola_katup,
        "karet_kiri": karet_kiri,
        "karet_kanan": karet_kanan,
    }


def _buat_piringan_berlubang(nama, radius, tebal, posisi_z, lubang_sudut, mat_obj):
    """Piringan keramik silinder smooth dengan 2 lubang melingkar/slot lewat Boolean DIFFERENCE bersih."""
    cakram = silinder(nama, (0.0, 0.0, posisi_z), radius, tebal, "#F8FAFC", sisi=32, bahan_obj=mat_obj, halus=True)
    lubang_list = []
    for idx, (ang_deg, r_off, r_lub) in enumerate(lubang_sudut):
        rad = math.radians(ang_deg)
        lx, ly = math.cos(rad) * r_off, math.sin(rad) * r_off
        bor = silinder(f"{nama}-bor-{idx}", (lx, ly, posisi_z), r_lub, tebal * 2.4, "#1E293B", sisi=16)
        bor.hide_render = True
        bor.display_type = "WIRE"
        mod = cakram.modifiers.new(f"lubang-{idx}", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = bor
        lubang_list.append(bor)
    return cakram, lubang_list


def piringan_keramik(nama, posisi=(0.0, 0.0, 0.0), radius=0.14, skala=1.0):
    """Sepasang piringan keramik putih kilap berlubang presisi (bawah diam + atas dapat diputar, ala keran #33–#35)."""
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    mat_ker = (
        bahan_stylized("#F8FAFC", kasar=0.12, ao=0.18)
        if pakai_stylized()
        else bahan("#F8FAFC")
    )
    tebal = radius * 0.24
    bawah, bor_b = _buat_piringan_berlubang(
        f"{nama}-bawah", radius, tebal, tebal * 0.5, ((-145, radius * 0.48, radius * 0.22), (-35, radius * 0.48, radius * 0.22)), mat_ker
    )
    atas, bor_a = _buat_piringan_berlubang(
        f"{nama}-atas", radius, tebal, tebal * 1.65, ((90, radius * 0.44, radius * 0.26),), mat_ker
    )
    for part in (bawah, atas, *bor_b, *bor_a):
        ke_induk(part, induk)

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    return {"induk": induk, "bawah": bawah, "atas": atas}


def gayung(nama, posisi=(0.0, 0.0, 0.0), skala=1.0, hexs="#EC4899"):
    """Gayung mandi plastik khas Indonesia (cangkir berongga smooth + gagang ergonomis, alas di z=0)."""
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    mat = _bahan_prop(hexs, kasar=0.34)
    cangkir = _buat_wadah_berongga(f"{nama}-cangkir", 0.095, 0.125, 0.165, tebal=0.010, sisi=24, bahan_obj=mat)
    gagang = kotak(f"{nama}-gagang", (0.205, 0.0, 0.145), (0.19, 0.036, 0.022), hexs, bevel=True, bahan_obj=mat)
    gagang.rotation_euler = (0.0, math.radians(-10), 0.0)
    ke_induk(cangkir, induk)
    ke_induk(gagang, induk)
    induk.location = posisi
    induk.scale = (skala, skala, skala)
    return induk


def ember(nama, posisi=(0.0, 0.0, 0.0), skala=1.0, hexs="#2563EB"):
    """Ember plastik meruncing berongga lengkap dengan bibir atas & pegangan kawat lengkung (alas di z=0)."""
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    mat = _bahan_prop(hexs, kasar=0.36)
    mat_kawat = bahan_logam_brushed(f"{nama}_kawat", "#94A3B8", kasar=0.25, logam=0.88) if pakai_stylized() else bahan_logam("#94A3B8")
    badan = _buat_wadah_berongga(f"{nama}-badan", 0.165, 0.225, 0.38, tebal=0.014, sisi=28, bahan_obj=mat)
    ke_induk(badan, induk)

    # Pegangan kawat setengah lingkaran di tepi atas ember
    bm = bmesh.new()
    segs = 18
    pts = [(-math.cos(math.pi * i / segs) * 0.23, 0.0, 0.37 + math.sin(math.pi * i / segs) * 0.20) for i in range(segs + 1)]
    r_k = 0.009
    cincin = []
    for i, p in enumerate(pts):
        from mathutils import Vector

        pv = Vector(p)
        t = (Vector(pts[min(segs, i + 1)]) - Vector(pts[max(0, i - 1)])).normalized()
        n = Vector((0.0, 1.0, 0.0))
        b = t.cross(n).normalized()
        ring = [bm.verts.new(pv + (n * math.cos(math.tau * s / 8) + b * math.sin(math.tau * s / 8)) * r_k) for s in range(8)]
        cincin.append(ring)
    for ra, rb in zip(cincin, cincin[1:]):
        for s in range(8):
            f = bm.faces.new((ra[s], ra[(s + 1) % 8], rb[(s + 1) % 8], rb[s]))
            f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"{nama}-pegangan")
    bm.to_mesh(me)
    bm.free()
    kawat = bpy.data.objects.new(f"{nama}-pegangan", me)
    kawat.data.materials.append(mat_kawat)
    bpy.context.collection.objects.link(kawat)
    ke_induk(kawat, induk)

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    return induk


def panci_kompor(nama, posisi=(0.0, 0.0, 0.0), skala=1.0, warna_panci="#1E3A5F", warna_kompor="#0E7490"):
    """Kompor portabel + panci bertelinga dua + tutup kaca transparan ber-kenop (alas di z=0, ala keran #18)."""
    from inti import bahan_tembus

    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    mat_kompor = _bahan_prop(warna_kompor, kasar=0.38)
    mat_panci = _bahan_prop(warna_panci, kasar=0.34, logam=0.25)
    mat_gagang = _bahan_prop("#1E293B", kasar=0.55)
    mat_kaca = bahan_tembus("#E0F2FE", alfa=0.36)

    kompor = silinder(f"{nama}-kompor", (0.0, 0.0, 0.085), 0.25, 0.17, warna_kompor, sisi=28, bahan_obj=mat_kompor, halus=True)
    panel = kotak(f"{nama}-panel", (0.0, -0.245, 0.085), (0.14, 0.025, 0.055), "#1E293B", bevel=True, bahan_obj=mat_gagang)
    panci = silinder(f"{nama}-panci", (0.0, 0.0, 0.305), 0.215, 0.26, warna_panci, sisi=28, bahan_obj=mat_panci, halus=True)
    tutup = silinder(f"{nama}-tutup", (0.0, 0.0, 0.44), 0.22, 0.018, "#E0F2FE", sisi=28, bahan_obj=mat_kaca, halus=True)
    kenop = silinder(f"{nama}-kenop", (0.0, 0.0, 0.475), 0.036, 0.055, "#475569", sisi=16, bahan_obj=mat_gagang, halus=True)
    for part in (kompor, panel, panci, tutup, kenop):
        ke_induk(part, induk)

    for sisi_x in (-1, 1):
        tangkai = kotak(f"{nama}-tangkai-{sisi_x}", (sisi_x * 0.26, 0.0, 0.39), (0.10, 0.032, 0.026), "#1E293B", bevel=True, bahan_obj=mat_gagang)
        ujung = silinder(f"{nama}-ujung-{sisi_x}", (sisi_x * 0.31, 0.0, 0.39), 0.022, 0.095, "#1E293B", rotasi=(math.radians(90), 0.0, 0.0), sisi=14, bahan_obj=mat_gagang, halus=True)
        ke_induk(tangkai, induk)
        ke_induk(ujung, induk)

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    return induk


def papan_gantung(
    nama,
    teks="LAGI MANDI",
    posisi=(0.0, 0.0, 0.0),
    skala=1.0,
    warna_papan="#D4A373",
    warna_teks="#1E293B",
):
    """Papan gantung pintu ber-tali V dengan titik poros di puncak tali (siap diayun dengan `ayun_teredam`)."""
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    lebar = max(0.58, len(teks) * 0.056 + 0.20)
    tinggi = 0.26
    z_papan = -0.34

    mat_papan = _bahan_prop(warna_papan, kasar=0.72)
    mat_tali = _bahan_prop("#475569", kasar=0.80)
    papan = kotak(f"{nama}-papan", (0.0, 0.0, z_papan), (lebar, 0.028, tinggi), warna_papan, bevel=True, bahan_obj=mat_papan)
    t_obj = teks_3d(f"{nama}-teks", teks, (0.0, -0.020, z_papan), ukuran=0.088, hexs=warna_teks, emisi=0.05, tebal=0.006)
    ke_induk(papan, induk)
    ke_induk(t_obj, induk)

    for idx, sx in enumerate((-lebar * 0.32, lebar * 0.32)):
        tali = silinder_antara(f"{nama}-tali-{idx}", (0.0, 0.0, 0.0), (sx, 0.0, z_papan + tinggi * 0.45), 0.006, "#475569", sisi=8, bahan_obj=mat_tali)
        ke_induk(tali, induk)
    paku = silinder(f"{nama}-paku", (0.0, -0.01, 0.0), 0.014, 0.03, "#334155", rotasi=(math.radians(90), 0.0, 0.0), sisi=12, bahan_obj=mat_tali, halus=True)
    ke_induk(paku, induk)

    induk.location = posisi
    induk.scale = (skala, skala, skala)
    return induk


def siar_muai(nama, posisi=(0.0, 0.0, 0.0), lebar=2.4, jari=8, celah=0.06, hexs="#475569"):
    """Sambungan ekspansi sisir baja saling mengunci (`{"induk", "kiri", "kanan"}`, ala jembatan #29)."""
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    kiri = kosong((0.0, 0.0, 0.0))
    kiri.name = f"{nama}-kiri"
    kanan = kosong((0.0, 0.0, 0.0))
    kanan.name = f"{nama}-kanan"
    ke_induk(kiri, induk)
    ke_induk(kanan, induk)

    mat = bahan_logam_brushed(f"{nama}_baja", hexs, kasar=0.30, logam=0.85) if pakai_stylized() else bahan_logam(hexs)
    n_jari = max(4, int(jari))
    pitch = float(lebar) / n_jari
    w_jari = pitch * 0.44
    l_jari = 0.42
    tebal = 0.065

    pelat_kiri = kotak(f"{nama}-pelat-kiri", (-0.42 - celah * 0.5, 0.0, tebal * 0.5), (0.48, lebar, tebal), hexs, bevel=True, bahan_obj=mat)
    pelat_kanan = kotak(f"{nama}-pelat-kanan", (0.42 + celah * 0.5, 0.0, tebal * 0.5), (0.48, lebar, tebal), hexs, bevel=True, bahan_obj=mat)
    ke_induk(pelat_kiri, kiri)
    ke_induk(pelat_kanan, kanan)

    for i in range(n_jari):
        y_kiri = -lebar * 0.5 + pitch * (i + 0.25)
        y_kanan = -lebar * 0.5 + pitch * (i + 0.75)
        jk = kotak(f"{nama}-jk-{i}", (-celah * 0.5, y_kiri, tebal * 0.5), (l_jari, w_jari, tebal), hexs, bevel=True, bahan_obj=mat)
        jr = kotak(f"{nama}-jr-{i}", (celah * 0.5, y_kanan, tebal * 0.5), (l_jari, w_jari, tebal), hexs, bevel=True, bahan_obj=mat)
        ke_induk(jk, kiri)
        ke_induk(jr, kanan)

    induk.location = posisi
    return {"induk": induk, "kiri": kiri, "kanan": kanan}


def bantalan_karet(nama, posisi=(0.0, 0.0, 0.0), ukuran=(0.65, 0.55, 0.26), lapis=4):
    """Bantalan karet elastomer berlapis pelat baja (alas di z=0, siap digeser dengan `geser_elastomer`, ala jembatan #31)."""
    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama
    sx, sy, sz = (float(ukuran[0]), float(ukuran[1]), float(ukuran[2]))
    n_lapis = max(2, int(lapis))
    mat_karet = _bahan_prop("#1E242B", kasar=0.78)
    mat_baja = bahan_logam_brushed(f"{nama}_pelat", "#94A3B8", kasar=0.28, logam=0.88) if pakai_stylized() else bahan_logam("#94A3B8")

    # Pelat baja atas/bawah + lapisan karet & pelat tipis berselang-seling
    t_pelat = sz * 0.075
    t_karet = (sz - t_pelat * (n_lapis + 1)) / n_lapis
    z_cur = 0.0
    for i in range(n_lapis + 1):
        p = kotak(f"{nama}-baja-{i}", (0.0, 0.0, z_cur + t_pelat * 0.5), (sx, sy, t_pelat), "#94A3B8", bevel=True, bahan_obj=mat_baja)
        ke_induk(p, induk)
        z_cur += t_pelat
        if i < n_lapis:
            k = kotak(f"{nama}-karet-{i}", (0.0, 0.0, z_cur + t_karet * 0.5), (sx * 0.96, sy * 0.96, t_karet), "#1E242B", bevel=True, bahan_obj=mat_karet)
            ke_induk(k, induk)
            z_cur += t_karet

    induk.location = posisi
    return induk
