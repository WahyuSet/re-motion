# Sinematografi 3D, Mood Cahaya & Overlay Seri ("Bikin X dari Nol")

## 1. Peta 6 Kuadran Kamera & 5 Pola Shot Kontras (Anti-Monoton)

**Aturan Anti-Monoton & Rotasi Kuadran (`K1–K3` di `cek:3d`):**
- Dilarang menembak seluruh video dari koridor depan (`az = -25°..+25°`) pada ketinggian rata mata (`0°..16°`). Dua shot berurutan tidak boleh kembar sudut (`|Δaz| ≥ 15°`, `|Δel| ≥ 10°`, beda jarak `≥ 25%`, atau memakai sapuan **`orbit`**).
- Dalam 1 episode seri (≥ 6 shot), **wajib** memakai minimal **4 dari 6 kuadran sudut** di bawah serta minimal **1 shot *High-Angle / Bird's-Eye* (`el ≥ 35°`)** dan **1 shot *True Low-Angle* (`el ≤ 0°`)**:

| Kuadran / Sudut | Azimuth & Elevasi | Efek Dramatis & Contoh Pakai |
|---|---|---|
| **1. Front-Left / Front-Right 3/4** | `az: -55°..-30°` atau `+30°..+60°`, `el: +12°..+25°` | *Hero establishing*, membaca sisi depan & samping sekaligus |
| **2. Side Profile / Cutaway Penampang** | `az: -90°..-65°` atau `+65°..+90°`, `el: 0°..+12°` | Penampang bawah tanah/air, mekanisme internal, aliran lurus |
| **3. High-Angle / Bird's-Eye** | `el: +40°..+72°` (`radius 6–11 m`) | Memperlihatkan tata letak atas, atap, retakan lahan, atau pusaran air |
| **4. True Low-Angle Worm's-Eye (+ Roll)** | `el: -12°..0°`, opsional `"roll": 4..6` | Mendongak ke bangunan tinggi, badai ombak, atau momen mesin raksasa |
| **5. Over-the-Shoulder / Rear 3/4** | `az: +125°..+165°` atau `-165°..-125°` | Sudut dari belakang bahu maskot menatap masalah/mega-proyek (butuh panggung `keliling=True`) |
| **6. True Close-Up / Macro + DoF** | `jarak: 2.0–4.2 m`, `42–58mm`, `"dof": 2.8` | Fokus komponen kecil/reaksi wajah dekat — jangan menjauh `11 m` lalu di-zoom |

| Pola Shot | Lensa & DoF | Sudut & Gerak Kamera | Kapan Dipakai |
|---|---|---|---|
| **1. Diorama 3/4 & Low-Angle Scale** | `22–30mm` | Orbit `35°–60°` atau **true low-angle** (`el <= 0°`, opsional `roll`) mendongak ke megastruktur | Hook skala gunung/sungai, kemunculan mesin raksasa, badai |
| **2. Cutaway Vertikal Atas-Bawah** | `38–48mm` | Tampak samping/serong agar **permukaan + bawah tanah/air** terlihat dalam 1 frame 9:16 | Mesin bor TBM, rembesan fondasi, tekanan hidrostatik, ponton/jangkar |
| **3. True Close-Up + DoF** | `42–58mm`, `"dof": 2.8–3.5` | Dekat komponen (`radius 2.2–4.2 m`), orbit kecil `15°–30°` | Analogi mikro, celah sambungan beton, reaksi wajah maskot |
| **4. X-Ray Transparan** | `34–46mm` | Dinding luar memakai `bahan_tembus()` + orbit halus `20°–35°` | Ulir TBM, ruang bertekanan, piston hidraulik, rumah turbin |
| **5. Bird's-Eye / OTS / Scale Pull-Back** | `22–28mm`, `orbit` / `jalur` | **Kontras sudut:** *bird's-eye* (`el +55°`) atau *pull-back + crane* dari bahu maskot memperlihatkan megastruktur utuh | **Real-World Payoff** & kejutan tata letak keseluruhan |

### Teknik Gerak Kamera Ringan di Engine (`inti.py` & `aset/efek.py`)
1. **Kamera `orbit` + `roll` + `gaya_kamera` (Direkomendasikan untuk Dinamika 360°):**
   - Pakai `"orbit": {"pusat": [...], "pusat_ke": [...], "radius": [awal, akhir], "sudut": [az0, az1], "elevasi": [el0, el1], "langkah": 9}` di `katalog.json` tanpa perlu menghitung koordinat XYZ manual (`0° = -Y depan`, `+90° = +X kanan`, `-90° = -X kiri`, `±180° = +Y belakang`; elevasi otomatis aman `±82°`).
   - Tambahkan `"roll": 5` (atau `[0, 6]`) untuk *Dutch angle* saat krisis/badai, `"lensa": [24, 34]` untuk dorongan *dolly-zoom*, dan `"gaya_kamera": "halus"|"linear"|"snappy"|"berat"`.
