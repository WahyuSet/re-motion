# Worker Blender persisten untuk merender banyak klip/gambar dalam satu sesi proses.
# Dipanggil oleh scripts/3d/lib/blender.mjs (bukaSesiBlender):
#   blender -b --factory-startup --python-exit-code 1 -P sesi.py
# Protokol: tiap baris stdin berisi JSON {"rencana", "folder", "uji"}, tiap hasil dicetak sebagai
#   __SESI_HASIL__ {"status": 0}  atau  __SESI_HASIL__ {"status": 1, "ekor": "..."}

import importlib.util
import json
import os
import sys
import traceback

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, DIR)

import inti  # noqa: E402

PENANDA = "__SESI_HASIL__ "


def _objek_transparan(obj):
    """Deteksi material tembus pandang (X-Ray / air) agar tidak memicu false-positive halangan lensa."""
    if obj is None or obj.type != "MESH" or not getattr(obj, "data", None):
        return False
    mats = [m for m in obj.data.materials if m is not None]
    if not mats:
        return False
    for m in mats:
        if getattr(m, "surface_render_method", None) == "BLENDED" or getattr(m, "blend_method", None) == "BLEND":
            return True
        if m.use_nodes and m.node_tree:
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            if bsdf and "Alpha" in bsdf.inputs and bsdf.inputs["Alpha"].default_value < 0.7:
                return True
    return False


def cek_halangan_kamera(frame_akhir, langkah=15):
    """Raycast 5 sinar frustum di depan lensa pada frame uji untuk mendeteksi kabel/tiang/objek terlalu dekat kamera."""
    scene = bpy.context.scene
    cam = scene.camera
    if cam is None or frame_akhir <= 1:
        return []
    target = inti.target_kamera()
    bingkai = list(range(0, frame_akhir, max(1, int(langkah))))
    if bingkai[-1] != frame_akhir - 1:
        bingkai.append(frame_akhir - 1)
    temuan = {}
    for f in bingkai:
        scene.frame_set(f)
        deps = bpy.context.evaluated_depsgraph_get()
        cam_m = cam.matrix_world
        cam_pos = cam_m.translation.copy()
        dist_target = (target.matrix_world.translation - cam_pos).length if target is not None else 8.0
        jarak_batas = min(1.35, max(0.35, dist_target * 0.36))
        sudut = cam.data.view_frame(scene=scene)
        tengah = (sudut[0] + sudut[2]) * 0.5
        sinar = [tengah] + [tengah.lerp(c, 0.45) for c in sudut]
        rot = cam_m.to_3x3()
        for arah_lokal in sinar:
            arah = (rot @ arah_lokal).normalized()
            awal_jarak = 0.05
            for _ in range(4):
                sisa = jarak_batas - awal_jarak
                if sisa <= 0.02:
                    break
                kena, lokasi, _n, _idx, objek, _mat = scene.ray_cast(
                    deps, cam_pos + arah * awal_jarak, arah, distance=sisa
                )
                if not kena or objek is None:
                    break
                jarak = (lokasi - cam_pos).length
                if objek.hide_render or _objek_transparan(objek):
                    awal_jarak = jarak + 0.02
                    continue
                lama = temuan.get(objek.name)
                if lama is None or jarak < lama[1]:
                    temuan[objek.name] = (f, jarak, jarak_batas)
                break
    scene.frame_set(0)
    urut = sorted(temuan.items(), key=lambda kv: kv[1][1])[:5]
    return [
        f'halangan dekat lensa: "{nama}" pada frame {f} (jarak {jarak:.2f} m dari kamera, batas aman {batas:.2f} m)'
        for nama, (f, jarak, batas) in urut
    ]


