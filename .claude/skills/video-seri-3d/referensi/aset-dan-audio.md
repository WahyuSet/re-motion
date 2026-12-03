# Aset 3D Hybrid (`assets/3d/`), Helper Sinematik & Audio Fisika

## 1. Katalog Aset 3D `assets/3d/` (Starter + Pack CC0 Kenney)

Semua aset kendaraan/lingkungan/bangunan diimpor melalui `scripts/blender/aset/impor.py` (`impor_glb` / `impor_blend`) dan otomatis mendapat shading AO + normalisasi alas di `z = 0`. **Khusus maskot, wajib gunakan `impor_maskot()`** (bukan `impor_glb()` kaku) agar engsel bahu/badan/kepala/kaki terpasang otomatis dan siap dianimasikan oleh `aset/maskot.py`.

| File | Arah Hadap | Ukuran BBox (`skala = 1.0`) | Kegunaan & Catatan Kontak |
|---|---|---|---|
| `assets/3d/maskot.glb` | **`-Y`** | Lebar `0.68`, Dalam `0.55`, Tinggi `1.74` | Maskot artikulasi 45-tulang + 6 aksi NLA (`Idle`/`Walk`/`Run`/`Jump`/`Crouch`/`Death`). Pakai `impor_maskot(...)` dan daftarkan `"aset/maskot.py"` di `dependensi` katalog. Sisi lengan mengikuti anatomi karakter: saat menghadap `-Y`, `sisi="kiri"` (`LeftHand`) di `+X` dan `sisi="kanan"` (`RightHand`) di `-X`. Parameter `warna_bodi` tidak mengubah tekstur `skin`. Jangkauan tangan saat mendorong (`condong=22°`) `~0.64` ke arah hadap. Putar `hadap=90` agar menghadap `+X`. |
| `assets/3d/mobil.glb` | **`+X`** | Panjang `2.25` (`x = -1.13..+1.13`), Lebar `1.32`, Tinggi `1.15` | Sedan stylized (Kenney Car Kit CC0). |
| `assets/3d/taksi.glb` | **`+X`** | Panjang `2.30`, Lebar `1.25`, Tinggi `1.25` | Taksi kuning stylized untuk variasi lalu lintas. |
| `assets/3d/ambulans.glb` | **`+X`** | Panjang `2.95`, Lebar `1.36`, Tinggi `1.63` | Ambulans putih-merah stylized. |
| `assets/3d/truk.glb` | **`+X`** | Panjang `3.05`, Lebar `1.41`, Tinggi `1.55` | Truk boks kargo stylized untuk beban berat. |
| `assets/3d/ekskavator.glb` | **`+X`** | Panjang `2.60`, Lebar `1.75`, Tinggi `1.59` | Loader/bulldozer konstruksi teknik sipil. |
| `assets/3d/motor.glb` | **`+X`** | Panjang `1.44`, Lebar `0.54`, Tinggi `1.50` | Motor harian Indonesia + pengendara; material `bodi` bisa diwarnai lewat `warna_bodi`. |
| `assets/3d/kapal.glb` | **`+X`** | Panjang `5.50`, Lebar `2.04`, Tinggi `1.76` | Kapal kargo kontainer stylized. |
| `assets/3d/kapal-pesiar.glb` | **`+X`** | Panjang `7.20`, Lebar `1.61`, Tinggi `3.02` | Kapal pesiar 4 cerobong stylized. |
| `assets/3d/perahu.glb` | **`+X`** | Panjang `2.40`, Lebar `1.27`, Tinggi `1.07` | Speedboat kecil stylized. |
| `assets/3d/kapal-layar.glb` | **`+X`** | Panjang `2.60`, Lebar `1.23`, Tinggi `3.27` | Kapal layar stylized. |
| `assets/3d/pesawat.glb` | **`+X`** | Pesawat komersial stylized | Untuk topik bandara, landasan, dan aerodinamika. |
| `assets/3d/rumah.glb` | **`-Y`** | Lebar `3.10`, Dalam `1.93`, Tinggi `1.93` | Rumah hunian stylized berjendela. |
| `assets/3d/kafe.glb` | **`-Y`** | Lebar `1.81`, Dalam `1.85`, Tinggi `3.00` | Ruko/kafe kota bertingkat berpintu depan (`-Y`). |
| `assets/3d/gedung-sedang.glb` | **`-Y`** | Lebar `1.65`, Dalam `1.66`, Tinggi `4.20` | Gedung perkantoran/apartemen menengah untuk permukaan kota. |
| `assets/3d/gedung.glb` | **`-Y`** | Lebar `3.68`, Dalam `3.68`, Tinggi `7.80` | Gedung pencakar langit kaca bertingkat. |
| `assets/3d/rumah-sakit.glb` | **`-Y`** | Lebar `4.30`, Dalam `3.38`, Tinggi `4.60` | Gedung rumah sakit dengan kanopi & palang hijau. |
| `assets/3d/pohon.glb` | Simetris | Lebar `1.46`, Tinggi `2.80` | Pohon rindang stylized; skala `0.75..1.25`. |
| `assets/3d/pohon-cemara.glb` | Simetris | Lebar `1.40`, Tinggi `3.10` | Pohon cemara bertingkat stylized. |
| `assets/3d/pohon-kelapa.glb` | Simetris | Lebar `2.62`, Tinggi `3.60` | Pohon kelapa tropis. |
| `assets/3d/batu.glb` | Simetris | Lebar `1.60`, Dalam `2.07`, Tinggi `0.53` | Batu alam stylized untuk tepi sungai, tebing, atau foreground. |
| `assets/3d/kucing.glb` | **`-Y`** | Lebar `0.48`, Dalam `0.69`, Tinggi `0.65` | Kucing kubus lucu untuk *easter egg* / prop pendamping. |

