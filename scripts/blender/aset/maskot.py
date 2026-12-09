# Maskot 3D reusable (@okesini-id): adaptor rig 45-tulang + NLA layering dan fallback blocky.
# Tinggi total ~1.74 unit pada skala 1.0, menghadap -Y (sisi anatomis: kiri = +X, kanan = -X).

import math
import os

import bmesh
import bpy
from mathutils import Euler, Vector

from aset.impor import ROOT_ASET, impor_maskot, siapkan_idle_armature
from aset.lookdev import bahan_stylized
from inti import bahan, ke_induk, kosong, kotak, pakai_stylized, silinder, ubah, warna

_PETA_LENGAN_ARM = {
    "kiri": ("LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand"),
    "kanan": ("RightShoulder", "RightArm", "RightForeArm", "RightHand"),
}

EKSPRESI_MASKOT = {
    "senyum": 0,
    "kedip": 1,
    "kaget": 2,
    "teriak": 3,
    "kesal": 4,
    "mengernyit": 5,
    "menggigil": 6,
    "meringis": 7,
}

_ATLAS_WAJAH_PATH = os.path.join(ROOT_ASET, "maskot-wajah-atlas.png")
_UV_WAJAH = (224.0 / 1024.0, 416.0 / 1024.0, 1.0 - 376.0 / 1024.0, 1.0 - 184.0 / 1024.0)


def _bahan_maskot(hexs, kasar=0.65):
    if pakai_stylized():
        return bahan_stylized(hexs, kasar=kasar, ao=0.35)
    return bahan(hexs)


def _bagian(nama, posisi, ukuran, hexs, induk, bevel=True):
    o = kotak(nama, posisi, ukuran, hexs, bevel=bevel, bahan_obj=_bahan_maskot(hexs))
    ke_induk(o, induk)
    return o


def _paket_sendi(induk, badan, kepala, lengan, kaki, tangan, armature=None, aksi=None):
    data = {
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
    if armature is not None:
        data["armature"] = armature
        data["aksi"] = aksi or {}
    return data


def _buat_soket_tulang(nama, arm, tulang):
    p = kosong((0, 0, 0))
    p.name = nama
    p.parent = arm
    p.parent_type = "BONE"
    p.parent_bone = tulang
    p.matrix_parent_inverse.identity()
    return p


def _solusi_pose_armature(arm, permintaan):
    """Hitung quaternion lokal tiap tulang di ruang armature (0 side-effect depsgraph)."""
    posed = {}
    hasil = {}
    bones = arm.data.bones
    for nama, mode, val in permintaan:
        b = bones.get(nama)
        if b is None:
            continue
        r_rest = b.matrix_local.to_3x3()
        anc = b.parent
        while anc is not None and anc.name not in posed:
            anc = anc.parent
        if anc is not None:
            anc_rest = anc.matrix_local.to_3x3()
            r_zero = posed[anc.name] @ (anc_rest.inverted() @ r_rest)
        else:
            r_zero = r_rest
        if mode == "arah":
            tdir = Vector(val).normalized()
            cur_y = (r_zero @ Vector((0, 1, 0))).normalized()
            r_pose = cur_y.rotation_difference(tdir).to_matrix() @ r_zero
        elif mode == "euler_zero":
            r_pose = Euler(val, "XYZ").to_matrix() @ r_zero
        else:
            r_pose = Euler(val, "XYZ").to_matrix() @ r_rest
        posed[nama] = r_pose
        hasil[nama] = (r_zero.inverted() @ r_pose).to_quaternion()
    return hasil


def _arah_dari_sudut_lengan(sudut_x, sudut_y=0.0, sudut_z=0.0):
    return Euler((math.radians(sudut_x), math.radians(sudut_y), math.radians(sudut_z)), "XYZ").to_matrix() @ Vector((0, 0, -1))


def _pasang_klip_nla(m, kunci_aksi, mulai, selesai, repeat_penuh=True, blend=4, nama_track=None):
    arm = m.get("armature")
    act = (m.get("aksi") or {}).get(kunci_aksi)
    if arm is None or act is None or not arm.animation_data:
        return None
    dur = max(1.0, float(selesai - mulai))
    clip_len = max(1.0, float(act.frame_range[1] - act.frame_range[0]))
    tr = arm.animation_data.nla_tracks.new()
    tr.name = nama_track or f"{kunci_aksi}_{mulai}"
    st = tr.strips.new(act.name, int(round(mulai)), act)
    if getattr(act, "slots", None):
        st.action_slot = act.slots[0]
    if repeat_penuh:
        st.repeat = max(1.0, dur / clip_len)
    else:
        st.scale = dur / clip_len
    st.frame_start = float(mulai)
    st.frame_end = float(mulai + dur)
    st.extrapolation = "NOTHING"
    b = float(min(blend, dur * 0.3))
    st.blend_in = b
    st.blend_out = b
    return tr


def _dorong_pose_nla(arm, nama_track, mulai, selesai, key_list, blend=5, blend_in=None, blend_out=None, tahan=False):
    """Push beberapa frame pose tulang ke track NLA tersendiri di atas Idle/Walk."""
    ad = arm.animation_data
    if not ad:
        ad = arm.animation_data_create()
    dur = max(2.0, float(selesai - mulai))
    act = bpy.data.actions.new(f"{arm.name}-{nama_track}-{mulai}")
    slot = act.slots.new(id_type="OBJECT", name=arm.name) if hasattr(act, "slots") else None
    ad.action = act
    if slot is not None:
        ad.action_slot = slot
    for fr_lokal, permintaan in key_list:
        quat_peta = _solusi_pose_armature(arm, permintaan)
        for bname, q in quat_peta.items():
            pb = arm.pose.bones.get(bname)
            if pb is None:
                continue
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=float(fr_lokal))
    ad.action = None
    tr = ad.nla_tracks.new()
    tr.name = f"{nama_track}_{mulai}"
    st = tr.strips.new(nama_track, int(round(mulai)), act)
    if slot is not None:
        st.action_slot = slot
    st.action_frame_start = 0.0
    st.action_frame_end = dur
    st.frame_start = float(mulai)
    st.frame_end = float(mulai + dur)
    st.extrapolation = "HOLD_FORWARD" if tahan else "NOTHING"
    st.blend_type = "REPLACE"
    raw_in = float(blend if blend_in is None else blend_in)
    raw_out = 0.0 if tahan else float(blend if blend_out is None else blend_out)
    b_in = max(0.0, min(raw_in, dur))
    b_out = max(0.0, min(raw_out, max(0.0, dur - b_in)))
    st.blend_in = b_in
    st.blend_out = b_out
    return tr


