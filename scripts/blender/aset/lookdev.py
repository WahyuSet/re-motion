# Look-Dev EEVEE stylized (opt-in untuk seri 3D): 3-point lighting, Shader AO + micro-bump,
# air reflektif beriak, kabut jarak jauh, jalan bermarka, dan bukit organik bertingkat.

import math
import os

import bmesh
import bpy

from inti import (
    SUASANA,
    bahan,
    daftar_lampu_lookdev,
    ke_induk,
    kosong,
    kotak,
    kotak_lentur,
    matahari,
    pakai_lingkungan,
    warna,
)

_cache = {}


def mulai_lookdev():
    _cache.clear()


def _atur_ao_sampel(jumlah):
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        for node in mat.node_tree.nodes:
            if node.type == "AMBIENT_OCCLUSION":
                node.samples = jumlah


def _optimasi_render_stylized(scene, *_):
    """Preset render cepat untuk panggung stylized (~2-3x lebih cepat, refleksi air & AO kontak tetap utuh)."""
    uji = scene.render.resolution_percentage < 100
    eevee = scene.eevee
    if hasattr(eevee, "use_fast_gi"):
        eevee.use_fast_gi = False
    if hasattr(eevee, "shadow_resolution_scale"):
        eevee.shadow_resolution_scale = 0.5
    if hasattr(eevee, "shadow_ray_count"):
        eevee.shadow_ray_count = 1
    if hasattr(eevee, "shadow_step_count"):
        eevee.shadow_step_count = 4
    if hasattr(scene.render, "use_persistent_data"):
        scene.render.use_persistent_data = True
    if scene.frame_end > scene.frame_start:
        scene.render.image_settings.compression = 0

    if uji:
        if hasattr(eevee, "use_raytracing"):
            eevee.use_raytracing = False
        if hasattr(eevee, "taa_render_samples"):
            eevee.taa_render_samples = 4
        _atur_ao_sampel(2)
        return

    sampel = max(4, int(os.environ.get("SAMPLES_3D", "8")))
    if hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = sampel
    opts = getattr(eevee, "ray_tracing_options", None)
    if opts is not None:
        if hasattr(opts, "resolution_scale"):
            opts.resolution_scale = "2"
        if hasattr(opts, "screen_trace_max_roughness"):
            opts.screen_trace_max_roughness = 0.25
        if hasattr(opts, "use_denoise"):
            opts.use_denoise = True
    _atur_ao_sampel(4)


def aktifkan_panggung_stylized(suasana="siang"):
    """Tambahkan 3-point lighting stylized di atas matahari utama agar siluet & volume 3D hidup."""
    mulai_lookdev()
    # Daftarkan sekali per sesi render (terpicu setelah inti.atur_render, jadi tidak menyentuh video standar).
    if _optimasi_render_stylized not in bpy.app.handlers.render_init:
        bpy.app.handlers.render_init.append(_optimasi_render_stylized)
    spec = SUASANA.get(suasana, SUASANA["siang"])
    sun_obj = matahari()
    if sun_obj is not None and suasana == "siang":
        sun_obj.rotation_euler = (math.radians(46), math.radians(12), math.radians(-38))
        sun_obj.data.energy = 3.8
        sun_obj.data.color = (1.0, 0.97, 0.91)
        sun_obj.data.angle = math.radians(6.5)

    # Naikkan ambient dunia di suasana terang agar ruang interior/cutaway tidak gelap kusam tanpa GI berat.
    w = bpy.context.scene.world
    if w and w.use_nodes and suasana != "malam":
        bg = w.node_tree.nodes.get("Background")
        min_bg = 1.35 if suasana == "siang" else (1.15 if suasana == "sore" else spec["langit"])
        if bg and bg.inputs["Strength"].default_value < min_bg:
            bg.inputs["Strength"].default_value = min_bg

    # Sky Fill cerah dari sisi berlawanan agar bayangan lembut & bersih (gaya miniatur studio).
    bpy.ops.object.light_add(type="AREA", location=(-14.0, -10.0, 12.0), rotation=(math.radians(52), 0, math.radians(-48)))
    fill = bpy.context.active_object
    fill.name = "lookdev-fill"
    fill.data.energy = spec["fill_energi"]
    fill.data.size = 18.0
    fill.data.color = spec["fill_warna"]

    # Rim Light tipis dari belakang-atas agar tepi objek & maskot terpisah tajam dari latar.
    bpy.ops.object.light_add(type="AREA", location=(10.0, 16.0, 11.0), rotation=(math.radians(-125), 0, math.radians(-28)))
    rim = bpy.context.active_object
    rim.name = "lookdev-rim"
    rim.data.energy = spec["rim_energi"]
    rim.data.size = 12.0
    rim.data.color = spec["rim_warna"]
    daftar_lampu_lookdev(fill, rim)
    return {"fill": fill, "rim": rim}


