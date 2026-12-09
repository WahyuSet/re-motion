# Modul panggung kaya & helper peletakan proporsional 1:1 untuk seri animasi 3D.
# Menyediakan 3 template panggung siap pakai (panggung_alam, panggung_laut, panggung_ruangan)
# serta helper anti-melayang & anti-tabrakan (batas_dunia, duduk_di, sebar_props, klaster_props).

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from aset.impor import impor_glb
from aset.lookdev import (
    bahan_air,
    bahan_beton,
    bahan_dinding_plaster,
    bahan_kayu_papan,
    bahan_keramik_kilap,
    bahan_logam_brushed,
    bahan_rumput,
    bahan_stylized,
    bukit_organik,
    tanpa_garis,
)
from aset.properti import awan_gerak, batu_organik, buih_air, pohon_stylized, pulau_cakrawala, rumput_padang, semak_organik
from inti import ke_induk, kosong, kotak, silinder, warna


# ---------- helper batas dunia, kontak, & sebaran anti-tabrakan ----------


def batas_dunia(obj):
    """Kembalikan `(min_x, max_x, min_y, max_y, min_z, max_z)` dunia mencakup seluruh anak mesh."""
    bpy.context.view_layer.update()
    semua = [obj, *getattr(obj, "children_recursive", ())]
    meshes = [
        o for o in semua
        if o.type == "MESH"
        and not any(c.name.startswith("glTF_not_exported") for c in o.users_collection)
    ]
    if not meshes:
        p = obj.matrix_world.translation
        return (p.x, p.x, p.y, p.y, p.z, p.z)

    pakai_eval = any(o.type == "ARMATURE" for o in semua)
    deps = bpy.context.evaluated_depsgraph_get() if pakai_eval else None
    xs, ys, zs = [], [], []
    for o in meshes:
        oe = o.evaluated_get(deps) if deps else o
        for b in oe.bound_box:
            v = oe.matrix_world @ Vector(b)
            xs.append(v.x)
            ys.append(v.y)
            zs.append(v.z)
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def duduk_di(obj, target, offset_z=0.0):
    """Dudukkan alas `obj` tepat di atas permukaan `target` (objek Blender atau tinggi float `z`)."""
    z_target = float(target) if isinstance(target, (int, float)) else batas_dunia(target)[5]
    min_z = batas_dunia(obj)[4]
    obj.matrix_world.translation.z += (z_target + offset_z) - min_z
    bpy.context.view_layer.update()
    return obj


def _di_zona_larang(x, y, zona_larang):
    for cx, cy, r in zona_larang:
        if math.hypot(x - cx, y - cy) < r:
            return True
    return False


def sebar_props(
    nama,
    daftar_glb,
    area_x,
    area_y,
    z_perm=0.0,
    jumlah=12,
    jarak_min=1.2,
    zona_larang=(),
    skala_rentang=(0.85, 1.18),
    putar_acak=True,
    seed=1,
    tanpa_garis_obj=False,
    syarat=None,
    tanam_z=None,
):
    """Sebar aset `.glb` secara deterministik dengan cek jarak minimum, bebas zona larang, & tanam pangkal di lereng."""
    berkas_list = (daftar_glb,) if isinstance(daftar_glb, str) else tuple(daftar_glb)
    if not berkas_list or jumlah <= 0:
        return []

    offset_tanam = float(tanam_z) if tanam_z is not None else (-0.12 if callable(z_perm) else 0.0)
    acak = random.Random(seed)
    terpasang = []
    hasil = []
    batas_coba = max(jumlah * 28, 120)

    for _ in range(batas_coba):
        if len(hasil) >= jumlah:
            break
        x = acak.uniform(area_x[0], area_x[1])
        y = acak.uniform(area_y[0], area_y[1])
        if _di_zona_larang(x, y, zona_larang):
            continue
        if any(math.hypot(x - px, y - py) < jarak_min for px, py in terpasang):
            continue

        z_val = z_perm(x, y) if callable(z_perm) else float(z_perm)
        if syarat is not None and not syarat(x, y, z_val):
            continue
        berkas = berkas_list[acak.randrange(len(berkas_list))]
        sk = acak.uniform(skala_rentang[0], skala_rentang[1])
        rz = acak.uniform(0.0, 360.0) if putar_acak else 0.0
        o = impor_glb(
            f"{nama}-{len(hasil)}",
            berkas,
            posisi=(x, y, z_val + offset_tanam),
            skala=sk,
            rotasi=(0.0, 0.0, rz),
            skala_nyata=True,
        )
        if tanpa_garis_obj:
            tanpa_garis(o)
        terpasang.append((x, y))
        hasil.append(o)
    return hasil