2. **Multi-Waypoint `jalur` (*Match-on-Action* & *Motivated Push-In*):**
   - Gunakan field `"jalur": [{"fraksi": 0.0, "posisi": [...], "lihat": [...], "lensa": 30}, ...]` di `katalog.json` untuk menyambung transisi antar shot (mis. push-in menuju mulut terowongan di akhir Shot A → hard cut langsung masuk ke dalam cutaway di Shot B dengan arah gerak lanjutan).
3. **Depth of Field (`"dof"`):**
   - Pasang `"dof": 2.8` (atau `3.2`) pada kamera Close-Up/Macro di `katalog.json`. Fokus otomatis terkunci ke `target_kamera()`.
4. **Impact *Camera Shake* (`getar_kamera`):**
   - Panggil `getar_kamera(mulai, mulai + 10, amplitudo=0.08)` dari `aset/efek.py` tepat saat atap ambruk, tanah longsor, pilar ambles, atau kepala bor menghantam batu. Aman dipakai bersama `orbit` / `jalur` / `roll`.

---

## 2. Lighting Mood Arc (Pergeseran Cahaya Mengikuti Emosi Babak)

Atur `"suasana"` per klip di `<slug>.3d.json` (atau transisikan di tengah shot lewat `ubah_suasana()` di `inti.py`, yang otomatis menggeser `sun`, `fill`, `rim`, dan `world`):

| Babak Cerita | Preset `suasana` | Rekomendasi `langit` | Rasa Cahaya |
|---|---|---|---|
| **Hook & Setup Awal** | `siang` | `["#F6E9D7", "#7FBCE6"]` | Cerah hangat, bersih, mengundang |
| **Krisis Struktur / Masalah** | `tegang` | `["#DCE4EE", "#7B8FA6"]` | Sedikit lebih sejuk & kontras tegas (tetap terbaca jelas, tidak gelap kusam) |
| **Badai / Hujan Deras / Banjir** | `mendung` | `["#CBD5E1", "#64748B"]` | Kelabu berkabut lembut + `efek.hujan()` |
| **Analogi Makro / Payoff Interior Terang** | `studio` | `["#FAF6EE", "#E2E8F0"]` | Terang lembut merata (*high-key*), ideal untuk meja eksperimen & lorong MRT putih terang |
| **Solusi Berhasil / Hero Finale** | `emas` | `["#FDE2B8", "#6EA8DC"]` | *Golden hour* rendah keemasan + rim light hangat untuk rasa lega & epik |
| **Penerangan Malam (hanya bila relevan)** | `malam` | `["#1E293B", "#0F172A"]` | Hanya dipakai jika topik benar-benar membahas penerangan/lampu malam |

> **Aturan Narasi Memimpin Visual:** visual penutup selalu mengikuti kalimat *Real-World Payoff* narasi. **Dilarang** menyelipkan kata *"sampai malam"* demi memicu efek malam.

---

## 3. 3-Layer Depth, Props Lapangan, & Acting Maskot (9:16)

- **3 Lapis Kedalaman (FG / MG / BG):**
  - **Foreground (10–15% tepi kiri/bawah dekat lensa):** taruh 1–2 prop ringan (`kerucut_proyek`, `pembatas_jalan`, pagar jembatan, batu tepi, atau bingkai potongan tanah) agar gerak kamera menghasilkan paralaks.
  - **Midground (Hero):** struktur utama + maskot pembanding skala + aksi fisika.
  - **Background:** bukit organik, gedung/rumah, dan `awan_gerak()` melayang pelan dari frame 0 sampai akhir.
- **Zona Aman Shorts & Margin:**
  - Subjek penting tidak boleh di kanan `>86%` (tombol Like/Komen), atas `<22%` (area `HeaderFase`), atau bawah `>74%` (subtitle *active-word*).
  - Sisakan margin kiri/kanan minimal **10–12%** pada shot close-up agar maskot & alat peraga tidak terpotong.
- **Proporsi Dunia Nyata 1:1 (*Door Test*) & Anti-Floating-Stage (`aset/panggung.py`):**
  - Gunakan `maskot.glb` (`1.74 m`) sebagai penggaris mutlak: pintu rumah ~`2.1 m`, tinggi rumah 1 lantai `4.4–4.6 m`, meja/counter dapur `0.85–0.90 m`, kulkas ~`1.80 m`, mobil `1.50 m`, pohon `5.0–6.0 m`, kucing `0.35 m`. Wajib gunakan 24 aset lingkungan 1:1 atau `impor_glb(..., skala_nyata=True)`.
  - **Anti-Floating-Stage:** dilarang menaruh mesin/kulkas/eksperimen sendirian di atas papan lantai hampa. Wajib bungkus dengan `panggung_ruangan(gaya="dapur"|"bengkel"|"studio")`, `panggung_alam()`, atau `panggung_laut()`.
  - **Kontak & Pengelompokan Alami:** pakai `duduk_di(prop, meja)` agar nol benda melayang/tembus permukaan, `klaster_props()` untuk klaster *Rule of Odds* (1 pohon + 2–3 semak/batu), dan `sebar_props(..., zona_larang=...)` agar prop tidak menabrak maskot/bangunan.
