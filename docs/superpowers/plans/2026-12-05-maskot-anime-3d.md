# Upgrade Visual Maskot 3D Gaya Anime Jepang Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild `assets/3d/maskot.glb` with a sculpted 3D Japanese anime head (oval-V jawline, small 3D nose, 3D ears), layered 3D swept anime hair, expressive Japanese anime face texture, and minimalist casual outfit while preserving 100% compatibility with the 45-bone rig, 6 NLA animations, and all 14 animation helpers.

**Architecture:** Keep `character-medium.glb` (Kenney CC0) for the 45-bone armature, 6 embedded NLA clips, and humanoid body mesh (neck down). In `scripts/blender/bangun-maskot.py`, replace the legacy Kenney head dome with a procedurally sculpted smooth anime head + layered 3D hair locks weighted 100% to the `Head` bone and joined into the single skinned mesh (`materials[0]` = `skin` packed 1024x1024 PNG, `materials[1]` = `rambut` dark espresso). In `scripts/blender/buat-skin-maskot.mjs`, redraw the 1024x1024 SVG atlas with Japanese anime facial features mapped to the new head UV and the minimalist casual outfit (warm-grey t-shirt, charcoal trousers, off-white dark-sole sneakers).

**Tech Stack:** Blender 4.x headless Python (`bpy`, `bmesh`, `mathutils`), Node.js (`sharp`, `node:test`), Soft-Anime EEVEE lookdev (`scripts/blender/aset/lookdev.py`).

**Spec:** `docs/superpowers/specs/2026-12-05-maskot-anime-3d-design.md`

## Global Constraints
- Must preserve exact 45-bone armature and 6 NLA clips (`idle`, `walk`, `run`, `jump`, `crouch`, `death`) in `assets/3d/maskot.glb`.
- Standing `Idle` height must stay within `1.68..1.80 m` (target `1.74 m`), width `< 1.0 m` (not stuck in T-pose), floor base `|min_z| < 0.06 m`.
- Single unified skinned `MESH` object under the armature; `materials[0]` must retain a packed `TEX_IMAGE` node so `tests/3d/maskot.test.mjs` and `_konversi_bahan_soft_anime` work cleanly.
- Do not modify `scripts/blender/aset/maskot.py` animation helpers or existing episode files.
- Keep total mesh polygon count lightweight (`<= 6,500` polygons) so batch `3d:uji` and Grease Pencil `AnimeLineArt` remain fast.
- Palette pinned by spec: skin `#F8C9B0`, hair `#2A2120`, t-shirt `#AAA59F`, trousers `#4A494D`, sneakers `#E6E8EC` with dark sole `#32363C`.

## Review Focus
1. **Neck seam gap on head rotation:** Rotating `Head` (`maskot_lihat` / `maskot_angguk`) could expose a hollow gap between the new sculpted head and the Kenney neck cylinder if the head base sits too high or lacks overlap. Pinned in Task 2 test by verifying head base `min_z` overlaps neck top (`z <= 2.66` in local rest space) and checking rotated head in visual verification.
2. **UV distortion or inverted face orientation:** Front-facing anime eyes/mouth could end up mirrored, upside down, or clipped onto the back (`+Y`) instead of front (`-Y`) if UV projection uses wrong axis sign. Pinned in Task 2 test by verifying front face vertices (`y < -0.25`) map cleanly inside the SVG face rectangle `(180..460, 140..360)` and verified visually from 4 angles in Task 3.
3. **Multi-mesh / missing texture regression:** Leaving hair or ears as separate mesh objects breaks `next(c for c in statis.children_recursive if c.type == "MESH")` in `maskot.test.mjs` or drops `TEX_IMAGE` on `materials[0]`. Pinned in Task 2 test by asserting exactly 1 `MESH` child under the armature, `materials[0]` has packed `TEX_IMAGE`, and `len(materials) == 2`.
4. **3D hair / head inflating height or bounding box:** Tall top hair spikes could push `Idle` height outside `1.68..1.80 m` or shift feet off `z = 0` if normalization runs before geometry assembly. Pinned in Task 2 by running `_ukur_idle` normalization AFTER head+hair join, and verified by `maskot.test.mjs` (`1.68 <= dz <= 1.80`, `|min_z| < 0.06`).
5. **Sleeves / forearm UV bleed from old orange jacket:** Old `buat-skin-maskot.mjs` painted rolled orange jacket cuffs onto `y: 524..592` in the forearm UV region (`x: 639..1024`), which would leave stray orange bands on bare arms of the new short-sleeve t-shirt. Pinned in Task 1 test by verifying the SVG has zero old orange jacket hex codes (`#EE6734`, `#DC5220`, `#BA3E12`, `#C94617`) and contains the new casual palette hexes.