def klaster_props(
    nama,
    pusat,
    daftar_glb=("pohon-rindang.glb", "semak.glb", "batu-kecil.glb"),
    z_perm=0.0,
    radius=1.1,
    seed=1,
    tanpa_garis_obj=False,
    tanam_z=None,
):
    """Susun klaster organik *Rule of Odds* (1 utama di pusat + 2-3 pendamping di pangkal) dengan tanam pangkal di lereng."""
    berkas_list = (daftar_glb,) if isinstance(daftar_glb, str) else tuple(daftar_glb)
    if not berkas_list:
        return []

    offset_tanam = float(tanam_z) if tanam_z is not None else (-0.12 if callable(z_perm) else 0.0)
    acak = random.Random(seed)
    cx, cy = float(pusat[0]), float(pusat[1])
    z_utama = z_perm(cx, cy) if callable(z_perm) else float(z_perm)
    hasil = []

    utama = impor_glb(
        f"{nama}-utama",
        berkas_list[0],
        posisi=(cx, cy, z_utama + offset_tanam),
        skala=acak.uniform(0.94, 1.08),
        rotasi=(0.0, 0.0, acak.uniform(0.0, 360.0)),
        skala_nyata=True,
    )
    if tanpa_garis_obj:
        tanpa_garis(utama)
    hasil.append(utama)

    pendamping = berkas_list[1:]
    if not pendamping:
        return hasil

    jumlah_anak = max(2, min(3, len(pendamping) + 1))
    sudut_awal = acak.uniform(0.0, math.tau)
    for i in range(jumlah_anak):
        sudut = sudut_awal + i * (math.tau / jumlah_anak) + acak.uniform(-0.35, 0.35)
        jarak = radius * acak.uniform(0.68, 1.15)
        px = cx + math.cos(sudut) * jarak
        py = cy + math.sin(sudut) * jarak
        pz = z_perm(px, py) if callable(z_perm) else float(z_perm)
        berkas = pendamping[i % len(pendamping)]
        anak = impor_glb(
            f"{nama}-sub-{i}",
            berkas,
            posisi=(px, py, pz + offset_tanam),
            skala=acak.uniform(0.76, 1.04),
            rotasi=(0.0, 0.0, acak.uniform(0.0, 360.0)),
            skala_nyata=True,
        )
        if tanpa_garis_obj:
            tanpa_garis(anak)
        hasil.append(anak)
    return hasil


# ---------- pembuat permukaan berkontur & lantai ubin ----------


def _tinggi_kontur(x, y, z_perm, zona_larang, amplitudo, rawa, seed):
    jarak_tepi = min(
        (math.hypot(x - cx, y - cy) - r for cx, cy, r in zona_larang),
        default=10.0,
    )
    if jarak_tepi <= 0.0:
        return z_perm
    t = min(1.0, jarak_tepi / 5.5)
    halus = t * t * (3.0 - 2.0 * t)
    gel = (
        math.sin(x * 0.21 + seed * 1.3) * math.cos(y * 0.19 - seed * 0.7) * 0.65
        + math.sin((x + y) * 0.11 + seed) * 0.35
    )
    if rawa:
        # Di mode rawa, bagian luar membentuk cekungan genangan & gundukan dangkal organik.
        return z_perm + halus * (gel * amplitudo - 0.14)
    return z_perm + halus * (abs(gel) * amplitudo)


def _tanah_berkontur(nama, lebar, dalam, z_perm, zona_larang, hexs, amplitudo=0.65, rawa=False, seed=1, sub=28, mat_obj=None):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=sub, y_segments=sub, size=0.5)
    for v in bm.verts:
        v.co.x *= lebar
        v.co.y *= dalam
        v.co.z = _tinggi_kontur(v.co.x, v.co.y, z_perm, zona_larang, amplitudo, rawa, seed)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nama)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(nama, mesh)
    o.data.materials.append(mat_obj if mat_obj is not None else bahan_stylized(hexs, kasar=0.86, ao=0.30, noise=9.0, bump=0.04))
    bpy.context.collection.objects.link(o)
    tanpa_garis(o)
    return o


# ---------- 3 template panggung siap pakai ----------


