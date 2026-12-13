# Aset 3D Hybrid (`assets/3d/`), Helper Sinematik & Audio Fisika

## 1. Katalog Aset 3D `assets/3d/` (Starter + Pack CC0 Kenney)

Semua aset kendaraan/lingkungan/bangunan diimpor melalui `scripts/blender/aset/impor.py` (`impor_glb` / `impor_blend`) dan otomatis mendapat shading AO + normalisasi alas di `z = 0`. Untuk set baru, pasang **`skala_nyata=True`** (atau `tinggi_target=...`) pada `impor_glb()` agar aset legacy (`rumah.glb` 4.4 m, `mobil.glb` 1.5 m, `pohon.glb` 5.0 m, `kucing.glb` 0.35 m, dll.) otomatis proporsional 1:1 terhadap `maskot.glb` (`1.74 m`). **Khusus maskot, wajib gunakan `impor_maskot()`** (bukan `impor_glb()` kaku) agar engsel bahu/badan/kepala/kaki terpasang otomatis dan siap dianimasikan oleh `aset/maskot.py`.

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
| `assets/3d/kucing.glb` | **`-Y`** | Lebar `0.48`, Dalam `0.69`, Tinggi `0.65` | Kucing kubus lucu untuk *easter egg* / prop pendamping (`skala_nyata=True` -> tinggi `0.35 m`). |

### Katalog 24 Aset Lingkungan Berskala Nyata 1:1 (`assets/3d/`, `skala = 1.0` langsung pas terhadap `maskot.glb` `1.74 m`)

| Kategori | File (`assets/3d/`) | Ukuran Nyata (`skala = 1.0`) | Kegunaan |
|---|---|---|---|
| **Vegetasi & Rawa** | `rumput.glb`, `rumput-daun.glb`, `bunga.glb` | Tinggi `0.45 m`, `0.34 m` (`skala_nyata=True`, asli `1.84×1.88×0.55 m`), `0.38 m` | Penutup tanah organik anti-papan polos |
| | `semak.glb`, `semak-besar.glb`, `teratai.glb` | Tinggi `0.78 m`, `1.15 m`, lebar `0.72 m` | Pangkal pohon/bangunan & permukaan air rawa |
| **Batu & Tebing** | `batu-kecil.glb`, `batu-besar.glb`, `batu-tinggi.glb` | `0.79×0.79×0.42 m`, `2.87×3.71×0.95 m`, `1.63×1.13×1.65 m` | Klaster alam, tepi sungai, dan dasar laut cutaway |
| | `kayu-gelondong.glb`, `tebing-batu.glb` | `0.88×1.48×0.72 m`, `3.20×1.34×3.20 m` | Dekorasi tepi hutan/proyek & dinding tebing alami (hindari balok kotak kaku) |
| **Variasi Pohon** | `pohon-rindang.glb`, `pohon-pinus.glb`, `pohon-palem-miring.glb` | `3.31×2.97×5.20 m`, `2.62×3.02×5.80 m`, `3.80×4.11×5.60 m` | Variasi siluet pohon agar tidak kembar |
| **Permukiman & Teras** | `rumah-modern.glb`, `rumah-tingkat.glb` | `7.66×4.49×5.40 m`, `8.16×8.03×6.50 m` | Rumah 1 & 2 lantai lolos *Door Test* terhadap maskot |
| | `pagar-kayu.glb`, `pot-tanaman.glb`, `kanopi-toko.glb` | `1.67×0.26×0.95 m`, `0.58 m` (`skala_nyata=True`), `1.70×0.31×0.85 m` | Pagar halaman, sudut interior/teras, & detail fasad |
| **Laut & Pelabuhan** | `pelampung.glb`, `pelampung-bendera.glb`, `kontainer.glb` | Tinggi `2.10 m`, `2.40 m`, `2.55 m` | Pelampung laut + peti kemas dermaga 1:1 |
| | `perahu-nelayan.glb`, `kapal-tunda.glb` | Panjang `4.80 m`, `8.00 m` | Perahu pesisir & kapal tunda pelabuhan |

