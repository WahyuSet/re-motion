# Sinematografi 3D, Mood Cahaya & Overlay Seri ("Bikin X dari Nol")

## 1. Identitas Visual, 6 Kuadran Sudut, 7 Gaya Gerak & Pacing (`K1-K7`)

**Standar Identitas Visual:** *Stylized 3D Educational Explainer (Blender Diorama Style)*. Pertahankan lookdev & material 3D Stylized Diorama (Soft-PBR) yang konsisten di seluruh episode, sementara sudut dan gerak kamera selalu menyesuaikan informasi teknis yang sedang dijelaskan (jangan mengunci seluruh video ke sudut isometric yang sama).

**Aturan Sinematografi Wajib (`K1-K7` di `cek:3d`):**
- **Sudut (`K1-K3`):** dilarang menembak seluruh video dari koridor depan (`az = -25°..+25°`) pada ketinggian mata terus-menerus. Dua shot berurutan tidak boleh kembar sudut + gaya gerak (`|Δaz| >= 15°`, `|Δel| >= 10°`, beda jarak `>= 25%`, sapuan `orbit`, atau ganti gaya gerak nyata seperti `diam` -> `punch-in`).
- Dalam 1 episode seri (`>= 6` shot), **wajib** memakai minimal **4 dari 6 kuadran sudut** di bawah serta minimal **1 shot High-Angle / Bird's-Eye** (`el >= 35°`) dan **1 shot True Low-Angle** (`el <= 0°`).
- **Gaya Gerak (`K4`):** dilarang memakai `orbit` di setiap shot ("muter-muter terus"). Batasi `orbit` maksimal **40% total shot** (ideal 2-4 shot saja) dan **maksimal 2 shot `orbit` berturut-turut**. Episode `>= 6` shot wajib memadukan minimal **3 gaya gerak berbeda** dan minimal **1 shot zoom** (`zoom-in`, `zoom-out`, atau `dolly-zoom`).
- **Pacing Ramping & Multi-Beat (`K5`):** pertahankan jumlah scene tetap ramping (**9-12 scene**, nyaman **4-7 dtk/shot**) agar VO tidak terpotong-potong dan waktu render tetap efisien. Untuk babak penjelasan yang butuh **> 8,5 detik** (mis. cutaway 9-12 dtk), utamakan **tetap 1 scene** dengan **multi-beat `jalur` (`>= 3` titik)** (mis. *wide -> pedestal/punch-in -> settle*, 0% tambahan waktu render); pecah jadi 2 scene (`fase` identik) hanya saat berganti panggung atau masuk cutaway internal. Dilarang memakai `gaya_kamera: "snappy"` penuh (tanpa `rentang` dan tanpa `jalur >= 3`) pada klip `> 6,0` dtk karena ~70% paruh akhir menjadi nyaris diam. Scene 1 (`hook`) wajib langsung aktif bergerak sejak detik 1-2 (bukan `diam`).
- **Hero Anchor Angle (`K6`):** tandai **1 sudut acuan 3/4 wide** (`radius >= 5 m`, mis. Front-Left/Right 3/4) dengan `"jangkar": true` di `katalog.json` lalu munculkan kembali di **minimal 2-3 titik non-berurutan** (awal, pertengahan setelah struktur utama jadi, dan payoff) pada episode `>= 8` shot. Sudut awal antar jangkar wajib konsisten (`|Δaz| <= 15°`, `|Δel| <= 10°`) agar progres kumulatif objek langsung terbaca, sementara shot di antaranya bebas memakai cutaway, underwater low-angle, close-up, atau bird's-eye.
- **Transisi Ciri Khas & Disiplin `roll` (`K7`):** di dalam babak yang sama (`fase` identik), **wajib hard cut** (`transition` kosong / `'none'`) agar `HeaderFase (lanjut={true})` tetap tenang. Untuk pergantian antar-babak (`!faseSama`), pakai ciri khas berupa **3D camera whip** di Blender (`gaya_kamera: "whip"`) dan/atau **1-2 jenis transisi Remotion konsisten** pada 2-4 batas babak utama: utamakan `'fade'` (cross-dissolve cubic in-out tanpa `whoosh`, HUD `HeaderFase` & `ExplainerSubtitle` tetap diam stabil di layer atas), dan simpan `'whip'`/`'zoom'` hanya untuk lompatan lokasi/skala kontras. Kunci *Dutch angle* (`roll` non-nol pada shot non-`whip`) khusus untuk puncak masalah/krisis (`fase.warna: 'merah'` atau `suasana: 'tegang' | 'mendung'`), jangan muncul acak di shot solusi/selesai.