def _rangkai_lengan_permintaan(sisi, arah_atas, arah_bawah=None):
    bahu, atas, bawah, _ = _PETA_LENGAN_ARM[sisi]
    v_atas = Vector(arah_atas).normalized()
    v_bawah = v_atas if arah_bawah is None else Vector(arah_bawah).normalized()
    return [
        (bahu, "euler", (0.0, 0.0, 0.0)),
        (atas, "arah", v_atas),
        (bawah, "arah", v_bawah),
    ]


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
    """Pasangkan adaptor tulang (armature GLB) atau engsel sendi fallback (22-objek) sebelum induk ditransformasi."""
    arm = next((o for o in objek_baru if o.type == "ARMATURE"), None)
    if arm is not None:
        ad = arm.animation_data or arm.animation_data_create()
        aksi = {}
        for tr in ad.nla_tracks:
            for st in tr.strips:
                if st.action:
                    aksi.setdefault(st.action.name.split(".")[0].lower(), st.action)
        if ad.action:
            aksi.setdefault(ad.action.name.split(".")[0].lower(), ad.action)
        siapkan_idle_armature(arm)
        badan = _buat_soket_tulang(f"{nama}-badan", arm, "Chest")
        kepala = _buat_soket_tulang(f"{nama}-kepala", arm, "Head")
        lengan = {
            "kiri": _buat_soket_tulang(f"{nama}-lengan-kiri", arm, "LeftArm"),
            "kanan": _buat_soket_tulang(f"{nama}-lengan-kanan", arm, "RightArm"),
        }
        kaki = {
            "kiri": _buat_soket_tulang(f"{nama}-kaki-kiri", arm, "LeftUpLeg"),
            "kanan": _buat_soket_tulang(f"{nama}-kaki-kanan", arm, "RightUpLeg"),
        }
        tangan = {
            "kiri": _buat_soket_tulang(f"{nama}-pegang-kiri", arm, "LeftHand"),
            "kanan": _buat_soket_tulang(f"{nama}-pegang-kanan", arm, "RightHand"),
        }
        bpy.context.view_layer.update()
        return _paket_sendi(induk, badan, kepala, lengan, kaki, tangan, armature=arm, aksi=aksi)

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


_PRESET_WARGA = {
    "warga": {"skala": 0.98, "jaket": "#0F766E", "celana": "#334155", "kaos": "#F8FAFC", "rambut": "#2D1F14"},
    "ibu": {"skala": 0.93, "jaket": "#D97706", "celana": "#475569", "kaos": "#FEF3C7", "rambut": "#3A261A", "kerudung": "#B45309"},
    "lansia": {"skala": 0.88, "jaket": "#78716C", "celana": "#44403C", "kaos": "#F5F5F4", "rambut": "#CBD5E1"},
    "anak": {"skala": 0.62, "jaket": "#EAB308", "celana": "#2563EB", "kaos": "#FFFFFF", "rambut": "#2B1D12"},
    "pekerja": {"skala": 1.0, "jaket": "#EA580C", "celana": "#1E293B", "kaos": "#FACC15", "rambut": "#2B1D12", "helm": "#FACC15"},
}

_PALET_BAJU_WARGA = ("#0F766E", "#2563EB", "#D97706", "#059669", "#7C3AED", "#DC2626")


def _mask_kotak_uv(nt, u_sock, v_sock, u_min, u_max, v_min, v_max):
    """Kembalikan socket float 1.0 jika (u, v) berada di dalam kotak UV target, selain itu 0.0."""
    def _gt(sock, batas):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = "GREATER_THAN"
        nt.links.new(sock, n.inputs[0])
        n.inputs[1].default_value = batas
        return n.outputs["Value"]

    def _lt(sock, batas):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = "LESS_THAN"
        nt.links.new(sock, n.inputs[0])
        n.inputs[1].default_value = batas
        return n.outputs["Value"]

    def _mul(a, b):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = "MULTIPLY"
        nt.links.new(a, n.inputs[0])
        nt.links.new(b, n.inputs[1])
        return n.outputs["Value"]

    u_ok = _mul(_gt(u_sock, u_min), _lt(u_sock, u_max))
    v_ok = _mul(_gt(v_sock, v_min), _lt(v_sock, v_max))
    return _mul(u_ok, v_ok)