def panggung_alam(
    nama="alam",
    lebar=42.0,
    dalam=42.0,
    z_perm=0.0,
    zona_larang=((0.0, 0.0, 5.0),),
    frame_akhir=150,
    rawa=False,
    awan=True,
    keliling=True,
    seed=1,
):
    """Panggung alam/pedesaan/rawa kaya 360°: tanah berkontur, bukit berkabut keliling, klaster pohon, rumput, & awan."""
    zona = tuple(zona_larang)
    hw, hd = lebar * 0.5, dalam * 0.5
    sx, sy = lebar / 42.0, dalam / 42.0
    z_air = z_perm - 0.08
    hexs_tanah = "#5E8547" if rawa else "#689F42"
    mat_tanah = bahan_rumput(
        nama,
        warna_teduh="#4A7A3A" if rawa else "#4E8539",
        warna_cerah="#6CA348" if rawa else "#7ABA48",
        z_tepi_air=z_air if rawa else None,
    )
    tanah = _tanah_berkontur(
        f"{nama}-tanah",
        lebar,
        dalam,
        z_perm,
        zona,
        hexs_tanah,
        amplitudo=0.55 if rawa else 0.72,
        rawa=rawa,
        seed=seed,
        mat_obj=mat_tanah,
    )

    def elevasi(x, y):
        return _tinggi_kontur(x, y, z_perm, zona, 0.55 if rawa else 0.72, rawa, seed)

    air_rawa = None
    teratai = []
    if rawa:
        mat_rawa = bahan_air("#2D89A3", alfa=0.76, riak=12.0, kekuatan=0.06)
        air_rawa = kotak(f"{nama}-air-rawa", (0.0, 0.0, z_air - 0.03), (lebar * 0.96, dalam * 0.96, 0.06), "#2D89A3", bevel=False, bahan_obj=mat_rawa)
        tanpa_garis(air_rawa)
        # Sebar daun teratai di titik cekungan yang tergenang air rawa.
        acak_t = random.Random(seed + 77)
        titik_t = []
        tx_lim = min(12.0, max(1.0, hw - 1.0))
        ty_min, ty_max = -min(6.0, max(1.0, hd - 1.0)), min(11.0, max(1.0, hd - 1.0))
        for _ in range(180):
            if len(titik_t) >= 10:
                break
            tx = acak_t.uniform(-tx_lim, tx_lim)
            ty = acak_t.uniform(ty_min, ty_max)
            if _di_zona_larang(tx, ty, zona):
                continue
            if elevasi(tx, ty) > z_air - 0.03:
                continue
            if any(math.hypot(tx - px, ty - py) < 1.35 for px, py in titik_t):
                continue
            t_obj = impor_glb(
                f"{nama}-teratai-{len(titik_t)}",
                "teratai.glb",
                posisi=(tx, ty, z_air + 0.01),
                skala=acak_t.uniform(0.85, 1.25),
                rotasi=(0.0, 0.0, acak_t.uniform(0.0, 360.0)),
                skala_nyata=True,
            )
            tanpa_garis(t_obj)
            titik_t.append((tx, ty))
            teratai.append(t_obj)

    # Bukit organik berlapis di cakrawala (otomatis memudar oleh Depth Fog anime; 360° bila keliling=True).
    spek_bukit = [
        (-16.0, 22.0, 11.5, 7.5, 4.6, "#5C9147"),
        (0.0, 26.5, 14.0, 8.5, 5.8, "#52854B"),
        (17.0, 21.5, 11.0, 7.5, 4.4, "#5E9349"),
        (-25.0, 14.0, 9.5, 8.0, 3.8, "#629747"),
        (24.5, 14.5, 9.5, 8.0, 3.9, "#609446"),
    ]
    if keliling:
        spek_bukit.extend([
            (-24.5, -12.0, 10.0, 8.5, 4.2, "#5F9447"),
            (25.0, -11.5, 10.0, 8.5, 4.3, "#5C9146"),
            (-13.5, -24.5, 11.5, 7.5, 4.7, "#598E48"),
            (12.5, -24.0, 11.5, 7.5, 4.8, "#588D48"),
        ])
    bukit = [
        bukit_organik(
            f"{nama}-bukit-{i}",
            (bx * sx, by * sy, z_perm - 0.4),
            radius_x=rx * sx,
            radius_y=ry * sy,
            tinggi=tg,
            hexs=hx,
            seed=seed + i,
        )
        for i, (bx, by, rx, ry, tg, hx) in enumerate(spek_bukit)
    ]

    # Klaster pohon + semak + batu organik stylized (Rule of Odds) di kiri, kanan, belakang, & kuadran belakang kamera.
    titik_klaster = [
        (-5.8, 7.2, "rindang", False),
        (5.9, 7.8, "cemara", False),
        (-3.9, 13.4, "cemara", True),
        (4.6, 13.8, "rindang", True),
        (-10.2, 10.5, "rindang", False),
        (10.5, 9.8, "tropis" if rawa else "cemara", False),
    ]
    if keliling:
        titik_klaster.extend([
            (-11.0, -9.2, "cemara", True),
            (10.8, -8.8, "rindang", True),
            (-9.8, -18.5, "rindang", True),
            (9.6, -18.2, "cemara", True),
        ])
    klaster = []
    zona_props = list(zona)
    acak_k = random.Random(seed + 19)
    for idx, (kx, ky, jenis_pohon, tanpa_g_k) in enumerate(titik_klaster):
        kx_s, ky_s = kx * sx, ky * sy
        if abs(kx_s) > hw - 1.0 or abs(ky_s) > hd - 1.0 or _di_zona_larang(kx_s, ky_s, zona):
            continue
        if rawa and elevasi(kx_s, ky_s) < z_air + 0.02:
            continue
        z_k = elevasi(kx_s, ky_s) - 0.12
        pohon = pohon_stylized(
            f"{nama}-pohon-{idx}",
            posisi=(kx_s, ky_s, z_k),
            jenis=jenis_pohon,
            skala=acak_k.uniform(1.05, 1.32),
            hadap=acak_k.uniform(0.0, 360.0),
            seed=seed + idx * 11,
        )
        if tanpa_g_k or (ky_s > 11.5 * sy):
            tanpa_garis(pohon)
        klaster.append(pohon)

        # 2 pendamping organik di pangkal pohon (1 semak + 1 batu berlumut)
        ang0 = acak_k.uniform(0.0, math.tau)
        for j, pembuat in enumerate((semak_organik, batu_organik)):
            ang = ang0 + j * 2.3 + acak_k.uniform(-0.35, 0.35)
            jr = acak_k.uniform(1.05, 1.55)
            px, py = kx_s + math.cos(ang) * jr, ky_s + math.sin(ang) * jr
            pz = elevasi(px, py) - 0.10
            sub = pembuat(
                f"{nama}-sub-{idx}-{j}",
                posisi=(px, py, pz),
                skala=acak_k.uniform(0.75, 1.15),
                seed=seed + idx * 17 + j,
            )
            sub.rotation_euler = (0.0, 0.0, acak_k.uniform(0.0, math.tau))
            klaster.append(sub)
        zona_props.append((kx_s, ky_s, 2.2))

    # Hamparan rumput multi-helai melengkung (1 mesh tunggal) + aksen semak & batu organik tersebar.
    px_lim = min(10.5, max(1.0, hw - 1.0))
    py_max = min(11.0, max(1.0, hd - 1.0))
    py_min = -py_max if keliling else -min(5.5, max(1.0, hd - 1.0))
    padang = rumput_padang(
        f"{nama}-padang",
        area_x=(-px_lim, px_lim),
        area_y=(py_min, py_max),
        z_perm=elevasi,
        jumlah=220 if keliling else 150,
        zona_larang=zona_props,
        tinggi=0.28,
        bunga=not rawa,
        seed=seed + 31,
    )
    props = [padang]
    acak_p = random.Random(seed + 47)
    titik_p = []
    for _ in range(120):
        if len(titik_p) >= (12 if keliling else 8):
            break
        px = acak_p.uniform(-px_lim, px_lim)
        py = acak_p.uniform(py_min, py_max)
        if _di_zona_larang(px, py, zona_props) or any(math.hypot(px - ox, py - oy) < 2.2 for ox, oy in titik_p):
            continue
        pz = elevasi(px, py)
        if rawa and pz < z_air + 0.02:
            continue
        pembuat = batu_organik if len(titik_p) % 2 == 0 else semak_organik
        obj_p = pembuat(f"{nama}-alam-{len(titik_p)}", posisi=(px, py, pz - 0.08), skala=acak_p.uniform(0.65, 1.05), seed=seed + len(titik_p) * 9)
        obj_p.rotation_euler = (0.0, 0.0, acak_p.uniform(0.0, math.tau))
        titik_p.append((px, py))
        props.append(obj_p)

    awan_list = []
    if awan:
        pos_awan = [(-13.0, 26.0, 12.5), (1.5, 30.0, 14.5), (14.5, 25.0, 12.0)]
        if keliling:
            pos_awan.extend([(-26.0, -3.0, 12.8), (26.0, -2.0, 13.0), (0.0, -28.0, 14.0)])
        awan_list = awan_gerak(
            f"{nama}-awan",
            tuple(pos_awan),
            frame_akhir=frame_akhir,
            geser_x=1.6,
            skala=2.2,
        )

    return {
        "tanah": tanah,
        "air": air_rawa,
        "teratai": teratai,
        "bukit": bukit,
        "klaster": klaster,
        "props": props,
        "awan": awan_list,
    }