### Kontinuitas Dunia, Cutaway Presisi & Efisiensi Runtime (`sesi.py`)
- **Khusus Jalur B (`niche: 'bangun'`): *Connected Master World*, Progres Kumulatif & *Zone Culling*:**
  - Bangun lingkungan tetap lewat 1 fungsi bersama `_bangun_dunia_tetap(zona=...)` pada **1 sistem koordinat dunia konstan** (1 skala tetap). Parameter `tahap` hanya menyalakan progres kumulatif (`tahap_idx >= k`) dan toggle lokal (`buka_dinding_depan`, `potong_lokal`) tanpa memindahkan koordinat objek utama atau mereset panggung.
  - **Efisiensi *Zone Culling* (sesuai `sesi.py`):** karena `sesi.py` membangun ulang scene tiap klip, untuk set multi-zona `_bangun_dunia_tetap(zona=...)` boleh melewati prop zona jauh yang 100% di luar bingkai kamera pada shot close-up/interior, selama semua objek yang terlihat di bingkai tetap konsisten posisi & skalanya.
  - Perpindahan antar zona (mis. luar -> dalam) disambung jalur fisik nyata sebelum menetap di panggung inti. Penggantian komponen dianimasikan langsung pada bodi/posisi yang sama (***In-Place Swap***). Dilarang cabang `if tahap == ...` yang mereset panggung atau mengubah skala dunia.
- **Aturan Pemakaian Cutaway yang Pas & Presisi:**
  - *Syarat pakai (Universal):* gunakan cutaway **hanya** saat narasi menjelaskan bagian yang benar-benar tertutup di balik kulit luar (bawah tanah, bawah air, isi dalam mesin/pipa/katup). Dilarang memakai cutaway pada adegan permukaan yang sudah jelas terlihat dari luar.
  - *Scene 1 (`hook`) pada `bangun`:* buka dari tampilan dunia nyata/permukaan (*establishing*), bukan langsung cutaway diagram dingin sejak frame 0.
  - *Cara membuka (Universal: **In-Place Cutaway**):* belah kulit depan objek/tanah langsung di dalam dunia dan koordinat yang sama (dinding ruangan, bangunan sekitar, atau horizon tetap konsisten), bukan memotong seluruh dunia menjadi balok mengambang di ruang hampa. Bila memungkinkan, mulai dari tampilan utuh lalu belah kulit objeknya di tempat (*luar -> belah di tempat*) agar transisi mata halus.
  - *Porsi presisi per jenis topik:*
    - **Jalur B `bangun` (Domino Struktur / Luar Ruang):** hemat **`25-35%`** total shot (2-4 shot) agar evolusi konstruksi permukaan tetap dominan.
    - **Jalur B `bangun` (Domino Mesin / Siklus Internal):** proporsional **`35-55%`** total shot selama tetap ***In-Place Cutaway***.
    - **Jalur A (`rahasia` / `bahaya` / `eksperimen`):** tetap utuh & fleksibel penuh sesuai kebutuhan bedah mekanisme (bebas reset skenario perbandingan A vs B, pindah lokasi logis antar beat, dan porsi cutaway/X-Ray lebih tinggi).
- **Panggung Interior Persisten & Set Campuran Luar/Dalam (Universal, Aman `K2`/`K6` & `sesi.py`):**
  - Ruangan interior persisten (kamar mandi, dapur, bengkel) wajib memakai bukaan dinding selektif (`dinding=2`/`dinding=3` tanpa plafon penghalang, atau toggle `buka_dinding_depan=True`) agar Hero Anchor `>= 5.0 m` (`K6`) dan high-angle `el >= 35°` (`K2`) bebas `halangan dekat lensa`.
  - Karena konstanta `INTERIOR` di `sesi.py` dibaca di level file `.py`, set campuran outdoor + indoor wajib memakai `INTERIOR = False` di level modul, lalu menyetel `"suasana": "studio"` pada klip interior di `<slug>.3d.json`.
- **Spatial Continuity Bridge (Universal, pasangan `K1-K4`):** setiap rotasi sudut antar shot wajib menjaga minimal **1 landmark tetap** di bingkai atau menyambung lewat gerak kamera (`geser`/`whip`/`jalur`) mengikuti objek/jalur penghubung.

### Peta 6 Kuadran Sudut

