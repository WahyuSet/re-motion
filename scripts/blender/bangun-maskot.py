# Builder aset maskot artikulasi 45-tulang bergaya anime Jepang (@okesini-id) -> assets/3d/maskot.glb.
# Pemakaian: blender -b --factory-startup --python-exit-code 1 -P scripts/blender/bangun-maskot.py -- [--asset-dir <path>] [--skin <png>] [--out <glb>]

import math
import os
import subprocess
import sys
import tempfile

import bmesh
import bpy
from mathutils import Quaternion, Vector

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_ASSET_DIR = os.environ.get("KENNEY_CHAR_DIR", r"G:\asset 3D\Animated Charackter")
DEFAULT_OUT = os.path.join(REPO_ROOT, "assets", "3d", "maskot.glb")
SKIN_SCRIPT = os.path.join(REPO_ROOT, "scripts", "blender", "buat-skin-maskot.mjs")
AKSI_DISEMARKAN = ("idle", "walk", "run", "jump", "crouch", "death")
TINGGI_TARGET = 1.74
WARNA_RAMBUT_HEX = "#2A2120"

# Kurva proporsi tinggi badan (rest Z lama -> rest Z baru: kaki ~46%, rasio kepala ~1:5.16)
_KNOT_Z = (
    (0.000, 0.000),
    (0.200, 0.180),  # pergelangan kaki
    (0.780, 1.000),  # lutut (betis lebih jenjang)
    (1.301, 1.920),  # pangkal paha (total kaki ~46% tinggi badan)
    (1.564, 2.170),  # pinggang / spine dasar
    (1.849, 2.500),  # dada
    (2.153, 2.840),  # dada atas
    (2.424, 3.140),  # pangkal leher / bahu
    (2.699, 3.380),  # engsel kepala
    (3.200, 3.880),
)
_SKALA_KEPALA = 0.77
_PUSAT_KEPALA_LAMA = Vector((0.0, -0.01, 3.16))
_PUSAT_KEPALA_BARU = Vector((0.0, -0.005, 3.745))


def _srgb_ke_linear(hexs):
    h = hexs.lstrip("#")
    vals = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple((c / 12.92) if c <= 0.04045 else (((c + 0.055) / 1.055) ** 2.4) for c in vals) + (1.0,)