def panggung_laut(
    nama="laut",
    lebar=64.0,
    dalam=64.0,
    z_air=0.0,
    z_dasar=-4.5,
    cutaway=False,
    frame_akhir=150,
    pulau=True,
    awan=True,
    pelampung=True,
    keliling=True,
    seed=1,
):
    """Panggung laut/pesisir kaya 360°: air 4D reflektif, dasar pasir, pulau berkabut keliling, pelampung/perahu, & awan."""
    pusat_laut = (0.0, 0.0) if keliling else (0.0, 4.0)
    span_x = lebar * 1.45 if keliling else lebar
    span_y = dalam * 1.45 if keliling else dalam
    mat_air = bahan_air("#1988CC", alfa=0.72 if cutaway else 0.88, riak=10.0, kekuatan=0.09)
    air = kotak(f"{nama}-air", (pusat_laut[0], pusat_laut[1], z_air - 0.04), (span_x, span_y, 0.08), "#1988CC", bevel=False, bahan_obj=mat_air)
    tanpa_garis(air)

    if cutaway:
        zona_dasar = ((0.0, 0.0, 4.0),)
        dasar_x = span_x if keliling else lebar * 0.7
        dasar_y = span_y if keliling else dalam * 0.7
        dasar = _tanah_berkontur(
            f"{nama}-dasar", dasar_x, dasar_y, z_dasar, zona_dasar, "#C7A774", amplitudo=0.45, seed=seed, sub=24 if keliling else 20
        )

        def elevasi_dasar(x, y):
            return _tinggi_kontur(x, y, z_dasar, zona_dasar, 0.45, False, seed)

        batu_dasar = sebar_props(
            f"{nama}-batu-dasar",
            ("batu-kecil.glb", "batu-besar.glb"),
            area_x=(-10.0, 10.0),
            area_y=(-5.0, 8.0),
            z_perm=elevasi_dasar,
            jumlah=6,
            jarak_min=2.4,
            zona_larang=((0.0, 0.0, 3.2),),
            seed=seed + 5,
            tanpa_garis_obj=True,
        )
    else:
        mat_dalam = bahan_stylized("#0C4A73", kasar=0.90, ao=0.15)
        dasar = kotak(f"{nama}-dasar", (pusat_laut[0], pusat_laut[1], z_dasar), (span_x, span_y, 0.2), "#0C4A73", bevel=False, bahan_obj=mat_dalam)
        tanpa_garis(dasar)
        batu_dasar = []

    pulau_list = []
    if pulau:
        spek_pulau = [(-22.0, 36.0, 11.0, 3.6), (-3.5, 42.0, 14.5, 4.8), (19.0, 35.0, 10.5, 3.2)]
        if keliling:
            spek_pulau.extend([
                (-38.0, 4.0, 13.0, 4.2),
                (38.0, -3.0, 12.5, 4.0),
                (-15.0, -37.0, 12.0, 3.8),
                (16.0, -36.0, 13.5, 4.4),
            ])
        pulau_list = pulau_cakrawala(
            f"{nama}-pulau",
            tuple(spek_pulau),
            hexs="#6A9AD0",
            z_dasar=z_air - 0.2,
        )

    props = []
    buih = []
    if pelampung:
        p1 = impor_glb(f"{nama}-pelampung-1", "pelampung.glb", posisi=(-4.4, 8.2, z_air - 0.35), skala_nyata=True, rotasi=(0, 0, 22))
        p2 = impor_glb(f"{nama}-pelampung-2", "pelampung-bendera.glb", posisi=(5.2, 11.4, z_air - 0.35), skala_nyata=True, rotasi=(0, 0, -18))
        perahu = impor_glb(
            f"{nama}-perahu-jauh", "perahu-nelayan.glb", posisi=(-4.8, 16.2, z_air - 0.28), skala_nyata=True, rotasi=(0, 0, 28)
        )
        tanpa_garis(perahu)
        props.extend([p1, p2, perahu])
        buih.append(buih_air(f"{nama}-buih-1", (-4.4, 8.2, z_air), radius=0.58, lebar=0.14, seed=seed))
        buih.append(buih_air(f"{nama}-buih-2", (5.2, 11.4, z_air), radius=0.56, lebar=0.14, seed=seed + 2))
        buih.append(buih_air(f"{nama}-buih-3", (-4.8, 16.2, z_air), radius=1.95, lebar=0.22, seed=seed + 4))

    awan_list = []
    if awan:
        pos_awan = [(-14.0, 28.0, 11.5), (2.0, 34.0, 14.0), (16.0, 27.0, 11.0)]
        if keliling:
            pos_awan.extend([(-30.0, -5.0, 12.2), (30.0, 4.0, 12.4), (1.0, -31.0, 13.8)])
        awan_list = awan_gerak(
            f"{nama}-awan",
            tuple(pos_awan),
            frame_akhir=frame_akhir,
            geser_x=1.8,
            skala=2.4,
        )

    return {
        "air": air,
        "dasar": dasar,
        "batu_dasar": batu_dasar,
        "pulau": pulau_list,
        "props": props,
        "buih": buih,
        "awan": awan_list,
    }