| Kuadran / Sudut | Azimuth & Elevasi | Efek Dramatis & Contoh Pakai |
|---|---|---|
| **1. Front-Left / Front-Right 3/4** | `az: -55°..-30°` atau `+30°..+60°`, `el: +12°..+25°` | *Hero establishing*, membaca sisi depan & samping sekaligus |
| **2. Side Profile / Cutaway Penampang** | `az: -90°..-65°` atau `+65°..+90°`, `el: 0°..+12°` | Penampang bawah tanah/air, mekanisme internal, aliran lurus |
| **3. High-Angle / Bird's-Eye** | `el: +40°..+72°` (`radius 6–11 m`) | Memperlihatkan tata letak atas, atap, retakan lahan, atau pusaran air |
| **4. True Low-Angle Worm's-Eye (+ Roll)** | `el: -12°..0°`, opsional `"roll": 4..6` | Mendongak ke bangunan tinggi, badai ombak, atau momen mesin raksasa |
| **5. Over-the-Shoulder / Rear 3/4** | `az: +125°..+165°` atau `-165°..-125°` | Sudut dari belakang bahu maskot menatap masalah/mega-proyek (butuh panggung `keliling=True`) |
| **6. True Close-Up / Macro + DoF** | `jarak: 2.0–4.2 m`, `42–58mm`, `"dof": 2.8` | Fokus komponen kecil/reaksi wajah dekat — jangan menjauh `11 m` lalu di-zoom |

### 7 Gaya Gerak Kamera & Resep `katalog.json`

| Gaya Gerak | Kelas `K4` | Resep Ringkas di `katalog.json` | Kapan Dipakai & Ritme Cerita |
|---|---|---|---|
| **1. Locked / Static Hold** | `diam` | `"dari": p, "ke": p`, opsional `"napas": false` | Gag fisika, kabel/struktur retak, mesin berputar, atau cutaway padat agar animasi 3D & caption terbaca bersih |
| **2. Push-In & Punch-In** | `zoom-in` | `dari -> ke` maju lurus (`lihat` tetap), atau `orbit` dengan `sudut` tetap & `radius: [9, 5]`; tambah `"rentang": [0.25, 0.50], "gaya_kamera": "snappy"` untuk *punch-in* | *Slow push-in* untuk membangun tensi masalah; *punch-in* untuk snap mendadak ke detail pemicu |
| **3. Pull-Back / Crane-Out & Vertigo** | `zoom-out` / `dolly-zoom` | Mundur lurus `radius: [4.5, 11]` (plus naik elevasi), atau `dolly-zoom` dengan jarak & `lensa` berlawanan arah (mis. `radius: [10, 5], lensa: [46, 23]`) | Membuka skala konteks (*reveal*) dari detail kecil ke sistem utuh, atau efek kaget dramatis (*dolly-zoom*) |
| **4. Truck / Slide & Pedestal** | `geser` | Geser `dari -> ke` **bersama** `lihat -> lihat_ke` sejajar horizontal (kiri-kanan) atau vertikal Z (permukaan ke bawah tanah/air) | Menyusuri cutaway memanjang atau penampang bertingkat tanpa memutar sudut kamera |
| **5. Aerial Flyover** | `geser` | High-angle `dari -> ke` + `lihat -> lihat_ke` melaju maju menyusuri jalur (kabel, pipa, jalan, jembatan) | Menghubungkan sumber ke tujuan lintas area luas |
| **6. Whip-Pan / Whip-Slide** | `whip` | Tahan Subjek A -> ayun cepat ke Subjek B memakai `"gaya_kamera": "whip"`, `"rentang": [0.35, 0.62]`, opsional `"motion_blur": true` (atau `jalur` dengan `"gaya": "whip"`) | Transisi kontinuitas ruang dalam 1 shot (mis. objek pemicu -> akibat di bagian lain) |
| **7. Orbit Selektif** | `orbit` | `"orbit": {"pusat": [...], "radius": ..., "sudut": [az0, az1], "elevasi": ...}` (`<= 40%` shot, maks. 2 berurutan) | Khusus *Hero Establishing* atau *Payoff* megastruktur, bukan default tiap shot |

**Ritme Masalah vs Solusi (Kontras Pacing):**
- **Shot Masalah:** utamakan *Locked Hold* (`diam`), *Slow Push-In*, atau *Punch-In* (`rentang` + `snappy`) di sudut dekat/eye-level agar kegagalan fisik & reaksi maskot terasa tajam.
- **Shot Solusi:** buka dengan *Pull-Back Reveal* (`zoom-out`), *Truck/Pedestal* cutaway (`geser`), *Flyover*, atau *Locked Wide* saat infrastruktur baru muncul utuh, lalu sisipkan *Whip* untuk menyambung dua tempat.

### 5 Pola Shot Kontras