### Helper Pose & Acting Maskot (`scripts/blender/aset/maskot.py`)
- **Kontak fisik & aksi:**
  - `maskot_dorong(m, dari, ke, mulai, selesai, target=mobil, ke_target=...)`
  - `maskot_tarik(m, dari, ke, mulai, selesai, target=..., ke_target=...)`
  - `maskot_tunjuk(m, mulai, selesai, sisi="kanan")`
  - `maskot_pegang_benda(m, benda, mulai, sisi="kanan", lepas_di=..., posisi_lepas=..., durasi_lepas=6)`
  - `maskot_jalan`, `maskot_angkat_tangan`, `maskot_oleng`, `maskot_jatuh`, `maskot_lompat`
- **Acting kepala, emosi & micro-life (baru):**
  - `maskot_lihat(m, yaw_derajat, pitch_derajat, mulai, selesai, balik_di=None)` — menoleh/mendongak ke sumber kejadian (pitch positif = mendongak).
  - `maskot_angguk(m, mulai, selesai, jumlah=2, sudut=16)` — mengangguk setuju/paham.
  - `maskot_kaget(m, mulai, selesai, mundur=0.35)` — kedua lengan naik defensif, badan condong mundur, kepala mendongak, langkah mundur pendek.
  - `maskot_sorak(m, mulai, selesai)` — kedua lengan terangkat tinggi merayakan hasil (*payoff*).
  - `maskot_idle(m, mulai, frame_akhir, siklus=45, sudut=1.8)` — ayunan napas badan super halus sepanjang shot.

### Kit Props Lapangan, Micro-Life & Branding (`scripts/blender/aset/properti.py`)
- `papan_merek(nama, teks="OKE SINI", posisi=(x, y, z), skala=1.0, hadap=0.0, tiang=True, ...)` — papan nama channel organik di shot establishing.
- `kerucut_proyek(nama, posisi, skala=1.0)` — kerucut proyek oranye-putih (<40 poli), cocok untuk *foreground framing*.
- `pembatas_jalan(nama, posisi, panjang=1.6, hadap=0.0, skala=1.0)` — *road barrier* merah-putih berkaki.
- `lampu_kerja(nama, posisi, hadap=0.0, skala=1.0, menyala=True)` — tiang tripod lampu kerja proyek beremisi hangat.
- `awan_gerak(nama, daftar_posisi, frame_akhir, geser_x=1.8, skala=1.0)` — klaster awan melayang kontinu sepanjang shot (otomatis bergaya Ghibli 7-gumpalan halus pada `"lookdev": "anime"`).
- `buih_air(nama, posisi, radius=0.65, lebar=0.14, z_offset=0.03, seed=1)` — pita buih putih bergelombang organik untuk objek yang menyentuh air (`tanpa_garis`).
- `pulau_cakrawala(nama, daftar_pulau, hexs="#6694C8")` — siluet pulau/bukit cakrawala jauh agar horizon laut/darat tidak hampa (`tanpa_garis`).
- Daftarkan `"aset/properti.py"` di `dependensi` katalog bila memakainya.

