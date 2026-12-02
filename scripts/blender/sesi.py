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

DIR = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, DIR)

import inti  # noqa: E402

PENANDA = "__SESI_HASIL__ "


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
    bpy.ops.render.render(animation=True)


def main():
    for baris in sys.stdin:
        teks = baris.strip()
        if not teks:
            continue
        try:
            tugas = json.loads(teks)
            jalankan_satu(tugas["rencana"], tugas["folder"], bool(tugas.get("uji", False)))
            hasil = {"status": 0, "ekor": ""}
        except Exception:
            tb = traceback.format_exc().strip()
            ekor = "\n".join(tb.splitlines()[-20:])
            hasil = {"status": 1, "ekor": ekor}
        print(f"\n{PENANDA}{json.dumps(hasil)}", flush=True)


main()