| Pola Shot | Lensa & DoF | Sudut & Gaya Gerak Disarankan | Kapan Dipakai |
|---|---|---|---|
| **1. Diorama 3/4 & Low-Angle Scale** | `22–30mm` | Orbit selektif `30°–50°`, *slow push-in*, atau **true low-angle** (`el <= 0°`, opsional `roll`) mendongak | Hook skala gunung/sungai, kemunculan mesin raksasa, badai |
| **2. Cutaway Vertikal / Horizontal** | `38–48mm` | **Pedestal / Truck (`geser`)** atau **Locked Hold (`diam`)** dari samping/serong agar permukaan + bawah tanah/air terbaca rapi | Mesin bor TBM, rembesan fondasi, tekanan hidrostatik, ponton/jangkar |
| **3. True Close-Up / Punch-In + DoF** | `42–58mm`, `"dof": 2.8–3.5` | Dekat komponen (`radius 2.2–4.2 m`), **Punch-In (`rentang` + `snappy`)** atau **Locked Hold** (`napas: false`) | Detail komponen mikro, celah sambungan beton, reaksi wajah maskot |
| **4. X-Ray Transparan** | `34–46mm` | Dinding luar `bahan_tembus()` + **Push-In** menembus dinding atau **Truck (`geser`)** sejajar | Ulir TBM, ruang bertekanan, piston hidraulik, rumah turbin |
| **5. Bird's-Eye / OTS / Scale Pull-Back** | `22–28mm`, `jalur` / `orbit` | **Pull-Back / Crane-Out (`zoom-out`)**, **Flyover**, atau *bird's-eye* (`el +55°`) dari detail ke megastruktur utuh | **Real-World Payoff** & kejutan tata letak keseluruhan |

### Teknik Gerak Kamera di Engine (`inti.py` & `aset/efek.py`)
1. **Jendela Waktu `rentang` & Kurva `whip`:**
   - Tambahkan `"rentang": [t0, t1]` (`0 <= t0 < t1 <= 1`, mis. `[0.25, 0.55]`) pada kamera `dari/ke`, `orbit`, `lensa`, maupun `roll` untuk pola **diam -> gerak -> diam** bebas overshoot (ideal untuk *punch-in*, *whip-slide*, dan *delayed pull-back*).
   - Gunakan `"gaya_kamera": "whip"` untuk kurva S-quintic super cepat di tengah segmen, dan tambahkan `"motion_blur": true` bila butuh *motion blur* saat render penuh (otomatis mati di `3d:uji` agar pratinjau tetap cepat).
2. **True Locked Hold (`napas`) & Multi-Waypoint `jalur`:**
   - Set `"napas": false` pada kamera *Locked Hold* (`diam`) jika ingin mematikan *camera breathing* bawaan mode `anime` (mis. agar potongan cutaway/gag fisika tampak benar-benar stabil).
   - Pada `"jalur": [{"fraksi": 0.0, "posisi": [...], "lihat": [...], "lensa": 30, "roll": 0, "gaya": "linear"}, ...]`, tiap titik kini mendukung `"roll"` (derajat) dan `"gaya"` (`halus`, `linear`, `snappy`, `berat`, `whip`) per segmen untuk koreografi multi-ketukan dalam 1 shot.
3. **Kamera `orbit` + `roll`:**
   - Pakai `"orbit": {"pusat": [...], "pusat_ke": [...], "radius": [awal, akhir], "sudut": [az0, az1], "elevasi": [el0, el1], "langkah": 9}` (`0° = -Y depan`, `+90° = +X kanan`, `-90° = -X kiri`, `±180° = +Y belakang`; elevasi otomatis aman `±82°`), lalu `"roll": 5` (atau `[0, 6]`) untuk *Dutch angle* saat krisis/badai. Jika `sudut` dibuat konstan dan `radius` diubah, gerak otomatis terbaca sebagai `zoom-in` / `zoom-out`.
4. **Depth of Field (`"dof"`) & Impact *Camera Shake* (`getar_kamera`):**
   - Pasang `"dof": 2.8` (atau `3.2`) pada Close-Up/Macro (fokus otomatis ke `target_kamera()`), dan panggil `getar_kamera(mulai, mulai + 10, amplitudo=0.08)` dari `aset/efek.py` tepat saat benturan/runtuh/ambles.

---

## 2. Lighting Mood Arc (Pergeseran Cahaya Mengikuti Emosi Babak)

Atur `"suasana"` per klip di `<slug>.3d.json` (atau transisikan di tengah shot lewat `ubah_suasana()` di `inti.py`, yang otomatis menggeser `sun`, `fill`, `rim`, dan `world`):

