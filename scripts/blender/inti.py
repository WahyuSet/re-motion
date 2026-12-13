# Bahan bersama semua set: bentuk, keyframe, lampu, kamera, dan pengaturan render.
# Frame di sini berbasis 0 dan sama dengan frame lokal scene di Remotion.

import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

GERAK = {}
_rencana = {}
_bahan = {}
_skala_asli = {}
_panggung = {"sun": None, "dunia": None, "kamera": None, "target": None, "fill": None, "rim": None, "interior": False, "suasana": "siang", "transisi_kabut": []}

SUASANA = {
    "siang": {
        "rotasi": (50, 0, -30), "energi": 3.0, "warna": (1.0, 0.95, 0.88), "sudut": 8, "langit": 1.0,
        "fill_energi": 260.0, "fill_warna": (0.86, 0.94, 1.0), "rim_energi": 260.0, "rim_warna": (1.0, 0.95, 0.85),
    },
    "sore": {
        "rotasi": (72, 0, -45), "energi": 2.6, "warna": (1.0, 0.78, 0.52), "sudut": 10, "langit": 0.9,
        "fill_energi": 140.0, "fill_warna": (0.86, 0.94, 1.0), "rim_energi": 260.0, "rim_warna": (1.0, 0.95, 0.85),
    },
    "malam": {
        "rotasi": (40, 0, 25), "energi": 0.45, "warna": (0.45, 0.62, 0.95), "sudut": 14, "langit": 0.35,
        "fill_energi": 35.0, "fill_warna": (0.86, 0.94, 1.0), "rim_energi": 85.0, "rim_warna": (0.55, 0.72, 1.0),
    },
    "tegang": {
        "rotasi": (58, 8, -18), "energi": 2.45, "warna": (0.88, 0.93, 1.0), "sudut": 5, "langit": 0.88,
        "fill_energi": 170.0, "fill_warna": (0.76, 0.86, 1.0), "rim_energi": 210.0, "rim_warna": (0.90, 0.94, 1.0),
    },
    "mendung": {
        "rotasi": (62, 6, -25), "energi": 1.65, "warna": (0.82, 0.88, 0.95), "sudut": 18, "langit": 0.82,
        "fill_energi": 210.0, "fill_warna": (0.78, 0.85, 0.94), "rim_energi": 130.0, "rim_warna": (0.84, 0.90, 0.96),
    },
    "studio": {
        "rotasi": (42, 10, -32), "energi": 2.9, "warna": (1.0, 0.99, 0.96), "sudut": 14, "langit": 1.30,
        "fill_energi": 300.0, "fill_warna": (0.94, 0.97, 1.0), "rim_energi": 240.0, "rim_warna": (1.0, 0.98, 0.94),
    },
    "emas": {
        "rotasi": (68, 10, -48), "energi": 3.6, "warna": (1.0, 0.83, 0.58), "sudut": 8, "langit": 1.15,
        "fill_energi": 180.0, "fill_warna": (0.95, 0.88, 0.80), "rim_energi": 300.0, "rim_warna": (1.0, 0.88, 0.65),
    },
}


def gerak(nama):
    """Daftarkan fungsi gerak dengan nama yang sama seperti di katalog.json."""

    def daftar(fungsi):
        GERAK[nama] = fungsi
        return fungsi

    return daftar


def mulai(rencana_baru):
    _rencana.clear()
    _rencana.update(rencana_baru)
    _bahan.clear()
    _skala_asli.clear()
    GERAK.clear()
    for k in _panggung:
        if k == "interior":
            _panggung[k] = False
        elif k == "suasana":
            _panggung[k] = "siang"
        elif k == "transisi_kabut":
            _panggung[k] = []
        else:
            _panggung[k] = None
    for nama_mod, nama_fn in (
        ("aset.lookdev", "mulai_lookdev"),
        ("lookdev", "mulai_lookdev"),
        ("aset.impor", "mulai_impor"),
        ("impor", "mulai_impor"),
    ):
        mod = sys.modules.get(nama_mod)
        if mod is not None and hasattr(mod, nama_fn):
            getattr(mod, nama_fn)()


def rencana():
    return _rencana


def pakai_stylized():
    return _rencana.get("lookdev") in ("stylized", "anime", "matte")


def pakai_anime():
    """Jalur Diorama Soft-PBR. `matte` adalah varian `anime` (palet kalem, tekstur berbintik, kontras lembut)."""
    return _rencana.get("lookdev") in ("anime", "matte")


def pakai_matte():
    return _rencana.get("lookdev") == "matte"


def matahari():
    return _panggung["sun"]


def kamera_aktif():
    return _panggung["kamera"]


def target_kamera():
    return _panggung["target"]


def daftar_lampu_lookdev(fill, rim):
    _panggung["fill"] = fill
    _panggung["rim"] = rim