def bahan_stylized(
    hexs,
    kasar=0.50,
    logam=0.0,
    ao=0.22,
    noise=0.0,
    bump=0.0,
    kabut=None,
    emisi=0.0,
    unik=False,
):
    """Material stylized dengan Ambient Occlusion bawaan + opsional micro-bump prosedural & kabut jarak."""
    kunci = (hexs, kasar, logam, ao, noise, bump, kabut, emisi)
    if not unik and kunci in _cache:
        return _cache[kunci]

    m = bpy.data.materials.new(f"st_{hexs}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = kasar
    bsdf.inputs["Metallic"].default_value = logam
    nama_emisi = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
    bsdf.inputs[nama_emisi].default_value = warna(hexs)
    bsdf.inputs["Emission Strength"].default_value = emisi

    # Warna dasar -> dicampur AO (MULTIPLY) agar sudut & lipatan punya bayangan kontak lembut.
    ao_node = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao_node.samples = 4
    ao_node.inputs["Distance"].default_value = 0.75

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs[0].default_value = ao
    rgba_in = [i for i in mix_ao.inputs if i.type == "RGBA"]
    rgba_out = next(o for o in mix_ao.outputs if o.type == "RGBA")
    rgba_in[0].default_value = warna(hexs)
    nt.links.new(ao_node.outputs["Color"], rgba_in[1])
    sumber_warna = rgba_out

    # Opsional: kabut jarak jauh (aktif hanya saat render lingkungan, mati di prop transparan).
    if kabut is not None and pakai_lingkungan():
        warna_kabut, mulai, akhir = kabut
        cam = nt.nodes.new("ShaderNodeCameraData")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value = mulai
        mr.inputs["From Max"].default_value = akhir
        mr.inputs["To Min"].default_value = 0.0
        mr.inputs["To Max"].default_value = 0.72
        mix_fog = nt.nodes.new("ShaderNodeMix")
        mix_fog.data_type = "RGBA"
        fog_in = [i for i in mix_fog.inputs if i.type == "RGBA"]
        fog_out = next(o for o in mix_fog.outputs if o.type == "RGBA")
        fog_in[1].default_value = warna(warna_kabut)
        nt.links.new(cam.outputs["View Z Depth"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mix_fog.inputs[0])
        nt.links.new(sumber_warna, fog_in[0])
        sumber_warna = fog_out

    nt.links.new(sumber_warna, bsdf.inputs["Base Color"])

    if noise > 0 and bump > 0:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = noise
        n.inputs["Detail"].default_value = 4.0
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.08
        nt.links.new(n.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])

    if not unik:
        _cache[kunci] = m
    return m


def bahan_air(hexs="#1E88C8", alfa=0.74, riak=10.0, kekuatan=0.09, kabut=None):
    """Material air reflektif semi-transparan dengan riak mikro prosedural."""
    kunci = ("air", hexs, alfa, riak, kekuatan, kabut)
    if kunci in _cache:
        return _cache[kunci]
    m = bahan_stylized(hexs, kasar=0.09, logam=0.0, ao=0.22, noise=riak, bump=kekuatan, kabut=kabut, unik=True)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Alpha"].default_value = alfa
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.333
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    elif hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    _cache[kunci] = m
    return m


def permukaan_jalan(nama, panjang, lebar, posisi, segmen=18, pagar=True):
    """Dek jalan aspal stylized lengkap dengan trotoar, marka putih putus-putus, dan pagar pengaman."""
    x0, y0, z0 = posisi
    induk = kosong((x0, y0, z0))
    induk.name = nama

    mat_aspal = bahan_stylized("#333E48", kasar=0.78, ao=0.4, noise=18.0, bump=0.05)
    mat_trotoar = bahan_stylized("#D7DEE4", kasar=0.72, ao=0.45, noise=12.0, bump=0.03)
    mat_marka = bahan_stylized("#F8FAFC", kasar=0.5, ao=0.15)
    mat_pagar = bahan_stylized("#ECEFF1", kasar=0.45, logam=0.35, ao=0.35)

    dek = kotak_lentur(f"{nama}-aspal", (x0, y0, z0), (panjang, lebar, 0.24), "#333E48", segmen=segmen, bahan_obj=mat_aspal)
    ke_induk(dek, induk)

    # Trotoar kiri & kanan
    for sisi in (-1, 1):
        ty = y0 + sisi * (lebar * 0.5 - 0.14)
        t = kotak(f"{nama}-trotoar-{sisi}", (x0, ty, z0 + 0.15), (panjang, 0.26, 0.12), "#D7DEE4", bevel=False, bahan_obj=mat_trotoar)
        ke_induk(t, induk)
        if pagar:
            py = y0 + sisi * (lebar * 0.5 - 0.05)
            rel = kotak(f"{nama}-rel-{sisi}", (x0, py, z0 + 0.42), (panjang, 0.06, 0.07), "#ECEFF1", bevel=False, bahan_obj=mat_pagar)
            ke_induk(rel, induk)
            jumlah_tiang = max(4, int(panjang // 1.4))
            for i in range(jumlah_tiang + 1):
                px = x0 - panjang * 0.5 + 0.2 + i * (panjang - 0.4) / jumlah_tiang
                tiang = kotak(f"{nama}-tp-{sisi}-{i}", (px, py, z0 + 0.29), (0.06, 0.06, 0.26), "#ECEFF1", bevel=False, bahan_obj=mat_pagar)
                ke_induk(tiang, induk)

    # Garis marka putih putus-putus di tengah jalan
    jumlah_marka = max(3, int(panjang // 1.35))
    for i in range(jumlah_marka):
        mx = x0 - panjang * 0.5 + 0.6 + i * (panjang - 1.2) / max(1, jumlah_marka - 1)
        m = kotak(f"{nama}-marka-{i}", (mx, y0, z0 + 0.125), (0.62, 0.10, 0.015), "#F8FAFC", bevel=False, bahan_obj=mat_marka)
        ke_induk(m, induk)

    return {"induk": induk, "dek": dek}


def blok_tebing(
    nama,
    x,
    y,
    panjang_x,
    lebar_y,
    z_atas,
    z_bawah=-2.0,
    tebal_rumput=0.28,
    mat_tanah=None,
    mat_rumput=None,
):
    """Susun balok tanah tepat di bawah lapisan rumput (nol tumpang-tindih bidang vertikal)."""
    z_batas = z_atas - tebal_rumput
    tinggi_tanah = max(0.05, z_batas - z_bawah)
    tanah = kotak(
        f"{nama}-tanah",
        (x, y, z_batas - tinggi_tanah * 0.5),
        (panjang_x, lebar_y, tinggi_tanah),
        "#8C6D53",
        bevel=False,
        bahan_obj=mat_tanah,
    )
    rumput = kotak(
        f"{nama}-rumput",
        (x, y, z_atas - tebal_rumput * 0.5),
        (panjang_x, lebar_y, tebal_rumput),
        "#73A942",
        bevel=False,
        bahan_obj=mat_rumput,
    )
    return tanah, rumput


def bukit_organik(nama, posisi, radius_x=10.0, radius_y=8.0, tinggi=3.8, hexs="#7CB342", kabut=None, seed=1):
    """Bukit low-poly bergelombang organik (bukan bola polos) dengan kabut jarak jauh."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        if v.co.z < 0:
            v.co.z *= 0.15
        gelombang = 1.0 + 0.14 * math.sin(v.co.x * 3.1 + seed) * math.cos(v.co.y * 2.7 - seed)
        v.co.x *= radius_x * gelombang
        v.co.y *= radius_y * gelombang
        v.co.z *= tinggi * (0.85 + 0.25 * math.sin(v.co.x * 0.4 + seed))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nama)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(nama, mesh)
    o.location = posisi
    o.data.materials.append(bahan_stylized(hexs, kasar=0.82, ao=0.32, noise=8.0, bump=0.04, kabut=kabut))
    bpy.context.collection.objects.link(o)
    return o