---

## 2. Look-Dev Soft-Anime, Motion & Efek (`inti.py`, `lookdev.py`, `efek.py`)

Aktifkan **`"lookdev": "anime"`** (default baru) atau `"stylized"` (legacy) di `scripts/blender/katalog.json`:
- **Mode `"lookdev": "anime"` (otomatis via `inti.atur_render()`):** konversi Soft-Anime `ShaderToRGB` (bayangan biru-hangat bervolume + AO kontak + rim light), *Fine Grease Pencil Line Art* (`radius 0.00095`, otomatis mengecualikan air/awan/latar jauh via `tanpa_garis()`), langit 3-stop `Is Camera Ray`, air 4D beranimasi (`bahan_air()`), *camera breathing* tipis otomatis, **Motion Blur (`0.35`)**, serta `silinder()`/`bola()` halus otomatis.
- **Kurva Gerak (`inti.ubah(..., gaya=...)`):** mendukung `gaya="snappy"` (default di mode `anime`, `QUART` ease-out), `"membal"` (`BACK` overshoot-settle), `"berat"` (`QUAD` in-out untuk mesin/kapal), dan `"linear"` (gerak kontinu).
- **7 Preset `suasana` sah** (bisa dipasang per klip di `<slug>.3d.json` atau dianimasikan lewat `ubah_suasana()`):
  - `siang` (cerah hangat), `tegang` (kontras agak dingin untuk krisis struktur), `mendung` (kelabu berkabut untuk hujan/banjir), `studio` (terang lembut merata untuk analogi makro/interior terang), `emas` (*golden hour* untuk solusi berhasil/finale), `sore`, dan `malam`.
- **Kamera `inti.kamera()`:** mendukung `dari`/`ke`/`lihat`/`lihat_ke`, multi-waypoint **`jalur`**, dan **`"dof": 2.8`** (angka f-stop, fokus otomatis ke `target_kamera()`).
- **Efek Kamera & Fisika (`scripts/blender/aset/efek.py`):**
  - `getar_kamera(mulai, selesai, amplitudo=0.08, langkah=2, seed=3)` — *impact shake* meluruh pada `target_kamera()`, aman dipakai bersama `jalur`.
  - `aliran_panah`, `lentur`, `puntir`, `getar`, `jatuh_roboh`, `terbang_isap`, `hujan`, `tetes_meresap`, `angin`, `sorot_bahan`.
- **Material & Lingkungan (`scripts/blender/aset/lookdev.py` & `inti.py`):**
  - `aktifkan_panggung_stylized(suasana)`, `terapkan_panggung_anime(suasana, interior)`, `tanpa_garis(o)`, `bahan_stylized(...)`, `bahan_air(...)` (riak 4D bergerak), `bahan_tembus(...)` (untuk X-Ray mekanisme dalam mesin), `permukaan_jalan(...)`, `blok_tebing(...)`, `bukit_organik(...)`.

---

## 3. Lapisan Audio: SFX Fisika, BGM, & VO Ekspresif

### 6 SFX Fisika di `public/sfx/` (dibuat oleh `node scripts/buat-sfx-explainer.mjs`)
Pasang di level scene lewat `scene.sfx: [{name, di, delay?, volume?}]`:

| Nama SFX | Kapan Dipakai |
|---|---|
| `crack` | Bambu patah, jalan/beton retak, sambungan pecah |
| `splash` | Motor/benda nyemplung ke parit/sungai, air menyembur/meluap |
| `wind` | Hembusan angin kencang, aliran kipas jet |
| `clank` | Pemasangan balok baja, tiang pancang, cincin beton, kabel, rangka pengaku |
| `rumble` | Pilar ambles, tanah longsor, mesin bor TBM menggerus batu |
| `switch` | Klik saklar mekanis, aliran listrik/turbin aktif, pengunci/gasket terpasang |

### BGM, Pacing & Voiceover
- Pasang `music: 'music/seri/<nama>.mp3'` dan `musicVolume: 0.14` di `ExplainerScript` (auto-ducking otomatis di `ExplainerVideo.tsx`).
- Ekspor naskah bersih dengan `npm run narasi -- <slug>` -> `narasi/<slug>/naskah-full.txt`.
- Rekam dengan tempo lisan mengalir (~2,4–2,6 kata/dtk) tanpa jeda panjang antar kalimat; sinkronkan dengan `node scripts/potong-narasi.mjs <slug> "<file-audio>"`.
