"""Ekspor 24 aset lingkungan CC0 Kenney ke assets/3d/ dalam skala dunia nyata 1:1.

Patokan skala: maskot.glb = tinggi 1.74 m.
Setiap berkas hasil memiliki alas tepat di z = 0.0, pusat XY di (0, 0),
dan transformasi mesh yang sudah dibakar bersih (skala = 1.0).

Jalankan lewat Blender headless:
    blender --background --python scripts/blender/kurasi-aset-lingkungan.py
"""

import os
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

AKAR = Path(__file__).resolve().parents[2]
FOLDER_SUMBER = Path(os.environ.get("ASET_3D_SUMBER", r"G:\asset 3D"))
FOLDER_TUJUAN = AKAR / "assets" / "3d"

# (nama_output, path_relatif_kenney, sumbu_acuan, ukuran_target_meter)
# sumbu_acuan: "z" = tinggi total, "xy" = bentang horizontal terpanjang (panjang/lebar)
DAFTAR_ASET = [
    # Vegetasi & Rawa
    ("rumput.glb", "kenney_nature-kit/Models/GLTF format/grass_large.glb", "z", 0.45),
    ("rumput-daun.glb", "kenney_nature-kit/Models/GLTF format/grass_leafsLarge.glb", "z", 0.55),
    ("semak.glb", "kenney_nature-kit/Models/GLTF format/plant_bushDetailed.glb", "z", 0.78),
    ("semak-besar.glb", "kenney_nature-kit/Models/GLTF format/plant_bushLarge.glb", "z", 1.15),
    ("bunga.glb", "kenney_nature-kit/Models/GLTF format/flower_yellowA.glb", "z", 0.38),
    ("teratai.glb", "kenney_nature-kit/Models/GLTF format/lily_large.glb", "xy", 0.72),
    # Batu & Tebing
    ("batu-kecil.glb", "kenney_nature-kit/Models/GLTF format/rock_smallA.glb", "z", 0.42),
    ("batu-besar.glb", "kenney_nature-kit/Models/GLTF format/rock_largeA.glb", "z", 0.95),
    ("batu-tinggi.glb", "kenney_nature-kit/Models/GLTF format/rock_tallA.glb", "z", 1.65),
    ("kayu-gelondong.glb", "kenney_nature-kit/Models/GLTF format/log_stack.glb", "z", 0.72),
    ("tebing-batu.glb", "kenney_nature-kit/Models/GLTF format/cliff_large_rock.glb", "z", 3.20),
    # Variasi Pohon
    ("pohon-rindang.glb", "kenney_nature-kit/Models/GLTF format/tree_detailed.glb", "z", 5.20),
    ("pohon-pinus.glb", "kenney_nature-kit/Models/GLTF format/tree_pineRoundA.glb", "z", 5.80),
    ("pohon-palem-miring.glb", "kenney_nature-kit/Models/GLTF format/tree_palmBend.glb", "z", 5.60),
    # Permukiman & Teras
    ("rumah-modern.glb", "kenney_city-kit-suburban_20/Models/GLB format/building-type-d.glb", "z", 5.40),
    ("rumah-tingkat.glb", "kenney_city-kit-suburban_20/Models/GLB format/building-type-f.glb", "z", 6.50),
    ("pagar-kayu.glb", "kenney_city-kit-suburban_20/Models/GLB format/fence.glb", "z", 0.95),
    ("pot-tanaman.glb", "kenney_city-kit-suburban_20/Models/GLB format/planter.glb", "z", 0.68),
    ("kanopi-toko.glb", "kenney_city-kit-commercial_2.1/Models/GLB format/detail-awning-wide.glb", "z", 0.85),
    # Laut & Pelabuhan
    ("pelampung.glb", "kenney_watercraft-pack/Models/GLB format/buoy.glb", "z", 2.10),
    ("pelampung-bendera.glb", "kenney_watercraft-pack/Models/GLB format/buoy-flag.glb", "z", 2.40),
    ("kontainer.glb", "kenney_watercraft-pack/Models/GLB format/cargo-container-a.glb", "z", 2.55),
    ("perahu-nelayan.glb", "kenney_watercraft-pack/Models/GLB format/boat-fishing-small.glb", "xy", 4.80),
    ("kapal-tunda.glb", "kenney_watercraft-pack/Models/GLB format/boat-tug-a.glb", "xy", 8.00),
]


