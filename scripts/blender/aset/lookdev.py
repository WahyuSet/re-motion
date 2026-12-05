# Look-Dev EEVEE stylized (opt-in untuk seri 3D): 3-point lighting, Shader AO + micro-bump,
# air reflektif beriak, kabut jarak jauh, jalan bermarka, dan bukit organik bertingkat.

import math
import os
import re

import bmesh
import bpy

from inti import (
    SUASANA,
    bahan,
    daftar_lampu_lookdev,
    fcurves_objek,
    ke_induk,
    kosong,
    kotak,
    kotak_lentur,
    matahari,
    pakai_anime,
    pakai_lingkungan,
    rencana,
    transisi_kabut,
    warna,
)

PALET_ANIME = {
    "siang": {
        "langit": ("#FFF2D4", "#45B8FA", "#1668D6"),
        "amb_warna": (0.50, 0.72, 0.98),
        "amb_kuat": 0.24,
        "bayangan": (0.36, 0.46, 0.68),
        "sorotan": (1.05, 1.02, 0.94),
        "tinta": (0.055, 0.045, 0.095),
        "sun_rot": (48, 10, -46),
        "sun_energi": 2.7,
        "sun_warna": (1.0, 0.96, 0.88),
        "exposure": -0.08,
    },
    "emas": {
        "langit": ("#FFDFAD", "#6BC2FA", "#1E66D4"),
        "amb_warna": (0.52, 0.66, 0.95),
        "amb_kuat": 0.22,
        "bayangan": (0.36, 0.42, 0.65),
        "sorotan": (1.06, 1.00, 0.90),
        "tinta": (0.065, 0.045, 0.090),
        "sun_rot": (56, 10, -52),
        "sun_energi": 2.65,
        "sun_warna": (1.0, 0.91, 0.76),
        "exposure": -0.10,
    },
    "sore": {
        "langit": ("#FFC78C", "#F28D77", "#3D5599"),
        "amb_warna": (0.58, 0.56, 0.86),
        "amb_kuat": 0.24,
        "bayangan": (0.36, 0.34, 0.58),
        "sorotan": (1.08, 0.94, 0.82),
        "tinta": (0.080, 0.045, 0.085),
        "sun_rot": (68, 8, -50),
        "sun_energi": 2.5,
        "sun_warna": (1.0, 0.80, 0.58),
        "exposure": -0.08,
    },
    "tegang": {
        "langit": ("#D8E6F2", "#7C9BB8", "#355378"),
        "amb_warna": (0.52, 0.64, 0.82),
        "amb_kuat": 0.26,
        "bayangan": (0.30, 0.37, 0.54),
        "sorotan": (1.02, 1.03, 1.05),
        "tinta": (0.040, 0.050, 0.090),
        "sun_rot": (54, 8, -24),
        "sun_energi": 2.4,
        "sun_warna": (0.92, 0.96, 1.0),
        "exposure": -0.08,
    },
    "mendung": {
        "langit": ("#D4DFEA", "#8FA6BC", "#516B85"),
        "amb_warna": (0.62, 0.70, 0.82),
        "amb_kuat": 0.34,
        "bayangan": (0.38, 0.44, 0.56),
        "sorotan": (1.00, 1.01, 1.03),
        "tinta": (0.050, 0.060, 0.100),
        "sun_rot": (60, 6, -28),
        "sun_energi": 1.85,
        "sun_warna": (0.88, 0.93, 0.98),
        "exposure": -0.06,
    },
    "studio": {
        "langit": ("#FFFDF8", "#E6F0FA", "#BDD8F2"),
        "amb_warna": (0.85, 0.90, 0.98),
        "amb_kuat": 0.36,
        "bayangan": (0.48, 0.54, 0.68),
        "sorotan": (1.03, 1.02, 0.99),
        "tinta": (0.060, 0.060, 0.100),
        "sun_rot": (44, 10, -36),
        "sun_energi": 2.4,
        "sun_warna": (1.0, 0.99, 0.96),
        "exposure": -0.06,
    },
    "malam": {
        "langit": ("#243A61", "#14223D", "#081024"),
        "amb_warna": (0.24, 0.36, 0.64),
        "amb_kuat": 0.32,
        "bayangan": (0.16, 0.21, 0.38),
        "sorotan": (0.82, 0.90, 1.06),
        "tinta": (0.020, 0.030, 0.060),
        "sun_rot": (42, 0, 25),
        "sun_energi": 0.95,
        "sun_warna": (0.58, 0.74, 1.0),
        "exposure": -0.05,
    },
}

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


def _sampel_anime(uji=False):
    if uji:
        return 4
    return max(4, int(os.environ.get("SAMPLES_3D", "6")))