def _warnai_warga_rig(rig, jaket=None, celana=None, rambut=None):
    """Salin material rig maskot.glb dan ubah warna baju/celana (via UV mask) + rambut tanpa PNG tambahan."""
    meshes = [o for o in rig["induk"].children_recursive if o.type == "MESH" and o.data]
    for o in meshes:
        for idx, mat in enumerate(o.data.materials):
            if mat is None or not mat.use_nodes or mat.node_tree is None:
                continue
            salin = mat.copy()
            salin.name = f"{rig['induk'].name}-{mat.name.split('.')[0]}"
            o.data.materials[idx] = salin
            nt = salin.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            if bsdf is None:
                continue
            nama_dasar = mat.name.split(".")[0].lower()
            if "rambut" in nama_dasar and rambut:
                w_r = warna(rambut)
                base_in = bsdf.inputs["Base Color"]
                if base_in.is_linked and base_in.links[0].from_node.bl_idname == "ShaderNodeMix":
                    rgba_in = [i for i in base_in.links[0].from_node.inputs if i.type == "RGBA"]
                    if rgba_in:
                        for lnk in list(rgba_in[0].links):
                            nt.links.remove(lnk)
                        rgba_in[0].default_value = w_r
                else:
                    for lnk in list(base_in.links):
                        nt.links.remove(lnk)
                    base_in.default_value = w_r
            elif any(n.type == "TEX_IMAGE" for n in nt.nodes) and (jaket or celana):
                tex_node = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
                out_links = list(tex_node.outputs["Color"].links)
                if not out_links:
                    continue
                tc = nt.nodes.new("ShaderNodeTexCoord")
                sep = nt.nodes.new("ShaderNodeSeparateXYZ")
                nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
                u_s, v_s = sep.outputs["X"], sep.outputs["Y"]
                cur = tex_node.outputs["Color"]

                if jaket:
                    # Area kaus SVG (x=160..483, y=490..1024 -> u=0.156..0.472, v=0.0..0.521), menutup logo dada maskot.
                    m_baju = _mask_kotak_uv(nt, u_s, v_s, 0.154, 0.474, -0.01, 0.522)
                    mix_b = nt.nodes.new("ShaderNodeMix")
                    mix_b.data_type = "RGBA"
                    bi = [i for i in mix_b.inputs if i.type == "RGBA"]
                    bo = next(out_s for out_s in mix_b.outputs if out_s.type == "RGBA")
                    bi[1].default_value = warna(jaket)
                    nt.links.new(m_baju, mix_b.inputs[0])
                    nt.links.new(cur, bi[0])
                    cur = bo

                if celana:
                    # Area celana SVG (x=611..1024, y=764..1024 -> u=0.596..1.0, v=0.0..0.254).
                    m_cel = _mask_kotak_uv(nt, u_s, v_s, 0.595, 1.01, -0.01, 0.256)
                    mix_c = nt.nodes.new("ShaderNodeMix")
                    mix_c.data_type = "RGBA"
                    ci = [i for i in mix_c.inputs if i.type == "RGBA"]
                    co = next(out_s for out_s in mix_c.outputs if out_s.type == "RGBA")
                    ci[1].default_value = warna(celana)
                    nt.links.new(m_cel, mix_c.inputs[0])
                    nt.links.new(cur, ci[0])
                    cur = co

                for lnk in out_links:
                    dst_sock = lnk.to_socket
                    nt.links.remove(lnk)
                    nt.links.new(cur, dst_sock)


def _mesh_halus(nama, bm, hexs, induk, kasar=0.62):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    o.data.materials.append(_bahan_maskot(hexs, kasar=kasar))
    bpy.context.collection.objects.link(o)
    ke_induk(o, induk)
    return o


def _tambah_helm_proyek(nama, hexs, rig):
    """Helm keselamatan halus (kubah + visor melengkung) di kepala rig 45-tulang."""
    bm = bmesh.new()
    res = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    cx, cy, cz = 0.0, 0.004, 1.595
    for v in res["verts"]:
        x, y, z = v.co.x, v.co.y, v.co.z
        if z < -0.08:
            z = -0.08
        # Sedikit memanjang ke depan (-Y) untuk visor proyek.
        visor = 1.24 if (y < -0.45 and z < 0.22) else 1.0
        v.co = Vector((cx + x * 0.172, cy + y * 0.184 * visor, cz + z * 0.172))
    # Bibir lingkar tipis di tepi bawah helm.
    res_b = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=0.188, radius2=0.180, depth=0.022)
    for v in res_b["verts"]:
        y_shift = -0.022 if v.co.y < 0 else 0.0
        v.co = Vector((cx + v.co.x, cy + v.co.y * 1.12 + y_shift, cz - 0.012 + v.co.z))
    _mesh_halus(f"{nama}-helm", bm, hexs, rig["kepala"], kasar=0.32)


def _tambah_kerudung_ibu(nama, hexs, rig):
    """Kerudung halus memeluk kepala (membuka wajah -Y) + lipatan bahu rapi."""
    bm = bmesh.new()
    res = bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=14, radius=1.0)
    cx, cy, cz = 0.0, 0.016, 1.562
    for v in res["verts"]:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Cekung ke belakang di area wajah depan (-Y) agar wajah anime tetap tampak utuh.
        if y < -0.35 and -0.58 <= z <= 0.42:
            y = -0.35
        v.co = Vector((cx + x * 0.188, cy + y * 0.198, cz + z * 0.222))
    _mesh_halus(f"{nama}-kerudung", bm, hexs, rig["kepala"], kasar=0.78)

    bm_b = bmesh.new()
    res_b = bmesh.ops.create_cone(bm_b, cap_ends=True, cap_tris=False, segments=20, radius1=0.22, radius2=0.145, depth=0.22)
    for v in res_b["verts"]:
        v.co = Vector((v.co.x * 1.05, 0.012 + v.co.y * 0.78, 1.295 + v.co.z))
    _mesh_halus(f"{nama}-kerudung-bahu", bm_b, hexs, rig["badan"], kasar=0.78)


def _tambah_tongkat_lansia(nama, rig):
    """Tongkat kayu halus di tangan kanan lansia, ujung bawah tepat di z=0."""
    tx, ty = -0.315, -0.06
    batang = silinder(f"{nama}-tongkat", (tx, ty, 0.385), 0.018, 0.77, "#6B4423", sisi=10, bahan_obj=_bahan_maskot("#6B4423", kasar=0.68))
    gagang = silinder(
        f"{nama}-tongkat-gagang",
        (tx, ty - 0.035, 0.775),
        0.019,
        0.11,
        "#5A371C",
        rotasi=(math.radians(90), 0.0, 0.0),
        sisi=10,
        bahan_obj=_bahan_maskot("#5A371C", kasar=0.62),
    )
    ke_induk(batang, rig["tangan_kanan"])
    ke_induk(gagang, rig["tangan_kanan"])