### Standar Dimensi Prosedural 1:1 & Aturan *Body-Fit* `.glb`
Saat membangun geometri prosedural di Python, ikuti standar dunia nyata 1:1 mengacu tinggi `maskot.glb` (`1.74 m`):

| Objek Prosedural | Dimensi Nyata 1:1 | Catatan |
|---|---|---|
| **Lantai gedung (lobi / tipikal)** | Lobi `3.4-4.0 m`, lantai atas `3.0-3.5 m` | Pintu utama/rumah tinggi `2.1-2.4 m`, lebar `0.9-1.8 m` |
| **Jalan & ruang bebas tol** | 1 lajur `3.2-3.5 m` (2 lajur `6.5-7.5 m`) | Ruang bebas kolong jembatan/tol (`clearance`) `>= 5.0-5.2 m` |
| **Truk flatbed / trailer** | Kabin tinggi `~3.0 m`, dek panjang `9-12 m` | Ketinggian dek muatan `1.1-1.3 m` dari aspal |
| **Pipa & alat kerja** | Domestik `0.1-0.2 m`, proyek berat `0.4-0.8 m` | Sesuaikan diameter/pegangan terhadap tangan maskot |

- **Aturan *Body-Fit* `.glb`:** cocokkan bentuk bodi fisik `.glb` dengan peran cerita sebelum mengimpor. Contoh: `truk.glb` adalah **truk boks** tertutup (cocok untuk logistik paket/lalu lintas; dilarang memaksakannya membawa tiang atau pipa panjang yang menembus boks, bangun flatbed/trailer prosedural di Python). Demikian juga untuk hero gedung utama 4 sisi, bangun prosedural berdetail bila `gedung.glb` terlalu generik.

### Kit Panggung Kaya & Peletakan Proporsional (`scripts/blender/aset/panggung.py`)
- **Template panggung siap pakai 360°-Ready (Anti-Floating-Stage):**
  - `panggung_alam(nama="alam", lebar=42, dalam=42, z_perm=0, zona_larang=((0,0,5),), frame_akhir=150, rawa=False, awan=True, keliling=True, seed=1)` — tanah berkontur rata di `zona_larang`, bukit berkabut keliling 360° (`keliling=True`), klaster pohon/semak/batu, rumput keliling, awan Ghibli 4 kuadran (plus genangan air & `teratai.glb` bila `rawa=True`).
  - `panggung_laut(nama="laut", lebar=64, dalam=64, z_air=0, z_dasar=-4.5, cutaway=False, frame_akhir=150, pulau=True, awan=True, pelampung=True, keliling=True, seed=1)` — air 4D reflektif 360°, dasar pasir/karang (`cutaway=True`), `pulau_cakrawala()` & awan Ghibli keliling 4 kuadran, pelampung/perahu proporsional + `buih_air()`.
  - `panggung_ruangan(nama="ruangan", lebar=8.0, dalam=6.5, tinggi=6.8, gaya="dapur", z_lantai=0, dinding=2)` — sudut ruangan 2 dinding (`dinding=2`) atau 3 dinding bentuk U (`dinding=3` untuk tembak kiri/kanan bebas), lantai ubin bujur sangkar 1:1, lis bawah, jendela terang, meja ergonomis (`0.90 m`, `gaya="dapur"|"bengkel"|"studio"`), & `pot-tanaman.glb`.
- **Helper kontak & sebaran anti-tabrakan:**
  - `batas_dunia(obj)` — `(min_x, max_x, min_y, max_y, min_z, max_z)` mencakup seluruh anak mesh.
  - `duduk_di(obj, target, offset_z=0.0)` — mendudukkan alas `obj` tepat di `max_z` target (atau float `z`) di ruang dunia, nol prop melayang/tenggelam.
  - `sebar_props(nama, daftar_glb, area_x, area_y, z_perm=0.0, jumlah=12, jarak_min=1.2, zona_larang=(), ..., syarat=None)` — sebar prop deterministik berskala nyata, bebas zona larang, jarak aman antar-prop, & predikat saringan opsional `(x, y, z) -> bool`.
  - `klaster_props(nama, pusat, daftar_glb=("pohon-rindang.glb", "semak.glb", "batu-kecil.glb"), ...)` — klaster alami *Rule of Odds* (1 utama + 2–3 pendamping).
