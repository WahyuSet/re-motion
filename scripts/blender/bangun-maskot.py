# Builder aset maskot artikulasi 45-tulang (@okesini-id Casual) -> assets/3d/maskot.glb.
# Pemakaian: blender -b --factory-startup --python-exit-code 1 -P scripts/blender/bangun-maskot.py -- [--asset-dir <path>] [--skin <png>] [--out <glb>]

import os
import subprocess
import sys
import tempfile

import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_ASSET_DIR = os.environ.get("KENNEY_CHAR_DIR", r"G:\asset 3D\Animated Charackter")
DEFAULT_OUT = os.path.join(REPO_ROOT, "assets", "3d", "maskot.glb")
SKIN_SCRIPT = os.path.join(REPO_ROOT, "scripts", "blender", "buat-skin-maskot.mjs")
AKSI_DISEMARKAN = ("idle", "walk", "run", "jump", "crouch", "death")
TINGGI_TARGET = 1.74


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
        bsdf.inputs["Roughness"].default_value = 0.78
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.22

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
        print(f"OK maskot -> {out_glb} (dz={dz:.3f}m, skala={skala:.4f}, size={os.path.getsize(out_glb)/1024:.1f}KB)")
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