def bangun_warga(nama="warga", peran="warga", posisi=(0, 0, 0), skala=None, hadap=0.0, **warna_opsi):
    """Bangun figur pendamping ber-rig 45-tulang (basis maskot.glb) untuk 5 peran yang 100% kompatibel dengan maskot_*."""
    if peran not in _PRESET_WARGA:
        raise ValueError(f'Peran warga "{peran}" tidak dikenal. Pilih: {", ".join(_PRESET_WARGA)}')
    preset = dict(_PRESET_WARGA[peran])
    skala_akhir = float(preset.pop("skala") if skala is None else skala)
    kerudung = warna_opsi.pop("kerudung", preset.pop("kerudung", None))
    helm = warna_opsi.pop("helm", preset.pop("helm", None))
    opsi = {**preset, **warna_opsi}

    pakai_glb = os.path.isfile(os.path.join(ROOT_ASET, "maskot.glb"))
    if pakai_glb:
        frame_awal = bpy.context.scene.frame_current
        rig = impor_maskot(nama=nama, posisi=(0, 0, 0), skala=1.0, hadap=0.0)
        try:
            bpy.context.scene.frame_set(1)
            bpy.context.view_layer.update()
            _warnai_warga_rig(rig, jaket=opsi.get("jaket"), celana=opsi.get("celana"), rambut=opsi.get("rambut"))
            if peran == "ibu" and kerudung:
                _tambah_kerudung_ibu(nama, kerudung, rig)
            elif peran == "pekerja" and helm:
                _tambah_helm_proyek(nama, helm, rig)
            elif peran == "lansia":
                _tambah_tongkat_lansia(nama, rig)
        finally:
            if bpy.context.scene.frame_current != frame_awal:
                bpy.context.scene.frame_set(frame_awal)
    else:
        rig = bangun_maskot(nama=nama, posisi=(0, 0, 0), skala=1.0, hadap=0.0, **opsi)
        if peran == "ibu" and kerudung:
            _bagian(f"{nama}-kerudung", (0, 0.03, 1.50), (0.40, 0.37, 0.38), kerudung, rig["kepala"])
            _bagian(f"{nama}-kerudung-bahu", (0, 0.02, 1.24), (0.42, 0.28, 0.16), kerudung, rig["badan"])
        elif peran == "pekerja" and helm:
            _bagian(f"{nama}-helm", (0, 0.0, 1.67), (0.40, 0.38, 0.15), helm, rig["kepala"])
            _bagian(f"{nama}-helm-visor", (0, -0.20, 1.60), (0.36, 0.12, 0.03), helm, rig["kepala"], bevel=False)
        elif peran == "lansia":
            _bagian(f"{nama}-tongkat", (0.26, -0.10, 0.42), (0.045, 0.045, 0.84), "#6B4423", rig["lengan_kanan"], bevel=False)
            _bagian(f"{nama}-tongkat-gagang", (0.26, -0.05, 0.84), (0.05, 0.14, 0.045), "#6B4423", rig["lengan_kanan"], bevel=False)

    induk = rig["induk"]
    induk.location = posisi
    induk.scale = (skala_akhir, skala_akhir, skala_akhir)
    induk.rotation_euler = (0, 0, math.radians(hadap))
    return rig


def kerumunan_warga(posisi_daftar, peran_daftar=None, hadap=0.0, prefix="warga", idle_akhir=None):
    """Tempatkan sekelompok figur warga/keluarga dengan rotasi peran, warna baju variatif, dan idle organik opsional."""
    peran_siklus = tuple(peran_daftar) if peran_daftar else ("warga", "ibu", "anak", "lansia")
    hasil = []
    for idx, pos in enumerate(posisi_daftar):
        peran = peran_siklus[idx % len(peran_siklus)]
        h = hadap[idx] if isinstance(hadap, (list, tuple)) else hadap
        ekstra = {"jaket": _PALET_BAJU_WARGA[idx % len(_PALET_BAJU_WARGA)]} if peran == "warga" else {}
        w = bangun_warga(f"{prefix}-{idx + 1}", peran=peran, posisi=pos, hadap=h, **ekstra)
        if idle_akhir is not None:
            maskot_idle(w, 1, idle_akhir, siklus=42 + (idx % 3) * 6)
        hasil.append(w)
    return hasil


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
    if m.get("armature") is not None:
        _pasang_klip_nla(m, "walk", mulai, selesai, repeat_penuh=True, blend=4, nama_track=f"Jalan_{mulai}")
        return
    _ayun_anggota(
        m,
        (("kaki_kiri", 1), ("kaki_kanan", -1), ("lengan_kiri", -0.7), ("lengan_kanan", 0.7)),
        mulai,
        selesai,
        langkah=langkah,
        amplitudo=24,
    )


def maskot_jatuh(m, mulai, selesai, arah=1):
    """Animasi tersandung lalu jatuh (klip NLA `Death` jatuh ke belakang lokal + geser lateral sesuai `arah` & `hadap`)."""
    arm = m.get("armature")
    if arm is not None and "death" in (m.get("aksi") or {}):
        bpy.context.scene.frame_set(mulai)
        induk = m["induk"]
        x0, y0, z0 = induk.location
        hadap = induk.rotation_euler.z
        dx = math.cos(hadap) * 0.25 * arah
        dy = math.sin(hadap) * 0.25 * arah
        induk.location = (x0, y0, z0)
        induk.keyframe_insert("location", frame=mulai)
        ubah(induk, "location", (x0 + dx, y0 + dy, z0), mulai, selesai)
        tr = _pasang_klip_nla(m, "death", mulai, selesai, repeat_penuh=False, blend=3, nama_track=f"Jatuh_{mulai}")
        if tr and tr.strips:
            tr.strips[0].extrapolation = "HOLD_FORWARD"
            tr.strips[0].blend_out = 0.0
        return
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
    arm = m.get("armature")
    if arm is None:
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
        if arm is not None:
            _pasang_klip_nla(m, "jump", f0, max(f0 + 2, f2), repeat_penuh=False, blend=2, nama_track=f"Lompat_{f0}")


