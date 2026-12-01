# Aset 3D Hybrid (`assets/3d/`) & Lapisan Audio Fisika

## 1. Katalog Aset 3D `assets/3d/` (Starter + Pack CC0 Kenney)

Semua aset kendaraan/lingkungan/bangunan diimpor melalui `scripts/blender/aset/impor.py` (`impor_glb` / `impor_blend`) dan otomatis mendapat shading AO + normalisasi alas di `z = 0`. **Khusus maskot yang beraksi fisik, wajib gunakan `impor_maskot()`** (bukan `impor_glb()` kaku) agar engsel bahu/badan/kaki terpasang otomatis dan siap dianimasikan oleh `aset/maskot.py`.

| File | Arah Hadap | Ukuran BBox (`skala = 1.0`) | Kegunaan & Catatan Kontak |
|---|---|---|---|
| `assets/3d/maskot.glb` | **`-Y`** | Lebar `0.63`, Dalam `0.40`, Tinggi `1.74` | Pakai `impor_maskot(...)` dan daftarkan `"aset/maskot.py"` di `dependensi` katalog. Jangkauan tangan saat mendorong (`condong=22°`) `~0.62` ke arah hadap (`0.19` condong bahu + `0.44` lengan). Putar `hadap=90` agar menghadap `+X`. |
| `assets/3d/mobil.glb` | **`+X`** | Panjang `2.25` (`x = -1.13..+1.13`), Lebar `1.32`, Tinggi `1.15` | Sedan stylized (Kenney Car Kit CC0). Bumper belakang di `x = -1.13`. Dorong dari belakang: posisikan maskot di `(mx - (1.13 * s_mobil + 0.62 * s_maskot), my, mz)` dengan `hadap=90`. |
| `assets/3d/taksi.glb` | **`+X`** | Panjang `2.30`, Lebar `1.25`, Tinggi `1.25` | Taksi kuning stylized untuk variasi lalu lintas kota / jalan tol. |
| `assets/3d/ambulans.glb` | **`+X`** | Panjang `2.95`, Lebar `1.36`, Tinggi `1.63` | Ambulans putih-merah stylized untuk topik keselamatan/lalu lintas/gedung. |
| `assets/3d/truk.glb` | **`+X`** | Panjang `3.05`, Lebar `1.41`, Tinggi `1.55` | Truk boks kargo stylized (Kenney Car Kit CC0) untuk beban berat jembatan/jalan tol. |
| `assets/3d/ekskavator.glb` | **`+X`** | Panjang `2.60`, Lebar `1.75`, Tinggi `1.59` | Loader/bulldozer konstruksi untuk topik teknik sipil (jalan tol, bendungan, terowongan, gedung). |
| `assets/3d/motor.glb` | **`+X`** | Panjang `1.44` (`x = -0.72..+0.72`), Lebar `0.54`, Tinggi `1.50` | Motor harian Indonesia + pengendara; material `bodi` bisa diwarnai lewat `warna_bodi`. |
| `assets/3d/kapal.glb` | **`+X`** | Panjang `5.50`, Lebar `2.04`, Tinggi `1.76` | Kapal kargo kontainer stylized (Kenney Watercraft CC0), siap melintas di bawah jembatan tinggi / pelabuhan. |
| `assets/3d/kapal-pesiar.glb` | **`+X`** | Panjang `7.20`, Lebar `1.61`, Tinggi `3.02` | Kapal pesiar 4 cerobong stylized (ala Titanic) untuk topik daya apung kapal baja / maritim. |
| `assets/3d/perahu.glb` | **`+X`** | Panjang `2.40`, Lebar `1.27`, Tinggi `1.07` | Speedboat kecil stylized untuk sungai, danau, dan dermaga. |
| `assets/3d/kapal-layar.glb` | **`+X`** | Panjang `2.60`, Lebar `1.23`, Tinggi `3.27` | Kapal layar stylized untuk topik angin, layar, dan laut. |
| `assets/3d/pesawat.glb` | **`+X`** | Pesawat komersial stylized | Untuk topik bandara, landasan, dan aerodinamika. |
| `assets/3d/rumah.glb` | **`-Y`** | Lebar `3.10`, Dalam `1.93`, Tinggi `1.93` | Rumah hunian stylized berjendela (Kenney Suburban CC0). |
| `assets/3d/kafe.glb` | **`-Y`** | Lebar `1.81`, Dalam `1.85`, Tinggi `3.00` | Ruko/kafe kota bertingkat berpintu depan (`-Y`), siap ditempeli `papan_merek(..., tiang=False)`. |
| `assets/3d/gedung-sedang.glb` | **`-Y`** | Lebar `1.65`, Dalam `1.66`, Tinggi `4.20` | Gedung perkantoran/apartemen menengah untuk latar kota. |
| `assets/3d/gedung.glb` | **`-Y`** | Lebar `3.68`, Dalam `3.68`, Tinggi `7.80` | Gedung pencakar langit kaca bertingkat (Kenney Commercial CC0). |
| `assets/3d/rumah-sakit.glb` | **`-Y`** | Lebar `4.30`, Dalam `3.38`, Tinggi `4.60` | Gedung rumah sakit dengan kanopi & palang hijau. |
| `assets/3d/pohon.glb` | Simetris | Lebar `1.46`, Tinggi `2.80` | Pohon rindang stylized (Kenney Nature CC0); skala `0.75..1.25`. |
| `assets/3d/pohon-cemara.glb` | Simetris | Lebar `1.40`, Tinggi `3.10` | Pohon cemara bertingkat stylized. |
| `assets/3d/pohon-kelapa.glb` | Simetris | Lebar `2.62`, Tinggi `3.60` | Pohon kelapa tropis — cocok untuk dermaga, pantai, sungai, dan desa Indonesia. |
| `assets/3d/batu.glb` | Simetris | Lebar `1.60`, Dalam `2.07`, Tinggi `0.53` | Batu alam stylized untuk tepi sungai, tebing, atau cutaway tanah. |
| `assets/3d/kucing.glb` | **`-Y`** | Lebar `0.48`, Dalam `0.69`, Tinggi `0.65` | Kucing kubus lucu (Kenney Cube Pets CC0) untuk *easter egg* atau prop pendamping. |

