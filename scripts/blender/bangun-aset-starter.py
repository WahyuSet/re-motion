# Generator aset 3D starter low-poly stylized (.glb) ke assets/3d/.
# Dipanggil sekali: blender -b --factory-startup --python-exit-code 1 -P scripts/blender/bangun-aset-starter.py
# Setiap file .glb hasil ekspor bisa ditimpa kapan saja dengan aset Kenney/Quaternius/custom tanpa ubah kode set.

import math
import os

import bmesh
import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "3d"))
os.makedirs(ROOT, exist_ok=True)


def _linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def warna(hexs):
    h = hexs.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return (_linear(r), _linear(g), _linear(b), 1.0)


def mat(nama, hexs, kasar=0.6, logam=0.0, emisi=0.0):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = warna(hexs)
    bsdf.inputs["Roughness"].default_value = kasar
    bsdf.inputs["Metallic"].default_value = logam
    em = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
    bsdf.inputs[em].default_value = warna(hexs)
    bsdf.inputs["Emission Strength"].default_value = emisi
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def bevel_obj(o, lebar=0.04, seg=2, halus=False):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = o.modifiers.new("bevel", "BEVEL")
    mod.width = lebar
    mod.segments = seg
    bpy.ops.object.modifier_apply(modifier="bevel")
    if halus:
        for p in o.data.polygons:
            p.use_smooth = True


def kotak(nama, pos, uk, m, bevel=0.03, seg=2, halus=False):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    o = bpy.context.active_object
    o.name = nama
    o.scale = uk
    if bevel > 0:
        bevel_obj(o, min(bevel, min(uk) * 0.32), seg, halus)
    else:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    return o


def kapsul(nama, pos, radius, tinggi, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=radius, location=pos)
    o = bpy.context.active_object
    o.name = nama
    o.scale = (1.0, 1.0, max(1.0, tinggi / (2 * radius)))
    o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def roda(nama, pos, r_ban, tebal, m_ban, m_velg):
    rot = (math.radians(90), 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=r_ban, depth=tebal, location=pos, rotation=rot)
    ban = bpy.context.active_object
    ban.name = f"{nama}-ban"
    ban.data.materials.append(m_ban)
    bevel_obj(ban, r_ban * 0.14, 2, halus=True)

    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=r_ban * 0.56, depth=tebal + 0.025, location=pos, rotation=rot)
    velg = bpy.context.active_object
    velg.name = f"{nama}-velg"
    velg.data.materials.append(m_velg)