- **Palet Terang Interior & Detail Sekunder:**
  - Interior cutaway wajib terang bersih (`#EAEFF5` / `#F3F1EA`), lapisan tanah cutaway bergradasi hangat bertingkat (bukan 1 blok abu polos).
  - Tambahkan detail pemecah siluet (panel, baut/rivet, pipa penghubung, strip warna, `lampu_kerja()`, `papan_merek()` organik 1 buah di shot establishing).
- **Acting Maskot Hidup (`aset/maskot.py`):**
  - Jangan hanya mengulang `maskot_tunjuk` & `maskot_oleng`. Gunakan `maskot_lihat()` (antisipasi menoleh/mendongak 6–8 frame sebelum kejadian), `maskot_kaget()` saat ambruk/ambles, `maskot_angguk()` saat solusi klik, `maskot_sorak()` saat selebrasi, dan `maskot_idle()` agar tidak membeku seperti patung.

---

## 4. Disiplin Overlay Remotion (`HeaderFase` & `Callout`)

1. **`HeaderFase` Berkelanjutan Per Babak (Anti "Ganti Slide Tiap 4 Detik"):**
   - `HeaderFase` memakai gradasi krem tipis **20%** di atas. Jika 1 babak terdiri dari 2–3 shot berurutan (mis. Masalah → Close-Up Detail), **pakai `fase` yang identik** agar `ExplainerVideo.tsx` otomatis mengaktifkan `lanjut={true}` (header bertahan tenang tanpa *spring* berulang).
   - Buat `fase.judul` super ringkas (**1–3 kata kunci**, contoh: `Pasang *pelengkung*`, `Belakang mesin *ambrol*`, `Dinding terowongan *bergaris*`).
2. **Diet Ketat `Callout` (Maks. 3–5 per Episode):**
   - Gunakan `callout` **hanya** untuk: (a) label komponen internal (`ULIR`, `GASKET`), (b) nama istilah teknik baru yang perlu diingat, atau (c) angka/fakta *wow* (`125 TAHUN`).
   - **Hindari** callout peringatan merah redundan di setiap shot masalah (`✗ atap ambruk`, `✗ asap terjebak`) — biarkan visual 3D, `getar_kamera()`, mood `tegang`/`mendung`, dan reaksi maskot yang bercerita.

---

## 5. Checklist Visual Gate & Self-Critique (`3d:uji`) Sebelum CHECKPOINT 2

- [ ] **Self-Critique Kepadatan Detail:** tidak ada shot dengan langit/laut/horizon hampa (`panggung_alam`/`panggung_laut`/`panggung_ruangan` atau `pulau_cakrawala()`/`bukit_organik()` + `awan_gerak()` Ghibli terpasang), objek air memiliki `buih_air()`, dan subjek tidak terlalu mungil/jauh.
- [ ] **Proporsi 1:1 (*Door Test*), Kontak & Anti-Floating-Stage:** skala rumah/pintu/meja/pohon/kendaraan proporsional terhadap maskot `1.74 m` (`skala_nyata=True` / aset 1:1), semua prop menapak presisi (`duduk_di()`), tidak ada objek sendirian di papan kosong, dan tidak ada prop menembus bangunan/maskot.
- [ ] **Soft-Anime & Line Shading Bersih:** `"lookdev": "anime"` aktif, bayangan berwarna terbaca tanpa *overexposure*, dan garis *Line Art* tipis rapi hanya pada hero/bangunan/maskot (air/awan/latar jauh memakai `tanpa_garis()`).
- [ ] **Anti-Monoton & Peta 6 Kuadran (`K1–K3`):** shot memadukan kuadran depan-kiri/kanan, samping, *bird's-eye* (`≥35°`), *low-angle* (`≤0°`), dan/atau OTS (`±135°`), dengan latar 360° aman (`keliling=True` / `dinding=3`).
- [ ] **3-Layer Depth:** shot luar/cutaway memiliki elemen FG, MG, BG dan micro-life kontinu sejak frame 0.
- [ ] **Mood Cahaya:** pergeseran `suasana` (`siang`/`tegang`/`mendung`/`studio`/`emas`) terbaca jelas tanpa membuat adegan gelap kusam.
- [ ] **Aset & Margin:** seluruh `.glb` dan maskot utuh dengan margin aman 10–12%, tidak terpotong tepi 9:16.
- [ ] **Kesesuaian Aktor–Verba & Kontak Fisik:** aksi di narasi sesuai visual 3D; untuk verba tubuh langsung, maskot menghadap target dan menyentuhnya via helper sendi.
- [ ] **Acting & Impact:** kepala maskot bereaksi (`maskot_lihat`/`maskot_kaget`/`maskot_sorak`), gerak objek memakai easing `ubah(..., gaya="snappy"|"membal")`, dan adegan runtuh/ambles memakai `getar_kamera()`.
- [ ] **Payoff Kontras:** shot penutup menampilkan kontras visual/skala yang kuat (One-Point POV atau Extreme Scale Pull-Back) sesuai *Real-World Payoff*.
- [ ] **Bebas Koplanar / *Z-Fighting*:** batas tanah–rumput (`blok_tebing()`), jalan–dek, dan material `BLENDED` (`bahan_air`/`bahan_tembus`) bersih di beberapa frame berurutan.