def maskot_oleng(m, mulai, selesai, frame_akhir, sudut=18, langkah=10):
    """Maskot terhuyung-huyung saat angin kencang atau permukaan bergoyang."""
    arm = m.get("armature")
    if arm is not None:
        lengan_oleng = (
            _rangkai_lengan_permintaan("kiri", (0.82, -0.10, -0.55), (0.86, -0.16, -0.48))
            + _rangkai_lengan_permintaan("kanan", (-0.82, -0.10, -0.55), (-0.86, -0.16, -0.48))
        )
        kunci = [(0.0, [("Spine", "euler", (0, 0, 0)), ("Chest", "euler", (0, 0, 0)), *lengan_oleng])]
        f, arah = mulai + langkah, 1
        while f <= frame_akhir:
            rad = math.radians(sudut * arah)
            kunci.append((float(f - mulai), [("Spine", "euler", (0, rad * 0.45, 0)), ("Chest", "euler", (0, rad, 0)), *lengan_oleng]))
            f += langkah
            arah = -arah
        _dorong_pose_nla(arm, "Oleng", mulai, frame_akhir, kunci, blend=6)
        return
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
    arm = m.get("armature")
    if arm is not None:
        dur = max(2.0, float(selesai - mulai))
        perm = _rangkai_lengan_permintaan(sisi, _arah_dari_sudut_lengan(sudut), _arah_dari_sudut_lengan(sudut - 8))
        _dorong_pose_nla(arm, f"Angkat_{sisi}", mulai, selesai, [(0.0, perm), (dur, perm)], blend=5, tahan=True)
        return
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

    arm = m.get("armature")
    if arm is not None:
        _pasang_klip_nla(m, "walk", mulai, selesai, repeat_penuh=True, blend=4, nama_track=f"DorongKaki_{mulai}")
        rad_s = math.radians(condong * 0.45)
        rad_c = math.radians(condong)
        if condong >= 0:
            perm = [
                ("Spine", "euler", (rad_s, 0.0, 0.0)),
                ("Chest", "euler", (rad_c, 0.0, 0.0)),
                ("UpperChest", "euler", (rad_c, 0.0, 0.0)),
                *_rangkai_lengan_permintaan("kiri", (0.08, -0.97, -0.22), (-0.04, -0.99, 0.08)),
                *_rangkai_lengan_permintaan("kanan", (-0.08, -0.97, -0.22), (0.04, -0.99, 0.08)),
            ]
        else:
            perm = [
                ("Spine", "euler", (rad_s, 0.0, 0.0)),
                ("Chest", "euler", (rad_c, 0.0, 0.0)),
                ("UpperChest", "euler", (rad_c, 0.0, 0.0)),
                *_rangkai_lengan_permintaan("kiri", (0.10, -0.96, -0.22), (-0.05, -0.92, 0.34)),
                *_rangkai_lengan_permintaan("kanan", (-0.10, -0.96, -0.22), (0.05, -0.92, 0.34)),
            ]
        dur = max(2.0, float(selesai - mulai))
        _dorong_pose_nla(arm, "DorongTarik", mulai, selesai, [(0.0, perm), (dur, perm)], blend=5)
        return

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
    arm = m.get("armature")
    if arm is not None:
        dur = max(2.0, float(selesai - mulai))
        perm = _rangkai_lengan_permintaan(sisi, _arah_dari_sudut_lengan(sudut_x, sudut_z=sudut_z), _arah_dari_sudut_lengan(sudut_x - 6, sudut_z=sudut_z))
        _dorong_pose_nla(arm, f"Tunjuk_{sisi}", mulai, selesai, [(0.0, perm), (dur, perm)], blend=6)
        return
    siap = min(selesai, mulai + 8)
    ubah(m[f"lengan_{sisi}"], "rotation_euler", (math.radians(sudut_x), 0, math.radians(sudut_z)), mulai, siap)
    m[f"lengan_{sisi}"].keyframe_insert("rotation_euler", frame=selesai)


def maskot_lihat(m, yaw_derajat, pitch_derajat, mulai, selesai, balik_di=None):
    """Putar poros kepala maskot untuk menoleh/mendongak (pitch positif = mendongak, yaw positif = menoleh ke +X)."""
    arm = m.get("armature")
    if arm is not None:
        rp, ry = math.radians(-pitch_derajat), math.radians(yaw_derajat)
        perm = [("Neck", "euler_zero", (rp * 0.35, 0.0, ry * 0.35)), ("Head", "euler", (rp, 0.0, ry))]
        balik = balik_di is not None and balik_di > selesai
        akhir = balik_di if balik else selesai
        dur = max(2.0, float(akhir - mulai))
        b_in = min(5.0, max(0.0, float(selesai - mulai)))
        b_out = float(balik_di - selesai) if balik else 0.0
        _dorong_pose_nla(arm, "Lihat", mulai, akhir, [(0.0, perm), (dur, perm)], blend_in=b_in, blend_out=b_out, tahan=not balik)
        return
    kepala = m["kepala"]
    siap = min(selesai, mulai + 6)
    ubah(kepala, "rotation_euler", (math.radians(-pitch_derajat), 0.0, math.radians(yaw_derajat)), mulai, siap)
    kepala.keyframe_insert("rotation_euler", frame=selesai)
    if balik_di is not None and balik_di > selesai:
        ubah(kepala, "rotation_euler", (0.0, 0.0, 0.0), selesai, balik_di)