- Daftarkan `"aset/panggung.py"` di `dependensi` katalog bila memakainya.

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
- **Karakter pendamping / keluarga / warga (untuk *Human Stakes*):**
  - `bangun_warga(nama, peran="warga", posisi=(0,0,0), skala=None, hadap=0.0, **warna)` — 5 preset siap pakai (`"warga"`, `"ibu"` kerudung halus, `"lansia"` rambut perak + tongkat, `"anak"` skala `0.62`, `"pekerja"` helm proyek halus) berbasis **rig 45-tulang `maskot.glb`** dengan pewarnaan baju/celana via UV mask shader & 100% kompatibel dengan seluruh helper `maskot_*`.
  - `kerumunan_warga(posisi_daftar, peran_daftar=None, hadap=0.0, prefix="warga", idle_akhir=None)` — menempatkan beberapa figur warga/keluarga sekaligus dengan rotasi peran, warna baju variatif, dan `maskot_idle()` tergeser fase agar organik.

### Kit Props Lapangan, Micro-Life & Branding (`scripts/blender/aset/properti.py`)
- `teks_3d(nama, isi, posisi, ukuran=0.4, hexs="#FFFFFF", emisi=0.5, rotasi=(math.radians(90), 0, 0), tebal=0.02)` : helper resmi **Diegetic Branding** untuk menempelkan teks 3D langsung ke fasad gedung, atap, pipa, atau badan alat (jangan menulis ulang `bpy.ops.object.text_add()` manual).
- `papan_merek(nama, teks="OKE SINI", posisi=(x, y, z), skala=1.0, hadap=0.0, tiang=True, ...)` : papan nama berdiri opsional hanya bila cocok dengan latar (mis. papan proyek/toko); untuk tampilan natural atau Mode Arsitektural, utamakan *Diegetic Branding* via `teks_3d()`.
- **Helper struktur & domestik siap pakai di `properti.py`:** cek `scripts/blender/aset/properti.py` sebelum menulis mesh dari nol karena sudah tersedia `balok_i`, `bambu_beruas`, `rangka_segitiga`, `rumah_kampung`, `rumput_padang`, `pipa_pvc`, `keran_ulir`, `katup_bola_mixer`, `piringan_keramik`, `gayung`, `ember`, `panci_kompor`, `papan_gantung`, `siar_muai`, dan `bantalan_karet`.
- `kerucut_proyek(nama, posisi, skala=1.0)` — kerucut proyek oranye-putih (<40 poli), cocok untuk *foreground framing*.
- `pembatas_jalan(nama, posisi, panjang=1.6, hadap=0.0, skala=1.0)` — *road barrier* merah-putih berkaki.
- `lampu_kerja(nama, posisi, hadap=0.0, skala=1.0, menyala=True)` — tiang tripod lampu kerja proyek beremisi hangat.
- `awan_gerak(nama, daftar_posisi, frame_akhir, geser_x=1.8, skala=1.0)` — klaster awan melayang kontinu sepanjang shot (otomatis bergaya Ghibli 7-gumpalan halus pada `"lookdev": "anime"`).
- `buih_air(nama, posisi, radius=0.65, lebar=0.14, z_offset=0.03, seed=1)` — pita buih putih bergelombang organik beranimasi 4D Noise (`BLENDED`, menyatu lembut ke `bahan_air()`, `tanpa_garis`, bebas bayangan).
- `pulau_cakrawala(nama, daftar_pulau, hexs="#6694C8")` — siluet pulau/bukit cakrawala jauh agar horizon laut/darat tidak hampa (`tanpa_garis`).
- Daftarkan `"aset/properti.py"` di `dependensi` katalog bila memakainya.

---