---

### Task 1: Redraw Minimalist Casual Outfit & Japanese Anime Face Texture

**Files:**
- Modify: `scripts/blender/buat-skin-maskot.mjs:8-85`
- Test: `tests/3d/maskot-skin.test.mjs` (Create)

**Interfaces:**
- Consumes: `sharp` (already installed)
- Produces: `export const SVG_SKIN_MASKOT: string` and `export const buatSkinMaskot(outPath?: string) -> Promise<string>` in `scripts/blender/buat-skin-maskot.mjs` producing a valid 1024x1024 PNG matching the `character-medium.glb` body UV map and the front-face UV map (`x: 0..639, y: 0..490`).

- [ ] **Step 1: Write the failing test in `tests/3d/maskot-skin.test.mjs`**

```javascript
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import sharp from 'sharp';
import {SVG_SKIN_MASKOT, buatSkinMaskot} from '../../scripts/blender/buat-skin-maskot.mjs';

test('SVG_SKIN_MASKOT memakai palet anime kasual minimalis tanpa sisa jaket oranye lama', async () => {
  for (const lama of ['#EE6734', '#DC5220', '#BA3E12', '#C94617', '#F5C518']) {
    assert.ok(!SVG_SKIN_MASKOT.includes(lama), `Masih ada warna lama ${lama}`);
  }
  for (const baru of ['#F8C9B0', '#AAA59F', '#4A494D', '#E6E8EC', '#32363C']) {
    assert.ok(SVG_SKIN_MASKOT.includes(baru), `Warna baru ${baru} belum ada`);
  }

  const out = path.join(os.tmpdir(), `uji-skin-maskot-${process.pid}.png`);
  try {
    await buatSkinMaskot(out);
    const meta = await sharp(out).metadata();
    assert.equal(meta.width, 1024);
    assert.equal(meta.height, 1024);
  } finally {
    fs.rmSync(out, {force: true});
  }
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `node --test tests/3d/maskot-skin.test.mjs`
Expected: FAIL on old color `#EE6734` still present in `SVG_SKIN_MASKOT`.

- [ ] **Step 3: Update `SVG_SKIN_MASKOT` in `scripts/blender/buat-skin-maskot.mjs`**

Redraw all four UV atlas quadrants of the 1024x1024 SVG:
1. **Head & Face (`x: 0..639, y: 0..490`):** Warm anime skin gradient (`#F8C9B0` to `#F0B99C`), clean neck shadow, subtle ear shading on left/right UV edges, **no painted flat hair cap** (since 3D hair covers the scalp; keep subtle dark hairline shadow `#2A2120` only near the top scalp `y: 0..105` so no bald skin peeks under hair partings). Draw Japanese anime facial features centered at `cx = 320`:
   - Large clean almond anime eyes (`cx = 266` and `374`, `cy = 248`) with crisp dark upper lash arcs (`#1A1B22`), clean sclera (`#FFFFFF`), dark charcoal-slate gradient iris (`#2A303C` -> `#4A5568`), crisp dual white specular highlights, and thin lower lash hint.
   - Neat Japanese anime eyebrows (`#2A2120`, gentle natural arch above eyes).
   - Minimal anime nose bridge shadow (`#DC9E82`) aligned with the 3D nose tip, soft subtle cheek warmth (`#F29982`, low opacity `0.18`), and clean friendly slim anime smile (`#8C4F42`).
2. **Torso & Short Sleeves (`x: 0..639, y: 490..1024`):** Warm-grey/taupe t-shirt (`#AAA59F` to `#9B9690`), crisp crew-neck collar ribbing + neck skin V/U opening (`#F8C9B0`) at top center, subtle t-shirt bottom hem seam line (`#86817B`) near `y = 995..1024`.
3. **Forearms, Hands & Sneakers (`x: 639..1024, y: 0..764`):**
   - Bare forearms & hands (`x: 824..1024, y: 134..524` and `x: 639..1024, y: 524..764`) filled with clean anime skin (`#F8C9B0` gradient) with only a thin warm-grey short-sleeve hem band (`#9E9993` + `#85807A` shadow, `y: 524..544`) at the upper arm transition, zero orange cuffs.
   - Sneakers (`x: 639..824, y: 134..524` + sole region `x: 639..1024, y: 0..134`): dark charcoal outsole (`#32363C`), clean off-white/light-grey upper (`#E6E8EC`), crisp light-grey toe/tongue shading (`#D1D5DB`), and neat laced detail (`#F8FAFC`).