| Babak Cerita | Preset `suasana` | Rekomendasi `langit` | Rasa Cahaya |
|---|---|---|---|
| **Hook & Setup Awal** | `siang` | `["#F6E9D7", "#7FBCE6"]` | Cerah hangat, bersih, mengundang |
| **Krisis Struktur / Masalah** | `tegang` | `["#DCE4EE", "#7B8FA6"]` | Sedikit lebih sejuk & kontras tegas (tetap terbaca jelas, tidak gelap kusam) |
| **Badai / Hujan Deras / Banjir** | `mendung` | `["#CBD5E1", "#64748B"]` | Kelabu berkabut lembut + `efek.hujan()` |
| **Cutaway / X-Ray / Interior Terang** | `studio` | `["#FAF6EE", "#E2E8F0"]` | Terang lembut merata (*high-key*), ideal untuk potongan mekanisme dalam & interior terang |
| **Solusi Berhasil / Hero Finale** | `emas` | `["#FDE2B8", "#6EA8DC"]` | *Golden hour* rendah keemasan + rim light hangat untuk rasa lega & epik |
| **Penerangan Malam (hanya bila relevan)** | `malam` | `["#1E293B", "#0F172A"]` | Hanya dipakai jika topik benar-benar membahas penerangan/lampu malam |

> **Aturan Narasi Memimpin Visual:** visual penutup selalu mengikuti kalimat *Real-World Payoff* narasi. **Dilarang** menyelipkan kata *"sampai malam"* demi memicu efek malam.

---

## 3. 3-Layer Depth, Props Lapangan, & Acting Maskot (9:16)

- **3 Lapis Kedalaman & Staging Vertikal 9:16 (FG / MG / BG):**
  - **Staging Berlapis Kedalaman / Diagonal (Anti-Baris Horizontal):** layar 9:16 sempit kiri-kanan dan tinggi atas-bawah. Hindari menderetkan rantai komponen `> 25 m` lurus sepanjang sumbu X (membuat hulu/hilir terpotong tepi atau menyisakan 35% rumput/langit kosong). Susun komponen secara **diagonal dari dekat ke jauh (FG -> MG -> BG)** atau **bertingkat vertikal (atas -> bawah)** agar konteks awal hingga tujuan tetap terbaca dalam 1 bingkai 9:16.
  - **Foreground (10–15% tepi kiri/bawah dekat lensa):** taruh 1–2 prop ringan (`kerucut_proyek`, `pembatas_jalan`, pagar jembatan, batu tepi, atau bingkai potongan tanah) agar gerak kamera menghasilkan paralaks, tanpa menghalangi 55% area tengah lensa.
  - **Midground (Hero):** struktur utama + maskot pembanding skala + aksi fisika.
  - **Background:** bukit organik, gedung/rumah, dan `awan_gerak()` melayang pelan dari frame 0 sampai akhir.
- **Presisi Anchor, *Show What You Say* & Bebas Halangan Lensa (*Near-Plane Clearance*):**
  - **Show What You Say (Visibilitas Subjek Akibat & Anti No-Op):** setiap klausa narasi yang menyebut subjek/akibat konkret (*"lampu rumah gak nyala"*, *"Lampu rumah gelap lagi"*, *"baterai penuh"*) wajib memperlihatkan objeknya secara jelas (`>= 2,5%` layar) di dalam zona aman (`10–86%` X, `22–74%` Y) tepat saat kata itu diucapkan. Bila Subjek A (mis. puncak menara) dan Subjek B (mis. lampu rumah di tanah) berjauhan, arahkan kamera `jalur` (pan/tilt/whip) ke Subjek B di fraksi kata pemicunya atau pecah jadi 2 shot terpisah (dilarang zoom-in menjauhi Subjek B). Tampilkan perubahan status nyata (mis. kedip redup -> padam beserta jendela rumah, bukan no-op mati -> mati), lalu daftarkan `"fokus": "<nama-objek>"` pada `gerak` di `katalog.json` agar diverifikasi otomatis oleh `3d:uji`.
  - Setiap komponen yang tersambung (kabel -> isolator, pipa -> flensa, buih -> kaki objek) wajib mengambil koordinat socket/anchor dari objek pembuatnya (contoh: 3 jalur kabel wajib punya 3 titik isolator, bukan 2) dan tidak boleh muncul duluan sebelum objek induknya tampil.
  - Jalur kamera (`dari -> ke`, `jalur`, `orbit`) dilarang melintas `< 1,35 m` di depan kabel, tiang, atau prop padat (diverifikasi otomatis lewat raycast `halangan dekat lensa` saat `3d:uji`). Hindari frame awal kosong menatap tanah/rumput sebelum hero pop-up.