def _batas_objek_dunia(obj, deps):
    """Kembalikan 8 sudut + pusat BBox ruang dunia untuk mesh tampak, atau None bila tersembunyi."""
    semua = [obj, *getattr(obj, "children_recursive", ())]
    meshes = [
        o
        for o in semua
        if o.type == "MESH"
        and not o.hide_render
        and not any(c.name.startswith("glTF_not_exported") for c in o.users_collection)
        and max(abs(s) for s in o.matrix_world.to_scale()) >= 0.01
    ]
    if not meshes:
        return None
    pakai_eval = any(o.type == "ARMATURE" for o in semua)
    xs, ys, zs = [], [], []
    for o in meshes:
        oe = o.evaluated_get(deps) if pakai_eval else o
        for b in oe.bound_box:
            v = oe.matrix_world @ Vector(b)
            xs.append(v.x)
            ys.append(v.y)
            zs.append(v.z)
    x0, x1, y0, y1, z0, z1 = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    titik = [Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    titik.append(Vector(((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5)))
    return titik


def cek_fokus_gerak(gerak_list, frame_akhir, zona_subjek=None):
    """Verifikasi objek `fokus` tiap gerak benar-benar masuk zona aman kamera dan cukup besar terbaca saat aksinya berjalan."""
    scene = bpy.context.scene
    cam = scene.camera
    if cam is None or frame_akhir <= 1 or not gerak_list:
        return []
    zona = zona_subjek if isinstance(zona_subjek, (list, tuple)) and len(zona_subjek) == 4 else (8, 20, 88, 78)
    kiri, atas, kanan, bawah = (float(v) for v in zona)
    peringatan = []
    for g in gerak_list:
        daftar = g.get("fokus")
        if not daftar:
            continue
        if isinstance(daftar, str):
            daftar = [daftar]
        jenis = g.get("jenis", "?")
        mulai = int(g.get("mulai", 0))
        selesai = int(g.get("selesai", mulai))
        f_tengah = min(frame_akhir - 1, max(0, round((mulai + selesai) * 0.5)))
        f_akhir = min(frame_akhir - 1, max(0, selesai))
        bingkai = [f_tengah] if f_tengah == f_akhir else [f_tengah, f_akhir]
        for nama_obj in daftar:
            obj = bpy.data.objects.get(nama_obj)
            if obj is None:
                peringatan.append(f'fokus gerak "{jenis}": objek "{nama_obj}" tidak ditemukan di scene')
                continue
            terburuk = None
            for f in bingkai:
                scene.frame_set(f)
                deps = bpy.context.evaluated_depsgraph_get()
                titik = _batas_objek_dunia(obj, deps)
                kandidat = None
                if titik is None:
                    kandidat = (4, f'fokus gerak "{jenis}" ("{nama_obj}") masih tersembunyi pada frame {f}')
                else:
                    proy = [world_to_camera_view(scene, cam, pt) for pt in titik]
                    depan = [p for p in proy if p.z > 0.01]
                    if not depan:
                        kandidat = (3, f'fokus gerak "{jenis}" ("{nama_obj}") di belakang kamera pada frame {f}')
                    else:
                        xs = [p.x * 100.0 for p in depan]
                        ys = [(1.0 - p.y) * 100.0 for p in depan]
                        min_x, max_x, min_y, max_y = min(xs), max(xs), min(ys), max(ys)
                        # Ukur hanya bagian yang tampak di layar: objek panjang (rel, kereta, jembatan) yang
                        # ujungnya jauh di luar frame tetap lolos selama bagian tampaknya ada di zona aman.
                        tx0, tx1 = max(0.0, min_x), min(100.0, max_x)
                        ty0, ty1 = max(0.0, min_y), min(100.0, max_y)
                        cx, cy = (tx0 + tx1) * 0.5, (ty0 + ty1) * 0.5
                        ukuran = max(tx1 - tx0, ty1 - ty0)
                        zx = min(tx1, kanan + 2.0) - max(tx0, kiri - 2.0)
                        zy = min(ty1, bawah + 2.0) - max(ty0, atas - 2.0)
                        if max_x < 0.0 or min_x > 100.0 or max_y < 0.0 or min_y > 100.0:
                            kandidat = (3, f'fokus gerak "{jenis}" ("{nama_obj}") di luar frame ({cx:.1f}%, {cy:.1f}%) pada frame {f}')
                        elif (
                            zx <= 0.0
                            or zy <= 0.0
                            or (zx * zy < 0.5 * max(1e-6, (tx1 - tx0) * (ty1 - ty0)) and max(zx, zy) < 15.0)
                        ):
                            kandidat = (
                                2,
                                f'fokus gerak "{jenis}" ("{nama_obj}") keluar zona aman ({cx:.1f}%, {cy:.1f}%) pada frame {f} (batas {int(kiri)}-{int(kanan)}% X, {int(atas)}-{int(bawah)}% Y)',
                            )
                        elif ukuran < 2.5:
                            kandidat = (1, f'fokus gerak "{jenis}" ("{nama_obj}") terlalu kecil ({ukuran:.1f}% layar) pada frame {f}')
                if kandidat is not None and (terburuk is None or kandidat[0] > terburuk[0]):
                    terburuk = kandidat
            if terburuk is not None:
                peringatan.append(terburuk[1])
    scene.frame_set(0)
    return peringatan


def muat_set(file):
    jalur = os.path.join(DIR, "set", file)
    spec = importlib.util.spec_from_file_location(f"set_{os.path.splitext(file)[0]}", jalur)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def jalankan_satu(file_rencana, folder, uji):
    with open(file_rencana, encoding="utf-8") as f:
        rencana = json.load(f)

    # Bersihkan handler render_init agar optimasi stylized tidak bocor ke klip non-stylized berikutnya.
    bpy.app.handlers.render_init.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    inti.mulai(rencana)
    modul = muat_set(rencana["file"])
    akhir = rencana["frame_akhir"]
    interior = getattr(modul, "INTERIOR", False)
    suasana = rencana.get("suasana", "siang")
    inti.lampu(interior, suasana)
    kekuatan = 0.6 if interior else inti.SUASANA.get(suasana, inti.SUASANA["siang"])["langit"]
    inti.dunia(rencana["langit"], kekuatan)
    inti.kamera(rencana["kamera"], akhir)

    obj = modul.bangun(rencana["isi"])
    for g in rencana["gerak"]:
        if g["jenis"] not in inti.GERAK:
            raise ValueError(f'gerak tidak dikenal di {rencana["file"]}: {g["jenis"]}')
        inti.GERAK[g["jenis"]](obj, g["mulai"], g["selesai"], akhir)

    inti.atur_render(folder, uji)
    peringatan = (
        cek_halangan_kamera(akhir, bpy.context.scene.frame_step)
        + cek_fokus_gerak(rencana.get("gerak", []), akhir, rencana.get("zona_subjek"))
        if uji
        else []
    )
    bpy.ops.render.render(animation=True)
    return peringatan


def main():
    for baris in sys.stdin:
        teks = baris.strip()
        if not teks:
            continue
        try:
            tugas = json.loads(teks)
            peringatan = jalankan_satu(tugas["rencana"], tugas["folder"], bool(tugas.get("uji", False)))
            hasil = {"status": 0, "ekor": "", **({"peringatan": peringatan} if peringatan else {})}
        except Exception:
            tb = traceback.format_exc().strip()
            ekor = "\n".join(tb.splitlines()[-20:])
            hasil = {"status": 1, "ekor": ekor}
        print(f"\n{PENANDA}{json.dumps(hasil)}", flush=True)


if __name__ == "__main__":
    main()