4. **Trousers (`x: 611..1024, y: 764..1024`):** Straight-fit charcoal grey trousers (`#4A494D` to `#3E3D42`) with subtle waistband seam (`#353438`) and ankle hem shading (`#323136`).

- [ ] **Step 4: Run test to verify it passes**

Run: `node --test tests/3d/maskot-skin.test.mjs`
Expected: PASS (1/1).

---

### Task 2: Sculpt 3D Anime Head & Layered 3D Anime Hair in `bangun-maskot.py` and Rebuild `assets/3d/maskot.glb`

**Files:**
- Modify: `scripts/blender/bangun-maskot.py:53-146`
- Regenerate: `assets/3d/maskot.glb`
- Modify: `tests/3d/maskot.test.mjs:40-56`

**Interfaces:**
- Consumes: `buatSkinMaskot()` via `scripts/blender/buat-skin-maskot.mjs` (Task 1) and `character-medium.glb` + 6 animations from `DEFAULT_ASSET_DIR`.
- Produces: `_ganti_kepala_dan_rambut_anime(mesh, arm)` inside `scripts/blender/bangun-maskot.py`, and rebuilt `assets/3d/maskot.glb` passing all existing + new geometry/material/seam/UV checks in `tests/3d/maskot.test.mjs`.

- [ ] **Step 1: Add failing assertions to `tests/3d/maskot.test.mjs` covering the Review Focus items**

Extend section `# 1. Uji impor_glb statis` in `tests/3d/maskot.test.mjs` to assert:
- Exactly 1 `MESH` object under `statis.children_recursive` (`len(meshes_s) == 1`).
- `len(mesh_s.data.materials) == 2` (`materials[0]` has packed `TEX_IMAGE`, `materials[1].name` contains `rambut`).
- Polygon count stays lightweight (`1800 <= len(mesh_s.data.polygons) <= 6500` — confirms sculpted 3D anime head + 3D hair replaced the flat 1604-poly head while staying render-fast).
- Head vertex group has sculpted 3D nose/ear/hair volume and its base overlaps neck cleanly without a gap (in evaluated Idle pose and rotated `maskot_lihat` pose).

- [ ] **Step 2: Run test to verify the new assertions fail on the old `assets/3d/maskot.glb`**

Run: `node --test tests/3d/maskot.test.mjs`
Expected: FAIL because current `maskot.glb` has `len(materials) == 1` and `polys == 1604 < 1800`.

- [ ] **Step 3: Implement `_ganti_kepala_dan_rambut_anime(mesh, arm)` in `scripts/blender/bangun-maskot.py`**

Implement procedural `bmesh` assembly in `character-medium.glb` local rest coordinates (where `Head` bone starts at `(0, -0.0088, 2.6985)`, front is `-Y`, neck top is around `z = 2.56..2.66`):
1. **Remove old Kenney head vertices:** Identify and delete vertices whose primary vertex group is `Head` and `co.z >= 2.66` (keeping the lower neck transition vertices intact, and seating the new anime head base down to `z = 2.63` so it solidly overlaps the top of the neck with zero gap when `Head` pitches or yaws).
2. **Build sculpted 3D Anime Head (`material_index = 0`, `Head` weight = `1.0`):**
   - Start from a UV sphere (`28` segments x `20` rings) centered around `(0, -0.02, 3.16)` with base radii `(0.40, 0.43, 0.48)`, then apply smooth anime sculptural deformation:
     - Taper lower front jaw (`z < 3.05, y < 0.05`) inward in `X` and gently down/forward to a soft oval-V anime chin around `(0, -0.34, 2.65)`.
     - Gently flatten the upper cheek/eye plane on `-Y` so anime eyes sit cleanly without bulging distortion.
     - Add a subtle sculpted 3D anime nose ridge & petite tip protruding cleanly at `(0, -0.45, 3.02)` (small and crisp, not round Pixar).
     - Add two sculpted 3D ears on `±X` (`x = ±0.39, y = 0.03, z = 3.03`, slightly tilted back, smooth shaded).
   - Assign clean cylindrical-front UVs to all head vertices: front `-Y` centered at `u = 320/1024`, spanning `u in [0.04, 0.59]` and `v in [1 - 430/1024, 1 - 40/1024]` so the eye centers `(266, 248)` & `(374, 248)`, nose `(320, 290)`, and mouth `(320, 336)` align accurately on the front face (`y < -0.25`) with zero mirroring.