def transisi_kabut():
    return list(_panggung.get("transisi_kabut") or ())


def pakai_lingkungan():
    """False saat merender prop transparan: hanya bendanya yang dibangun."""
    return not _rencana.get("transparan", False)


# ---------- warna dan bahan ----------


def _linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def warna(hexs):
    h = hexs.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return (_linear(r), _linear(g), _linear(b), 1.0)


def _nama_emisi(bsdf):
    return "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"


def bahan(hexs, emisi=0.0, unik=False):
    kunci = ("matte", hexs, emisi)
    if not unik and kunci in _bahan:
        return _bahan[kunci]
    m = bpy.data.materials.new(f"w{hexs}{emisi}")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = warna(hexs)
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs[_nama_emisi(bsdf)].default_value = warna(hexs)
    bsdf.inputs["Emission Strength"].default_value = emisi
    if not unik:
        _bahan[kunci] = m
    return m


def bahan_tembus(hexs, alfa=0.45, emisi=0.0, unik=False):
    kunci = ("tembus", hexs, alfa, emisi)
    if not unik and kunci in _bahan:
        return _bahan[kunci]
    m = bahan(hexs, emisi, unik=True)
    m.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = alfa
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    elif hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    if not unik:
        _bahan[kunci] = m
    return m


def bahan_logam(hexs, kasar=0.35, logam=0.75, unik=False):
    kunci = ("logam", hexs, kasar, logam)
    if not unik and kunci in _bahan:
        return _bahan[kunci]
    m = bahan(hexs, 0.0, unik=True)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = kasar
    bsdf.inputs["Metallic"].default_value = logam
    if not unik:
        _bahan[kunci] = m
    return m


# ---------- bentuk ----------


def _aktif(nama, hexs, emisi=0.0, bahan_obj=None):
    o = bpy.context.active_object
    o.name = nama
    o.data.materials.append(bahan_obj if bahan_obj is not None else bahan(hexs, emisi))
    return o


def kotak(nama, posisi, ukuran, hexs, emisi=0.0, bevel=True, bahan_obj=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=posisi)
    o = bpy.context.active_object
    o.name = nama
    o.scale = ukuran
    if bevel:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width = min(0.03, min(ukuran) * 0.3)
        mod.segments = 2
    o.data.materials.append(bahan_obj if bahan_obj is not None else bahan(hexs, emisi))
    return o