def _ekspor_satu(nama_out: str, rel_sumber: str, sumbu: str, target: float) -> tuple[float, float, float]:
    sumber = FOLDER_SUMBER / rel_sumber
    if not sumber.exists():
        raise FileNotFoundError(f"Sumber Kenney tidak ditemukan: {sumber}")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(sumber))
    bpy.context.view_layer.update()

    meshes = [
        o for o in bpy.data.objects
        if o.type == "MESH"
        and not any(c.name.startswith("glTF_not_exported") for c in o.users_collection)
    ]
    if not meshes:
        raise RuntimeError(f"Tidak ada mesh di {sumber}")

    # Bakar world matrix ke geometri setiap mesh lalu lepas parent
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        if o.data.users > 1:
            o.data = o.data.copy()
        o.data.transform(mw)
        if mw.determinant() < 0:
            o.data.flip_normals()
        o.matrix_world = Matrix.Identity(4)

    # Hapus objek non-mesh (Empty / armature widget)
    for o in list(bpy.data.objects):
        if o not in meshes:
            bpy.data.objects.remove(o, do_unlink=True)

    # Hitung batas keseluruhan vertex
    mins = Vector((float("inf"), float("inf"), float("inf")))
    maxs = Vector((float("-inf"), float("-inf"), float("-inf")))
    for o in meshes:
        for v in o.data.vertices:
            co = v.co
            if co.x < mins.x:
                mins.x = co.x
            if co.y < mins.y:
                mins.y = co.y
            if co.z < mins.z:
                mins.z = co.z
            if co.x > maxs.x:
                maxs.x = co.x
            if co.y > maxs.y:
                maxs.y = co.y
            if co.z > maxs.z:
                maxs.z = co.z

    dx = maxs.x - mins.x
    dy = maxs.y - mins.y
    dz = maxs.z - mins.z
    acuan = dz if sumbu == "z" else max(dx, dy)
    if acuan <= 1e-6:
        raise RuntimeError(f"Dimensi tidak valid ({dx}, {dy}, {dz}) pada {sumber}")

    faktor = target / acuan
    geser = Vector((-(mins.x + maxs.x) * 0.5, -(mins.y + maxs.y) * 0.5, -mins.z))
    mat_norm = Matrix.Scale(faktor, 4) @ Matrix.Translation(geser)

    for o in meshes:
        o.data.transform(mat_norm)
        o.data.update()

    tujuan = FOLDER_TUJUAN / nama_out
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(tujuan),
        export_format="GLB",
        export_materials="EXPORT",
        export_normals=True,
        export_yup=True,
    )
    return (dx * faktor, dy * faktor, dz * faktor)


def main():
    gagal = []
    total_bytes = 0
    for nama_out, rel_sumber, sumbu, target in DAFTAR_ASET:
        try:
            dx, dy, dz = _ekspor_satu(nama_out, rel_sumber, sumbu, target)
            ukuran = (FOLDER_TUJUAN / nama_out).stat().st_size
            total_bytes += ukuran
            print(f"[OK] {nama_out:24s} -> {dx:.2f} x {dy:.2f} x {dz:.2f} m ({ukuran/1024:.1f} KB)")
        except Exception as err:
            gagal.append((nama_out, str(err)))
            print(f"[GAGAL] {nama_out}: {err}", file=sys.stderr)

    print(f"Selesai: {len(DAFTAR_ASET) - len(gagal)}/{len(DAFTAR_ASET)} aset ({total_bytes/1024:.1f} KB total)")
    if gagal:
        sys.exit(1)


if __name__ == "__main__":
    main()