def _clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def _smoothstep(edge0, edge1, x):
    t = _clamp((x - edge0) / max(1e-6, edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _remap_z(z):
    if z <= _KNOT_Z[0][0]:
        return z
    for (a0, b0), (a1, b1) in zip(_KNOT_Z, _KNOT_Z[1:]):
        if z <= a1:
            t = (z - a0) / (a1 - a0)
            return b0 + (b1 - b0) * t
    return _KNOT_Z[-1][1] + (z - _KNOT_Z[-1][0])


def _ubah_titik_tubuh(co):
    """Petakan koordinat rest-pose Kenney ke proporsi anime kasual ramping."""
    x, y, z = co.x, co.y, co.z

    # 1. Lengan & telapak tangan (|x| > 0.36 pada T-pose rest): panjang +14%, tangan lebih mungil
    if abs(x) > 0.36 and z >= 2.00:
        sign = 1.0 if x >= 0.0 else -1.0
        ax = abs(x)
        dz_bahu = _remap_z(2.3589) - 2.3589
        # Rampingkan ketebalan lengan & perkecil ukuran telapak tangan di luar pergelangan (x=1.329)
        if ax <= 1.329:
            nx = sign * (0.336 + (ax - 0.336) * 1.14)
            # Sumbu vertikal lengan turun tipis dari bahu (2.359) ke pergelangan (2.276)
            t_arm = _clamp((ax - 0.336) / (1.329 - 0.336), 0.0, 1.0)
            z_axis = 2.3589 + (2.2756 - 2.3589) * t_arm
            y_axis = -0.0167 + (-0.0396 - (-0.0167)) * t_arm
            tebal = 0.85 - 0.04 * t_arm
            ny = y_axis + (y - y_axis) * tebal
            nz = (z_axis + (z - z_axis) * tebal) + dz_bahu
        else:
            nx_wrist = sign * (0.336 + (1.329 - 0.336) * 1.14)
            y_wrist = -0.0396
            z_wrist = 2.2756 + dz_bahu
            nx = nx_wrist + sign * (ax - 1.329) * 0.78
            ny = y_wrist + (y - y_wrist) * 0.72
            nz = z_wrist + (z - 2.2756) * 0.74
        return Vector((nx, ny, nz))

    nz = _remap_z(z)

    # 2. Kaki & sepatu (z < 1.32): geser sedikit lebih rapat (-0.042 per sisi), betis ramping, sepatu proporsional
    if z < 1.32 and abs(x) > 0.025:
        sign = 1.0 if x >= 0.0 else -1.0
        # Sumbu tengah kaki asli: kaki (0.31) -> lutut (0.27) -> paha (0.20)
        if z <= 0.25:
            cx_asal = sign * 0.315
        elif z <= 0.78:
            t = (z - 0.25) / (0.78 - 0.25)
            cx_asal = sign * (0.315 + (0.270 - 0.315) * t)
        else:
            t = (z - 0.78) / (1.32 - 0.78)
            cx_asal = sign * (0.270 + (0.200 - 0.270) * t)
        geser_dalam = sign * 0.042 * (1.0 - _smoothstep(1.05, 1.32, z))
        cx_baru = cx_asal - geser_dalam

        w_sepatu = 1.0 - _smoothstep(0.18, 0.28, z)
        sx = 0.78 * w_sepatu + 0.84 * (1.0 - w_sepatu)
        sy = 0.82 * w_sepatu + 0.85 * (1.0 - w_sepatu)
        cy = -0.02 if z <= 0.26 else -0.01
        nx = cx_baru + (x - cx_asal) * sx
        ny = cy + (y - cy) * sy
        return Vector((nx, ny, nz))

    # 3. Torso, pinggul, & leher: pinggul/pinggang lebih ramping agar tidak berbentuk buah pir, bahu seimbang
    t_pinggang = 1.0 - abs(_clamp((z - 1.55) / 0.50, -1.0, 1.0))
    t_bahu = _smoothstep(1.85, 2.38, z) * (1.0 - _smoothstep(2.45, 2.66, z))
    t_leher = _smoothstep(2.42, 2.58, z)
    sx = 0.84 + 0.14 * t_bahu - 0.03 * t_pinggang
    sy = 0.86 + 0.04 * t_bahu
    if t_leher > 0.0:
        sx = sx * (1.0 - t_leher) + 0.84 * t_leher
        sy = sy * (1.0 - t_leher) + 0.84 * t_leher
    return Vector((x * sx, -0.01 + (y + 0.01) * sy, nz))


def _ubah_titik_tulang(co, nama_tulang=""):
    """Petakan posisi tulang di edit-mode agar selaras presisi dengan mesh proporsi baru."""
    x, y, z = co.x, co.y, co.z
    # Lengan & jari (kecuali LeftShoulder/RightShoulder yang menempel di dada)
    if ("Arm" in nama_tulang or "Hand" in nama_tulang) and "Shoulder" not in nama_tulang:
        sign = 1.0 if x >= 0.0 else -1.0
        ax = abs(x)
        dz_bahu = _remap_z(2.3589) - 2.3589
        if ax <= 1.329:
            nx = sign * (0.336 + (ax - 0.336) * 1.14)
            ny = y
            nz = z + dz_bahu
        else:
            nx_wrist = sign * (0.336 + (1.329 - 0.336) * 1.14)
            nx = nx_wrist + sign * (ax - 1.329) * 0.78
            ny = -0.0396 + (y - (-0.0396)) * 0.72
            nz = 2.2756 + dz_bahu + (z - 2.2756) * 0.74
        return Vector((nx, ny, nz))

    nz = _remap_z(z)
    if any(k in nama_tulang for k in ("Leg", "Foot", "Toes", "Heel", "Toe", "Knee")):
        sign = 1.0 if x >= 0.0 else -1.0
        return Vector((x - sign * 0.042, y, nz))
    if "Shoulder" in nama_tulang and abs(x) > 0.25:
        sign = 1.0 if x >= 0.0 else -1.0
        return Vector((sign * 0.336, y, _remap_z(2.3589)))
    return Vector((x, y, nz))


def _ubah_proporsi_tubuh(arm, mesh):
    """Sesuaikan proporsi edit-bone dan mesh badan ke rasio anime dewasa-muda (~1:5.16)."""
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    orig_rolls = {eb.name: eb.roll for eb in arm.data.edit_bones}
    for eb in arm.data.edit_bones:
        eb.head = _ubah_titik_tulang(eb.head, eb.name)
        eb.tail = _ubah_titik_tulang(eb.tail, eb.name)
        eb.roll = orig_rolls[eb.name]
    bpy.ops.object.mode_set(mode="OBJECT")

    me = mesh.data
    head_idx = mesh.vertex_groups["Head"].index
    for v in me.vertices:
        d = v.groups
        if d:
            utama = max(d, key=lambda g: g.weight).group
            if utama == head_idx and v.co.z >= 2.58:
                continue
        v.co = _ubah_titik_tubuh(v.co)
    me.update()


def _iter_channelbag_fcurves(act):
    if hasattr(act, "layers") and act.layers:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        yield fc
    elif hasattr(act, "fcurves"):
        for fc in act.fcurves:
            yield fc


def _luruskan_pose_idle(idle_act):
    """Luruskan lekuk lutut & bungkuk bawaan klip Idle Kenney menjadi berdiri santai tegap (napas tetap aktif)."""
    if idle_act is None:
        return
    # Faktor tarikan menuju pose netral tegap (0 = asli jongkok, 1 = rest lurus kaku)
    tarik_rot = {
        "LeftUpLeg": 0.80,
        "LeftLeg": 0.82,
        "LeftFoot": 0.82,
        "RightUpLeg": 0.80,
        "RightLeg": 0.82,
        "RightFoot": 0.82,
        "Spine": 0.78,
        "Chest": 0.78,
        "UpperChest": 0.78,
        "Neck": 0.65,
        "Head": 0.70,
        "LeftForeArm": 0.55,
        "RightForeArm": 0.55,
    }
    quat_fcs = {}
    hips_loc_y = None
    hips_loc_z = None

    for fc in _iter_channelbag_fcurves(idle_act):
        if '"' not in fc.data_path:
            continue
        bname = fc.data_path.split('"')[1]
        if fc.data_path.endswith(".rotation_quaternion") and bname in tarik_rot:
            quat_fcs.setdefault(bname, {})[fc.array_index] = fc
        elif bname == "HipsCtrl" and fc.data_path.endswith(".location"):
            if fc.array_index == 1:
                hips_loc_y = fc
            elif fc.array_index == 2:
                hips_loc_z = fc

    ident = Quaternion((1.0, 0.0, 0.0, 0.0))
    for bname, axes in quat_fcs.items():
        if len(axes) < 4:
            continue
        w_blend = tarik_rot[bname]
        n_keys = min(len(axes[i].keyframe_points) for i in range(4))
        for k in range(n_keys):
            q = Quaternion((axes[0].keyframe_points[k].co.y, axes[1].keyframe_points[k].co.y, axes[2].keyframe_points[k].co.y, axes[3].keyframe_points[k].co.y))
            q.normalize()
            if q.dot(ident) < 0.0:
                q = -q
            q_baru = q.slerp(ident, w_blend)
            for idx in range(4):
                kp = axes[idx].keyframe_points[k]
                kp.co.y = q_baru[idx]
                kp.handle_left.y = q_baru[idx]
                kp.handle_right.y = q_baru[idx]

    # Kurangi turunnya pinggul (HipsCtrl loc[1]) dari 0.114 ke ~0.018 supaya kaki lurus tidak tembus lantai
    for fc, kurangi in ((hips_loc_y, 0.092), (hips_loc_z, 0.055)):
        if fc is None:
            continue
        for kp in fc.keyframe_points:
            kp.co.y -= kurangi
            kp.handle_left.y -= kurangi
            kp.handle_right.y -= kurangi

    for fc in _iter_channelbag_fcurves(idle_act):
        fc.update()


def _skala_kepala_anime(verts):
    """Pindahkan & perkecil kepala+rambut ke rasio proporsional 1:5.16 di engsel kepala baru."""
    for v in verts:
        v.co = _PUSAT_KEPALA_BARU + (v.co - _PUSAT_KEPALA_LAMA) * _SKALA_KEPALA


def _catmull_sampel(pts, langkah=7):
    """Interpolasi halus kurva 3D melalui daftar titik kontrol."""
    vecs = [Vector(p) for p in pts]
    if len(vecs) <= 2:
        return [vecs[0].lerp(vecs[-1], i / max(1, langkah)) for i in range(langkah + 1)]
    hasil = []
    n = len(vecs)
    for k in range(langkah + 1):
        u = (k / langkah) * (n - 1)
        i = min(n - 2, int(math.floor(u)))
        t = u - i
        p0 = vecs[max(0, i - 1)]
        p1 = vecs[i]
        p2 = vecs[i + 1]
        p3 = vecs[min(n - 1, i + 2)]
        t2, t3 = t * t, t * t * t
        pos = 0.5 * (
            (2.0 * p1)
            + (-p0 + p2) * t
            + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
            + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
        )
        hasil.append(pos)
    return hasil


def _tambah_helai_rambut(bm, uv_layer, titik_kontrol, lebar_pangkal, tebal_pangkal, langkah=7, mat_idx=1, pusat_kepala=Vector((0.0, -0.01, 3.16))):
    """Buat 1 helai rambut 3D berlapis berpenampang lensa meruncing dengan ujung lancip halus."""
    kurva = _catmull_sampel(titik_kontrol, langkah=langkah)
    sisi = 6
    cincin = []
    # Ujung pangkal tertutup rapi di dalam kepala, ujung tip meruncing anime
    for i, pos in enumerate(kurva):
        t = i / max(1, len(kurva) - 1)
        if i == 0:
            tan = (kurva[1] - kurva[0]).normalized()
        elif i == len(kurva) - 1:
            tan = (kurva[-1] - kurva[-2]).normalized()
        else:
            tan = (kurva[i + 1] - kurva[i - 1]).normalized()
        keluar = (pos - pusat_kepala)
        keluar = keluar - tan * keluar.dot(tan)
        if keluar.length < 1e-4:
            keluar = Vector((0.0, -1.0, 0.0))
        keluar.normalize()
        samping = tan.cross(keluar).normalized()

        # Profil lebar/tebal helai: penuh di 20-55%, meruncing tajam di ujung (t -> 1)
        skala_l = math.sin(min(1.0, t * 1.15) * math.pi * 0.5) * ((1.0 - t) ** 0.72) if t < 0.999 else 0.0
        skala_l = max(0.0, skala_l * 1.38)
        skala_t = skala_l * 0.92
        if i == 0:
            v_pangkal = bm.verts.new(pos)
            cincin.append([v_pangkal])
            continue
        if i == len(kurva) - 1:
            v_ujung = bm.verts.new(pos)
            cincin.append([v_ujung])
            continue

        w = lebar_pangkal * max(0.14, skala_l)
        th = tebal_pangkal * max(0.14, skala_t)
        ring = []
        for s in range(sisi):
            ang = 2.0 * math.pi * s / sisi
            # Penampang lensa agak pipih di sisi luar/dalam agar tampak seperti helai anime
            cx = math.cos(ang) * w
            cy = math.sin(ang) * th * (1.12 if math.sin(ang) > 0 else 0.72)
            ring.append(bm.verts.new(pos + samping * cx + keluar * cy))
        cincin.append(ring)

    faces = []
    # Sambungkan pangkal -> cincin 1
    v0 = cincin[0][0]
    r1 = cincin[1]
    for s in range(sisi):
        f = bm.faces.new((v0, r1[(s + 1) % sisi], r1[s]))
        faces.append(f)
    # Sambungkan antar cincin tengah
    for idx in range(1, len(cincin) - 2):
        ra, rb = cincin[idx], cincin[idx + 1]
        for s in range(sisi):
            sn = (s + 1) % sisi
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            faces.append(f)
    # Sambungkan cincin terakhir -> ujung lancip
    rl = cincin[-2]
    vt = cincin[-1][0]
    for s in range(sisi):
        f = bm.faces.new((rl[s], rl[(s + 1) % sisi], vt))
        faces.append(f)

    for f in faces:
        f.material_index = mat_idx
        f.smooth = True
        for loop in f.loops:
            loop[uv_layer].uv = (0.05, 0.95)
    return [v for ring in cincin for v in ring]


def _uv_kepala_anime(co, cy=-0.01):
    """Proyeksi UV silindris-depan: pusat wajah (-Y) jatuh tepat di SVG x=320, y=50..430."""
    ang = math.atan2(co.x, -(co.y - cy))
    u = _clamp(320.0 / 1024.0 + (ang / math.pi) * 0.28, 0.015, 0.615)
    tz = _clamp((co.z - 2.62) / (3.68 - 2.62), 0.0, 1.0)
    svg_y = 430.0 - tz * 380.0
    v = _clamp(1.0 - svg_y / 1024.0, 0.53, 0.985)
    return (u, v)


def _buat_kepala_anime_mesh(bm, uv_layer):
    """Bangun kepala anime 3D halus (dagu oval-V lembut, hidung mungil 3D, telinga 3D, sumbat leher)."""
    cx, cy, cz = 0.0, -0.01, 3.16
    rx, ry, rz = 0.405, 0.435, 0.485
    u_segs, v_rings = 32, 18
    verts_baru = []

    # 1. Kubah kepala anime sculpted (theta: 0=ubun-ubun -> pi=dagu, phi: 0=depan -Y)
    v_atas = bm.verts.new((cx, cy, cz + rz))
    v_bawah = bm.verts.new((cx, cy - 0.06, 2.635))
    verts_baru.extend([v_atas, v_bawah])

    cincin = []
    for ir in range(1, v_rings):
        theta = math.pi * ir / v_rings
        st = math.sin(theta)
        ct = math.cos(theta)
        ring = []
        for iseg in range(u_segs):
            phi = 2.0 * math.pi * iseg / u_segs
            nx = math.sin(phi) * st
            ny = -math.cos(phi) * st
            nz = ct

            x = nx * rx
            y = ny * ry
            z = nz * rz

            # Bagian belakang tengkorak sedikit penuh natural
            if ny > 0.0 and nz > -0.25:
                y *= 1.05

            # Bidang pipi-mata depan sedikit diratakan agar mata anime tidak melengkung cembung
            if ny < -0.25 and -0.25 <= nz <= 0.30:
                depan = (-ny - 0.25) / 0.75
                profil_z = 1.0 - abs(nz - 0.02) / 0.32
                y += 0.028 * (depan ** 1.5) * max(0.0, profil_z)

            # Rahang & dagu oval-V halus khas anime Jepang (tirus lembut ke bawah depan)
            if nz < 0.05:
                jaw = _clamp((0.05 - nz) / 1.05, 0.0, 1.0)
                tirus = 1.0 - 0.34 * (jaw ** 1.45)
                x *= tirus
                if ny < 0.0:
                    depan = -ny
                    y -= 0.050 * (jaw ** 1.25) * depan
                    z -= 0.052 * (jaw ** 1.55) * depan
                else:
                    # Bawah belakang tengkorak masuk rapi ke pangkal leher
                    y *= 1.0 - 0.26 * (jaw ** 1.3)
                    z += 0.065 * (jaw ** 1.4) * ny

            px, py, pz = cx + x, cy + y, cz + z

            # Hidung anime 3D mungil & tegas di depan (-Y, z ~ 3.015)
            if ny < -0.68:
                dx_n = px / 0.044
                dz_n = (pz - 3.015) / (0.068 if pz >= 3.015 else 0.036)
                g_hidung = math.exp(-(dx_n * dx_n + dz_n * dz_n))
                py -= 0.046 * g_hidung

            v = bm.verts.new((px, py, pz))
            ring.append(v)
            verts_baru.append(v)
        cincin.append(ring)

    faces_kepala = []
    # Top cap
    r0 = cincin[0]
    for i in range(u_segs):
        faces_kepala.append(bm.faces.new((v_atas, r0[i], r0[(i + 1) % u_segs])))
    # Middle quads
    for ir in range(len(cincin) - 1):
        ra, rb = cincin[ir], cincin[ir + 1]
        for i in range(u_segs):
            inext = (i + 1) % u_segs
            faces_kepala.append(bm.faces.new((ra[i], rb[i], rb[inext], ra[inext])))
    # Bottom cap
    rl = cincin[-1]
    for i in range(u_segs):
        faces_kepala.append(bm.faces.new((rl[i], v_bawah, rl[(i + 1) % u_segs])))

    for f in faces_kepala:
        f.material_index = 0
        f.smooth = True
        uvs = [_uv_kepala_anime(loop.vert.co, cy=cy) for loop in f.loops]
        us = [u for u, _ in uvs]
        # Hindari peregangan UV di jahitan belakang (+Y) dengan menyatukan sisi seam
        if max(us) - min(us) > 0.35:
            kanan_dominan = sum(1 for u in us if u > 0.3125) >= len(us) / 2
            uvs = [((0.60 if kanan_dominan else 0.025) if abs(u - (0.60 if kanan_dominan else 0.025)) > 0.25 else u, v) for u, v in uvs]
        for loop, uv in zip(f.loops, uvs):
            loop[uv_layer].uv = uv

    # 2. Sepasang telinga 3D rapi di sisi kiri/kanan kepala
    for sisi in (-1.0, 1.0):
        res_e = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
        ev = res_e["verts"]
        for v in ev:
            lx, ly, lz = v.co.x, v.co.y, v.co.z
            # Cekungan halus di sisi depan telinga
            if ly < 0.0 and lx * sisi > -0.2:
                ly *= 0.65
            # Bentuk daun telinga proporsional anime
            vx = lx * 0.040
            vy = ly * 0.064
            vz = lz * 0.098
            # Sedikit miring ke belakang dan membuka tipis keluar
            ang_z = math.radians(-14.0 * sisi)
            rx_e = vx * math.cos(ang_z) - vy * math.sin(ang_z)
            ry_e = vx * math.sin(ang_z) + vy * math.cos(ang_z)
            v.co = Vector((sisi * 0.376 + rx_e, 0.020 + ry_e, 3.015 + vz))
        uv_telinga = (177.0 / 1024.0 if sisi < 0 else 463.0 / 1024.0, 1.0 - 288.0 / 1024.0)
        for f in set(f for v in ev for f in v.link_faces):
            f.material_index = 0
            f.smooth = True
            for loop in f.loops:
                loop[uv_layer].uv = uv_telinga
        verts_baru.extend(ev)

    # 3. Silinder penghubung leher mulus dari bahu masuk ke pangkal rahang
    res_n = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=16,
        radius1=0.145,
        radius2=0.132,
        depth=0.28,
    )
    nv = res_n["verts"]
    for v in nv:
        v.co += Vector((0.0, 0.012, 2.60))
    for f in set(f for v in nv for f in v.link_faces):
        f.material_index = 0
        f.smooth = True
        for loop in f.loops:
            loop[uv_layer].uv = (320.0 / 1024.0, 1.0 - 462.0 / 1024.0)
    verts_baru.extend(nv)

    return verts_baru


def _buat_rambut_anime_3d(bm, uv_layer):
    """Bangun rambut anime 3D bervolume (base skullcap + 24 helai poni, mahkota, samping, belakang)."""
    cx, cy, cz = 0.0, -0.01, 3.16
    pusat = Vector((cx, cy, cz))
    verts_baru = []

    # 1. Base hair cap rapat menutup ubun-ubun, belakang, dan pelipis atas (nol celah botak)
    u_segs, v_rings = 28, 12
    v_top = bm.verts.new((cx, cy + 0.01, 3.705))
    verts_baru.append(v_top)
    cincin = []
    for ir in range(1, v_rings + 1):
        frac = ir / v_rings
        ring = []
        for iseg in range(u_segs):
            phi = 2.0 * math.pi * iseg / u_segs
            # Garis batas rambut lebih tinggi di dahi depan (-Y) dan turun rapi ke tengkuk (+Y)
            depan = max(0.0, math.cos(phi))
            belakang = max(0.0, -math.cos(phi))
            samping = abs(math.sin(phi))
            theta_maks = math.radians(52.0 * depan + 116.0 * belakang + 88.0 * samping * (1.0 - 0.45 * depan))
            theta = theta_maks * frac
            st = math.sin(theta)
            ct = math.cos(theta)
            nx = math.sin(phi) * st
            ny = -math.cos(phi) * st
            nz = ct

            # Volume rambut sedikit lebih penuh di atas & belakang agar rapat dengan helai luar
            tebal_cap = 0.052 + 0.028 * max(0.0, nz) + 0.022 * belakang
            px = cx + nx * (0.408 + tebal_cap)
            py = cy + ny * (0.438 + tebal_cap * (1.15 if ny > 0 else 0.96))
            pz = cz + nz * (0.488 + tebal_cap)
            if frac > 0.85 and ny > 0.15:
                # Merapat halus di tengkuk bawah
                k = (frac - 0.85) / 0.15
                px *= 1.0 - 0.12 * k
                py -= 0.045 * k
            v = bm.verts.new((px, py, pz))
            ring.append(v)
            verts_baru.append(v)
        cincin.append(ring)

    faces_cap = []
    for i in range(u_segs):
        faces_cap.append(bm.faces.new((v_top, cincin[0][i], cincin[0][(i + 1) % u_segs])))
    for ir in range(len(cincin) - 1):
        ra, rb = cincin[ir], cincin[ir + 1]
        for i in range(u_segs):
            inext = (i + 1) % u_segs
            faces_cap.append(bm.faces.new((ra[i], rb[i], rb[inext], ra[inext])))
    # Tutup tepi bawah hair cap ke dalam kepala agar tidak berlubang
    v_dalam = bm.verts.new((cx, cy + 0.02, 3.05))
    verts_baru.append(v_dalam)
    rl = cincin[-1]
    for i in range(u_segs):
        faces_cap.append(bm.faces.new((rl[i], v_dalam, rl[(i + 1) % u_segs])))

    for f in faces_cap:
        f.material_index = 1
        f.smooth = True
        for loop in f.loops:
            loop[uv_layer].uv = (0.05, 0.95)

    # 2. Helai rambut 3D berlapis rapat memeluk kubah rambut (nol celah tembus langit)
    helai_specs = [
        # --- Poni depan menyamping kiri (+X, 4 helai di atas alis, tidak menutup mata) ---
        ([(-0.06, -0.26, 3.63), ( 0.02, -0.43, 3.53), ( 0.11, -0.45, 3.39), ( 0.16, -0.42, 3.28)], 0.088, 0.046),
        ([(-0.01, -0.23, 3.66), ( 0.11, -0.41, 3.55), ( 0.22, -0.42, 3.40), ( 0.28, -0.37, 3.27)], 0.094, 0.048),
        ([( 0.07, -0.20, 3.66), ( 0.20, -0.36, 3.54), ( 0.33, -0.33, 3.38), ( 0.38, -0.25, 3.23)], 0.095, 0.048),
        ([(-0.09, -0.28, 3.61), (-0.03, -0.43, 3.51), ( 0.03, -0.46, 3.38), ( 0.05, -0.44, 3.30)], 0.064, 0.038),
        # --- Poni depan menyamping kanan (-X, 3 helai membingkai dahi kanan) ---
        ([(-0.09, -0.26, 3.63), (-0.17, -0.41, 3.53), (-0.26, -0.40, 3.39), (-0.30, -0.35, 3.27)], 0.088, 0.046),
        ([(-0.14, -0.22, 3.64), (-0.25, -0.34, 3.52), (-0.35, -0.30, 3.36), (-0.39, -0.22, 3.22)], 0.092, 0.046),
        ([(-0.07, -0.29, 3.62), (-0.13, -0.44, 3.51), (-0.18, -0.44, 3.38), (-0.19, -0.42, 3.30)], 0.066, 0.038),
        # --- Volume mahkota atas rapat menyapu samping-belakang (5 helai lebar menyatu) ---
        ([(-0.08, -0.22, 3.65), (-0.03, -0.18, 3.72), ( 0.06, -0.04, 3.72), ( 0.16,  0.12, 3.66)], 0.135, 0.056),
        ([(-0.04, -0.18, 3.66), ( 0.09, -0.18, 3.72), ( 0.23, -0.09, 3.67), ( 0.35,  0.04, 3.54)], 0.128, 0.054),
        ([(-0.10, -0.18, 3.65), (-0.21, -0.16, 3.69), (-0.32, -0.06, 3.61), (-0.40,  0.06, 3.46)], 0.122, 0.052),
        ([( 0.02, -0.06, 3.69), ( 0.14,  0.06, 3.71), ( 0.29,  0.17, 3.60), ( 0.39,  0.23, 3.40)], 0.125, 0.054),
        ([(-0.06, -0.06, 3.69), (-0.18,  0.06, 3.70), (-0.31,  0.17, 3.59), (-0.40,  0.23, 3.38)], 0.122, 0.054),
        # Helai puncak kecil halus khas anime (ramping, menempel di mahkota tanpa celah)
        ([(-0.06, -0.14, 3.69), (-0.02, -0.16, 3.75), ( 0.04, -0.13, 3.77), ( 0.10, -0.07, 3.75)], 0.048, 0.026),
        # --- Jambang & helai samping membingkai telinga kiri/kanan (4 helai rapat) ---
        ([( 0.32, -0.16, 3.44), ( 0.39, -0.14, 3.28), ( 0.40, -0.10, 3.10), ( 0.38, -0.07, 2.96)], 0.064, 0.034),
        ([(-0.32, -0.16, 3.44), (-0.39, -0.14, 3.28), (-0.40, -0.10, 3.10), (-0.38, -0.07, 2.96)], 0.064, 0.034),
        ([( 0.36,  0.02, 3.46), ( 0.43,  0.08, 3.29), ( 0.42,  0.14, 3.10), ( 0.37,  0.18, 2.93)], 0.082, 0.042),
        ([(-0.36,  0.02, 3.46), (-0.43,  0.08, 3.29), (-0.42,  0.14, 3.10), (-0.37,  0.18, 2.93)], 0.082, 0.042),
        # --- Helai berlapis bagian belakang & tengkuk (6 helai) ---
        ([( 0.00,  0.14, 3.68), ( 0.00,  0.39, 3.54), ( 0.00,  0.47, 3.24), ( 0.00,  0.40, 2.86)], 0.130, 0.054),
        ([( 0.14,  0.14, 3.66), ( 0.22,  0.37, 3.49), ( 0.23,  0.44, 3.20), ( 0.18,  0.36, 2.84)], 0.118, 0.052),
        ([(-0.14,  0.14, 3.66), (-0.22,  0.37, 3.49), (-0.23,  0.44, 3.20), (-0.18,  0.36, 2.84)], 0.118, 0.052),
        ([( 0.26,  0.12, 3.60), ( 0.36,  0.29, 3.41), ( 0.37,  0.33, 3.14), ( 0.30,  0.27, 2.84)], 0.106, 0.048),
        ([(-0.26,  0.12, 3.60), (-0.36,  0.29, 3.41), (-0.37,  0.33, 3.14), (-0.30,  0.27, 2.84)], 0.106, 0.048),
        ([( 0.00,  0.36, 3.05), ( 0.00,  0.41, 2.90), ( 0.00,  0.34, 2.75)], 0.105, 0.038),
    ]

    for pts, w, th in helai_specs:
        verts_baru.extend(_tambah_helai_rambut(bm, uv_layer, pts, w, th, langkah=7, mat_idx=1, pusat_kepala=pusat))

    return verts_baru


def _ganti_kepala_dan_rambut_anime(mesh, arm):
    """Ganti kubah kepala Kenney dengan kepala anime 3D + rambut 3D berlapis (1 mesh tunggal, bobot Head=1.0)."""
    me = mesh.data
    head_idx = mesh.vertex_groups["Head"].index
    chest_idx = mesh.vertex_groups["Chest"].index if "Chest" in mesh.vertex_groups else head_idx

    # Tambahkan material slot kedua 'rambut' (matte-satin gelap, otomatis terkonversi Soft-Anime saat render)
    mat_rambut = bpy.data.materials.new("rambut")
    if mat_rambut.node_tree is None:
        mat_rambut.use_nodes = True
    bsdf_r = mat_rambut.node_tree.nodes.get("Principled BSDF")
    bsdf_r.inputs["Base Color"].default_value = _srgb_ke_linear(WARNA_RAMBUT_HEX)
    bsdf_r.inputs["Roughness"].default_value = 0.72
    if "Specular IOR Level" in bsdf_r.inputs:
        bsdf_r.inputs["Specular IOR Level"].default_value = 0.25
    me.materials.append(mat_rambut)

    bm = bmesh.new()
    bm.from_mesh(me)
    deform_layer = bm.verts.layers.deform.verify()
    uv_layer = bm.loops.layers.uv.verify()

    # Hapus seluruh vertex kepala Kenney lama (termasuk dagu bawah 2.609..2.66 agar nol serpihan di leher)
    lama = []
    for v in bm.verts:
        d = v[deform_layer]
        if not d:
            continue
        utama = max(d.items(), key=lambda kv: kv[1])[0]
        if utama == head_idx and v.co.z >= 2.58:
            lama.append(v)
    bmesh.ops.delete(bm, geom=lama, context="VERTS")

    verts_kepala = _buat_kepala_anime_mesh(bm, uv_layer)
    verts_rambut = _buat_rambut_anime_3d(bm, uv_layer)
    _skala_kepala_anime(verts_kepala + verts_rambut)

    # Tetapkan bobot tulang Head=1.0 (khusus dasar sumbat leher di bawah 3.31 ikut blend Chest/Neck)
    for v in verts_kepala:
        d = v[deform_layer]
        d.clear()
        if v.co.z < 3.30:
            d[chest_idx] = 0.65
            d[head_idx] = 0.35
        else:
            d[head_idx] = 1.0
    for v in verts_rambut:
        d = v[deform_layer]
        d.clear()
        d[head_idx] = 1.0

    # Normalkan arah face kepala & rambut baru saja agar badan eksisting tidak terganggu
    faces_baru = list({f for v in (verts_kepala + verts_rambut) for f in v.link_faces})
    bmesh.ops.recalc_face_normals(bm, faces=faces_baru)

    bm.to_mesh(me)
    bm.free()
    me.update()


def _baca_arg(bendera, bawaan=None):
    if bendera in sys.argv:
        i = sys.argv.index(bendera)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return bawaan


def _buat_skin_sementara():
    fd, jalur = tempfile.mkstemp(prefix="okesini-skin-", suffix=".png")
    os.close(fd)
    r = subprocess.run(["node", SKIN_SCRIPT, "--out", jalur], check=False, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Gagal membuat skin maskot: {r.stderr.strip() or r.stdout.strip()}")
    return jalur


def _ukur_idle(arm, mesh, frame=10):
    bpy.context.scene.frame_set(frame)
    deps = bpy.context.evaluated_depsgraph_get()
    me = mesh.evaluated_get(deps)
    pts = [me.matrix_world @ v.co for v in me.data.vertices]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return (
        (min(xs) + max(xs)) * 0.5,
        (min(ys) + max(ys)) * 0.5,
        min(zs),
        max(zs) - min(zs),
    )


def bangun_maskot_kenney(asset_dir=DEFAULT_ASSET_DIR, skin_png=None, out_glb=DEFAULT_OUT):
    model_glb = os.path.join(asset_dir, "Models", "GLB format", "character-medium.glb")
    anim_dir = os.path.join(asset_dir, "Animations", "GLB format")
    if not os.path.isfile(model_glb):
        raise FileNotFoundError(f"Model sumber Kenney tidak ditemukan: {model_glb}")

    hapus_skin = False
    if not skin_png:
        skin_png = _buat_skin_sementara()
        hapus_skin = True

    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=model_glb)

        for o in list(bpy.data.objects):
            if o.type == "MESH" and o.parent is None:
                bpy.data.objects.remove(o, do_unlink=True)

        arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        mesh = next(o for o in bpy.data.objects if o.type == "MESH" and o.parent == arm)

        # Muat 6 animasi standar dan buang 0.Targeting Pose* / dummy Cube bawaan glTF.
        aksi_peta = {}
        for nama in AKSI_DISEMARKAN:
            file_anim = os.path.join(anim_dir, f"{nama}.glb")
            if not os.path.isfile(file_anim):
                raise FileNotFoundError(f"File animasi Kenney tidak ditemukan: {file_anim}")
            obj_sblm = set(bpy.data.objects)
            act_sblm = set(bpy.data.actions)
            bpy.ops.import_scene.gltf(filepath=file_anim)
            for o in [o for o in bpy.data.objects if o not in obj_sblm]:
                bpy.data.objects.remove(o, do_unlink=True)
            for a in [a for a in bpy.data.actions if a not in act_sblm]:
                if "Targeting" in a.name:
                    bpy.data.actions.remove(a)
                else:
                    a.name = nama.capitalize()
                    a.use_fake_user = True
                    aksi_peta[nama] = a

        # Rombak proporsi tubuh & pose berdiri Idle + pasang kepala/rambut anime 1:5.16 SEBELUM normalisasi skala 1.74m.
        _ubah_proporsi_tubuh(arm, mesh)
        _ganti_kepala_dan_rambut_anime(mesh, arm)
        _luruskan_pose_idle(aksi_peta["idle"])

        # Normalkan skala berdiri Idle menjadi tepat 1.74m dan alas di z = 0.0.
        arm.animation_data_create()
        idle = aksi_peta["idle"]
        arm.animation_data.action = idle
        if getattr(idle, "slots", None):
            arm.animation_data.action_slot = idle.slots[0]
        _, _, _, dz0 = _ukur_idle(arm, mesh, frame=10)
        skala = TINGGI_TARGET / max(1e-4, dz0)
        arm.scale = (skala, skala, skala)
        cx, cy, min_z, dz = _ukur_idle(arm, mesh, frame=10)
        arm.location = (-cx, -cy, -min_z)

        # Pasang tekstur custom + shader matte-satin studio dan pack ke GLB.
        img = bpy.data.images.load(os.path.abspath(skin_png), check_existing=False)
        img.pack()
        mat = mesh.data.materials[0]
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.78
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.24

        # Susun NLA tracks bersih dengan Idle aktif agar import statis/dinamis siap pakai.
        bpy.ops.outliner.orphans_purge(do_recursive=True)
        arm.animation_data.action = None
        for pb in arm.pose.bones:
            pb.matrix_basis.identity()
        for nama in AKSI_DISEMARKAN:
            act = aksi_peta[nama]
            tr = arm.animation_data.nla_tracks.new()
            tr.name = act.name
            st = tr.strips.new(act.name, 0, act)
            if getattr(act, "slots", None):
                st.action_slot = act.slots[0]
            tr.mute = nama != "idle"

        os.makedirs(os.path.dirname(os.path.abspath(out_glb)), exist_ok=True)
        bpy.ops.export_scene.gltf(
            filepath=os.path.abspath(out_glb),
            export_format="GLB",
            export_animations=True,
            export_animation_mode="NLA_TRACKS",
            export_nla_strips=True,
        )
        print(
            f"OK maskot -> {out_glb} (dz={dz:.3f}m, skala={skala:.4f}, polys={len(mesh.data.polygons)}, size={os.path.getsize(out_glb)/1024:.1f}KB)"
        )
        return out_glb
    finally:
        if hapus_skin and os.path.isfile(skin_png):
            os.remove(skin_png)


if __name__ == "__main__":
    bangun_maskot_kenney(
        asset_dir=_baca_arg("--asset-dir", DEFAULT_ASSET_DIR),
        skin_png=_baca_arg("--skin", None),
        out_glb=_baca_arg("--out", DEFAULT_OUT),
    )