def kotak_lentur(nama, posisi, ukuran, hexs, segmen=12, sumbu="X", bahan_obj=None):
    """Balok dengan cincin subdivisi sepanjang `sumbu` agar deformasi BEND/TWIST melengkung halus."""
    sx, sy, sz = ukuran
    bm = bmesh.new()
    idx = "XYZ".index(sumbu)
    cincin = []
    for i in range(segmen + 1):
        t = -0.5 + i / segmen
        if idx == 0:
            titik = [(t * sx, -sy / 2, -sz / 2), (t * sx, sy / 2, -sz / 2), (t * sx, sy / 2, sz / 2), (t * sx, -sy / 2, sz / 2)]
        elif idx == 1:
            titik = [(-sx / 2, t * sy, -sz / 2), (sx / 2, t * sy, -sz / 2), (sx / 2, t * sy, sz / 2), (-sx / 2, t * sy, sz / 2)]
        else:
            titik = [(-sx / 2, -sy / 2, t * sz), (sx / 2, -sy / 2, t * sz), (sx / 2, sy / 2, t * sz), (-sx / 2, sy / 2, t * sz)]
        cincin.append([bm.verts.new(p) for p in titik])
    bm.faces.new(list(reversed(cincin[0])))
    for a, b in zip(cincin, cincin[1:]):
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new([a[k], a[k2], b[k2], b[k]])
    bm.faces.new(cincin[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nama)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(nama, mesh)
    o.location = posisi
    o.data.materials.append(bahan_obj if bahan_obj is not None else bahan(hexs))
    bpy.context.collection.objects.link(o)
    return o


def bidang(nama, posisi, ukuran, hexs, subdivisi=0, bahan_obj=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=posisi)
    o = bpy.context.active_object
    o.scale = (ukuran[0], ukuran[1], 1.0)
    if subdivisi > 0:
        mod = o.modifiers.new("sub", "SUBSURF")
        mod.subdivision_type = "SIMPLE"
        mod.levels = subdivisi
        mod.render_levels = subdivisi
    return _aktif(nama, hexs, bahan_obj=bahan_obj)


def bola(nama, posisi, radius, hexs, emisi=0.0, subdivisi=2, bahan_obj=None, halus=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisi, radius=radius, location=posisi)
    o = _aktif(nama, hexs, emisi, bahan_obj=bahan_obj)
    if (pakai_anime() and subdivisi >= 2) if halus is None else bool(halus):
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def silinder(nama, posisi, radius, tinggi, hexs, emisi=0.0, rotasi=(0, 0, 0), sisi=12, bahan_obj=None, halus=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sisi, radius=radius, depth=tinggi, location=posisi, rotation=rotasi)
    o = _aktif(nama, hexs, emisi, bahan_obj=bahan_obj)
    if (pakai_anime() and sisi >= 10) if halus is None else bool(halus):
        for p in o.data.polygons:
            p.use_smooth = abs(p.normal.z) < 0.85
    return o


def silinder_antara(nama, a, b, radius, hexs, sisi=10, bahan_obj=None):
    """Silinder lurus yang menghubungkan langsung titik 3D `a` ke `b` (kabel, rangka baja, pipa)."""
    va, vb = Vector(a), Vector(b)
    d = vb - va
    panjang = d.length
    if panjang < 1e-6:
        return kosong(a)
    tengah = (va + vb) * 0.5
    rot = d.to_track_quat("Z", "Y").to_euler()
    return silinder(nama, tuple(tengah), radius, panjang, hexs, rotasi=tuple(rot), sisi=sisi, bahan_obj=bahan_obj)


def kerucut(nama, posisi, radius, tinggi, hexs, emisi=0.0, rotasi=(0, 0, 0), bahan_obj=None, sisi=12, halus=None):
    bpy.ops.mesh.primitive_cone_add(vertices=sisi, radius1=radius, depth=tinggi, location=posisi, rotation=rotasi)
    o = _aktif(nama, hexs, emisi, bahan_obj=bahan_obj)
    if (pakai_anime() and sisi >= 12) if halus is None else bool(halus):
        for p in o.data.polygons:
            p.use_smooth = abs(p.normal.z) < 0.85
    return o


def kosong(posisi):
    bpy.ops.object.empty_add(location=posisi)
    return bpy.context.active_object


def ke_induk(o, induk):
    o.parent = induk
    o.matrix_parent_inverse = induk.matrix_world.inverted()


def engsel(o, pivot):
    """Parent objek ke empty di titik putar, lalu kembalikan empty itu."""
    e = kosong(pivot)
    ke_induk(o, e)
    return e


def panah(nama, hexs, skala=1.0, emisi=0.35):
    """Panah ramping menghadap +X dengan titik asal di tengah."""
    induk = kosong((0, 0, 0))
    induk.name = nama
    samping = (0, math.radians(90), 0)
    batang = silinder(
        f"{nama}-batang",
        (-0.13 * skala, 0, 0),
        0.036 * skala,
        0.46 * skala,
        hexs,
        emisi,
        samping,
        sisi=16,
        halus=True,
    )
    ujung = kerucut(f"{nama}-ujung", (0.21 * skala, 0, 0), 0.105 * skala, 0.28 * skala, hexs, emisi, samping)
    for p in ujung.data.polygons:
        p.use_smooth = abs(p.normal.z) < 0.85
    for bagian in (batang, ujung):
        if hasattr(bagian, "visible_shadow"):
            bagian.visible_shadow = False
        ke_induk(bagian, induk)
    return induk


# ---------- keyframe ----------


def fcurves_objek(o):
    """Ambil daftar fcurve objek untuk Blender 5.x (layered action) maupun Blender 4.x."""
    anim = getattr(o, "animation_data", None)
    action = getattr(anim, "action", None)
    if action is None:
        return []
    if hasattr(action, "fcurves"):
        return list(action.fcurves)
    hasil = []
    slot = getattr(anim, "action_slot", None)
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            cb = strip.channelbag(slot) if slot is not None else None
            if cb is not None:
                hasil.extend(cb.fcurves)
    return hasil


def atur_interpolasi(o, gaya="BEZIER"):
    for fc in fcurves_objek(o):
        for kp in fc.keyframe_points:
            kp.interpolation = gaya


_GAYA_KEYFRAME = {
    "snappy": ("QUART", "EASE_OUT", None),
    "membal": ("BACK", "EASE_OUT", 1.15),
    "berat": ("QUAD", "EASE_IN_OUT", None),
    "linear": ("LINEAR", "AUTO", None),
    "halus": ("BEZIER", "AUTO", None),
    "whip": ("QUINT", "EASE_IN_OUT", None),
}


def _setel_kp_gaya(kp, interp, easing, back):
    kp.interpolation = interp
    if interp not in ("BEZIER", "LINEAR", "CONSTANT"):
        kp.easing = easing
    if back is not None and hasattr(kp, "back"):
        kp.back = back


def _atur_gaya_keyframe(o, jalur, frame_target, gaya):
    interp, easing, back = _GAYA_KEYFRAME.get(gaya, ("BEZIER", "AUTO", None))
    for fc in fcurves_objek(o):
        if fc.data_path != jalur:
            continue
        for kp in fc.keyframe_points:
            if abs(kp.co.x - frame_target) < 0.5:
                _setel_kp_gaya(kp, interp, easing, back)


def ubah(o, jalur, nilai, mulai_f, selesai_f, gaya=None):
    """Dari nilai saat `mulai_f` ke `nilai` saat `selesai_f`, jadi gerak berurutan saling menyambung."""
    bpy.context.scene.frame_set(mulai_f)
    o.keyframe_insert(jalur, frame=mulai_f)
    setattr(o, jalur, nilai)
    o.keyframe_insert(jalur, frame=selesai_f)
    mode = gaya or ("snappy" if pakai_anime() else None)
    if mode is not None:
        _atur_gaya_keyframe(o, jalur, mulai_f, mode)


def sembunyi(o):
    """Objek tidak terlihat sampai `tampil` dipanggil oleh geraknya."""
    _skala_asli[o.name] = tuple(o.scale)
    o.scale = (0.001, 0.001, 0.001)
    o.keyframe_insert("scale", frame=0)


def tampil(o, frame):
    o.keyframe_insert("scale", frame=max(0, frame - 1))
    o.scale = _skala_asli[o.name]
    o.keyframe_insert("scale", frame=frame)


def tampil_pop(o, frame, durasi=8):
    """Muncul dengan overshoot singkat (0.001 -> 1.12x -> asli), khas komponen baru yang dipasang."""
    asli = _skala_asli.get(o.name, tuple(o.scale))
    puncak = frame + max(2, round(durasi * 0.65))
    o.scale = (0.001, 0.001, 0.001)
    o.keyframe_insert("scale", frame=max(0, frame - 1))
    o.scale = tuple(s * 1.12 for s in asli)
    o.keyframe_insert("scale", frame=puncak)
    o.scale = asli
    o.keyframe_insert("scale", frame=frame + durasi)


def sembunyi_di(o, frame):
    """Sembunyikan objek mulai `frame` (mis. saat versi primitif diganti solusi baru)."""
    bpy.context.scene.frame_set(max(0, frame - 1))
    o.keyframe_insert("scale", frame=max(0, frame - 1))
    o.scale = (0.001, 0.001, 0.001)
    o.keyframe_insert("scale", frame=frame)


# ---------- lampu, dunia, kamera, render ----------


def lampu(interior, suasana="siang"):
    if pakai_anime():
        from aset.lookdev import palet_diorama

        palet = palet_diorama(suasana)
        rot = tuple(math.radians(r) for r in palet["sun_rot"])
        energi, w_sun, sudut = palet["sun_energi"], palet["sun_warna"], 4.5
    else:
        spec = SUASANA.get(suasana, SUASANA["siang"])
        rot = tuple(math.radians(r) for r in spec["rotasi"])
        energi, w_sun, sudut = spec["energi"], spec["warna"], spec["sudut"]
    bpy.ops.object.light_add(type="SUN", rotation=rot)
    sun_obj = bpy.context.active_object
    sun = sun_obj.data
    sun.energy = energi
    sun.color = w_sun
    sun.angle = math.radians(sudut)
    _panggung["sun"] = sun_obj
    _panggung["interior"] = bool(interior)
    _panggung["suasana"] = suasana
    if not interior:
        return
    bpy.ops.object.light_add(type="AREA", location=(1.5, 3.6, 1.8), rotation=(math.radians(-90), 0, 0))
    area = bpy.context.active_object.data
    area.energy = 80
    area.size = 1.5
    area.color = (0.85, 0.93, 1.0)


def lampu_sorot(nama, posisi, lihat, energi=400, hexs="#FFF8E7", sudut=55, lembut=0.45):
    """Tambahkan lampu SPOT yang diarahkan ke `lihat` (mis. lampu stadion atau sorotan malam)."""
    target = kosong(lihat)
    target.name = f"{nama}-target"
    bpy.ops.object.light_add(type="SPOT", location=posisi)
    o = bpy.context.active_object
    o.name = nama
    o.data.energy = energi
    o.data.color = warna(hexs)[:3]
    o.data.spot_size = math.radians(sudut)
    o.data.spot_blend = lembut
    c = o.constraints.new("TRACK_TO")
    c.target = target
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return o


def dunia(langit, kekuatan):
    w = bpy.data.worlds.new("dunia")
    w.use_nodes = True
    bpy.context.scene.world = w
    if pakai_anime() and pakai_lingkungan():
        from aset.lookdev import bangun_dunia_anime

        _panggung["dunia"] = bangun_dunia_anime(
            w,
            suasana=_panggung.get("suasana") or _rencana.get("suasana", "siang"),
            interior=bool(_panggung.get("interior", False)),
        )
        return
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = kekuatan
    if isinstance(langit, (list, tuple)) and len(langit) == 2:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value = -0.05
        mr.inputs["From Max"].default_value = 0.42
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        rgba_in = [i for i in mix.inputs if i.type == "RGBA"]
        rgba_out = next(o for o in mix.outputs if o.type == "RGBA")
        rgba_in[0].default_value = warna(langit[0])
        rgba_in[1].default_value = warna(langit[1])
        nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mix.inputs[0])
        nt.links.new(rgba_out, bg.inputs["Color"])
        _panggung["dunia"] = {"bg": bg, "bawah": rgba_in[0], "atas": rgba_in[1]}
    else:
        bg.inputs["Color"].default_value = warna(langit)
        _panggung["dunia"] = {"bg": bg}