def maskot_angguk(m, mulai, selesai, jumlah=2, sudut=16):
    """Maskot menganggukkan kepala dengan ritme natural."""
    arm = m.get("armature")
    if arm is not None:
        rentang = max(4, (selesai - mulai) // max(1, jumlah))
        kunci = []
        netral = [("Neck", "euler_zero", (0.0, 0.0, 0.0)), ("Head", "euler", (0.0, 0.0, 0.0))]
        angguk = [("Neck", "euler_zero", (math.radians(sudut * 0.35), 0.0, 0.0)), ("Head", "euler", (math.radians(sudut), 0.0, 0.0))]
        for i in range(jumlah):
            f0 = i * rentang
            f1 = f0 + rentang // 2
            f2 = min(selesai - mulai, f0 + rentang)
            kunci.extend([(float(f0), netral), (float(f1), angguk), (float(f2), netral)])
        _dorong_pose_nla(arm, "Angguk", mulai, max(mulai + 2, selesai), kunci, blend=2)
        return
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
    arm = m.get("armature")
    if arm is not None:
        dur = max(2.0, float(selesai - mulai))
        perm = [
            ("Spine", "euler", (math.radians(-6), 0.0, 0.0)),
            ("Chest", "euler", (math.radians(-12), 0.0, 0.0)),
            ("Head", "euler", (math.radians(-14), 0.0, 0.0)),
            *_rangkai_lengan_permintaan("kiri", (0.35, -0.78, 0.42), (-0.12, -0.25, 0.96)),
            *_rangkai_lengan_permintaan("kanan", (-0.35, -0.78, 0.42), (0.12, -0.25, 0.96)),
        ]
        _dorong_pose_nla(arm, "Kaget", mulai, selesai, [(0.0, perm), (dur, perm)], blend=4, tahan=True)
        return
    ubah(m["badan"], "rotation_euler", (math.radians(-10), 0.0, 0.0), mulai, siap)
    ubah(m["kepala"], "rotation_euler", (math.radians(-12), 0.0, 0.0), mulai, siap)
    ubah(m["lengan_kiri"], "rotation_euler", (math.radians(-115), math.radians(18), 0.0), mulai, siap)
    ubah(m["lengan_kanan"], "rotation_euler", (math.radians(-115), math.radians(-18), 0.0), mulai, siap)


def maskot_sorak(m, mulai, selesai):
    """Pose selebrasi kedua lengan terangkat tinggi dan kepala mendongak senang."""
    arm = m.get("armature")
    if arm is not None:
        dur = max(2.0, float(selesai - mulai))
        perm = [
            ("Chest", "euler", (math.radians(-6), 0.0, 0.0)),
            ("Head", "euler", (math.radians(-12), 0.0, 0.0)),
            *_rangkai_lengan_permintaan("kiri", (0.45, -0.25, 0.86), (0.28, -0.15, 0.95)),
            *_rangkai_lengan_permintaan("kanan", (-0.45, -0.25, 0.86), (-0.28, -0.15, 0.95)),
        ]
        _dorong_pose_nla(arm, "Sorak", mulai, selesai, [(0.0, perm), (dur, perm)], blend=6, tahan=True)
        return
    siap = min(selesai, mulai + 8)
    ubah(m["lengan_kiri"], "rotation_euler", (math.radians(-152), math.radians(14), 0.0), mulai, siap)
    ubah(m["lengan_kanan"], "rotation_euler", (math.radians(-152), math.radians(-14), 0.0), mulai, siap)
    ubah(m["kepala"], "rotation_euler", (math.radians(-10), 0.0, 0.0), mulai, siap)
    m["lengan_kiri"].keyframe_insert("rotation_euler", frame=selesai)
    m["lengan_kanan"].keyframe_insert("rotation_euler", frame=selesai)


def maskot_idle(m, mulai, frame_akhir, siklus=45, sudut=1.8):
    """Gerak napas/ayun badan super halus agar maskot tidak membeku seperti patung."""
    arm = m.get("armature")
    if arm is not None:
        siapkan_idle_armature(arm, max(mulai, frame_akhir))
        return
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
    arm = m.get("armature")
    if arm is not None:
        f_siap = max(0, mulai - 6)
        tahan = lepas_di is None
        f_akhir_pegang = (mulai + 2) if tahan else (lepas_di + 2)
        dur = max(2.0, float(f_akhir_pegang - f_siap))
        perm = _rangkai_lengan_permintaan(sisi, _arah_dari_sudut_lengan(sudut_lengan), _arah_dari_sudut_lengan(sudut_lengan - 10))
        _dorong_pose_nla(
            arm,
            f"Pegang_{sisi}",
            f_siap,
            f_akhir_pegang,
            [(0.0, perm), (dur, perm)],
            blend_in=float(max(0, mulai - f_siap)),
            blend_out=0.0 if tahan else 4.0,
            tahan=tahan,
        )
    else:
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


# ---------- ekspresi wajah (UV-swap atlas 4x2) & gestur reaksi komedi ----------


def _pasang_node_wajah(m):
    """Sisipkan node UV-swap atlas 4x2 pada material skin maskot (lazy, independen per instance, kompatibel bangun_warga)."""
    node_ada = m.get("_ekspresi_node")
    if node_ada is not None:
        return node_ada
    if not os.path.isfile(_ATLAS_WAJAH_PATH):
        return None
    meshes = [o for o in m["induk"].children_recursive if o.type == "MESH" and o.data]
    atlas_img = bpy.data.images.load(os.path.abspath(_ATLAS_WAJAH_PATH), check_existing=True)

    for o in meshes:
        for idx, mat in enumerate(o.data.materials):
            if mat is None or not mat.use_nodes or mat.node_tree is None:
                continue
            nt = mat.node_tree
            tex_node = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
            if tex_node is None:
                continue
            # Salin material bila masih dipakai objek lain agar ekspresi tiap karakter independen.
            if mat.users > 1:
                salin = mat.copy()
                salin.name = f"{m['induk'].name}-skin-ekspresi"
                o.data.materials[idx] = salin
                mat = salin
                nt = mat.node_tree
                tex_node = next(n for n in nt.nodes if n.type == "TEX_IMAGE")

            out_links = list(tex_node.outputs["Color"].links)
            if not out_links:
                continue

            u0, u1, v0, v1 = _UV_WAJAH
            tc = nt.nodes.new("ShaderNodeTexCoord")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
            u_s, v_s = sep.outputs["X"], sep.outputs["Y"]

            val_idx = nt.nodes.new("ShaderNodeValue")
            val_idx.name = "ekspresi_idx"
            val_idx.outputs[0].default_value = 0.0

            fl_idx = nt.nodes.new("ShaderNodeMath")
            fl_idx.operation = "FLOOR"
            nt.links.new(val_idx.outputs[0], fl_idx.inputs[0])

            # row = floor(idx * 0.25), col = idx - row * 4
            mul_q = nt.nodes.new("ShaderNodeMath")
            mul_q.operation = "MULTIPLY"
            mul_q.inputs[1].default_value = 0.25
            nt.links.new(fl_idx.outputs["Value"], mul_q.inputs[0])

            row_n = nt.nodes.new("ShaderNodeMath")
            row_n.operation = "FLOOR"
            nt.links.new(mul_q.outputs["Value"], row_n.inputs[0])

            row_x4 = nt.nodes.new("ShaderNodeMath")
            row_x4.operation = "MULTIPLY"
            row_x4.inputs[1].default_value = 4.0
            nt.links.new(row_n.outputs["Value"], row_x4.inputs[0])

            col_n = nt.nodes.new("ShaderNodeMath")
            col_n.operation = "SUBTRACT"
            nt.links.new(fl_idx.outputs["Value"], col_n.inputs[0])
            nt.links.new(row_x4.outputs["Value"], col_n.inputs[1])

            inv_row = nt.nodes.new("ShaderNodeMath")
            inv_row.operation = "SUBTRACT"
            inv_row.inputs[0].default_value = 1.0
            nt.links.new(row_n.outputs["Value"], inv_row.inputs[1])

            mr_u = nt.nodes.new("ShaderNodeMapRange")
            mr_u.clamp = True
            mr_u.inputs["From Min"].default_value = u0
            mr_u.inputs["From Max"].default_value = u1
            mr_u.inputs["To Min"].default_value = 0.01
            mr_u.inputs["To Max"].default_value = 0.99
            nt.links.new(u_s, mr_u.inputs["Value"])

            mr_v = nt.nodes.new("ShaderNodeMapRange")
            mr_v.clamp = True
            mr_v.inputs["From Min"].default_value = v0
            mr_v.inputs["From Max"].default_value = v1
            mr_v.inputs["To Min"].default_value = 0.01
            mr_v.inputs["To Max"].default_value = 0.99
            nt.links.new(v_s, mr_v.inputs["Value"])

            au_add = nt.nodes.new("ShaderNodeMath")
            au_add.operation = "ADD"
            nt.links.new(col_n.outputs["Value"], au_add.inputs[0])
            nt.links.new(mr_u.outputs["Result"], au_add.inputs[1])

            au_mul = nt.nodes.new("ShaderNodeMath")
            au_mul.operation = "MULTIPLY"
            au_mul.inputs[1].default_value = 0.25
            nt.links.new(au_add.outputs["Value"], au_mul.inputs[0])

            av_add = nt.nodes.new("ShaderNodeMath")
            av_add.operation = "ADD"
            nt.links.new(inv_row.outputs["Value"], av_add.inputs[0])
            nt.links.new(mr_v.outputs["Result"], av_add.inputs[1])

            av_mul = nt.nodes.new("ShaderNodeMath")
            av_mul.operation = "MULTIPLY"
            av_mul.inputs[1].default_value = 0.5
            nt.links.new(av_add.outputs["Value"], av_mul.inputs[0])

            comb = nt.nodes.new("ShaderNodeCombineXYZ")
            nt.links.new(au_mul.outputs["Value"], comb.inputs["X"])
            nt.links.new(av_mul.outputs["Value"], comb.inputs["Y"])

            tex_atlas = nt.nodes.new("ShaderNodeTexImage")
            tex_atlas.name = "atlas_wajah_tex"
            tex_atlas.image = atlas_img
            tex_atlas.extension = "EXTEND"
            nt.links.new(comb.outputs["Vector"], tex_atlas.inputs["Vector"])

            m_wajah = _mask_kotak_uv(nt, u_s, v_s, u0, u1, v0, v1)
            mix_w = nt.nodes.new("ShaderNodeMix")
            mix_w.data_type = "RGBA"
            wi = [i for i in mix_w.inputs if i.type == "RGBA"]
            wo = next(out_s for out_s in mix_w.outputs if out_s.type == "RGBA")
            nt.links.new(m_wajah, mix_w.inputs[0])
            nt.links.new(tex_node.outputs["Color"], wi[0])
            nt.links.new(tex_atlas.outputs["Color"], wi[1])

            for lnk in out_links:
                dst_sock = lnk.to_socket
                nt.links.remove(lnk)
                nt.links.new(wo, dst_sock)

            m["_ekspresi_node"] = val_idx
            m["_ekspresi_nt"] = nt
            m["_ekspresi_rentang"] = []
            return val_idx
    return None


def _set_konstan_fcurve(nt, val_node):
    from inti import fcurves_objek

    for fc in fcurves_objek(nt):
        if val_node.name in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def maskot_ekspresi(m, nama, frame, kembali_di=None, balik_ke="senyum"):
    """Ganti ekspresi wajah maskot secara instan (stepped CONSTANT) di `frame` memakai atlas 8 ekspresi."""
    if nama not in EKSPRESI_MASKOT:
        raise ValueError(f'Ekspresi "{nama}" tidak dikenal. Pilih: {", ".join(EKSPRESI_MASKOT)}')
    val_node = _pasang_node_wajah(m)
    if val_node is None:
        return None
    nt = m["_ekspresi_nt"]
    val_node.outputs[0].default_value = float(EKSPRESI_MASKOT[nama])
    val_node.outputs[0].keyframe_insert("default_value", frame=int(frame))
    if nama != "senyum" and nama != "kedip":
        m["_ekspresi_rentang"].append((int(frame), int(kembali_di) if kembali_di is not None else 10**6))
    if kembali_di is not None:
        if balik_ke not in EKSPRESI_MASKOT:
            raise ValueError(f'Ekspresi balik "{balik_ke}" tidak dikenal.')
        val_node.outputs[0].default_value = float(EKSPRESI_MASKOT[balik_ke])
        val_node.outputs[0].keyframe_insert("default_value", frame=int(kembali_di))
    _set_konstan_fcurve(nt, val_node)
    return val_node


def maskot_kedip(m, mulai, frame_akhir, interval=78, durasi=4):
    """Sisipkan kedip mata natural periodik (otomatis melewati rentang saat ekspresi reaksi aktif)."""
    val_node = _pasang_node_wajah(m)
    if val_node is None:
        return None
    nt = m["_ekspresi_nt"]
    aktif = m.get("_ekspresi_rentang") or []
    f = int(mulai) + max(18, int(interval) // 2)
    while f + durasi < frame_akhir:
        if not any(a - 4 <= f <= b + 4 for a, b in aktif):
            val_node.outputs[0].default_value = float(EKSPRESI_MASKOT["kedip"])
            val_node.outputs[0].keyframe_insert("default_value", frame=f)
            val_node.outputs[0].default_value = float(EKSPRESI_MASKOT["senyum"])
            val_node.outputs[0].keyframe_insert("default_value", frame=f + max(2, int(durasi)))
        f += max(24, int(interval))
    _set_konstan_fcurve(nt, val_node)
    return val_node


def maskot_pegang_kepala(m, mulai, selesai, tahan=False, ekspresi="teriak"):
    """Pose reaksi panik: kedua tangan mencengkeram sisi kepala + badan condong mundur (ala referensi jembatan #19)."""
    if ekspresi:
        maskot_ekspresi(m, ekspresi, mulai, kembali_di=None if tahan else selesai)
    arm = m.get("armature")
    if arm is not None:
        dur = max(2.0, float(selesai - mulai))
        perm = [
            ("Spine", "euler", (math.radians(-6), 0.0, 0.0)),
            ("Chest", "euler", (math.radians(-10), 0.0, 0.0)),
            ("Head", "euler", (math.radians(-6), 0.0, 0.0)),
            *_rangkai_lengan_permintaan("kiri", (0.78, -0.22, 0.58), (-0.72, -0.05, 0.69)),
            *_rangkai_lengan_permintaan("kanan", (-0.78, -0.22, 0.58), (0.72, -0.05, 0.69)),
        ]
        _dorong_pose_nla(arm, "PegangKepala", mulai, selesai, [(0.0, perm), (dur, perm)], blend=4, tahan=tahan)
        return
    siap = min(selesai, mulai + 6)
    ubah(m["lengan_kiri"], "rotation_euler", (math.radians(-145), math.radians(-24), 0.0), mulai, siap)
    ubah(m["lengan_kanan"], "rotation_euler", (math.radians(-145), math.radians(24), 0.0), mulai, siap)


def maskot_facepalm(m, mulai, selesai, sisi="kanan", tahan=False, ekspresi="meringis"):
    """Pose reaksi malu/canggung: satu tangan menutup dahi/wajah + kepala menunduk miring (ala referensi jembatan #04)."""
    if ekspresi:
        maskot_ekspresi(m, ekspresi, mulai, kembali_di=None if tahan else selesai)
    arm = m.get("armature")
    if arm is not None:
        dur = max(2.0, float(selesai - mulai))
        tanda = 1.0 if sisi == "kiri" else -1.0
        perm = [
            ("Chest", "euler", (math.radians(8), 0.0, 0.0)),
            ("Head", "euler", (math.radians(14), math.radians(-8 * tanda), math.radians(6 * tanda))),
            *_rangkai_lengan_permintaan(sisi, (0.22 * tanda, -0.82, 0.52), (-0.56 * tanda, -0.18, 0.81)),
        ]
        _dorong_pose_nla(arm, f"Facepalm_{sisi}", mulai, selesai, [(0.0, perm), (dur, perm)], blend=5, tahan=tahan)
        return
    siap = min(selesai, mulai + 6)
    ubah(m[f"lengan_{sisi}"], "rotation_euler", (math.radians(-135), math.radians(-18 if sisi == "kiri" else 18), 0.0), mulai, siap)
    ubah(m["kepala"], "rotation_euler", (math.radians(14), 0.0, 0.0), mulai, siap)


def maskot_menggigil(m, mulai, selesai, frekuensi=3, ekspresi="menggigil"):
    """Pose kedinginan: kedua lengan memeluk bahu/dada + getaran cepat torso & kepala (ala referensi keran #17)."""
    if ekspresi:
        maskot_ekspresi(m, ekspresi, mulai, kembali_di=selesai)
    arm = m.get("armature")
    step = max(2, int(frekuensi))
    if arm is not None:
        peluk = (
            _rangkai_lengan_permintaan("kiri", (0.18, -0.55, -0.82), (-0.88, -0.28, 0.38))
            + _rangkai_lengan_permintaan("kanan", (-0.18, -0.55, -0.82), (0.88, -0.28, 0.38))
        )
        kunci = []
        f = 0
        arah = 1
        dur = max(2, int(selesai - mulai))
        while f <= dur:
            ry = math.radians(4.5 * arah)
            rz = math.radians(5.5 * arah)
            kunci.append(
                (
                    float(f),
                    [
                        ("Spine", "euler", (math.radians(10), ry * 0.5, 0.0)),
                        ("Chest", "euler", (math.radians(14), ry, 0.0)),
                        ("Head", "euler", (math.radians(10), -ry, rz)),
                        *peluk,
                    ],
                )
            )
            f += step
            arah = -arah
        _dorong_pose_nla(arm, "Menggigil", mulai, selesai, kunci, blend=4)
        return
    badan = m["badan"]
    ubah(m["lengan_kiri"], "rotation_euler", (math.radians(-68), math.radians(-35), 0.0), mulai, min(selesai, mulai + 5))
    ubah(m["lengan_kanan"], "rotation_euler", (math.radians(-68), math.radians(35), 0.0), mulai, min(selesai, mulai + 5))
    f, arah = mulai, 1
    while f <= selesai:
        badan.rotation_euler = (math.radians(10), math.radians(4 * arah), 0.0)
        badan.keyframe_insert("rotation_euler", frame=f)
        f += step
        arah = -arah