def _optimasi_render_stylized(scene, *_):
    """Preset render cepat untuk panggung stylized & Soft-Anime."""
    uji = scene.render.resolution_percentage < 100
    anime = pakai_anime()
    eevee = scene.eevee
    if hasattr(eevee, "use_fast_gi"):
        eevee.use_fast_gi = False
    if hasattr(eevee, "shadow_step_count"):
        eevee.shadow_step_count = 4
    if hasattr(scene.render, "use_persistent_data"):
        scene.render.use_persistent_data = True
    if scene.frame_end > scene.frame_start:
        scene.render.image_settings.compression = 0

    if anime:
        if hasattr(eevee, "use_raytracing"):
            eevee.use_raytracing = False
        if hasattr(eevee, "shadow_resolution_scale"):
            eevee.shadow_resolution_scale = 0.75
        if hasattr(eevee, "shadow_ray_count"):
            eevee.shadow_ray_count = 1
        if hasattr(eevee, "taa_render_samples"):
            eevee.taa_render_samples = _sampel_anime(uji)
        _atur_ao_sampel(2 if uji else 3)
        return

    if hasattr(eevee, "shadow_resolution_scale"):
        eevee.shadow_resolution_scale = 0.5
    if hasattr(eevee, "shadow_ray_count"):
        eevee.shadow_ray_count = 1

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
    anime = pakai_anime()
    spec = SUASANA.get(suasana, SUASANA["siang"])
    if not anime:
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
    fill.data.energy = (10.0 if suasana == "malam" else 18.0) if anime else spec["fill_energi"]
    fill.data.size = 18.0
    fill.data.color = PALET_ANIME.get(suasana, PALET_ANIME["siang"])["amb_warna"] if anime else spec["fill_warna"]

    # Rim Light tipis dari belakang-atas agar tepi objek & maskot terpisah tajam dari latar.
    bpy.ops.object.light_add(type="AREA", location=(10.0, 16.0, 11.0), rotation=(math.radians(-125), 0, math.radians(-28)))
    rim = bpy.context.active_object
    rim.name = "lookdev-rim"
    rim.data.energy = (40.0 if suasana == "malam" else 85.0) if anime else spec["rim_energi"]
    rim.data.size = 12.0
    rim.data.color = PALET_ANIME.get(suasana, PALET_ANIME["siang"])["sun_warna"] if anime else spec["rim_warna"]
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


def _warna_geser(hexs, faktor, tambah_biru=0.0):
    r, g, b, _ = warna(hexs)
    return (
        min(1.0, max(0.0, r * faktor)),
        min(1.0, max(0.0, g * faktor + tambah_biru * 0.45)),
        min(1.0, max(0.0, b * faktor + tambah_biru)),
        1.0,
    )


def _animasi_w_linear(node, w_akhir, akhir):
    w_in = node.inputs["W"]
    w_in.default_value = 0.0
    w_in.keyframe_insert("default_value", frame=0)
    w_in.default_value = w_akhir
    w_in.keyframe_insert("default_value", frame=akhir)