def ubah_suasana(suasana_akhir, mulai_f, selesai_f, langit_akhir=None):
    """Animasikan transisi matahari, 3-point lookdev (jika aktif), dan langit ke `suasana_akhir`."""
    anime = pakai_anime()
    if anime:
        from aset.lookdev import palet_diorama

        palet = palet_diorama(suasana_akhir)
        energi_sun, warna_sun = palet["sun_energi"], palet["sun_warna"]
    else:
        spec = SUASANA[suasana_akhir]
        energi_sun, warna_sun = spec["energi"], spec["warna"]
    sun_obj = _panggung["sun"]
    if sun_obj is not None:
        sun = sun_obj.data
        sun.keyframe_insert("energy", frame=mulai_f)
        sun.keyframe_insert("color", frame=mulai_f)
        sun.energy = energi_sun
        sun.color = warna_sun
        sun.keyframe_insert("energy", frame=selesai_f)
        sun.keyframe_insert("color", frame=selesai_f)
    if anime:
        interior = bool(_panggung.get("interior", False))
        spec_lampu = {
            "fill": (18.0 if suasana_akhir == "malam" else (110.0 if interior else 52.0), palet["amb_warna"]),
            "rim": (65.0 if suasana_akhir == "malam" else 145.0, palet["sun_warna"]),
        }
        for kunci, (en_baru, wr_baru) in spec_lampu.items():
            lampu_obj = _panggung.get(kunci)
            if lampu_obj is not None:
                ld = lampu_obj.data
                ld.keyframe_insert("energy", frame=mulai_f)
                ld.keyframe_insert("color", frame=mulai_f)
                ld.energy = en_baru
                ld.color = wr_baru
                ld.keyframe_insert("energy", frame=selesai_f)
                ld.keyframe_insert("color", frame=selesai_f)
    else:
        for kunci, k_energi, k_warna in (
            ("fill", "fill_energi", "fill_warna"),
            ("rim", "rim_energi", "rim_warna"),
        ):
            lampu_obj = _panggung.get(kunci)
            if lampu_obj is not None and k_energi in spec:
                ld = lampu_obj.data
                ld.keyframe_insert("energy", frame=mulai_f)
                ld.keyframe_insert("color", frame=mulai_f)
                ld.energy = spec[k_energi]
                ld.color = spec[k_warna]
                ld.keyframe_insert("energy", frame=selesai_f)
                ld.keyframe_insert("color", frame=selesai_f)
    d = _panggung["dunia"]
    if d is None:
        return
    if anime:
        if "ramp" not in d:
            return
        amb_kuat = 0.56 if _panggung.get("interior", False) else palet["amb_kuat"]
        amb_w = palet["amb_warna"]
        kuat = d["bg"].inputs["Strength"]
        col = d["bg"].inputs["Color"]
        kuat.keyframe_insert("default_value", frame=mulai_f)
        col.keyframe_insert("default_value", frame=mulai_f)
        kuat.default_value = amb_kuat
        col.default_value = (amb_w[0], amb_w[1], amb_w[2], 1.0)
        kuat.keyframe_insert("default_value", frame=selesai_f)
        col.keyframe_insert("default_value", frame=selesai_f)
        if isinstance(langit_akhir, (list, tuple)) and len(langit_akhir) == 3:
            target_langit = langit_akhir
        elif isinstance(langit_akhir, (list, tuple)) and len(langit_akhir) == 2:
            target_langit = (langit_akhir[0], langit_akhir[0], langit_akhir[1])
        elif isinstance(langit_akhir, str):
            target_langit = (langit_akhir, langit_akhir, langit_akhir)
        else:
            target_langit = palet["langit"]
        for el, hex_w in zip(d["ramp"].color_ramp.elements, target_langit):
            el.keyframe_insert("color", frame=mulai_f)
            el.color = warna(hex_w)
            el.keyframe_insert("color", frame=selesai_f)
        _panggung["transisi_kabut"].append((mulai_f, selesai_f, target_langit[0]))
        return
    kuat = d["bg"].inputs["Strength"]
    kuat.keyframe_insert("default_value", frame=mulai_f)
    kuat.default_value = spec["langit"]
    kuat.keyframe_insert("default_value", frame=selesai_f)
    if langit_akhir is None:
        return
    if "bawah" in d and isinstance(langit_akhir, (list, tuple)) and len(langit_akhir) == 2:
        for kunci, hex_w in (("bawah", langit_akhir[0]), ("atas", langit_akhir[1])):
            d[kunci].keyframe_insert("default_value", frame=mulai_f)
            d[kunci].default_value = warna(hex_w)
            d[kunci].keyframe_insert("default_value", frame=selesai_f)
    elif isinstance(langit_akhir, str):
        c = d["bg"].inputs["Color"]
        c.keyframe_insert("default_value", frame=mulai_f)
        c.default_value = warna(langit_akhir)
        c.keyframe_insert("default_value", frame=selesai_f)


