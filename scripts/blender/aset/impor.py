# Loader aset 3D hybrid (.glb / .gltf / .blend) dari folder assets/3d/.
# Memungkinkan set Python menata objek hero & props bermodel rapi (bukan membangun dari kubus),
# dan file di assets/3d/ bisa ditimpa kapan saja dengan aset Kenney/Quaternius/custom tanpa ubah kode.

import colorsys
import math
import os

import bpy
from mathutils import Vector

ROOT_ASET = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "3d"))

# Tinggi target dunia nyata (meter) mengacu maskot.glb = 1.74 m untuk aset legacy berskala campuran.
TINGGI_NYATA = {
    "kucing.glb": 0.35,
    "rumput-daun.glb": 0.34,
    "pot-tanaman.glb": 0.58,
    "batu.glb": 0.75,
    "perahu.glb": 1.35,
    "mobil.glb": 1.50,
    "taksi.glb": 1.55,
    "motor.glb": 1.45,
    "ambulans.glb": 2.35,
    "pesawat.glb": 2.60,
    "truk.glb": 2.65,
    "ekskavator.glb": 2.90,
    "rumah.glb": 4.40,
    "kafe.glb": 5.60,
    "pohon.glb": 5.00,
    "pohon-cemara.glb": 5.60,
    "pohon-kelapa.glb": 6.00,
    "kapal.glb": 6.50,
    "kapal-layar.glb": 6.80,
    "gedung-sedang.glb": 9.50,
    "rumah-sakit.glb": 9.00,
    "kapal-pesiar.glb": 12.00,
    "gedung.glb": 16.00,
}

# Palet harmonisasi otomatis untuk material mentah Kenney Nature Kit (mengganti cyan-mint & salmon neon).
_PALET_ALAM_GLB = {
    "grass": ("#63A140", 0.82, 0.0),
    "leafsgreen": ("#5A9C3D", 0.80, 0.0),
    "leafsdark": ("#3D783B", 0.82, 0.0),
    "woodbark": ("#865C3E", 0.86, 0.0),
    "woodbarkdark": ("#724D33", 0.88, 0.0),
    "woodinner": ("#CFA87C", 0.78, 0.0),
    "coloryellow": ("#F2B738", 0.75, 0.0),
    "colorred": ("#D85B66", 0.75, 0.0),
}

_KENDARAAN_GLB = ("mobil", "taksi", "ambulans", "truk", "ekskavator", "motor", "pesawat")
_LAUT_GLB = ("kapal", "perahu", "pelampung", "kontainer")

_cache_glb = {}


def mulai_impor():
    _cache_glb.clear()


def _jalur(berkas):
    jalur = berkas if os.path.isabs(berkas) else os.path.join(ROOT_ASET, berkas)
    if not os.path.exists(jalur):
        raise FileNotFoundError(f"Aset 3D tidak ditemukan: {jalur}")
    return jalur


def _bungkus_dan_normalkan(nama, objek_baru, posisi, skala, rotasi_derajat, alas_nol=True):
    bpy.ops.object.empty_add(location=(0, 0, 0))
    induk = bpy.context.active_object
    induk.name = nama

    # Pilih hanya objek akar agar hirarki internal (mis. armature/rig) tetap utuh.
    set_baru = set(objek_baru)
    akar = [o for o in objek_baru if o.parent is None or o.parent not in set_baru]
    for o in akar:
        o.parent = induk
        o.matrix_parent_inverse = induk.matrix_world.inverted()

    if alas_nol:
        bpy.context.view_layer.update()
        mesh_obj = [o for o in objek_baru if o.type == "MESH"]
        if mesh_obj:
            pakai_eval = any(o.type == "ARMATURE" for o in objek_baru)
            deps = bpy.context.evaluated_depsgraph_get() if pakai_eval else None
            sudut = []
            for o in mesh_obj:
                oe = o.evaluated_get(deps) if deps else o
                sudut.extend(oe.matrix_world @ Vector(b) for b in oe.bound_box)
            min_z = min(v.z for v in sudut)
            cx = (min(v.x for v in sudut) + max(v.x for v in sudut)) * 0.5
            cy = (min(v.y for v in sudut) + max(v.y for v in sudut)) * 0.5
            for o in akar:
                o.location.x -= cx
                o.location.y -= cy
                o.location.z -= min_z

    induk.location = posisi
    induk.scale = (skala, skala, skala) if isinstance(skala, (int, float)) else skala
    induk.rotation_euler = tuple(math.radians(r) for r in rotasi_derajat)
    return induk