### Helper Pose & Aksi Maskot (`scripts/blender/aset/maskot.py`)
- `maskot_dorong(m, dari, ke, mulai, selesai, target=mobil, ke_target=...)` — badan condong ke depan, dua lengan mendorong horizontal, kaki melangkah sinkron dengan perpindahan `target`.
- `maskot_tarik(m, dari, ke, mulai, selesai, target=..., ke_target=...)` — badan condong ke belakang sambil menarik beban.
- `maskot_tunjuk(m, mulai, selesai, sisi="kanan")` — menunjuk objek yang dijelaskan narasi.
- `maskot_pegang_benda(m, benda, mulai, sisi="kanan", lepas_di=..., posisi_lepas=..., durasi_lepas=6)` — menautkan benda ke tangan dengan `CHILD_OF` (pastikan benda sudah dekat tangan pada frame `mulai`); saat `lepas_di`, transformasi dunia di-bake agar benda tidak melompat balik.
- Pose lain yang tersedia: `maskot_jalan`, `maskot_angkat_tangan`, `maskot_oleng`, `maskot_jatuh`, `maskot_lompat`.

### Branding Organik 3D (`scripts/blender/aset/properti.py`)
- `papan_merek(nama, teks="OKE SINI", posisi=(x, y, z), skala=1.0, hadap=0.0, tiang=True, ...)` — pasang 1 papan nama channel yang menyatu alami dengan latar di shot establishing (mis. `DERMAGA OKE SINI`, `STASIUN OKE SINI`, `KOPI OKE SINI`, atau `tiang=False` untuk ditempel di dinding toko/lambung kapal). Daftarkan `"aset/properti.py"` di `dependensi` katalog.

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