- **Zona Aman Shorts & Margin:**
  - Subjek penting tidak boleh di kanan `>86%` (tombol Like/Komen), atas `<22%` (area `HeaderFase`), atau bawah `>74%` (subtitle *active-word*).
  - Sisakan margin kiri/kanan minimal **10–12%** pada shot close-up agar maskot & alat peraga tidak terpotong.
- **Proporsi Dunia Nyata 1:1 (*Door Test*) & Anti-Floating-Stage (`aset/panggung.py`):**
  - Gunakan `maskot.glb` (`1.74 m`) sebagai penggaris mutlak: pintu rumah ~`2.1 m`, tinggi rumah 1 lantai `4.4–4.6 m`, meja/counter dapur `0.85–0.90 m`, kulkas ~`1.80 m`, mobil `1.50 m`, pohon `5.0–6.0 m`, kucing `0.35 m`. Wajib gunakan 24 aset lingkungan 1:1 atau `impor_glb(..., skala_nyata=True)`.
  - **Anti-Floating-Stage:** dilarang menaruh mesin/kulkas/eksperimen sendirian di atas papan lantai hampa. Wajib bungkus dengan `panggung_ruangan(gaya="dapur"|"bengkel"|"studio")`, `panggung_alam()`, atau `panggung_laut()`.
  - **Kontak & Pengelompokan Alami:** pakai `duduk_di(prop, meja)` agar nol benda melayang/tembus permukaan, `klaster_props()` untuk klaster *Rule of Odds* (1 pohon + 2–3 semak/batu), dan `sebar_props(..., zona_larang=...)` agar prop tidak menabrak maskot/bangunan.
- **Palet Terang Interior, Detail Sekunder & *Diegetic Branding*:**
  - Interior cutaway wajib terang bersih (`#EAEFF5` / `#F3F1EA`), lapisan tanah cutaway bergradasi hangat bertingkat (bukan 1 blok abu polos).
  - Tambahkan detail pemecah siluet (panel, baut/rivet, pipa penghubung, strip warna, `lampu_kerja()`). Untuk identitas channel, utamakan **Diegetic Branding** yang menyatu organik di objek dunia via `teks_3d()` (fasad gedung, atap, pipa, baju, tuas); gunakan `papan_merek()` hanya bila cocok dengan latar (mis. papan proyek/toko).
- **2 Mode Karakter & Acting Maskot Hidup (`aset/maskot.py`):**
  - **Mode Tokoh Maskot** (default untuk cerita pengalaman harian, kontak tubuh, atau pembanding skala): jangan hanya mengulang `maskot_tunjuk` & `maskot_oleng`. Gunakan `maskot_lihat()` (antisipasi menoleh/mendongak 6–8 frame sebelum kejadian), `maskot_kaget()` saat ambruk/ambles, `maskot_angguk()` saat solusi klik, `maskot_sorak()` saat selebrasi, dan `maskot_idle()` agar tidak membeku seperti patung.
  - **Mode Arsitektural / Mesin Bersih:** bila topik fokus murni pada struktur/mesin atau user meminta tanpa maskot, fokuskan komposisi pada objek 3D utama & *Diegetic Branding* tanpa memaksakan maskot maupun papan biru terpisah.

---

## 4. Disiplin Overlay Remotion (`HookScene`, `HeaderFase` & `Callout`)

1. **Frame-0 Hook Besar (`HookScene` Tanpa `fase`):**
   - Pada episode dengan `formatHook` selain `'bikin'` (`kenapa`, `rahasia`, `pov`, `akibat`, `peringatan`, `hari-ke`), **kosongkan `fase` di Scene 1** agar judul besar 2 baris (`baris1`/`baris2`) tampil tegas di Frame 0 di atas klip 3D. Untuk `formatHook: 'bikin'`, **fleksibel**: boleh mengosongkan `fase` di Scene 1 agar memakai Judul Besar Frame-0, atau langsung memasang `HeaderFase` sejak Scene 1 bila visual pembuka membutuhkan ruang atas lega.
   - Saat Scene 1 tanpa `fase` lalu Scene 2 memakai `fase` dan `transition` aktif (`fade`/`whip`/`zoom`), engine otomatis memudarkan judul Frame-0 selama 6 frame tepat sebelum `HeaderFase` Scene 2 muncul sehingga tidak pernah bertabrakan. Bila ingin judul hilang lebih awal di kata tertentu, pasang opsional `judulSampai: '<kata>'`.