def _rentang_cam(nilai, bawaan=0.0):
    if isinstance(nilai, (list, tuple)) and len(nilai) == 2:
        return float(nilai[0]), float(nilai[1])
    v = float(bawaan if nilai is None else nilai)
    return v, v


def _titik_orbit(orbit, t):
    p0 = orbit["pusat"]
    p1 = orbit.get("pusat_ke", p0)
    cx = p0[0] + (p1[0] - p0[0]) * t
    cy = p0[1] + (p1[1] - p0[1]) * t
    cz = p0[2] + (p1[2] - p0[2]) * t
    r0, r1 = _rentang_cam(orbit.get("radius"), 8.0)
    a0, a1 = _rentang_cam(orbit.get("sudut"), 0.0)
    e0, e1 = _rentang_cam(orbit.get("elevasi"), 12.0)
    rad = r0 + (r1 - r0) * t
    az = math.radians(a0 + (a1 - a0) * t)
    # Clamp elevasi ke +-82 derajat agar TRACK_TO tetap stabil tanpa gimbal flip di top-down.
    el_deg = max(-82.0, min(82.0, e0 + (e1 - e0) * t))
    el = math.radians(el_deg)
    horiz = rad * math.cos(el)
    pos = (cx + horiz * math.sin(az), cy - horiz * math.cos(az), cz + rad * math.sin(el))
    return pos, (cx, cy, cz)