## 2. Look-Dev 3D Stylized Diorama (Soft-PBR), Motion & Efek (`inti.py`, `lookdev.py`, `efek.py`)

Aktifkan **`"lookdev": "anime"`** (default baru — sekarang berarsitektur **3D Stylized Diorama / Soft-PBR**) atau `"stylized"` (legacy) di `scripts/blender/katalog.json`:
- **Mode `"lookdev": "anime"` (otomatis via `inti.atur_render()`):** mempertahankan `Principled BSDF` nyata per kelas bahan (logam mengilap, keramik/satin berkilau halus + coat, matte ber-micro-roughness `Object`-space anti-swimming), color management **`AgX - Punchy`**, **World Split `Camera OR Glossy`** (permukaan logam/kaca/air memantulkan langit 3-stop tanpa raytracing mahal), 3-point lighting tanpa bayangan ganda (`use_shadow=False` pada fill/rim), **Atmospheric Depth Fog** outdoor `18–58 m` via `MixShader + Emission`, **GPU Compositor** (*Fog Glow* + *Color Balance* per suasana, otomatis nonaktif saat `uji`/`transparan`), harmonisasi palet & roughness GLB otomatis di `impor.py` (membuang cyan-mint/salmon Kenney Nature Kit & mengkalibrasi `colormap` kecuali `maskot.glb`), serta `silinder()`/`bola()` halus otomatis. Grease Pencil Line Art dimatikan default agar render lebih cepat dan bersih (opt-in via `LINEART_3D=1`).
- **Mode `"lookdev": "matte"` (varian `anime`, gaya Kalau Boleh Tau):** dipilih per video lewat `"lookdev": "matte"` di tingkat atas `<slug>.3d.json` (hanya menimpa set ber-`anime`; nilai lain ditolak `cek:3d` J1). Semua jalur `anime` tetap aktif (`pakai_anime()` bernilai benar), lalu ditambah: palet `PALET_MATTE` (langit dicampur krem `#EAE4D8`, ambient +30%, matahari -18% dengan sudut 10° agar bayangan lembut, exposure -0,40, grading nyaris netral), `AgX - Base Contrast`; suasana high-key (`studio`, `mendung`, ambient ≥ 0,47) otomatis memakai ambient dibatasi 0,55, matahari -5%, exposure -0,80, dan `AgX - Medium High Contrast` agar close-up abu-abu tidak pucat (uji batu balas rel-kerikil: kecerahan & kontras setara `anime`), kabut jarak `24–80 m` lebih tipis, bintik halus gelap/terang + saturasi albedo 0,86 di material non-`tex_`, dan Hue/Sat compositor 0,90. Uji 2026-12-12 (paku-bumi): ±3 dtk per frame penuh, sama dengan `anime`.
- **Kurva Gerak (`inti.ubah(..., gaya=...)`):** mendukung `gaya="snappy"` (default di mode `anime`, `QUART` ease-out), `"membal"` (`BACK` overshoot-settle), `"berat"` (`QUAD` in-out untuk mesin/kapal), dan `"linear"` (gerak kontinu).
- **7 Preset `suasana` sah** (bisa dipasang per klip di `<slug>.3d.json` atau dianimasikan lewat `ubah_suasana()`):
  - `siang` (cerah hangat), `tegang` (kontras agak dingin untuk krisis struktur), `mendung` (kelabu berkabut untuk hujan/banjir), `studio` (terang lembut merata untuk cutaway/X-Ray/interior terang), `emas` (*golden hour* untuk solusi berhasil/finale), `sore`, dan `malam`.