2. **`HeaderFase` Berkelanjutan Per Babak (Anti "Ganti Slide Tiap 4 Detik"):**
   - `HeaderFase` memakai gradasi krem tipis **26%** di atas (dimulai di Scene 2 bila Scene 1 memakai Judul Besar Frame-0). Jika 1 babak terdiri dari 2–3 shot berurutan (mis. Masalah → Close-Up Detail), **pakai `fase` yang identik** agar `ExplainerVideo.tsx` otomatis mengaktifkan `lanjut={true}` (header bertahan tenang tanpa *spring* berulang).
   - Buat `fase.judul` super ringkas (**1–3 kata kunci**, contoh: `Pasang *pelengkung*`, `Lubang *ke samping*`, `Rebah *ke atas*`).
3. **Diet Ketat `Callout` (Maks. 3–5 per Episode) & Opsi HUD Bersih (`gayaHud: 'bersih'`):**
   - Gunakan `callout` **hanya** untuk: (a) label komponen internal (`ULIR`, `GASKET`), (b) nama istilah teknik baru yang perlu diingat, atau (c) angka/fakta *wow* (`125 TAHUN`, `+30%`, `+1 LANTAI` — gunakan `gayaCallout: 'aksen'` oranye kontras bila di atas langit biru/air).
   - **Hindari** callout peringatan merah redundan di setiap shot masalah (`✗ atap ambruk`, `✗ asap terjebak`) — biarkan visual 3D, `getar_kamera()`, mood `tegang`/`mendung`, dan reaksi maskot yang bercerita.
   - **Pilihan Setara HUD (`gayaHud: 'bersih'` vs `'lengkap'`):** kedua mode setara sesuai kebutuhan topik dan permintaan user. Pakai `gayaHud: 'bersih'` untuk alur cerita imersif full-3D + subtitle aktif + 0-2 callout kunci tanpa `HeaderFase` atas dan tanpa judul Frame-0 raksasa (zona atas bebas hingga `12,5%`), atau `'lengkap'` bila topik ber-babak terbantu oleh `HeaderFase` & judul Frame-0. Saat memakai `gayaHud: 'bersih'`, metadata `fase` tetap boleh dipertahankan di `<slug>.ts` (otomatis disembunyikan di layar) atau gunakan `3D whip` agar deteksi transisi babak `K7` tetap bekerja akurat.

---

4. **Overlay Pengukur & Lompat Waktu (opsional, hemat):**
   - `pengukur: {ke, dari?, di?, sampai?, sisi?, label?, warna?}` di scene menampilkan tabung vertikal di sisi layar (default kiri, `top` 29%, tinggi 30%) yang terisi dari `dari` ke `ke` (0..1) mulai kata `di`. Pakai saat narasi membandingkan kedalaman, tekanan, atau tinggi air ("makin dalam makin kuat dorongannya"). Maksimal 1 pengukur per scene; jangan dipakai sebagai dekorasi.
   - `lompatWaktu: true` atau `{di?, sampai?}` menampilkan ikon ⏩ kanan atas (`top` 25,5%) untuk lompatan waktu ("beberapa bulan kemudian", "betonnya ngeras"). Pastikan subjek 3D tidak berada di pojok kanan atas saat ikon tampil.
   - Keduanya ikut disembunyikan oleh `gayaHud: 'bersih'`; `cek:explainer` memeriksa nilai `ke`/`dari` (0..1) dan kata `di`/`sampai`.

## 5. Checklist Visual Gate & Self-Critique (`3d:uji`) Sebelum CHECKPOINT 2