def profil_ekstrusi(nama, titik_xz, lebar_y, pos, m, bevel=0.04, halus=False):
    """Bangun mesh 3D dari profil 2D di bidang XZ lalu ekstrusi sepanjang Y (untuk mobil, kapal, dll.)."""
    bm = bmesh.new()
    hy = lebar_y * 0.5
    depan = [bm.verts.new((x, -hy, z)) for x, z in titik_xz]
    belakang = [bm.verts.new((x, hy, z)) for x, z in titik_xz]
    bm.faces.new(depan)
    bm.faces.new(list(reversed(belakang)))
    n = len(titik_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([depan[i], belakang[i], belakang[j], depan[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nama)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(nama, mesh)
    o.location = pos
    bpy.context.collection.objects.link(o)
    if bevel > 0:
        bevel_obj(o, bevel, 2, halus=halus)
    o.data.materials.append(m)
    return o


def ekspor(nama_file):
    jalur = os.path.join(ROOT, nama_file)
    bpy.ops.export_scene.gltf(filepath=jalur, export_format="GLB", export_apply=True)
    print(f"  ✓ assets/3d/{nama_file}")


# 1. MOBIL (siluet hatchback/sedan miring dengan kaca terpisah, bumper, lampu, 4 roda ber-velg)
def buat_mobil():
    reset()
    m_bodi = mat("bodi", "#E53935", kasar=0.35, logam=0.12)
    m_kaca = mat("kaca", "#263849", kasar=0.12, logam=0.2)
    m_bumper = mat("bumper", "#37474F", kasar=0.65)
    m_ban = mat("ban", "#1F2429", kasar=0.82)
    m_velg = mat("velg", "#CFD8DC", kasar=0.3, logam=0.75)
    m_lampu = mat("lampu", "#FFF9C4", kasar=0.2, emisi=1.1)
    m_rem = mat("rem", "#EF5350", kasar=0.25, emisi=0.9)

    profil_bodi = [
        (-1.05, 0.22), (1.08, 0.22), (1.12, 0.44), (1.02, 0.58), (0.56, 0.63),
        (0.28, 0.98), (-0.54, 0.98), (-0.88, 0.62), (-1.08, 0.54),
    ]
    profil_ekstrusi("mobil-bodi", profil_bodi, 0.96, (0, 0, 0), m_bodi, bevel=0.05)

    profil_kaca = [(0.50, 0.65), (0.26, 0.93), (-0.50, 0.93), (-0.78, 0.65)]
    profil_ekstrusi("mobil-kaca", profil_kaca, 0.99, (0, 0, 0), m_kaca, bevel=0.015)

    kotak("bumper-d", (1.06, 0, 0.25), (0.14, 0.98, 0.14), m_bumper, bevel=0.03)
    kotak("bumper-b", (-1.05, 0, 0.25), (0.14, 0.98, 0.14), m_bumper, bevel=0.03)
    for sy in (-0.32, 0.32):
        kotak(f"lampu-{sy}", (1.08, sy, 0.46), (0.06, 0.20, 0.11), m_lampu, bevel=0.02)
        kotak(f"rem-{sy}", (-1.06, sy, 0.46), (0.06, 0.20, 0.10), m_rem, bevel=0.02)
    for rx in (-0.64, 0.64):
        for ry in (-0.46, 0.46):
            roda(f"r-{rx}-{ry}", (rx, ry, 0.22), 0.22, 0.15, m_ban, m_velg)
    ekspor("mobil.glb")


# 2. TRUK KARGO
def buat_truk():
    reset()
    m_bodi = mat("bodi", "#1E88E5", kasar=0.38, logam=0.1)
    m_boks = mat("boks", "#F5F7FA", kasar=0.58)
    m_strip = mat("strip", "#B0BEC5", kasar=0.45, logam=0.35)
    m_kaca = mat("kaca", "#263849", kasar=0.12, logam=0.2)
    m_ban = mat("ban", "#1F2429", kasar=0.82)
    m_velg = mat("velg", "#CFD8DC", kasar=0.3, logam=0.75)
    m_lampu = mat("lampu", "#FFF9C4", kasar=0.2, emisi=1.1)

    kotak("sasis", (-0.1, 0, 0.34), (3.1, 1.02, 0.18), mat("sasis", "#37474F", 0.7), bevel=0.03)
    kotak("boks-kargo", (-0.58, 0, 1.02), (2.15, 1.18, 1.18), m_boks, bevel=0.04)
    for dx in (-1.3, -0.7, -0.1, 0.42):
        kotak(f"rusuk-{dx}", (dx, 0, 1.02), (0.06, 1.21, 1.10), m_strip, bevel=0.01)

    profil_kabin = [(0.56, 0.38), (1.42, 0.38), (1.46, 0.78), (1.30, 1.32), (0.56, 1.32)]
    profil_ekstrusi("kabin", profil_kabin, 1.08, (0, 0, 0), m_bodi, bevel=0.05)
    profil_kaca = [(1.35, 0.88), (1.24, 1.24), (0.94, 1.24), (0.94, 0.88)]
    profil_ekstrusi("kaca-kabin", profil_kaca, 1.11, (0, 0, 0), m_kaca, bevel=0.01)
    for sy in (-0.36, 0.36):
        kotak(f"lampu-{sy}", (1.44, sy, 0.58), (0.06, 0.22, 0.12), m_lampu, bevel=0.02)
    for rx in (-1.22, -0.45, 1.02):
        for ry in (-0.52, 0.52):
            roda(f"r-{rx}-{ry}", (rx, ry, 0.26), 0.26, 0.18, m_ban, m_velg)
    ekspor("truk.glb")


# 3. MOTOR + PENGENDARA HARIAN INDONESIA
def buat_motor():
    reset()
    m_bodi = mat("bodi", "#E53935", kasar=0.35, logam=0.15)
    m_gelap = mat("gelap", "#263238", kasar=0.65)
    m_logam = mat("logam", "#B0BEC5", kasar=0.3, logam=0.8)
    m_ban = mat("ban", "#1C2024", kasar=0.85)
    m_jaket = mat("jaket", "#2E5EAA", kasar=0.68)
    m_helm = mat("helm", "#F8FAFC", kasar=0.28)
    m_visor = mat("visor", "#1E293B", kasar=0.12)
    m_lampu = mat("lampu", "#FFF9C4", kasar=0.2, emisi=1.2)

    for rx in (-0.48, 0.48):
        roda(f"rm-{rx}", (rx, 0, 0.24), 0.24, 0.13, m_ban, m_logam)
    profil_bodi = [(-0.52, 0.38), (0.28, 0.34), (0.50, 0.72), (0.34, 0.76), (0.14, 0.48), (-0.48, 0.56)]
    profil_ekstrusi("motor-bodi", profil_bodi, 0.28, (0, 0, 0), m_bodi, bevel=0.03)
    kotak("jok", (-0.22, 0, 0.60), (0.54, 0.26, 0.11), m_gelap, bevel=0.04, halus=True)
    kotak("stang", (0.38, 0, 0.80), (0.08, 0.54, 0.06), m_logam, bevel=0.02)
    kotak("knalpot", (-0.36, -0.17, 0.28), (0.48, 0.09, 0.09), m_logam, bevel=0.03)
    kotak("lampu-m", (0.49, 0, 0.70), (0.09, 0.15, 0.12), m_lampu, bevel=0.03)

    # Pengendara stylized
    kapsul("badan-p", (-0.12, 0, 0.96), 0.18, 0.52, m_jaket, rot=(0, math.radians(14), 0))
    kapsul("helm-p", (-0.02, 0, 1.34), 0.16, 0.32, m_helm)
    kotak("visor-p", (0.11, 0, 1.34), (0.10, 0.22, 0.10), m_visor, bevel=0.03)
    for sy in (-0.17, 0.17):
        kapsul(f"tangan-p-{sy}", (0.14, sy, 0.94), 0.065, 0.42, m_jaket, rot=(0, math.radians(68), 0))
    ekspor("motor.glb")


# 4. KAPAL KARGO (haluan lancip, 2 warna lambung, kontainer berjejer, anjungan bertingkat)
def buat_kapal():
    reset()
    m_bawah = mat("lambung-bawah", "#C62828", kasar=0.52)
    m_atas = mat("lambung-atas", "#1E293B", kasar=0.48)
    m_dek = mat("dek", "#475569", kasar=0.68)
    m_putih = mat("anjungan", "#F8FAFC", kasar=0.48)
    m_kaca = mat("kaca", "#0F172A", kasar=0.12, logam=0.2)
    m_cerobong = mat("cerobong", "#EA580C", kasar=0.45)

    def buat_lambung(nama, z0, z1, skala_bawah, skala_atas, m):
        bm = bmesh.new()
        # Profil perahu: buritan datar (-2.6) -> tengah -> haluan lancip (+2.9)
        pts = [(-2.6, -0.78), (1.3, -0.82), (2.3, -0.46), (2.9, 0.0), (2.3, 0.46), (1.3, 0.82), (-2.6, 0.78)]
        bawah = [bm.verts.new((x * skala_bawah, y * skala_bawah, z0)) for x, y in pts]
        atas = [bm.verts.new((x * skala_atas, y * skala_atas, z1)) for x, y in pts]
        bm.faces.new(list(reversed(bawah)))
        bm.faces.new(atas)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([bawah[i], bawah[j], atas[j], atas[i]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(nama)
        bm.to_mesh(mesh)
        bm.free()
        o = bpy.data.objects.new(nama, mesh)
        bpy.context.collection.objects.link(o)
        bevel_obj(o, 0.04, 2)
        o.data.materials.append(m)

    buat_lambung("lambung-bawah", 0.0, 0.42, 0.86, 0.96, m_bawah)
    buat_lambung("lambung-atas", 0.42, 0.92, 0.96, 1.02, m_atas)
    kotak("dek-kapal", (-0.1, 0, 0.94), (4.2, 1.38, 0.08), m_dek, bevel=0.02)

    # Kontainer warna-warni bertumpuk
    palet = ("#2563EB", "#F59E0B", "#16A34A", "#DC2626", "#0284C7", "#EA580C")
    idx = 0
    for ix, cx in enumerate((-0.45, 0.82)):
        for iz, cz in enumerate((1.22, 1.66)):
            for sy in (-0.34, 0.34):
                if iz == 1 and ix == 1 and sy > 0:
                    continue
                kotak(f"kont-{idx}", (cx, sy, cz), (1.12, 0.56, 0.42), mat(f"k{idx}", palet[idx % len(palet)], 0.55), bevel=0.025)
                idx += 1

    # Anjungan bertingkat + cerobong + tiang radar
    kotak("anj-1", (-1.78, 0, 1.48), (0.95, 1.24, 1.04), m_putih, bevel=0.04)
    kotak("anj-2", (-1.70, 0, 2.15), (0.76, 1.36, 0.42), m_putih, bevel=0.03)
    kotak("kaca-anj", (-1.30, 0, 2.18), (0.08, 1.18, 0.22), m_kaca, bevel=0.01)
    kotak("cerobong", (-2.12, 0, 2.38), (0.34, 0.30, 0.68), m_cerobong, bevel=0.04)
    kotak("radar", (-1.70, 0, 2.62), (0.06, 0.06, 0.52), m_atas, bevel=0.01)
    ekspor("kapal.glb")


# 5. MASKOT STYLIZED (utama: Kenney 45-tulang + casual skin; fallback: blocky 22-objek)
def buat_maskot_blok():
    reset()
    m_kulit = mat("kulit", "#F4C9A4", kasar=0.58)
    m_rambut = mat("rambut", "#4A2E1B", kasar=0.72)
    m_jaket = mat("bodi", "#E85D2A", kasar=0.62)
    m_kaos = mat("kaos", "#F8FAFC", kasar=0.68)
    m_celana = mat("celana", "#2E5EAA", kasar=0.72)
    m_sepatu = mat("sepatu", "#1E293B", kasar=0.55)
    m_sol = mat("sol", "#F8FAFC", kasar=0.65)
    m_mata = mat("mata", "#15181E", kasar=0.2)

    # Kaki & sepatu
    for sisi, sx in (("kiri", -0.105), ("kanan", 0.105)):
        kotak(f"sol-{sisi}", (sx, -0.025, 0.03), (0.16, 0.25, 0.06), m_sol, bevel=0.02, halus=True)
        kotak(f"sepatu-{sisi}", (sx, -0.02, 0.095), (0.15, 0.23, 0.10), m_sepatu, bevel=0.035, halus=True)
        kotak(f"kaki-{sisi}", (sx, 0, 0.42), (0.145, 0.165, 0.56), m_celana, bevel=0.045, halus=True)

    # Badan + kaos putih + jaket terbuka
    kotak("kaos", (0, -0.01, 0.96), (0.35, 0.21, 0.54), m_kaos, bevel=0.05, halus=True)
    kotak("jaket-kiri", (-0.135, -0.005, 0.96), (0.135, 0.255, 0.56), m_jaket, bevel=0.04, halus=True)
    kotak("jaket-kanan", (0.135, -0.005, 0.96), (0.135, 0.255, 0.56), m_jaket, bevel=0.04, halus=True)
    kotak("jaket-blkg", (0, 0.075, 0.96), (0.40, 0.12, 0.56), m_jaket, bevel=0.04, halus=True)
    kotak("logo-dada", (0, -0.118, 1.03), (0.11, 0.016, 0.048), m_jaket, bevel=0.006)

    # Lengan & tangan
    for sisi, sx in (("kiri", -0.255), ("kanan", 0.255)):
        kotak(f"lengan-{sisi}", (sx, 0, 0.98), (0.125, 0.145, 0.40), m_jaket, bevel=0.045, halus=True)
        kapsul(f"tangan-{sisi}", (sx, 0, 0.74), 0.062, 0.12, m_kulit)

    # Leher, kepala membulat, mata, rambut bervolume + cepol
    kapsul("leher", (0, 0, 1.26), 0.06, 0.10, m_kulit)
    kotak("kepala", (0, 0, 1.46), (0.36, 0.34, 0.36), m_kulit, bevel=0.11, seg=3, halus=True)
    for sisi, ex in (("kiri", -0.075), ("kanan", 0.075)):
        kapsul(f"mata-{sisi}", (ex, -0.168, 1.48), 0.028, 0.064, m_mata)
    kotak("rambut-atas", (0, 0.015, 1.62), (0.39, 0.37, 0.14), m_rambut, bevel=0.06, seg=3, halus=True)
    kotak("rambut-blkg", (0, 0.145, 1.47), (0.38, 0.11, 0.31), m_rambut, bevel=0.05, seg=3, halus=True)
    kapsul("cepol", (0, 0.21, 1.65), 0.095, 0.18, m_rambut)
    ekspor("maskot.glb")


def buat_maskot():
    try:
        from importlib.util import module_from_spec, spec_from_file_location

        jalur = os.path.join(os.path.dirname(__file__), "bangun-maskot.py")
        spec = spec_from_file_location("bangun_maskot", jalur)
        mod = module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.bangun_maskot_kenney()
    except (FileNotFoundError, RuntimeError) as err:
        print(f"Catatan: {err}; memakai fallback maskot blocky starter.")
        buat_maskot_blok()


# 6. RUMAH KAMPUNG INDONESIA (plint batu, teras kayu, genteng merah ber-bubungan, jendela berbingkai)
def buat_rumah():
    reset()
    m_dinding = mat("dinding", "#F4EAD8", kasar=0.75)
    m_plint = mat("plint", "#9E9589", kasar=0.82)
    m_atap = mat("bodi", "#C24E36", kasar=0.68)
    m_bubung = mat("bubung", "#9A3B27", kasar=0.65)
    m_kayu = mat("kayu", "#6D4C41", kasar=0.72)
    m_kaca = mat("kaca", "#64B5F6", kasar=0.16, logam=0.15)

    kotak("pondasi", (0, -0.12, 0.10), (2.6, 2.35, 0.20), m_plint, bevel=0.02)
    kotak("dinding", (0, 0.08, 0.96), (2.3, 1.85, 1.56), m_dinding, bevel=0.025)
    kotak("plint-bawah", (0, 0.08, 0.36), (2.34, 1.89, 0.34), m_plint, bevel=0.02)
    # Pintu & jendela berbingkai
    kotak("kusen-pintu", (0, -0.85, 0.68), (0.58, 0.08, 1.06), m_kayu, bevel=0.015)
    kotak("daun-pintu", (0, -0.86, 0.66), (0.46, 0.05, 0.98), mat("pintu", "#7B5444", 0.68), bevel=0.01)
    for jx in (-0.74, 0.74):
        kotak(f"kusen-j-{jx}", (jx, -0.85, 0.96), (0.48, 0.08, 0.50), m_kayu, bevel=0.015)
        kotak(f"kaca-j-{jx}", (jx, -0.865, 0.96), (0.36, 0.04, 0.38), m_kaca, bevel=0.005)
    # Tiang teras
    for tx in (-1.05, 1.05):
        kotak(f"tiang-teras-{tx}", (tx, -1.16, 0.88), (0.11, 0.11, 1.38), m_kayu, bevel=0.015)
    # Atap pelana overstek + bubungan
    for sisi in (-1, 1):
        a = kotak(f"atap-{sisi}", (0, 0.0 + sisi * 0.66, 2.02), (2.85, 1.62, 0.13), m_atap, bevel=0.02)
        a.rotation_euler = (math.radians(-30 * sisi), 0, 0)
    kotak("bubungan", (0, 0.0, 2.46), (2.88, 0.22, 0.16), m_bubung, bevel=0.04)
    ekspor("rumah.glb")


# 7. POHON STYLIZED (batang meruncing bercabang + multi-cluster tajuk 2 nuansa hijau)
def buat_pohon():
    reset()
    m_batang = mat("batang", "#6D4C41", kasar=0.84)
    m_daun1 = mat("daun-utama", "#558B2F", kasar=0.72)
    m_daun2 = mat("daun-cerah", "#7CB342", kasar=0.68)

    bpy.ops.mesh.primitive_cone_add(vertices=9, radius1=0.22, radius2=0.11, depth=1.45, location=(0, 0, 0.725))
    btg = bpy.context.active_object
    btg.name = "batang"
    btg.data.materials.append(m_batang)

    for nama, pos, rad, m in (
        ("tajuk-1", (0.0, 0.0, 1.85), 0.76, m_daun1),
        ("tajuk-2", (-0.42, -0.18, 1.58), 0.52, m_daun2),
        ("tajuk-3", (0.44, 0.14, 1.64), 0.54, m_daun1),
        ("tajuk-4", (0.05, 0.22, 2.28), 0.50, m_daun2),
    ):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rad, location=pos)
        o = bpy.context.active_object
        o.name = nama
        o.scale = (1.05, 0.96, 0.88)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.data.materials.append(m)
    ekspor("pohon.glb")


def main():
    print("Membuat 7 aset starter GLB ke assets/3d/ ...")
    buat_mobil()
    buat_truk()
    buat_motor()
    buat_kapal()
    buat_maskot()
    buat_rumah()
    buat_pohon()
    print("Selesai.")


main()