def _ease_fraksi(t, gaya):
    if gaya == "snappy":
        return 1.0 - (1.0 - t) ** 4
    if gaya == "berat":
        return 2.0 * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 2) * 0.5
    if gaya == "whip":
        return 16.0 * (t**5) if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 5) * 0.5
    return t


def _terapkan_gaya_kamera(obj, gaya, jalur=None):
    if not gaya:
        return
    interp, easing, back = _GAYA_KEYFRAME.get(gaya, ("BEZIER", "AUTO", None))
    for fc in fcurves_objek(obj):
        if jalur is not None and fc.data_path != jalur:
            continue
        for kp in fc.keyframe_points:
            _setel_kp_gaya(kp, interp, easing, back)


def _key_rentang(obj, jalur, v0, v1, f_mulai, f_selesai, akhir, gaya):
    if f_mulai > 0:
        setattr(obj, jalur, v0)
        obj.keyframe_insert(jalur, frame=0)
        _atur_gaya_keyframe(obj, jalur, 0, "linear")
    setattr(obj, jalur, v0)
    obj.keyframe_insert(jalur, frame=f_mulai)
    setattr(obj, jalur, v1)
    obj.keyframe_insert(jalur, frame=f_selesai)
    if gaya:
        _atur_gaya_keyframe(obj, jalur, f_mulai, gaya)
    if f_selesai < akhir:
        setattr(obj, jalur, v1)
        obj.keyframe_insert(jalur, frame=akhir)
        _atur_gaya_keyframe(obj, jalur, f_selesai, "linear")