def _pasang_ao_ke_objek(objek_baru, ao=0.35):
    """Suntikkan ShaderNodeAmbientOcclusion ke material Principled BSDF aset impor agar menyatu dengan look-dev."""
    if ao <= 0:
        return
    diproses = set()
    for o in objek_baru:
        if o.type != "MESH" or not o.data:
            continue
        for mat in o.data.materials:
            if mat is None or mat.name in diproses or not mat.use_nodes:
                continue
            diproses.add(mat.name)
            nt = mat.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            if bsdf is None:
                continue
            base_in = bsdf.inputs["Base Color"]
            ao_node = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao_node.samples = 8
            ao_node.inputs["Distance"].default_value = 0.65
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs[0].default_value = ao
            rgba_in = [i for i in mix.inputs if i.type == "RGBA"]
            rgba_out = next(out for out in mix.outputs if out.type == "RGBA")
            if base_in.is_linked:
                asal = base_in.links[0].from_socket
                nt.links.remove(base_in.links[0])
                nt.links.new(asal, rgba_in[0])
            else:
                rgba_in[0].default_value = tuple(base_in.default_value)
            nt.links.new(ao_node.outputs["Color"], rgba_in[1])
            nt.links.new(rgba_out, base_in)


def _warnai_ulang(objek_baru, nama_mat_kunci, hexs):
    """Ganti Base Color material tertentu pada aset impor (mis. warna bodi mobil agar variatif)."""
    from inti import warna

    target = nama_mat_kunci.lower()
    w = warna(hexs)
    for o in objek_baru:
        if o.type != "MESH" or not o.data:
            continue
        for i, mat in enumerate(o.data.materials):
            if mat is None or target not in mat.name.lower():
                continue
            salin = mat.copy()
            o.data.materials[i] = salin
            if not salin.use_nodes:
                continue
            nt = salin.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            if bsdf is None:
                continue
            base_in = bsdf.inputs["Base Color"]
            if base_in.is_linked and base_in.links[0].from_node.bl_idname == "ShaderNodeMix":
                rgba_in = [inp for inp in base_in.links[0].from_node.inputs if inp.type == "RGBA"]
                if rgba_in:
                    rgba_in[0].default_value = w
            else:
                base_in.default_value = w


def siapkan_idle_armature(arm, frame_akhir=600):
    """Pastikan loop NLA 'Dasar' (Idle) aktif hingga `frame_akhir` tanpa me-mute track aksi lain."""
    if arm.type != "ARMATURE":
        return None
    ad = arm.animation_data or arm.animation_data_create()
    idle = next(
        (
            a
            for a in ([ad.action] + [s.action for t in ad.nla_tracks for s in t.strips])
            if a and a.name.split(".")[0].lower() == "idle"
        ),
        None,
    )
    if idle is None:
        return None
    ad.action = None
    tr = ad.nla_tracks.get("Dasar")
    if tr is None:
        for t in ad.nla_tracks:
            t.mute = True
        tr = ad.nla_tracks.new()
        tr.name = "Dasar"
        st = tr.strips.new("Idle", 0, idle)
        if getattr(idle, "slots", None):
            st.action_slot = idle.slots[0]
        st.extrapolation = "HOLD"
    else:
        st = tr.strips[0]
    dur_idle = max(1.0, float(idle.frame_range[1] - idle.frame_range[0]))
    st.repeat = max(1.0, float(frame_akhir + 30) / dur_idle)
    return tr


def _siapkan_idle_armature(objek_baru):
    """Aktifkan loop NLA 'Idle' bawaan armature (bila ada) agar aset statis tidak membeku di T-pose."""
    for arm in objek_baru:
        if arm.type == "ARMATURE" and arm.animation_data:
            siapkan_idle_armature(arm)