3. **Build layered 3D Anime Hair (`material_index = 1`, `rambut` `#2A2120`, `Head` weight = `1.0`):**
   - Base sculpted skullcap closely hugging the upper/back/side scalp with slight volume offset (`+0.035..0.06 m`) and tapered nape at the back (`+Y`).
   - Layered curved tapered 3D hair locks (using clean multi-segment swept rib/tube strips with pinched tips, `smooth` shading):
     - **Crown volume & swept top layers** (5-6 overlapping curved broad locks sweeping slightly from an off-center right-to-left parting, matching the approved concept silhouette).
     - **Soft side-swept anime bangs (poni ringan)** (5-6 tapered curved strands framing the forehead above the eyebrows without covering the eyes, leaving an airy off-center part).
     - **Sideburns & back layered locks** (neat tapered strands framing the ears and back neck).
   - Ensure all normals point outward (`bmesh.ops.recalc_face_normals`), smooth-shade head + hair polygons, and create material slot 1 `rambut` (`Principled BSDF`, Base Color `#2A2120`, Roughness `0.72`, Specular IOR Level `0.25`).
4. **Normalize AFTER joining head & hair:** Run `_ganti_kepala_dan_rambut_anime(mesh, arm)` BEFORE `_ukur_idle` height normalization so `TINGGI_TARGET = 1.74 m` and `min_z = 0.0` account for the exact final hair crown height!

- [ ] **Step 4: Rebuild `assets/3d/maskot.glb` and run `tests/3d/maskot.test.mjs`**

Run:
1. Build: `blender -b --factory-startup --python-exit-code 1 -P scripts/blender/bangun-maskot.py` (using `cariBlender()`)
2. Test: `node --test tests/3d/maskot.test.mjs tests/3d/maskot-skin.test.mjs`
Expected: `OK maskot -> ...` and all tests PASS (0 fail).

---

### Task 3: Soft-Anime 4-Angle Visual Turnaround Inspection & Polish Pass

**Files:**
- Inspect/polish (if needed): `scripts/blender/bangun-maskot.py`, `scripts/blender/buat-skin-maskot.mjs`, `assets/3d/maskot.glb`
- Temporary render output (in artifact dir, not repo): `maskot-turntable-anime.jpg`

**Interfaces:**
- Consumes: `assets/3d/maskot.glb`, `scripts/blender/aset/impor.py` (`impor_maskot`), `scripts/blender/aset/lookdev.py` (`terapkan_panggung_anime`), `scripts/blender/aset/maskot.py` (`maskot_lihat`).
- Produces: 4-angle + close-up face contact sheet rendered directly in Blender EEVEE `lookdev: "anime"` mode for visual sign-off.

- [ ] **Step 1: Render 5-panel Soft-Anime contact sheet (Front, 3/4 Front-Left, Side Profile, Back, Close-Up Face with `maskot_lihat` head turn)**

Run a scratch Blender script importing `assets/3d/maskot.glb` via `impor_maskot()`, applying `terapkan_panggung_anime(suasana="studio", interior=True)`, and compositing the 5 views via `sharp` into the artifact directory.

- [ ] **Step 2: Visually inspect the rendered Soft-Anime contact sheet with `read_file`**

Check every item:
- Anime face readability (eye placement, symmetry, expression warmth, no UV stretch).
- 3D hair volume & silhouette from front, 3/4, side, and back (clean *Line Art*, no floating strands, no bald gaps, bangs not blocking eyes).
- Neck seam clean both straight and rotated (`maskot_lihat`).
- Minimalist casual outfit clean (warm-grey short-sleeve t-shirt, bare forearms with zero orange cuff bleed, charcoal trousers, off-white dark-sole sneakers).

- [ ] **Step 3: Polish geometry/UV/hair curves if any visual issue appears, rebuild `assets/3d/maskot.glb`, and re-render until clean**

- [ ] **Step 4: Run final full verification suite**

Run: `node --test tests/3d/maskot-skin.test.mjs tests/3d/maskot.test.mjs`
Expected: All tests PASS with 0 failures.
