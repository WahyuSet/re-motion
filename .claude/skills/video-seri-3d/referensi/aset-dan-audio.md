# Aset 3D Hybrid (`assets/3d/`) & Lapisan Audio Fisika

## 1. Katalog Aset Starter `assets/3d/`

Semua aset kendaraan/lingkungan diimpor melalui `scripts/blender/aset/impor.py` (`impor_glb` / `impor_blend`) dan otomatis mendapat shading AO + normalisasi alas di `z = 0`. **Khusus maskot yang beraksi fisik, wajib gunakan `impor_maskot()`** (bukan `impor_glb()` kaku) agar engsel bahu/badan/kaki terpasang otomatis dan siap dianimasikan oleh `aset/maskot.py`.

| File | Arah Hadap | Ukuran BBox (`skala = 1.0`) | Kegunaan & Catatan Kontak |
|---|---|---|---|
| `assets/3d/maskot.glb` | **`-Y`** | Lebar `0.63`, Dalam `0.40`, Tinggi `1.74` | Pakai `impor_maskot(...)` dan daftarkan `"aset/maskot.py"` di `dependensi` katalog. Jangkauan tangan saat mendorong (`condong=22°`) `~0.62` ke arah hadap (`0.19` condong bahu + `0.44` lengan). Putar `hadap=90` agar menghadap `+X`. |
| `assets/3d/mobil.glb` | **`+X`** | Panjang `2.25` (`x = -1.12..+1.13`), Lebar `0.98`, Tinggi `0.98` | Bumper belakang di `x = -1.12`. Dorong dari belakang: posisikan maskot di `(mx - (1.12 * s_mobil + 0.62 * s_maskot), my, mz)` dengan `hadap=90`. |
| `assets/3d/motor.glb` | **`+X`** | Panjang `1.44` (`x = -0.72..+0.72`), Lebar `0.54`, Tinggi `1.50` | Motor harian Indonesia + pengendara; material `bodi` bisa diwarnai lewat `warna_bodi`. |
| `assets/3d/truk.glb` | **`+X`** | Panjang `3.05`, Lebar `1.21`, Tinggi `1.36` | Truk kargo 6 roda; mendukung `warna_bodi`. |
| `assets/3d/kapal.glb` | **`+X`** | Panjang `5.50`, Lebar `1.64`, Tinggi `2.88` | Kapal kontainer berhaluan lancip, siap melintas di bawah jembatan tinggi. |
| `assets/3d/rumah.glb` | **`-Y`** | Lebar `2.88`, Dalam `2.35`, Tinggi `2.54` | Rumah kampung genteng merah berteras. |
| `assets/3d/pohon.glb` | Simetris | Lebar `1.70`, Tinggi `2.78` | Pohon low-poly multi-cluster 2 nuansa hijau; skala `0.75..1.25`. |

### Helper Pose & Aksi Maskot (`scripts/blender/aset/maskot.py`)
- `maskot_dorong(m, dari, ke, mulai, selesai, target=mobil, ke_target=...)` — badan condong ke depan, dua lengan mendorong horizontal, kaki melangkah sinkron dengan perpindahan `target`.
- `maskot_tarik(m, dari, ke, mulai, selesai, target=..., ke_target=...)` — badan condong ke belakang sambil menarik beban.
- `maskot_tunjuk(m, mulai, selesai, sisi="kanan")` — menunjuk objek yang dijelaskan narasi.
- `maskot_pegang_benda(m, benda, mulai, sisi="kanan", lepas_di=..., posisi_lepas=..., durasi_lepas=6)` — menautkan benda ke tangan dengan `CHILD_OF` (pastikan benda sudah dekat tangan pada frame `mulai`); saat `lepas_di`, transformasi dunia di-bake agar benda tidak melompat balik.
- Pose lain yang tersedia: `maskot_jalan`, `maskot_angkat_tangan`, `maskot_oleng`, `maskot_jatuh`, `maskot_lompat`.

**Cara upgrade aset dengan pack CC0 (Kenney / Quaternius / Poly Pizza) atau model Blender manual:**
1. Simpan file `.glb` baru ke `assets/3d/<nama>.glb` (menimpa nama yang sama) — `hashRencana` otomatis mendeteksi perubahan file biner tersebut.
2. Untuk karakter ber-rig `.blend`, simpan sebagai `assets/3d/maskot.blend` dengan koleksi bernama `Maskot`, lalu panggil `impor_blend("maskot", "maskot.blend", "Maskot", ...)`.

## 2. Look-Dev Stylized (`scripts/blender/aset/lookdev.py`)

Aktifkan `"lookdev": "stylized"` di `scripts/blender/katalog.json`, lalu panggil di awal `bangun(isi)`:
- `aktifkan_panggung_stylized(suasana)` — menyalakan 3-point lighting (Key Sun 3/4 + Sky Fill + Rim Light) dipadu `AgX - Medium High Contrast` + EEVEE Raytracing/Fast GI di `inti.py`.
- `bahan_stylized(hexs, kasar, logam, ao, noise, bump, kabut)` — material ber-AO dengan micro-bump & kabut jarak jauh opsional.
- `bahan_air(hexs, alfa, riak, kekuatan)` — permukaan air reflektif beriak.
- `permukaan_jalan(nama, panjang, lebar, posisi)` — aspal bermarka putih putus-putus + trotoar + pagar.
- `blok_tebing(nama, x, y, panjang_x, lebar_y, z_atas, z_bawah, tebal_rumput, mat_tanah, mat_rumput)` — susun balok tanah + rumput tanpa bidang vertikal koplanar (bebas *Z-fighting*).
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
| `switch` | Klik saklar mekanis, aliran listrik/sistem aktif, pengunci terpasang, atau lampu menyala |

### BGM & Auto-Ducking
- Pasang `music: 'music/seri/<nama>.mp3'` dan `musicVolume: 0.14` di tingkat `ExplainerScript`.
- `ExplainerVideo.tsx` otomatis menurunkan volume BGM saat narasi berbicara (*auto-ducking*) dan menaikkan sedikit saat jeda antar kalimat.

### Voiceover Ekspresif
- Ekspor naskah bersih dengan `npm run narasi -- <slug>` -> `narasi/<slug>/naskah-full.txt`.
- Untuk hasil terbaik setara referensi, rekam suara manusia atau pakai TTS ekspresif (intonasi *"Eh..."*, jeda komedi pendek, energi naik di *"Sekarang..."*). `edge-tts` dipakai hanya untuk prototipe cepat.
- Potong & sinkronkan timestamp per kata dengan `node scripts/potong-narasi.mjs <slug> "<file-audio>"`.