def _profil_kasar_glb(nama_berkas):
    dasar = os.path.splitext(os.path.basename(nama_berkas))[0].lower()
    if any(dasar.startswith(k) for k in _KENDARAAN_GLB):
        return 0.34, 0.58
    if any(dasar.startswith(k) for k in _LAUT_GLB):
        return 0.44, 0.52
    if dasar == "gedung":
        return 0.38, 0.60
    return 0.76, 0.40


def _harmonisasi_material_glb(objek_baru, berkas):
    """Selaraskan palet & roughness aset GLB Kenney agar menyatu dengan diorama (dan perbaiki metallic=1.0 pada maskot.glb)."""
    from inti import warna

    nama_berkas = os.path.basename(berkas).lower()
    if nama_berkas == "maskot.glb":
        for o in objek_baru:
            if o.type != "MESH" or not o.data:
                continue
            for mat in o.data.materials:
                if mat is None or not mat.use_nodes or mat.node_tree is None:
                    continue
                bsdf = mat.node_tree.nodes.get("Principled BSDF")
                if bsdf is None:
                    continue
                # Pastikan kulit & baju maskot selalu non-logam matte-satin (fix glTF metallic=1.0 bawaan Kenney).
                bsdf.inputs["Metallic"].default_value = 0.0
                bsdf.inputs["Roughness"].default_value = 0.76
                if "Specular IOR Level" in bsdf.inputs:
                    bsdf.inputs["Specular IOR Level"].default_value = 0.28
        return
    adalah_batu = nama_berkas.startswith(("batu", "tebing"))
    kasar_tex, spec_tex = _profil_kasar_glb(nama_berkas)
    diproses = set()
    for o in objek_baru:
        if o.type != "MESH" or not o.data:
            continue
        for mat in o.data.materials:
            if mat is None or mat.name in diproses or not mat.use_nodes or mat.node_tree is None:
                continue
            diproses.add(mat.name)
            nt = mat.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            if bsdf is None:
                continue
            kunci_mat = mat.name.split(".")[0].lower()
            base_in = bsdf.inputs["Base Color"]
            if (kunci_mat == "dirt" or (adalah_batu and kunci_mat == "_defaultmat")) and not base_in.is_linked:
                hexs, kasar, logam = ("#7C7870", 0.88, 0.0) if adalah_batu else ("#7D5C43", 0.90, 0.0)
                base_in.default_value = warna(hexs)
                bsdf.inputs["Roughness"].default_value = kasar
                bsdf.inputs["Metallic"].default_value = logam
            elif kunci_mat in _PALET_ALAM_GLB and not base_in.is_linked:
                hexs, kasar, logam = _PALET_ALAM_GLB[kunci_mat]
                if kunci_mat in ("grass", "leafsgreen", "leafsdark"):
                    # Tambahkan gradasi puncak kena sinar matahari (Normal.Z) agar tajuk GLB tidak tampak datar.
                    w_bawah = warna("#2F5E2B" if kunci_mat == "leafsdark" else "#417A30")
                    w_atas = warna("#6AB049" if kunci_mat == "leafsdark" else "#8AC94C")
                    geo_g = nt.nodes.new("ShaderNodeNewGeometry")
                    sep_g = nt.nodes.new("ShaderNodeSeparateXYZ")
                    nt.links.new(geo_g.outputs["Normal"], sep_g.inputs["Vector"])
                    mr_g = nt.nodes.new("ShaderNodeMapRange")
                    mr_g.interpolation_type = "SMOOTHSTEP"
                    mr_g.clamp = True
                    mr_g.inputs["From Min"].default_value = -0.35
                    mr_g.inputs["From Max"].default_value = 0.80
                    nt.links.new(sep_g.outputs["Z"], mr_g.inputs["Value"])
                    mix_g = nt.nodes.new("ShaderNodeMix")
                    mix_g.data_type = "RGBA"
                    gi = [i for i in mix_g.inputs if i.type == "RGBA"]
                    go = next(out_s for out_s in mix_g.outputs if out_s.type == "RGBA")
                    gi[0].default_value = w_bawah
                    gi[1].default_value = w_atas
                    nt.links.new(mr_g.outputs["Result"], mix_g.inputs[0])
                    nt.links.new(go, base_in)
                else:
                    base_in.default_value = warna(hexs)
                bsdf.inputs["Roughness"].default_value = kasar
                bsdf.inputs["Metallic"].default_value = logam
            elif not base_in.is_linked:
                # Auto-guard HSV: tangkap material solid tak terdaftar ber-hue cyan-mint/neon mentah.
                c_lin = base_in.default_value
                sr, sg, sb = (max(0.0, min(1.0, float(c_lin[i]))) ** (1.0 / 2.2) for i in range(3))
                h, s, v = colorsys.rgb_to_hsv(sr, sg, sb)
                if 0.41 <= h <= 0.57 and s > 0.45 and not any(nama_berkas.startswith(k) for k in _KENDARAAN_GLB + _LAUT_GLB):
                    base_in.default_value = warna("#4B8938")
                    bsdf.inputs["Roughness"].default_value = 0.82
                    bsdf.inputs["Metallic"].default_value = 0.0
                elif s > 0.78 and nama_berkas.startswith(("pohon", "semak", "rumput", "batu", "tebing", "bunga", "teratai")):
                    nr, ng, nb = colorsys.hsv_to_rgb(h, 0.62, min(0.88, v))
                    base_in.default_value = (nr ** 2.2, ng ** 2.2, nb ** 2.2, 1.0)
                    bsdf.inputs["Roughness"].default_value = 0.82
                    bsdf.inputs["Metallic"].default_value = 0.0
            elif any(n.type == "TEX_IMAGE" for n in nt.nodes) and base_in.is_linked:
                if not any(n.type == "HUE_SAT" for n in nt.nodes):
                    asal = base_in.links[0].from_socket
                    nt.links.remove(base_in.links[0])
                    hsv = nt.nodes.new("ShaderNodeHueSaturation")
                    hsv.inputs["Hue"].default_value = 0.50
                    hsv.inputs["Saturation"].default_value = 1.06
                    hsv.inputs["Value"].default_value = 1.02
                    nt.links.new(asal, hsv.inputs["Color"])
                    nt.links.new(hsv.outputs["Color"], base_in)
                bsdf.inputs["Metallic"].default_value = 0.0
                if not bsdf.inputs["Roughness"].is_linked:
                    bsdf.inputs["Roughness"].default_value = kasar_tex
                if "Specular IOR Level" in bsdf.inputs:
                    bsdf.inputs["Specular IOR Level"].default_value = spec_tex