- [ ] **Self-Critique Kepadatan Detail:** tidak ada shot dengan langit/laut/horizon hampa (`panggung_alam`/`panggung_laut`/`panggung_ruangan` atau `pulau_cakrawala()`/`bukit_organik()` + `awan_gerak()` Ghibli terpasang), objek air memiliki `buih_air()`, dan subjek tidak terlalu mungil/jauh.
- [ ] **Proporsi 1:1 (*Door Test*), Kontak & Anti-Floating-Stage:** skala rumah/pintu/meja/pohon/kendaraan proporsional terhadap maskot `1.74 m` (`skala_nyata=True` / aset 1:1), semua prop menapak presisi (`duduk_di()`), tidak ada objek sendirian di papan kosong, dan tidak ada prop menembus bangunan/maskot.
- [ ] **Shading Soft-PBR Diorama Bersih:** `"lookdev": "anime"` aktif, material logam/keramik/kain/matte terbaca berbeda tanpa *overexposure*, kabut atmosfer & kontras `AgX - Punchy` seimbang, dan bila `LINEART_3D=1` diaktifkan, garis *Line Art* tipis rapi hanya pada hero/bangunan/maskot (air/awan/latar jauh memakai `tanpa_garis()`).
- [ ] **Anti-Monoton, Pacing, Hero Anchor & Transisi (`K1-K7`):** shot memadukan kuadran depan-kiri/kanan, samping, *bird's-eye* (`≥35°`), *low-angle* (`≤0°`), dan/atau OTS (`±135°`) dengan latar 360° aman (`keliling=True` / `dinding=3`); memvariasikan gaya gerak nyata (`diam`, `zoom-in`/`punch-in`, `zoom-out`, `geser`, `whip`, `orbit <= 40%`); shot `> 8,5` dtk memakai multi-beat `jalur` (`>= 3` titik) dan tanpa `snappy` polos `> 6` dtk (`K5`); episode `>= 8` shot punya `>= 2` Hero Anchor `"jangkar": true` non-berurutan (`K6`); transisi ciri khas (`fade` cross-dissolve sebagai default, atau `whip`/`zoom` selektif di batas babak / `3D whip`) konsisten tanpa transisi intra-babak, dan `roll` khusus krisis (`K7`).
- [ ] **3-Layer Depth:** shot luar/cutaway memiliki elemen FG, MG, BG dan micro-life kontinu sejak frame 0.
- [ ] **Mood Cahaya:** pergeseran `suasana` (`siang`/`tegang`/`mendung`/`studio`/`emas`) terbaca jelas tanpa membuat adegan gelap kusam.
- [ ] **Aset & Margin:** seluruh `.glb` dan maskot utuh dengan margin aman 10–12%, tidak terpotong tepi 9:16.
- [ ] **Kesesuaian Aktor–Verba & Kontak Fisik:** aksi di narasi sesuai visual 3D; untuk verba tubuh langsung, maskot menghadap target dan menyentuhnya via helper sendi.
- [ ] **Acting & Impact:** kepala maskot bereaksi (`maskot_lihat`/`maskot_kaget`/`maskot_sorak`), gerak objek memakai easing `ubah(..., gaya="snappy"|"membal")`, dan adegan runtuh/ambles memakai `getar_kamera()`.
- [ ] **Payoff Kontras:** shot penutup menampilkan kontras visual/skala yang kuat (One-Point POV atau Extreme Scale Pull-Back) sesuai *Real-World Payoff*.
- [ ] **Bebas Halangan Lensa, *Show What You Say* & Staging 9:16:** 0 peringatan `halangan dekat lensa` dan 0 peringatan `fokus gerak` saat `3d:uji`; setiap subjek sebab & akibat narasi terlihat jelas di zona aman dengan kontras perubahan status nyata (anti no-op); tata ruang berlapis kedalaman 9:16 tanpa komponen payoff terpotong tepi; dan tidak ada frame awal kosong sebelum objek pop-up.
- [ ] **Sinkronisasi Multi-Beat (`W6`) & Siklus Fisika Utuh:** lolos `W6` (tiap kejadian visual terpisah `>= 1,8` dtk punya `@gerak` + `di` sendiri sesuai VO/SFX), sambungan kabel/isolator/buih presisi berbasis anchor, serta serpihan (`lontar_jatuh`) & asap (`kepul_asap`) mendarat/hilang alami tanpa membeku di udara.
- [ ] **Bebas Koplanar / *Z-Fighting*:** batas tanah–rumput (`blok_tebing()`), jalan–dek, dan material `BLENDED` (`bahan_air`/`bahan_tembus`) bersih di beberapa frame berurutan.
- [ ] **Khusus `bangun`: Connected Master World, Progres Kumulatif & Cutaway Presisi:** memakai 1 koordinat tetap (`_bangun_dunia_tetap` + *Zone Culling*), komponen tahap sebelumnya tetap hadir (atau berganti via *In-Place Swap*), Scene 1 non-cutaway, dan porsi cutaway pas (Struktur `25-35%` / Mesin `35-55%`).
- [ ] **Universal: *In-Place Cutaway*, Bukaan Interior, Prosedural 1:1, *Body-Fit* & Mode Karakter:** cutaway hanya dipakai saat isi tertutup & menyatu dengan dunianya, interior aman `K2`/`K6` (`buka_dinding_depan` / `INTERIOR = False` + `"studio"`), dimensi prosedural 1:1 & bodi `.glb` cocok dengan peran, serta Mode Karakter & *Diegetic Branding* sesuai arahan user.