def kamera(spec, frame_akhir):
    orbit = spec.get("orbit")
    jalur = spec.get("jalur")
    gaya_cam = spec.get("gaya_kamera")
    rentang = spec.get("rentang")
    akhir = max(1, frame_akhir - 1)
    l0, l1 = _rentang_cam(spec.get("lensa"), 30.0)
    t0, t1 = (float(rentang[0]), float(rentang[1])) if rentang else (0.0, 1.0)
    f_mulai = max(0, min(akhir - 1, round(t0 * akhir))) if frame_akhir > 1 else 0
    f_selesai = max(f_mulai + 1, min(akhir, round(t1 * akhir))) if frame_akhir > 1 else 0
    orbit_eased = bool(orbit and not jalur and gaya_cam in ("snappy", "berat", "whip"))

    if orbit and not jalur:
        min_langkah = 21 if orbit_eased else 2
        langkah = max(min_langkah, int(orbit.get("langkah", 9)))
        if frame_akhir > 1:
            langkah = max(2, min(langkah, f_selesai - f_mulai + 1))
        jalur = []
        for i in range(langkah):
            u = i / (langkah - 1)
            u_samp = _ease_fraksi(u, gaya_cam) if orbit_eased else u
            fraksi = (f_mulai + (f_selesai - f_mulai) * u) / akhir if frame_akhir > 1 else 0.0
            pos, pusat = _titik_orbit(orbit, u_samp)
            titik = {"fraksi": fraksi, "posisi": pos, "lihat": pusat}
            if abs(l1 - l0) > 1e-4:
                titik["lensa"] = l0 + (l1 - l0) * u_samp
            jalur.append(titik)
        if frame_akhir > 1 and f_mulai > 0:
            jalur.insert(0, {**jalur[0], "fraksi": 0.0, "gaya": "linear"})
        if frame_akhir > 1 and f_selesai < akhir:
            akhir_pt = {**jalur[-1], "fraksi": 1.0}
            jalur[-1]["gaya"] = "linear"
            jalur.append(akhir_pt)

    ada_lihat_jalur = bool(jalur and any("lihat" in pt for pt in jalur))
    ada_lensa_jalur = bool(jalur and any("lensa" in pt for pt in jalur))
    ada_roll_jalur = bool(jalur and any("roll" in pt for pt in jalur))
    lihat_awal = jalur[0].get("lihat", spec.get("lihat", (0, 0, 0))) if jalur else spec["lihat"]
    dari_awal = jalur[0]["posisi"] if jalur else spec["dari"]
    target = kosong(lihat_awal)

    roll_spec = spec.get("roll")
    if roll_spec is not None or ada_roll_jalur:
        rig = kosong(dari_awal)
        rig.name = "kamera-rig"
        bpy.ops.object.camera_add(location=(0, 0, 0))
        cam = bpy.context.active_object
        cam.parent = rig
        cam.matrix_parent_inverse.identity()
        gerak_obj = rig
    else:
        bpy.ops.object.camera_add(location=dari_awal)
        cam = bpy.context.active_object
        gerak_obj = cam

    cam.data.lens = float(jalur[0].get("lensa", l0)) if jalur else l0
    c = gerak_obj.constraints.new("TRACK_TO")
    c.target = target
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"

    r_awal = (
        float(jalur[0]["roll"])
        if (jalur and "roll" in jalur[0])
        else (_rentang_cam(roll_spec)[0] if roll_spec is not None else 0.0)
    )
    if roll_spec is not None or ada_roll_jalur:
        cam.rotation_euler = (0.0, 0.0, math.radians(r_awal))

    if frame_akhir <= 1:
        gerak_obj.location = dari_awal
        target.location = lihat_awal
        cam.data.lens = float(jalur[0].get("lensa", l0)) if jalur else l0
    elif jalur:
        lihat_kini = tuple(lihat_awal)
        lensa_kini = float(jalur[0].get("lensa", l0))
        roll_kini = r_awal
        for pt in jalur:
            f = round(pt["fraksi"] * akhir)
            gerak_obj.location = pt["posisi"]
            gerak_obj.keyframe_insert("location", frame=f)
            if "lihat" in pt:
                lihat_kini = tuple(pt["lihat"])
            if ada_lihat_jalur:
                target.location = lihat_kini
                target.keyframe_insert("location", frame=f)
            if "lensa" in pt:
                lensa_kini = float(pt["lensa"])
            if ada_lensa_jalur:
                cam.data.lens = lensa_kini
                cam.data.keyframe_insert("lens", frame=f)
            if "roll" in pt:
                roll_kini = float(pt["roll"])
            if ada_roll_jalur:
                cam.rotation_euler = (0.0, 0.0, math.radians(roll_kini))
                cam.keyframe_insert("rotation_euler", frame=f)
        if not ada_lensa_jalur and abs(l1 - l0) > 1e-4:
            _key_rentang(cam.data, "lens", l0, l1, f_mulai, f_selesai, akhir, gaya_cam)
        if roll_spec is not None and not ada_roll_jalur:
            r0, r1 = _rentang_cam(roll_spec)
            if abs(r1 - r0) > 1e-4:
                _key_rentang(
                    cam,
                    "rotation_euler",
                    (0.0, 0.0, math.radians(r0)),
                    (0.0, 0.0, math.radians(r1)),
                    f_mulai,
                    f_selesai,
                    akhir,
                    gaya_cam,
                )
        gaya_jalur = "linear" if orbit_eased else gaya_cam
        objek_jalur = [(gerak_obj, "location")]
        if ada_lihat_jalur:
            objek_jalur.append((target, "location"))
        if ada_lensa_jalur:
            objek_jalur.append((cam.data, "lens"))
        if ada_roll_jalur:
            objek_jalur.append((cam, "rotation_euler"))
        if gaya_jalur:
            for obj_k, jalur_k in objek_jalur:
                _terapkan_gaya_kamera(obj_k, gaya_jalur, jalur_k)
        for pt in jalur:
            g_pt = pt.get("gaya")
            if not g_pt:
                continue
            f = round(pt["fraksi"] * akhir)
            for obj_k, jalur_k in objek_jalur:
                _atur_gaya_keyframe(obj_k, jalur_k, f, g_pt)
    else:
        _key_rentang(gerak_obj, "location", tuple(spec["dari"]), tuple(spec["ke"]), f_mulai, f_selesai, akhir, gaya_cam)
        if "lihat_ke" in spec:
            _key_rentang(target, "location", tuple(spec["lihat"]), tuple(spec["lihat_ke"]), f_mulai, f_selesai, akhir, gaya_cam)
        if abs(l1 - l0) > 1e-4:
            _key_rentang(cam.data, "lens", l0, l1, f_mulai, f_selesai, akhir, gaya_cam)
        if roll_spec is not None:
            r0, r1 = _rentang_cam(roll_spec)
            if abs(r1 - r0) > 1e-4:
                _key_rentang(
                    cam,
                    "rotation_euler",
                    (0.0, 0.0, math.radians(r0)),
                    (0.0, 0.0, math.radians(r1)),
                    f_mulai,
                    f_selesai,
                    akhir,
                    gaya_cam,
                )

    dof = spec.get("dof")
    if dof:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_object = target
        cam.data.dof.aperture_fstop = float(dof)
    if pakai_anime() and frame_akhir > 1 and pakai_lingkungan() and spec.get("napas", True):
        if not fcurves_objek(target):
            target.keyframe_insert("location", frame=0)
        for fc in fcurves_objek(target):
            if fc.data_path == "location" and fc.array_index in (0, 2):
                mod = fc.modifiers.new(type="NOISE")
                mod.strength = 0.016
                mod.scale = 45.0
                mod.phase = 1.7 * (fc.array_index + 1)
    bpy.context.scene.camera = cam
    _panggung["kamera"] = cam
    _panggung["target"] = target