def _muat_glb_terpusat(nama, berkas, ao=0.32, warna_bodi=None, alas_nol=True, harmoni=True):
    jalur = _jalur(berkas)
    kunci = (os.path.abspath(jalur), round(float(ao), 4), warna_bodi, bool(alas_nol), bool(harmoni))
    entri = _cache_glb.get(kunci)
    if entri is not None:
        try:
            if all(m.name in bpy.data.meshes for m, _ in entri):
                bpy.ops.object.empty_add(location=(0, 0, 0))
                induk = bpy.context.active_object
                induk.name = nama
                koleksi = bpy.context.collection
                baru = []
                for idx, (mesh_data, rel_mat) in enumerate(entri):
                    o = bpy.data.objects.new(f"{nama}-m{idx}", mesh_data)
                    koleksi.objects.link(o)
                    o.parent = induk
                    o.matrix_basis = rel_mat.copy()
                    baru.append(o)
                return induk, baru
        except ReferenceError:
            pass
        _cache_glb.pop(kunci, None)

    sebelum = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=jalur)
    # Buang objek utilitas glTF (mis. bone shape Icosphere) agar tidak ikut terbungkus atau mengacaukan BBox.
    baru = [
        o
        for o in bpy.data.objects
        if o not in sebelum and not any(c.name.startswith("glTF_not_exported") for c in o.users_collection)
    ]
    if harmoni:
        _harmonisasi_material_glb(baru, berkas)
    if warna_bodi:
        _warnai_ulang(baru, "bodi", warna_bodi)
    _pasang_ao_ke_objek(baru, ao=ao)
    _siapkan_idle_armature(baru)
    induk = _bungkus_dan_normalkan(nama, baru, (0, 0, 0), 1.0, (0, 0, 0), alas_nol=alas_nol)
    if not any(o.type == "ARMATURE" for o in baru):
        bpy.context.view_layer.update()
        meshes = [(o.data, o.matrix_world.copy()) for o in baru if o.type == "MESH" and o.data is not None]
        if meshes:
            _cache_glb[kunci] = meshes
    return induk, baru