def bahan_air(hexs="#1E88C8", alfa=0.74, riak=10.0, kekuatan=0.09, kabut=None):
    """Material air stylized Soft-Anime/Diorama: koordinat meter dunia, alunan 2-skala 4D, jaring caustics Voronoi 4D, dan Fresnel horizon."""
    anime = pakai_anime()
    kunci = ("air", hexs, alfa, riak, kekuatan, kabut, anime)
    if kunci in _cache:
        return _cache[kunci]
    m = bahan_stylized(hexs, kasar=0.05 if anime else 0.08, logam=0.0, ao=0.20, noise=0.0, bump=0.0, kabut=kabut, unik=True)
    m.name = f"air_{hexs}"
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Alpha"].default_value = alfa
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.333
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.85

    akhir = max(1, int(rencana().get("frame_akhir", 1)))
    skala_dasar = max(0.25, float(riak) / 10.0)

    # Posisi dunia dalam meter nyata (konsisten di laut 92 m maupun tangki 2 m meski mesh di-scale).
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.80, 1.45, 1.0)
    nt.links.new(geom.outputs["Position"], mp.inputs["Vector"])
    if akhir > 1:
        mp.inputs["Location"].default_value = (0.0, 0.0, 0.0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=0)
        mp.inputs["Location"].default_value = (akhir / 55.0, akhir / 85.0, 0.0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=akhir)

    # Lapis 1: alunan ombak sedang 4D untuk gradasi lembah-puncak & distorsi organik.
    noise_ombak = nt.nodes.new("ShaderNodeTexNoise")
    noise_ombak.noise_dimensions = "4D"
    noise_ombak.inputs["Scale"].default_value = 0.34 * skala_dasar
    noise_ombak.inputs["Detail"].default_value = 3.5
    noise_ombak.inputs["Roughness"].default_value = 0.55
    nt.links.new(mp.outputs["Vector"], noise_ombak.inputs["Vector"])

    # Lapis 2: riak halus 4D untuk kilau specular matahari.
    noise_riak = nt.nodes.new("ShaderNodeTexNoise")
    noise_riak.noise_dimensions = "4D"
    noise_riak.inputs["Scale"].default_value = 1.85 * skala_dasar
    noise_riak.inputs["Detail"].default_value = 4.5
    noise_riak.inputs["Roughness"].default_value = 0.52
    nt.links.new(mp.outputs["Vector"], noise_riak.inputs["Vector"])

    # Lapis 3: jaring cahaya stylized tajam (Voronoi 4D Distance to Edge) dengan distorsi ombak halus.
    mix_dist = nt.nodes.new("ShaderNodeMix")
    mix_dist.data_type = "VECTOR"
    mix_dist.inputs[0].default_value = 0.075
    vec_in = [i for i in mix_dist.inputs if i.type == "VECTOR"]
    vec_out = next(o for o in mix_dist.outputs if o.type == "VECTOR")
    nt.links.new(mp.outputs["Vector"], vec_in[0])
    nt.links.new(noise_ombak.outputs["Color"], vec_in[1])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.voronoi_dimensions = "4D"
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 0.72 * skala_dasar
    vor.inputs["Randomness"].default_value = 0.85
    nt.links.new(vec_out, vor.inputs["Vector"])

    if akhir > 1:
        _animasi_w_linear(noise_ombak, akhir / 90.0, akhir)
        _animasi_w_linear(noise_riak, akhir / 65.0, akhir)
        _animasi_w_linear(vor, akhir / 110.0, akhir)
        for fc in fcurves_objek(nt):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

    # Warna dasar gelombang: lembah biru lebih kaya -> puncak lebih cerah.
    mr_ombak = nt.nodes.new("ShaderNodeMapRange")
    mr_ombak.clamp = True
    mr_ombak.inputs["From Min"].default_value = 0.28
    mr_ombak.inputs["From Max"].default_value = 0.72
    nt.links.new(noise_ombak.outputs["Fac"], mr_ombak.inputs["Value"])

    mix_gel = nt.nodes.new("ShaderNodeMix")
    mix_gel.data_type = "RGBA"
    gel_in = [i for i in mix_gel.inputs if i.type == "RGBA"]
    gel_out = next(o for o in mix_gel.outputs if o.type == "RGBA")
    gel_in[0].default_value = _warna_geser(hexs, 0.62)
    gel_in[1].default_value = _warna_geser(hexs, 1.15, tambah_biru=0.08)
    nt.links.new(mr_ombak.outputs["Result"], mix_gel.inputs[0])

    # Caustics jaring cahaya tajam (memudar di horizon jauh agar bersih bebas shimmer).
    mr_caus = nt.nodes.new("ShaderNodeMapRange")
    mr_caus.interpolation_type = "SMOOTHSTEP"
    mr_caus.clamp = True
    mr_caus.inputs["From Min"].default_value = 0.005
    mr_caus.inputs["From Max"].default_value = 0.072
    mr_caus.inputs["To Min"].default_value = 1.0
    mr_caus.inputs["To Max"].default_value = 0.0
    nt.links.new(vor.outputs["Distance"], mr_caus.inputs["Value"])

    cam_d = nt.nodes.new("ShaderNodeCameraData")
    mr_jarak = nt.nodes.new("ShaderNodeMapRange")
    mr_jarak.clamp = True
    mr_jarak.inputs["From Min"].default_value = 10.0
    mr_jarak.inputs["From Max"].default_value = 42.0
    mr_jarak.inputs["To Min"].default_value = 0.42 if anime else 0.32
    mr_jarak.inputs["To Max"].default_value = 0.08
    nt.links.new(cam_d.outputs["View Z Depth"], mr_jarak.inputs["Value"])

    mul_caus = nt.nodes.new("ShaderNodeMath")
    mul_caus.operation = "MULTIPLY"
    nt.links.new(mr_caus.outputs["Result"], mul_caus.inputs[0])
    nt.links.new(mr_jarak.outputs["Result"], mul_caus.inputs[1])

    mix_caus = nt.nodes.new("ShaderNodeMix")
    mix_caus.data_type = "RGBA"
    caus_in = [i for i in mix_caus.inputs if i.type == "RGBA"]
    caus_out = next(o for o in mix_caus.outputs if o.type == "RGBA")
    caus_in[1].default_value = warna("#D6F8FF")
    nt.links.new(mul_caus.outputs["Value"], mix_caus.inputs[0])
    nt.links.new(gel_out, caus_in[0])

    # Gradien Fresnel horizon (dekat lebih dalam/bening, jauh lebih cerah menyatu langit).
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.24
    mr_fres = nt.nodes.new("ShaderNodeMapRange")
    mr_fres.clamp = True
    mr_fres.inputs["From Min"].default_value = 0.28
    mr_fres.inputs["From Max"].default_value = 0.96
    mr_fres.inputs["To Min"].default_value = 0.0
    mr_fres.inputs["To Max"].default_value = 0.28
    nt.links.new(lw.outputs["Facing"], mr_fres.inputs["Value"])

    mix_fres = nt.nodes.new("ShaderNodeMix")
    mix_fres.data_type = "RGBA"
    fres_in = [i for i in mix_fres.inputs if i.type == "RGBA"]
    fres_out = next(o for o in mix_fres.outputs if o.type == "RGBA")
    fres_in[1].default_value = warna("#74D2FF")
    nt.links.new(mr_fres.outputs["Result"], mix_fres.inputs[0])
    nt.links.new(caus_out, fres_in[0])

    # Sambungkan ke rantai AO/kabut yang sudah disiapkan bahan_stylized().
    mix_ao = next((n for n in nt.nodes if n.type == "MIX" and n.data_type == "RGBA" and n.blend_type == "MULTIPLY"), None)
    if mix_ao is not None:
        ao_in = [i for i in mix_ao.inputs if i.type == "RGBA"]
        nt.links.new(fres_out, ao_in[0])
    else:
        nt.links.new(fres_out, bsdf.inputs["Base Color"])

    if anime:
        nama_emisi = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
        sumber_akhir = bsdf.inputs["Base Color"].links[0].from_socket if bsdf.inputs["Base Color"].is_linked else fres_out
        nt.links.new(sumber_akhir, bsdf.inputs[nama_emisi])
        bsdf.inputs["Emission Strength"].default_value = 0.20

    # Gabungan bump 2-skala untuk kilau matahari tajam pada permukaan air.
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    m1.inputs[1].default_value = 0.60
    nt.links.new(noise_ombak.outputs["Fac"], m1.inputs[0])

    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    m2.inputs[1].default_value = 0.40
    nt.links.new(noise_riak.outputs["Fac"], m2.inputs[0])

    m_add = nt.nodes.new("ShaderNodeMath")
    m_add.operation = "ADD"
    nt.links.new(m1.outputs["Value"], m_add.inputs[0])
    nt.links.new(m2.outputs["Value"], m_add.inputs[1])

    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = min(0.55, max(0.24, float(kekuatan) * 3.0))
    b.inputs["Distance"].default_value = 0.16
    nt.links.new(m_add.outputs["Value"], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])

    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    elif hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    _cache[kunci] = m
    return m


