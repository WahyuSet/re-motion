# Aset 3D Hybrid (`assets/3d/`) & Lapisan Audio Fisika

## 1. Katalog Aset Starter `assets/3d/`

Semua aset di bawah ini diimpor oleh set Blender melalui `scripts/blender/aset/impor.py` (`impor_glb` / `impor_blend`) dan otomatis mendapat shading AO + normalisasi alas di `z = 0`.

| File | Kegunaan | Catatan |
|---|---|---|
| `assets/3d/maskot.glb` | Maskot `@okesini` stylized | Bisa diganti `assets/3d/maskot.blend` ber-rig armature kapan saja via `impor_blend()` |
| `assets/3d/motor.glb` | Motor harian Indonesia + pengendara | Menghadap `+X`, material `bodi` bisa diwarnai ulang lewat `warna_bodi` |
| `assets/3d/mobil.glb` | Mobil kota (hatchback/sedan) | Menghadap `+X`, mendukung `warna_bodi` |
| `assets/3d/truk.glb` | Truk kargo 6 roda | Menghadap `+X`, mendukung `warna_bodi` |
| `assets/3d/kapal.glb` | Kapal kontainer berhaluan lancip | Menghadap `+X`, siap melintas di bawah jembatan tinggi |
| `assets/3d/rumah.glb` | Rumah kampung genteng merah berteras | Menghadap `-Y` |
| `assets/3d/pohon.glb` | Pohon low-poly multi-cluster 2 nuansa hijau | Skala bisa divariasikan `0.75..1.25` |

**Cara upgrade aset dengan pack CC0 (Kenney / Quaternius / Poly Pizza) atau model Blender manual:**
1. Simpan file `.glb` baru ke `assets/3d/<nama>.glb` (menimpa nama yang sama) — `hashRencana` otomatis mendeteksi perubahan file biner tersebut.
2. Untuk karakter ber-rig `.blend`, simpan sebagai `assets/3d/maskot.blend` dengan koleksi bernama `Maskot`, lalu panggil `impor_blend("maskot", "maskot.blend", "Maskot", ...)`.

## 2. Look-Dev Stylized (`scripts/blender/aset/lookdev.py`)

Aktifkan `"lookdev": "stylized"` di `scripts/blender/katalog.json`, lalu panggil di awal `bangun(isi)`:
- `aktifkan_panggung_stylized(suasana)` — menyalakan 3-point lighting (Key Sun 3/4 + Sky Fill + Rim Light) dipadu `AgX - Medium High Contrast` + EEVEE Raytracing/Fast GI di `inti.py`.
- `bahan_stylized(hexs, kasar, logam, ao, noise, bump, kabut)` — material ber-AO dengan micro-bump & kabut jarak jauh opsional.
- `bahan_air(hexs, alfa, riak, kekuatan)` — permukaan air reflektif beriak.
- `permukaan_jalan(nama, panjang, lebar, posisi)` — aspal bermarka putih putus-putus + trotoar + pagar.
- `bukit_organik(...)` — kontur bukit low-poly bergelombang dengan kabut horizon.

## 3. Lapisan Audio: SFX Fisika, BGM, & VO Ekspresif

### 6 SFX Fisika di `public/sfx/` (dibuat oleh `node scripts/buat-sfx-explainer.mjs`)
Pasang langsung di level scene lewat `scene.sfx: [{name, di, delay?, volume?}]` tanpa perlu prop 2D:

| Nama SFX | Kapan Dipakai |
|---|---|
| `crack` | Bambu patah, jalan/beton retak, sambungan pecah |
| `splash` | Motor/benda nyemplung ke parit/sungai |
| `wind` | Hembusan angin kencang memuntir jembatan atau menerbangkan atap |
| `clank` | Pemasangan balok baja I, tiang pancang, kabel, atau rangka pengaku |
| `rumble` | Pilar ambles di lumpur, tribun ambles, gempa/beban berat |
| `switch` | Lampu sorot malam menara/stadion menyala |

### BGM & Auto-Ducking
- Pasang `music: 'music/seri/<nama>.mp3'` dan `musicVolume: 0.14` di tingkat `ExplainerScript`.
- `ExplainerVideo.tsx` otomatis menurunkan volume BGM saat narasi berbicara (*auto-ducking*) dan menaikkan sedikit saat jeda antar kalimat.

### Voiceover Ekspresif
- Ekspor naskah bersih dengan `npm run narasi -- <slug>` -> `narasi/<slug>/naskah-full.txt`.
- Untuk hasil terbaik setara referensi, rekam suara manusia atau pakai TTS ekspresif (intonasi *"Eh..."*, jeda komedi pendek, energi naik di *"Sekarang..."*). `edge-tts` dipakai hanya untuk prototipe cepat.
- Potong & sinkronkan timestamp per kata dengan `node scripts/potong-narasi.mjs <slug> "<file-audio>"`.