def _tinggi_mesh(objek_baru):
    mesh_obj = [o for o in objek_baru if o.type == "MESH"]
    if not mesh_obj:
        return 0.0
    bpy.context.view_layer.update()
    pakai_eval = any(o.type == "ARMATURE" for o in objek_baru)
    deps = bpy.context.evaluated_depsgraph_get() if pakai_eval else None
    zs = []
    for o in mesh_obj:
        oe = o.evaluated_get(deps) if deps else o
        for b in oe.bound_box:
            zs.append((oe.matrix_world @ Vector(b)).z)
    return (max(zs) - min(zs)) if zs else 0.0


def impor_glb(
    nama,
    berkas,
    posisi=(0, 0, 0),
    skala=1.0,
    rotasi=(0, 0, 0),
    alas_nol=True,
    ao=0.32,
    warna_bodi=None,
    skala_nyata=False,
    tinggi_target=None,
    harmoni=True,
):
    induk, baru = _muat_glb_terpusat(nama, berkas, ao=ao, warna_bodi=warna_bodi, alas_nol=alas_nol, harmoni=harmoni)
    target = tinggi_target if tinggi_target is not None else (
        TINGGI_NYATA.get(os.path.basename(berkas)) if skala_nyata else None
    )
    faktor = 1.0
    if target is not None and target > 0:
        dz = _tinggi_mesh(baru)
        if dz > 1e-5:
            faktor = float(target) / dz
    induk.location = posisi
    if isinstance(skala, (int, float)):
        s = skala * faktor
        induk.scale = (s, s, s)
    else:
        induk.scale = tuple(v * faktor for v in skala)
    induk.rotation_euler = tuple(math.radians(r) for r in rotasi)
    return induk


def impor_maskot(nama="maskot", posisi=(0, 0, 0), skala=1.0, hadap=0.0, ao=0.32, warna_bodi=None):
    """Impor assets/3d/maskot.glb dan pasangkan adaptor tulang/sendi agar siap pose dorong/tarik/tunjuk.

    Catatan: `warna_bodi` hanya berpengaruh pada fallback blocky bermaterial `bodi` (tidak mengubah tekstur `skin`).
    """
    from aset.maskot import pasang_sendi_maskot_glb

    induk, baru = _muat_glb_terpusat(nama, "maskot.glb", ao=ao, warna_bodi=warna_bodi, alas_nol=True)
    rig = pasang_sendi_maskot_glb(baru, induk, nama=nama)
    induk.location = posisi
    induk.scale = (skala, skala, skala) if isinstance(skala, (int, float)) else skala
    induk.rotation_euler = (0, 0, math.radians(hadap))
    return rig


def impor_blend(nama, berkas, koleksi, posisi=(0, 0, 0), skala=1.0, rotasi=(0, 0, 0), alas_nol=True, ao=0.0):
    sebelum = set(bpy.data.objects)
    with bpy.data.libraries.load(_jalur(berkas), link=False) as (src, dst):
        if koleksi not in src.collections:
            raise ValueError(f'Koleksi "{koleksi}" tidak ada di {berkas}')
        dst.collections = [koleksi]
    for col in dst.collections:
        bpy.context.scene.collection.children.link(col)
    baru = [o for o in bpy.data.objects if o not in sebelum]
    if ao > 0:
        _pasang_ao_ke_objek(baru, ao=ao)
    return _bungkus_dan_normalkan(nama, baru, posisi, skala, rotasi, alas_nol=alas_nol)