- **Kamera `inti.kamera()`:** mendukung `dari`/`ke`/`lihat`/`lihat_ke`, multi-waypoint **`jalur`**, mode **`orbit`** (`pusat`, `pusat_ke`, `radius`, `sudut`, `elevasi`, `langkah` — elevasi aman `±82°`), **`roll`** (Dutch angle), **`gaya_kamera`** (`"halus"`/`"linear"`/`"snappy"`/`"berat"`), rentang **`lensa`** (`[awal, akhir]`), serta **`"dof": 2.8`** (fokus otomatis ke `target_kamera()`).
- **Efek Kamera, Fisika & Kit VFX Prosedural EEVEE (`scripts/blender/aset/efek.py`):**
  - `getar_kamera(mulai, selesai, amplitudo=0.08, langkah=2, seed=3)` — *impact shake* meluruh pada `target_kamera()`, aman dipakai bersama `jalur`.
  - **Fisika & Sorotan:** `lentur`, `puntir`, `getar`, `jatuh_roboh`, `terbang_isap`, `lontar_jatuh` (lontaran parabolik mendarat/hilang, anti serpihan beku di udara), `tetes_meresap`, `sorot_bahan`.
  - **Aturan Keras VFX (Dilarang bikin manual primitif):** dilarang menyalin `_aliran_panah_3d()` ke dalam file set, dilarang memakai bola abu-abu polos untuk asap, dan dilarang memakai kerucut kuning statis untuk api. Pilih helper VFX sesuai medium:

| Kebutuhan Visual | Helper (`aset/efek.py` / `aset/properti.py`) | Keterangan Singkat |
|---|---|---|
| Angin, udara, arus air melengkung | `aliran_3d(..., gaya="pita")` | 3 helai pita 3D silang berekor transparan (*Ghibli streamlines*) |
| Fluida dalam pipa, tekanan, X-Ray | `aliran_3d(..., gaya="chevron")` | Jalur transparan berpola `> > >` berjalan kontinu (shader UV-scroll) |
| Listrik, sinyal, daya di kabel | `aliran_3d(..., gaya="pulsa", selesai=...)` | Denyut cahaya putih-emas meluncur di kabel (otomatis padam di `selesai`) |
| Arah putaran, torsi, belok/yaw | `panah_gaya(..., gaya="busur", arah=..., sudut=210)` | Busur melengkung *sweep-in* berujung ramping mengelilingi poros |
| Daya apung, beban, tekanan searah | `panah_gaya(..., gaya="chevron", arah=...)` | Tumpukan 3 chevron 3D (`^ ^ ^`) berdenyut bergantian |
| Asap, uap, gas mengepul | `asap_berkepul(...)` | Gugusan puff bervolume Soft-Anime (Fresnel + Noise 4D) naik & memudar |
| Api, flare, pembakaran | `api_menyala(..., bara=True, lampu=True)` | 3 lidah api 4D Noise berkobar (putih-kuning-oranye) + bara & lampu kedip |
| Hujan & hembusan angin cuaca | `hujan(..., miring_x=0.14, percik_bawah=...)`, `angin(...)` | Streak/pita transparan gradasi ekor-ke-kepala, bebas bayangan |
| Cipratan, buih & gelombang ombak | `cipratan_air(...)`, `buih_air(...)`, `gelombang_ombak(...)` | Tetesan oval glossy + riak, buih 4D animasi, & punggungan ombak melengkung berbusa 4D (dilarang bikin ombak dari balok/silinder) |
| Korsleting, percikan & efek klik/dampak | `percikan_listrik(...)`, `cincin_denyut(...)` | Zig-zag bercahaya tajam & cincin mengembang *snappy* lalu memudar |
- **Material & Lingkungan (`scripts/blender/aset/lookdev.py` & `inti.py`):**
  - `aktifkan_panggung_stylized(suasana)`, `terapkan_panggung_anime(suasana, interior)`, `tanpa_garis(o)`, `bahan_stylized(...)`, `bahan_rumput(...)` (padang rumput + tepian lembab), `bahan_kayu_papan(...)` (papan & serat kayu untuk dermaga/meja), `bahan_dinding_plaster(...)` (gradien + plester dinding interior), `bahan_beton(...)` (pori & belang beton/lantai bengkel), `bahan_logam_brushed(...)` (sapuan logam anisotropic 12:1), `bahan_kain(...)` (tenunan mikro + sheen untuk selimut/karpet/kain), `bahan_keramik_kilap(...)` (ubin 1:1 kilap satin + nat cekung matte), `bahan_air(...)` (riak 4D bergerak), `bahan_tembus(...)` (untuk X-Ray mekanisme dalam mesin), `permukaan_jalan(...)`, `blok_tebing(...)`, `bukit_organik(...)`.