def _mulai_mat(nama, kasar=0.80):
    m = bpy.data.materials.new(nama)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = kasar
    return m, nt, bsdf


def _pasang_ao(nt, base_sock, bsdf, ao=0.25):
    """Kalikan AO kontak ke socket Base Color agar mode `stylized` tetap ber-AO dan `anime` memakainya ulang."""
    if ao <= 0:
        nt.links.new(base_sock, bsdf.inputs["Base Color"])
        return
    ao_node = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao_node.samples = 4
    ao_node.inputs["Distance"].default_value = 0.75
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs[0].default_value = ao
    ai = [i for i in mix_ao.inputs if i.type == "RGBA"]
    ao_out = next(o for o in mix_ao.outputs if o.type == "RGBA")
    nt.links.new(base_sock, ai[0])
    nt.links.new(ao_node.outputs["Color"], ai[1])
    nt.links.new(ao_out, bsdf.inputs["Base Color"])


def _tambah_bump(nt, bsdf, height_sock, kuat=0.18, jarak=0.06):
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = kuat
    bump.inputs["Distance"].default_value = jarak
    nt.links.new(height_sock, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def bahan_rumput(
    nama="rumput",
    warna_teduh="#4E8539",
    warna_cerah="#7ABA48",
    z_tepi_air=None,
    warna_lembab="#6E6843",
):
    """Material padang rumput prosedural berbasis koordinat dunia (patch luas + rumpun ber-bump + tepian lembab)."""
    kunci = ("tex_rumput", nama, warna_teduh, warna_cerah, z_tepi_air, warna_lembab)
    if kunci in _cache:
        return _cache[kunci]

    m, nt, bsdf = _mulai_mat(f"tex_rumput_{nama}", kasar=0.86)
    geo = nt.nodes.new("ShaderNodeNewGeometry")

    n_patch = nt.nodes.new("ShaderNodeTexNoise")
    n_patch.inputs["Scale"].default_value = 0.24
    n_patch.inputs["Detail"].default_value = 3.0
    n_patch.inputs["Roughness"].default_value = 0.55
    nt.links.new(geo.outputs["Position"], n_patch.inputs["Vector"])

    r_patch = nt.nodes.new("ShaderNodeValToRGB")
    r_patch.color_ramp.interpolation = "EASE"
    r_patch.color_ramp.elements[0].position = 0.30
    r_patch.color_ramp.elements[0].color = warna(warna_teduh)
    r_patch.color_ramp.elements[1].position = 0.72
    r_patch.color_ramp.elements[1].color = warna(warna_cerah)
    nt.links.new(n_patch.outputs["Fac"], r_patch.inputs["Fac"])

    n_helai = nt.nodes.new("ShaderNodeTexNoise")
    n_helai.inputs["Scale"].default_value = 6.2
    n_helai.inputs["Detail"].default_value = 5.0
    n_helai.inputs["Roughness"].default_value = 0.70
    nt.links.new(geo.outputs["Position"], n_helai.inputs["Vector"])

    r_helai = nt.nodes.new("ShaderNodeValToRGB")
    r_helai.color_ramp.elements[0].position = 0.36
    r_helai.color_ramp.elements[0].color = warna("#3F6E2E")
    r_helai.color_ramp.elements[1].position = 0.68
    r_helai.color_ramp.elements[1].color = warna("#90CC52")
    nt.links.new(n_helai.outputs["Fac"], r_helai.inputs["Fac"])

    mix_r = nt.nodes.new("ShaderNodeMix")
    mix_r.data_type = "RGBA"
    mix_r.inputs[0].default_value = 0.42
    ri = [i for i in mix_r.inputs if i.type == "RGBA"]
    hasil = next(o for o in mix_r.outputs if o.type == "RGBA")
    nt.links.new(r_patch.outputs["Color"], ri[0])
    nt.links.new(r_helai.outputs["Color"], ri[1])

    if z_tepi_air is not None:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])
        mr_z = nt.nodes.new("ShaderNodeMapRange")
        mr_z.clamp = True
        mr_z.inputs["From Min"].default_value = float(z_tepi_air) - 0.02
        mr_z.inputs["From Max"].default_value = float(z_tepi_air) + 0.14
        mr_z.inputs["To Min"].default_value = 0.85
        mr_z.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs["Z"], mr_z.inputs["Value"])

        mix_t = nt.nodes.new("ShaderNodeMix")
        mix_t.data_type = "RGBA"
        ti = [i for i in mix_t.inputs if i.type == "RGBA"]
        to = next(o for o in mix_t.outputs if o.type == "RGBA")
        ti[1].default_value = warna(warna_lembab)
        nt.links.new(mr_z.outputs["Result"], mix_t.inputs[0])
        nt.links.new(hasil, ti[0])
        hasil = to

    _pasang_ao(nt, hasil, bsdf, ao=0.28)
    _tambah_bump(nt, bsdf, n_helai.outputs["Fac"], kuat=0.22, jarak=0.08)
    _cache[kunci] = m
    return m