def panggung_ruangan(nama="ruangan", lebar=8.0, dalam=6.5, tinggi=6.8, gaya="dapur", z_lantai=0.0, dinding=2):
    """Panggung ruangan (2 dinding klasik atau 3 dinding bentuk U) + lantai ubin + lis + jendela/meja (atau ubin `kamar_mandi`)."""
    palet_gaya = {
        "dapur": ("#F5EFE4", "#EBE2D3", "#EFE6D6", "#E8DEC9", "#D7C9B4", "#FFFFFF", "#C68B59"),
        "bengkel": ("#E6EAEE", "#DAE0E6", "#CBD2D9", "#C2CAD2", "#A7B1BC", "#475569", "#8D6E63"),
        "studio": ("#F4F6FA", "#E8EEF6", "#ECEFF4", "#E5EAF2", "#D3DCE6", "#F8FAFC", "#D4A373"),
        "kamar_mandi": ("#9ED6C0", "#95CEB8", "#A65336", "#9A4B30", "#DCE8E2", "#E2ECE7", "#B88454"),
    }
    adalah_km = gaya == "kamar_mandi"
    w_db, w_dk, w_u1, w_u2, w_nat, w_lis, w_kayu = palet_gaya.get(gaya, palet_gaya["dapur"])

    induk = kosong((0.0, 0.0, 0.0))
    induk.name = nama

    hw = lebar * 0.5
    hd = dalam * 0.5
    tebal_d = 0.16

    # Lantai ubin keramik kilap (dapur/studio/kamar_mandi) atau beton bengkel (permukaan atas tepat di z_lantai; scale dibakar 1:1).
    if gaya == "bengkel":
        mat_lantai = bahan_beton(f"{nama}-lantai-beton", warna_dasar=w_u1, kasar=0.82, skala=3.8)
    elif adalah_km:
        mat_lantai = bahan_keramik_kilap(f"{nama}-lantai-km", w_u1, w_u2, "#D6C7B8", skala=1.15, kasar=0.24, bidang="XY")
    else:
        mat_lantai = bahan_keramik_kilap(f"{nama}-lantai-{gaya}", w_u1, w_u2, w_nat, skala=0.72, kasar=0.26)
    ekstra_x = 2.4 if dinding >= 3 else 1.6
    lantai = kotak(
        f"{nama}-lantai",
        (0.0, -0.5, z_lantai - 0.08),
        (lebar + ekstra_x, dalam + 2.6, 0.16),
        w_u1,
        bevel=False,
        bahan_obj=mat_lantai,
    )
    lantai.data.transform(Matrix.Diagonal((*lantai.scale, 1.0)))
    lantai.scale = (1.0, 1.0, 1.0)
    tanpa_garis(lantai)
    ke_induk(lantai, induk)

    if adalah_km:
        mat_db = bahan_keramik_kilap(f"{nama}-db-km", w_db, w_dk, w_nat, skala=1.35, kasar=0.18, bidang="XZ")
        mat_dk = bahan_keramik_kilap(f"{nama}-dk-km", w_db, w_dk, w_nat, skala=1.35, kasar=0.18, bidang="YZ")
    else:
        mat_db = bahan_dinding_plaster(f"{nama}-db-{gaya}", w_dk, w_db, tinggi_grad=min(3.0, tinggi * 0.55), z_dasar=z_lantai)
        mat_dk = bahan_dinding_plaster(f"{nama}-dk-{gaya}", w_nat, w_dk, tinggi_grad=min(3.0, tinggi * 0.55), z_dasar=z_lantai)
    dinding_b = kotak(
        f"{nama}-dinding-belakang",
        (0.0, hd + tebal_d * 0.5, z_lantai + tinggi * 0.5),
        (lebar + tebal_d * 2, tebal_d, tinggi),
        w_db,
        bevel=False,
        bahan_obj=mat_db,
    )
    # Dinding samping berhenti tepat di y = hd (sisi dalam dinding belakang), dipanjangkan ke depan -Y.
    panjang_dk = dalam + 1.6
    dinding_k = kotak(
        f"{nama}-dinding-kiri",
        (-hw - tebal_d * 0.5, hd - panjang_dk * 0.5, z_lantai + tinggi * 0.5),
        (tebal_d, panjang_dk, tinggi),
        w_dk,
        bevel=False,
        bahan_obj=mat_dk,
    )
    tanpa_garis(dinding_b)
    tanpa_garis(dinding_k)
    ke_induk(dinding_b, induk)
    ke_induk(dinding_k, induk)

    # Lis bawah (baseboard) rapi menempel di kedua dinding; lis_k berhenti di sisi depan lis_b (nol tumpang-tindih koplanar).
    mat_lis = bahan_stylized(w_lis, kasar=0.48, ao=0.28)
    lis_b = kotak(f"{nama}-lis-b", (0.0, hd - 0.025, z_lantai + 0.065), (lebar, 0.04, 0.13), w_lis, bevel=False, bahan_obj=mat_lis)
    panjang_lk = dalam + 1.4 - 0.045
    lis_k = kotak(
        f"{nama}-lis-k",
        (-hw + 0.025, (hd - 0.045) - panjang_lk * 0.5, z_lantai + 0.065),
        (0.04, panjang_lk, 0.13),
        w_lis,
        bevel=False,
        bahan_obj=mat_lis,
    )
    ke_induk(lis_b, induk)
    ke_induk(lis_k, induk)

    dinding_r = None
    if dinding >= 3:
        dinding_r = kotak(
            f"{nama}-dinding-kanan",
            (hw + tebal_d * 0.5, hd - panjang_dk * 0.5, z_lantai + tinggi * 0.5),
            (tebal_d, panjang_dk, tinggi),
            w_dk,
            bevel=False,
            bahan_obj=mat_dk,
        )
        tanpa_garis(dinding_r)
        ke_induk(dinding_r, induk)
        lis_r = kotak(
            f"{nama}-lis-r",
            (hw - 0.025, (hd - 0.045) - panjang_lk * 0.5, z_lantai + 0.065),
            (0.04, panjang_lk, 0.13),
            w_lis,
            bevel=False,
            bahan_obj=mat_lis,
        )
        ke_induk(lis_r, induk)

    if adalah_km:
        return {
            "induk": induk,
            "lantai": lantai,
            "dinding_belakang": dinding_b,
            "dinding_kiri": dinding_k,
            "dinding_kanan": dinding_r,
            "jendela": [],
            "meja": None,
            "dekor": [],
        }

    # Jendela berbingkai di sisi kiri dinding belakang (tampil langsung di rasio vertikal 9:16).
    j_x, j_z, j_lebar, j_tinggi = -1.75, z_lantai + 2.35, 1.55, 1.35
    mat_kaca = bahan_stylized("#FFF8E2", kasar=0.15, ao=0.0, emisi=1.40)
    kaca = kotak(f"{nama}-jendela-kaca", (j_x, hd - 0.02, j_z), (j_lebar, 0.03, j_tinggi), "#FFF8E2", bevel=False, bahan_obj=mat_kaca)
    tanpa_garis(kaca)
    ke_induk(kaca, induk)
    bingkai_sp = (
        ("atas", (j_x, hd - 0.045, j_z + j_tinggi * 0.5 + 0.035), (j_lebar + 0.14, 0.07, 0.07)),
        ("bawah", (j_x, hd - 0.06, j_z - j_tinggi * 0.5 - 0.035), (j_lebar + 0.18, 0.10, 0.07)),
        ("kiri", (j_x - j_lebar * 0.5 - 0.035, hd - 0.045, j_z), (0.07, 0.07, j_tinggi)),
        ("kanan", (j_x + j_lebar * 0.5 + 0.035, hd - 0.045, j_z), (0.07, 0.07, j_tinggi)),
        ("palang-v", (j_x, hd - 0.042, j_z), (0.045, 0.045, j_tinggi)),
        ("palang-h", (j_x, hd - 0.042, j_z), (j_lebar, 0.039, 0.045)),
    )
    jendela_parts = [kaca]
    for suf, pos, uk in bingkai_sp:
        b = kotak(f"{nama}-jendela-{suf}", pos, uk, w_lis, bevel=False, bahan_obj=mat_lis)
        ke_induk(b, induk)
        jendela_parts.append(b)

    # Meja counter/kerja ergonomis (tinggi 0.90 m, sepinggang maskot 1.74 m) di kanan-belakang.
    meja_induk = kosong((0.0, 0.0, 0.0))
    meja_induk.name = f"{nama}-meja"
    mx, my = hw - 1.95, hd - 0.46
    mw, md, mh = 2.50, 0.84, 0.90
    mat_kayu = bahan_kayu_papan(f"{nama}-kayu-{gaya}", w_kayu, skala=1.85)
    mat_kab = bahan_stylized("#FAF7F2" if gaya != "bengkel" else "#334155", kasar=0.46, ao=0.30)
    mat_logam = bahan_logam_brushed(f"{nama}-logam-{gaya}", "#64748B", kasar=0.30, logam=0.82)

    papan_atas = kotak(f"{nama}-meja-atas", (mx, my, z_lantai + mh - 0.03), (mw + 0.08, md + 0.06, 0.06), w_kayu, bahan_obj=mat_kayu)
    ke_induk(papan_atas, meja_induk)
    if gaya == "bengkel":
        for sx in (-mw * 0.44, mw * 0.44):
            for sy in (-md * 0.40, md * 0.40):
                k = kotak(f"{nama}-meja-kaki-{sx:.1f}-{sy:.1f}", (mx + sx, my + sy, z_lantai + (mh - 0.06) * 0.5), (0.08, 0.08, mh - 0.06), "#475569", bevel=False, bahan_obj=mat_logam)
                ke_induk(k, meja_induk)
    else:
        kab = kotak(f"{nama}-meja-kabinet", (mx, my + 0.02, z_lantai + (mh - 0.06) * 0.5), (mw - 0.06, md - 0.06, mh - 0.06), "#FAF7F2", bevel=False, bahan_obj=mat_kab)
        ke_induk(kab, meja_induk)
        for idx, dx in enumerate((-0.62, 0.62)):
            pintu = kotak(f"{nama}-meja-pintu-{idx}", (mx + dx, my - md * 0.5 + 0.01, z_lantai + 0.43), (1.10, 0.03, 0.72), "#FFFFFF", bevel=False, bahan_obj=mat_lis)
            gagang = kotak(f"{nama}-meja-gagang-{idx}", (mx + dx * 0.35, my - md * 0.5 - 0.025, z_lantai + 0.54), (0.035, 0.03, 0.16), "#64748B", bevel=False, bahan_obj=mat_logam)
            ke_induk(pintu, meja_induk)
            ke_induk(gagang, meja_induk)
    ke_induk(meja_induk, induk)

    # Rak dinding + dekorasi ringan di atas meja + pot tanaman proporsional di sudut kiri-belakang.
    dekor = []
    rak = kotak(f"{nama}-rak", (mx, hd - 0.16, z_lantai + 1.82), (2.10, 0.26, 0.05), w_kayu, bahan_obj=mat_kayu)
    ke_induk(rak, induk)
    dekor.append(rak)
    for idx, (ox, r, h, hx) in enumerate(((-0.55, 0.075, 0.20, "#F97316"), (-0.28, 0.065, 0.15, "#38BDF8"), (0.42, 0.085, 0.24, "#10B981"))):
        toples = silinder(f"{nama}-toples-{idx}", (mx + ox, hd - 0.16, z_lantai + 1.845 + h * 0.5), r, h, hx, sisi=12)
        ke_induk(toples, induk)
        dekor.append(toples)

    pot = impor_glb(
        f"{nama}-pot-sudut",
        "pot-tanaman.glb",
        posisi=(-hw + 0.72, hd - 0.68, z_lantai),
        tinggi_target=0.58,
        rotasi=(0.0, 0.0, 35.0),
    )
    ke_induk(pot, induk)
    dekor.append(pot)

    return {
        "induk": induk,
        "lantai": lantai,
        "dinding_belakang": dinding_b,
        "dinding_kiri": dinding_k,
        "dinding_kanan": dinding_r,
        "jendela": jendela_parts,
        "meja": meja_induk,
        "dekor": dekor,
    }