---

### Jebakan API Blender 5 & Signature Helper yang Rawan Salah

Satu kesalahan di file set menggagalkan seluruh batch `3d:uji`. Cek daftar ini sebelum menulis set baru:

- **`action.fcurves` tidak ada lagi di Blender 5** (action berlapis/*layered*). Jangan akses `o.animation_data.action.fcurves`; pakai `fcurves_objek(o)` dari `inti.py` (jalan di Blender 4 dan 5).
- **`lontar_jatuh(o, tujuan_jatuh, tinggi_puncak, mulai, selesai, putar_derajat=None, sembunyi_akhir=False)`**: `tujuan_jatuh` wajib tuple `(x, y, z)`; `putar_derajat` boleh tuple `(x, y, z)` derajat atau satu angka (= jungkir di sumbu X saja).
- **`ubah(o, jalur, nilai, mulai_f, selesai_f, gaya=None)`**: `jalur` nama properti (`"location"`, `"rotation_euler"` dalam radian, `"scale"`), `nilai` tuple lengkap 3 komponen.
- **`kotak(nama, posisi, ukuran, hexs, ...)`**: `ukuran` adalah ukuran penuh (bukan setengah) dalam meter. **`bola(nama, posisi, radius, hexs, ...)`** dan **`silinder(nama, posisi, radius, tinggi, hexs, rotasi=(0, 0, 0), ...)`**: `rotasi` dalam **radian** (diteruskan langsung ke Blender), pakai `math.radians(...)`; beda dengan `putar_derajat` di `lontar_jatuh` yang dalam derajat.
- **`tampil(o, frame)` / `sembunyi(o)`**: objek yang muncul di tengah klip disembunyikan dulu lalu ditampilkan di frame tertentu; jangan menghapus/membuat objek saat render.
- **Skala 1:1 dan framing:** benda tipis (rel 13 cm, kabel, pipa kecil) jadi garis tipis dari jarak > 5 m. Untuk close-up benda kecil, dekatkan kamera ke 1,5–3 m atau pakai lensa 50–85 mm, lalu coba dulu dengan `npm run 3d:uji -- <slug> --scene N --sekilas` sebelum uji penuh.

## 3. Lapisan Audio: SFX Fisika, BGM, & VO Ekspresif

### 7 SFX Fisika di `public/sfx/` (dibuat oleh `node scripts/buat-sfx-explainer.mjs`)
Pasang di level scene lewat `scene.sfx: [{name, di, delay?, volume?}]`:

| Nama SFX | Kapan Dipakai |
|---|---|
| `crack` | Bambu patah, jalan/beton retak, sambungan pecah |
| `splash` | Motor/benda nyemplung ke parit/sungai, air menyembur/cipratan hantaman tajam |
| `wave` | Gulungan ombak laut naik, pecah berbuih, atau gelombang melewati tiang/kapal |
| `wind` | Hembusan angin kencang, aliran kipas jet |
| `clank` | Pemasangan balok baja, tiang pancang, cincin beton, kabel, rangka pengaku |
| `rumble` | Pilar ambles, tanah longsor, mesin bor TBM menggerus batu |
| `switch` | Klik saklar mekanis, aliran listrik/turbin aktif, pengunci/gasket terpasang |

### BGM, Pacing & Voiceover
- Pasang `music: 'music/seri/<nama>.mp3'` dan `musicVolume: 0.14` di `ExplainerScript` (auto-ducking otomatis di `ExplainerVideo.tsx`).
- Ekspor naskah bersih dengan `npm run narasi -- <slug>` -> `narasi/<slug>/naskah-full.txt`.
- Rekam dengan tempo lisan mengalir (~2,4–2,6 kata/dtk) tanpa jeda panjang antar kalimat; sinkronkan dengan `node scripts/potong-narasi.mjs <slug> "<file-audio>"`.