def bahan_kayu_papan(
    nama="kayu",
    warna_a="#B37D4E",
    warna_b=None,
    warna_nat=None,
    skala=1.65,
):
    """Material papan kayu bersusun + serat kayu untuk permukaan horizontal XY (dermaga, meja, dek kayu)."""
    kunci = ("tex_kayu", nama, warna_a, warna_b, warna_nat, skala)
    if kunci in _cache:
        return _cache[kunci]

    ca = warna(warna_a)
    cb = warna(warna_b) if warna_b is not None else (ca[0] * 0.80, ca[1] * 0.80, ca[2] * 0.80, 1.0)
    cn = warna(warna_nat) if warna_nat is not None else (ca[0] * 0.34, ca[1] * 0.34, ca[2] * 0.34, 1.0)

    m, nt, bsdf = _mulai_mat(f"tex_kayu_{nama}", kasar=0.68)
    geo = nt.nodes.new("ShaderNodeNewGeometry")

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = skala
    brick.inputs["Mortar Size"].default_value = 0.016
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Brick Width"].default_value = 2.4
    brick.inputs["Row Height"].default_value = 0.42
    brick.inputs["Color1"].default_value = ca
    brick.inputs["Color2"].default_value = cb
    brick.inputs["Mortar"].default_value = cn
    nt.links.new(geo.outputs["Position"], brick.inputs["Vector"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 4.5
    wave.inputs["Distortion"].default_value = 4.2
    wave.inputs["Detail"].default_value = 3.0
    nt.links.new(geo.outputs["Position"], wave.inputs["Vector"])

    rw = nt.nodes.new("ShaderNodeValToRGB")
    rw.color_ramp.elements[0].position = 0.15
    rw.color_ramp.elements[0].color = (0.86, 0.84, 0.82, 1.0)
    rw.color_ramp.elements[1].position = 0.85
    rw.color_ramp.elements[1].color = (1.06, 1.04, 1.00, 1.0)
    nt.links.new(wave.outputs["Fac"], rw.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.72
    mi = [i for i in mix.inputs if i.type == "RGBA"]
    mo = next(o for o in mix.outputs if o.type == "RGBA")
    nt.links.new(brick.outputs["Color"], mi[0])
    nt.links.new(rw.outputs["Color"], mi[1])
    _pasang_ao(nt, mo, bsdf, ao=0.28)

    # TexBrick.Fac = 1.0 di nat/mortar dan 0.0 di papan -> balik dengan -0.75 * Fac + 0.75 agar nat cekung ke dalam.
    inv_nat = nt.nodes.new("ShaderNodeMath")
    inv_nat.operation = "MULTIPLY_ADD"
    inv_nat.inputs[1].default_value = -0.75
    inv_nat.inputs[2].default_value = 0.75
    nt.links.new(brick.outputs["Fac"], inv_nat.inputs[0])

    mix_h = nt.nodes.new("ShaderNodeMath")
    mix_h.operation = "MULTIPLY_ADD"
    mix_h.inputs[1].default_value = 0.25
    nt.links.new(wave.outputs["Fac"], mix_h.inputs[0])
    nt.links.new(inv_nat.outputs["Value"], mix_h.inputs[2])
    _tambah_bump(nt, bsdf, mix_h.outputs["Value"], kuat=0.24, jarak=0.05)

    _cache[kunci] = m
    return m


def bahan_dinding_plaster(
    nama="dinding",
    warna_bawah="#E5DAC8",
    warna_atas="#F9F4EA",
    tinggi_grad=2.6,
    z_dasar=0.0,
):
    """Material dinding interior gradien hangat vertikal + tekstur plester halus anti-papan polos."""
    kunci = ("tex_plaster", nama, warna_bawah, warna_atas, tinggi_grad, z_dasar)
    if kunci in _cache:
        return _cache[kunci]

    m, nt, bsdf = _mulai_mat(f"tex_plaster_{nama}", kasar=0.84)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = float(z_dasar)
    mr.inputs["From Max"].default_value = float(z_dasar) + max(0.5, float(tinggi_grad))
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])

    mix_g = nt.nodes.new("ShaderNodeMix")
    mix_g.data_type = "RGBA"
    gi = [i for i in mix_g.inputs if i.type == "RGBA"]
    go = next(o for o in mix_g.outputs if o.type == "RGBA")
    gi[0].default_value = warna(warna_bawah)
    gi[1].default_value = warna(warna_atas)
    nt.links.new(mr.outputs["Result"], mix_g.inputs[0])

    noise_p = nt.nodes.new("ShaderNodeTexNoise")
    noise_p.inputs["Scale"].default_value = 5.5
    noise_p.inputs["Detail"].default_value = 4.5
    noise_p.inputs["Roughness"].default_value = 0.62
    nt.links.new(geo.outputs["Position"], noise_p.inputs["Vector"])

    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.25
    rp.color_ramp.elements[0].color = (0.94, 0.93, 0.91, 1.0)
    rp.color_ramp.elements[1].position = 0.78
    rp.color_ramp.elements[1].color = (1.03, 1.02, 1.00, 1.0)
    nt.links.new(noise_p.outputs["Fac"], rp.inputs["Fac"])

    mp = nt.nodes.new("ShaderNodeMix")
    mp.data_type = "RGBA"
    mp.blend_type = "MULTIPLY"
    mp.inputs[0].default_value = 0.65
    mi = [i for i in mp.inputs if i.type == "RGBA"]
    mo = next(o for o in mp.outputs if o.type == "RGBA")
    nt.links.new(go, mi[0])
    nt.links.new(rp.outputs["Color"], mi[1])
    _pasang_ao(nt, mo, bsdf, ao=0.25)

    _tambah_bump(nt, bsdf, noise_p.outputs["Fac"], kuat=0.06, jarak=0.03)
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
    if pakai_anime():
        tanpa_garis(o)
    return o


# ---------- panggung Soft-Anime (Opsi B v2: ShaderToRGB + Fine Line Art) ----------


_KATA_TANPA_GARIS = frozenset(
    ("air", "laut", "awan", "buih", "pulau", "bukit", "hujan", "angin", "tetes", "ombak", "riak", "gelombang", "asap", "api", "percik", "ciprat")
)
_KATA_TRANSPARAN = frozenset(("air", "tembus", "kaca"))
_KATA_AIR = frozenset(("air", "laut"))
_RE_TOKEN = re.compile(r"[A-Z]+(?=[A-Z][a-z]|[^a-zA-Z]|$)|[A-Z]?[a-z]+|[0-9]+")


def _cocok_kata(teks, kata_set):
    return any(tok.lower() in kata_set for tok in _RE_TOKEN.findall(teks))


def bangun_dunia_anime(w, suasana="siang", interior=False):
    """Bangun langit 3-stop (kamera) vs ambient lembut (cahaya) lewat `Is Camera Ray`."""
    palet = PALET_ANIME.get(suasana, PALET_ANIME["siang"])
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")

    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_cam.inputs["Strength"].default_value = 1.02
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    e0, e1 = ramp.color_ramp.elements[0], ramp.color_ramp.elements[1]
    e0.position = 0.0
    e0.color = warna(palet["langit"][0])
    e1.position = 0.16
    e1.color = warna(palet["langit"][1])
    e2 = ramp.color_ramp.elements.new(0.46)
    e2.color = warna(palet["langit"][2])
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg_cam.inputs["Color"])

    amb_w = palet["amb_warna"]
    bg_amb = nt.nodes.new("ShaderNodeBackground")
    bg_amb.inputs["Color"].default_value = (amb_w[0], amb_w[1], amb_w[2], 1.0)
    bg_amb.inputs["Strength"].default_value = 0.45 if interior else palet["amb_kuat"]

    nt.links.new(lp.outputs["Is Camera Ray"], mix_sh.inputs["Fac"])
    nt.links.new(bg_amb.outputs["Background"], mix_sh.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return {"bg": bg_amb, "bg_cam": bg_cam, "ramp": ramp}


def tanpa_garis(o):
    """Kecualikan objek dan seluruh anaknya dari Grease Pencil Line Art (awan, air, latar jauh)."""
    if o is None:
        return o
    for target in (o, *getattr(o, "children_recursive", ())):
        target["tanpa_garis"] = True
        if hasattr(target, "lineart"):
            target.lineart.usage = "EXCLUDE"
    return o


def _adalah_bahan_transparan(mat):
    if mat is None or mat.node_tree is None:
        return False
    if _cocok_kata(mat.name, _KATA_TRANSPARAN):
        return True
    if getattr(mat, "surface_render_method", "") == "BLENDED":
        return True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    return bool(bsdf and bsdf.inputs["Alpha"].default_value < 0.95)


def _adalah_bahan_dilewati_anime(mat):
    if mat is None or mat.node_tree is None:
        return True
    if mat.name.startswith("anime_"):
        return True
    if _adalah_bahan_transparan(mat):
        return True
    nt = mat.node_tree
    if nt.animation_data and nt.animation_data.action:
        return True
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None or bsdf.inputs["Emission Strength"].default_value > 0.3:
        return True
    return False


def _konversi_bahan_soft_anime(mat, palet, ao_sampel=6, kabut_jarak=None, transisi=()):
    """Konversi material solid Principled BSDF ke Soft-Anime (bayangan berwarna + painterly + rim light + depth fog)."""
    if _adalah_bahan_dilewati_anime(mat):
        return
    nt = mat.node_tree
    if any(n.type == "SHADERTORGB" for n in nt.nodes):
        return
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if bsdf is None or out is None:
        return

    base_in = bsdf.inputs["Base Color"]
    src_socket = base_in.links[0].from_socket if base_in.is_linked else None
    base_col = tuple(base_in.default_value)
    metallic = bsdf.inputs["Metallic"].default_value
    norm_in = bsdf.inputs.get("Normal")
    norm_socket = norm_in.links[0].from_socket if (norm_in and norm_in.is_linked) else None

    if src_socket is not None:
        albedo_sock = src_socket
    else:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = base_col
        albedo_sock = rgb.outputs[0]

    # Variasi painterly multi-skala berbasis koordinat Object (tidak bergeser saat objek bergerak/beranimasi).
    if not any(n.type == "TEX_IMAGE" for n in nt.nodes):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n_besar = nt.nodes.new("ShaderNodeTexNoise")
        n_besar.inputs["Scale"].default_value = 1.4
        n_besar.inputs["Detail"].default_value = 2.5
        n_besar.inputs["Roughness"].default_value = 0.55
        nt.links.new(tc.outputs["Object"], n_besar.inputs["Vector"])

        n_detail = nt.nodes.new("ShaderNodeTexNoise")
        n_detail.inputs["Scale"].default_value = 4.2
        n_detail.inputs["Detail"].default_value = 4.0
        n_detail.inputs["Roughness"].default_value = 0.60
        nt.links.new(tc.outputs["Object"], n_detail.inputs["Vector"])

        mix_n = nt.nodes.new("ShaderNodeMath")
        mix_n.operation = "MULTIPLY_ADD"
        mix_n.inputs[1].default_value = 0.55
        nt.links.new(n_besar.outputs["Fac"], mix_n.inputs[0])

        mul2 = nt.nodes.new("ShaderNodeMath")
        mul2.operation = "MULTIPLY"
        mul2.inputs[1].default_value = 0.45
        nt.links.new(n_detail.outputs["Fac"], mul2.inputs[0])
        nt.links.new(mul2.outputs["Value"], mix_n.inputs[2])

        rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].position = 0.25
        rp.color_ramp.elements[0].color = (0.85, 0.88, 0.94, 1.0)
        rp.color_ramp.elements[1].position = 0.78
        rp.color_ramp.elements[1].color = (1.06, 1.04, 0.98, 1.0)
        nt.links.new(mix_n.outputs["Value"], rp.inputs["Fac"])

        mp = nt.nodes.new("ShaderNodeMix")
        mp.data_type = "RGBA"
        mp.blend_type = "MULTIPLY"
        mp.inputs[0].default_value = 0.60
        pin = [i for i in mp.inputs if i.type == "RGBA"]
        pout = next(o for o in mp.outputs if o.type == "RGBA")
        nt.links.new(albedo_sock, pin[0])
        nt.links.new(rp.outputs["Color"], pin[1])
        albedo_sock = pout

    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    diff.inputs["Roughness"].default_value = 0.65
    if norm_socket is not None:
        nt.links.new(norm_socket, diff.inputs["Normal"])
    s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
    nt.links.new(diff.outputs["BSDF"], s2rgb.inputs["Shader"])
    rgb2bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(s2rgb.outputs["Color"], rgb2bw.inputs["Color"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    e0, e1 = ramp.color_ramp.elements[0], ramp.color_ramp.elements[1]
    bay = palet["bayangan"]
    sor = palet["sorotan"]
    e0.position = 0.08
    e0.color = (bay[0], bay[1], bay[2], 1.0)
    e1.position = 0.36
    e1.color = (0.78, 0.81, 0.88, 1.0)
    e2 = ramp.color_ramp.elements.new(0.68)
    e2.color = (0.98, 0.96, 0.93, 1.0)
    e3 = ramp.color_ramp.elements.new(0.95)
    e3.color = (sor[0], sor[1], sor[2], 1.0)
    nt.links.new(rgb2bw.outputs["Val"], ramp.inputs["Fac"])

    ao_ada = next((n for n in nt.nodes if n.type == "AMBIENT_OCCLUSION"), None)
    if ao_ada is not None:
        ao_ada.samples = ao_sampel
        ao_out = albedo_sock
    else:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = ao_sampel
        ao.inputs["Distance"].default_value = 0.78
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs[0].default_value = 0.38
        ao_in = [i for i in mix_ao.inputs if i.type == "RGBA"]
        ao_out = next(o for o in mix_ao.outputs if o.type == "RGBA")
        nt.links.new(albedo_sock, ao_in[0])
        nt.links.new(ao.outputs["Color"], ao_in[1])

    mix_lit = nt.nodes.new("ShaderNodeMix")
    mix_lit.data_type = "RGBA"
    mix_lit.blend_type = "MULTIPLY"
    mix_lit.inputs[0].default_value = 1.0
    lit_in = [i for i in mix_lit.inputs if i.type == "RGBA"]
    lit_out = next(o for o in mix_lit.outputs if o.type == "RGBA")
    nt.links.new(ao_out, lit_in[0])
    nt.links.new(ramp.outputs["Color"], lit_in[1])

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.24
    rim_r = nt.nodes.new("ShaderNodeValToRGB")
    rim_r.color_ramp.elements[0].position = 0.64
    rim_r.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rim_r.color_ramp.elements[1].position = 0.90
    rim_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(lw.outputs["Facing"], rim_r.inputs["Fac"])

    m_rim = nt.nodes.new("ShaderNodeMath")
    m_rim.operation = "MULTIPLY"
    nt.links.new(rim_r.outputs["Color"], m_rim.inputs[0])
    nt.links.new(rgb2bw.outputs["Val"], m_rim.inputs[1])

    m_str = nt.nodes.new("ShaderNodeMath")
    m_str.operation = "MULTIPLY"
    m_str.inputs[1].default_value = 0.26 if metallic > 0.3 else 0.16
    nt.links.new(m_rim.outputs["Value"], m_str.inputs[0])

    mix_rim = nt.nodes.new("ShaderNodeMix")
    mix_rim.data_type = "RGBA"
    mix_rim.blend_type = "SCREEN"
    r_in = [i for i in mix_rim.inputs if i.type == "RGBA"]
    r_out = next(o for o in mix_rim.outputs if o.type == "RGBA")
    r_in[1].default_value = (1.0, 0.93, 0.78, 1.0)
    nt.links.new(m_str.outputs["Value"], mix_rim.inputs[0])
    nt.links.new(lit_out, r_in[0])

    hasil_akhir = r_out
    if kabut_jarak is not None and not any(n.type == "CAMERA" for n in nt.nodes):
        mulai, akhir, maks = kabut_jarak
        cam = nt.nodes.new("ShaderNodeCameraData")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value = mulai
        mr.inputs["From Max"].default_value = akhir
        mr.inputs["To Min"].default_value = 0.0
        mr.inputs["To Max"].default_value = maks
        mix_fog = nt.nodes.new("ShaderNodeMix")
        mix_fog.data_type = "RGBA"
        fog_in = [i for i in mix_fog.inputs if i.type == "RGBA"]
        fog_out = next(o for o in mix_fog.outputs if o.type == "RGBA")
        fog_in[1].default_value = warna(palet["langit"][0])
        for f0, f1, hex_t in transisi:
            fog_in[1].keyframe_insert("default_value", frame=f0)
            fog_in[1].default_value = warna(hex_t)
            fog_in[1].keyframe_insert("default_value", frame=f1)
        nt.links.new(cam.outputs["View Z Depth"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mix_fog.inputs[0])
        nt.links.new(r_out, fog_in[0])
        hasil_akhir = fog_out

    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(hasil_akhir, em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])


def terapkan_panggung_anime(suasana="siang", interior=False, uji=False):
    """Post-pass otomatis untuk mode `lookdev: anime` (Soft-Anime shader + World Split + Fine Line Art)."""
    scene = bpy.context.scene
    palet = PALET_ANIME.get(suasana, PALET_ANIME["siang"])

    if _optimasi_render_stylized not in bpy.app.handlers.render_init:
        bpy.app.handlers.render_init.append(_optimasi_render_stylized)

    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.exposure = palet["exposure"]
        try:
            scene.view_settings.look = "Medium Contrast"
        except TypeError:
            pass
    except TypeError:
        pass

    # Kalibrasi matahari & redam over-fill agar bayangan biru-hangat anime tegas dan bervolume.
    for o in bpy.data.objects:
        if o.type != "LIGHT":
            continue
        if o.data.type == "SUN":
            if not (o.data.animation_data and o.data.animation_data.action):
                o.rotation_euler = tuple(math.radians(a) for a in palet["sun_rot"])
                o.data.energy = palet["sun_energi"]
                o.data.color = palet["sun_warna"]
                o.data.angle = math.radians(4.5)
        elif "fill" in o.name.lower():
            if not (o.data.animation_data and o.data.animation_data.action):
                o.data.energy = 55.0 if interior else 18.0
        elif "rim" in o.name.lower():
            if not (o.data.animation_data and o.data.animation_data.action):
                o.data.energy = 85.0

    # Pisahkan langit kamera (cerah 3-stop) vs ambient dunia (lembut 0.22 / 0.45 interior) lewat Is Camera Ray.
    w = scene.world
    if w and w.node_tree and pakai_lingkungan():
        nt = w.node_tree
        if not (nt.animation_data and nt.animation_data.action):
            bangun_dunia_anime(w, suasana=suasana, interior=interior)

    # Konversi seluruh material solid + jaga air tetap cerah berkilau & kecualikan utilitas dari Line Art.
    ao_sampel = 2 if uji else 3
    kabut_jarak = (18.0, 58.0, 0.68) if (not interior and pakai_lingkungan()) else None
    daftar_transisi = transisi_kabut() if kabut_jarak is not None else ()
    diproses = set()
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.data:
            continue
        kecuali = bool(o.get("tanpa_garis")) or _cocok_kata(o.name, _KATA_TANPA_GARIS)
        mats = [m for m in o.data.materials if m is not None]
        semua_transparan = bool(mats)
        for mat in mats:
            if _adalah_bahan_transparan(mat):
                if mat.name not in diproses and (_cocok_kata(mat.name, _KATA_AIR) or _cocok_kata(o.name, _KATA_AIR)):
                    diproses.add(mat.name)
                    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                    if bsdf and bsdf.inputs["Emission Strength"].default_value < 0.05:
                        nama_em = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
                        base_in = bsdf.inputs["Base Color"]
                        if base_in.is_linked:
                            nt_m = mat.node_tree
                            nt_m.links.new(base_in.links[0].from_socket, bsdf.inputs[nama_em])
                        else:
                            bsdf.inputs[nama_em].default_value = tuple(base_in.default_value)
                        bsdf.inputs["Emission Strength"].default_value = 0.24
                continue
            semua_transparan = False
            if mat.name not in diproses:
                diproses.add(mat.name)
                _konversi_bahan_soft_anime(mat, palet, ao_sampel=ao_sampel, kabut_jarak=kabut_jarak, transisi=daftar_transisi)
        if (kecuali or semua_transparan) and hasattr(o, "lineart"):
            o.lineart.usage = "EXCLUDE"

    # Pasang Grease Pencil Fine Line Art sekali per scene.
    if bpy.data.objects.get("AnimeLineArt") is None:
        bpy.ops.object.grease_pencil_add(type="LINEART_SCENE")
        gp = bpy.context.active_object
        gp.name = "AnimeLineArt"
        mod = gp.modifiers[0]
        mod.use_contour = True
        mod.use_crease = True
        mod.crease_threshold = math.radians(122)
        mod.use_intersection = os.environ.get("LINEART_INTERSECTION_3D", "0") == "1"
        mod.use_material = True
        mod.radius = 0.00095
        mod.opacity = 0.70
        if gp.data.materials:
            t = palet["tinta"]
            gp.data.materials[0].grease_pencil.color = (t[0], t[1], t[2], 1.0)

    eevee = scene.eevee
    if hasattr(eevee, "use_raytracing"):
        eevee.use_raytracing = False
    if hasattr(eevee, "shadow_resolution_scale"):
        eevee.shadow_resolution_scale = 0.75
    if hasattr(eevee, "shadow_ray_count"):
        eevee.shadow_ray_count = 1
    if hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = _sampel_anime(uji)