def atur_render(folder, uji):
    s = bpy.context.scene
    r = _rencana
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            s.render.engine = engine
            break
        except TypeError:
            continue
    stylized = pakai_stylized()
    anime = pakai_anime()
    if stylized:
        if hasattr(s.eevee, "use_raytracing"):
            s.eevee.use_raytracing = not anime
        if hasattr(s.eevee, "use_fast_gi"):
            s.eevee.use_fast_gi = not anime
    if hasattr(s.eevee, "taa_render_samples"):
        s.eevee.taa_render_samples = 8 if uji else 32
    if hasattr(s.eevee, "use_gtao"):
        s.eevee.use_gtao = True
    try:
        s.view_settings.view_transform = "AgX" if stylized else "Standard"
        if stylized:
            # AgX secara bawaan meredam midtone; kompensasi exposure +0.32 & Punchy bikin warna miniatur cerah bersih.
            s.view_settings.exposure = 0.32
            try:
                s.view_settings.look = "AgX - Punchy"
            except TypeError:
                s.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    s.render.resolution_x = r["lebar"]
    s.render.resolution_y = r["tinggi"]
    s.render.resolution_percentage = 30 if uji else 100
    s.render.fps = r["fps"]
    s.frame_start = 0
    s.frame_end = r["frame_akhir"] - 1
    # Uji `sekilas`: cukup 3 frame (awal, tengah, akhir) untuk mencoba framing kamera.
    s.frame_step = (max(1, (r["frame_akhir"] - 1) // 2) if r.get("sekilas") else 15) if uji else 1
    s.frame_set(0)
    s.render.image_settings.file_format = "PNG"
    s.render.film_transparent = bool(r["transparan"])
    s.render.image_settings.color_mode = "RGBA" if r["transparan"] else "RGB"
    os.makedirs(folder, exist_ok=True)
    s.render.filepath = os.path.join(folder, "#####")
    if anime:
        from aset.lookdev import terapkan_panggung_anime

        terapkan_panggung_anime(
            suasana=_panggung.get("suasana") or r.get("suasana", "siang"),
            interior=bool(_panggung.get("interior", False)),
            uji=uji,
        )
    pakai_mb = bool(r.get("kamera", {}).get("motion_blur")) or (anime and os.environ.get("MOTION_BLUR_3D", "0") == "1")
    if not uji and r["frame_akhir"] > 1 and pakai_mb:
        s.render.use_motion_blur = True
        s.render.motion_blur_shutter = 0.35
