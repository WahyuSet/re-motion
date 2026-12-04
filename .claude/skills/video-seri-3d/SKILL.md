---
name: video-seri-3d
description: "Skill utama untuk SEMUA permintaan video 3D atau Blender (\"buat video 3D\", \"seri 3D\", \"bikin X dari nol\"). Format 9:16 Short mengalir 75-125 detik / 5-7 putaran domino (atau padat 45-60 detik bila diminta singkat) memakai Blender EEVEE stylized cepat (AgX, shader AO 4 sampel, 3-point lighting mood arc, 8 sampel TAA, half-res RT selektif, shadow 0.5x, sesi batch Blender, kamera jalur/dof/getar_kamera, aset .glb/.blend di assets/3d/) + overlay Remotion Fase 2 (HeaderFase berkelanjutan per babak, callout hemat, subtitle active-word, scene.sfx[] fisika, BGM ducking, thumbnail full-bleed 3D). Terpisah total dari skill video-explainer 2D standar."
---

# Video Seri 3D Progresif ("Bikin X dari Nol")

Kerjakan 6 langkah secara berurutan. Jangan pernah menulis kode set Blender sebelum **CHECKPOINT 1** disetujui, dan jangan pernah merender video penuh sebelum **Visual Gate** (`3d:uji`) + **CHECKPOINT 2** lolos pemeriksaan mata.

## Aturan Keras Sinematografi, Narasi & Visual

1. **Jangan sentuh `.claude/skills/video-explainer/`** atau video `@okesini-id` standar. Semua naskah seri wajib memasang `mode: 'seri'` dan `gayaSubtitle: 'aktif'`.
2. **Default Domino Mengalir 75–125 Detik (5–7 Putaran Berantai, Batas Validator 45–150 Detik):**
   - Utamakan durasi **75–125 detik** (5–7 putaran **efek domino**) agar alur terasa seperti film pendek edukasi dengan retensi tinggi; pakai mode padat **45–60 detik** (3–4 putaran) hanya bila user meminta versi super singkat.
   - **Wajib *Causal Domino* & *North Star Goal*:** setiap Masalah `N+1` harus lahir dari efek samping Solusi `N` atau eskalasi skala (*"Terus gimana kalau..."* / *"Biar makin..."*), bukan daftar 3 fakta terpisah. Tanam 1 tujuan konkret sejak awal (*North Star Goal*) dan sisipkan **1 *Mid-Video Wow Fact*** (fakta/angka tak terduga) di pertengahan video.
   - Pisahkan fase visual **Masalah** (`warna: 'merah'`, akibat konkret di permukaan/manusia) vs **Solusi / Analogi** (`warna: 'biru'`, komponen baru dipasang/muncul) vs **Selesai / Payoff** (`warna: 'hijau'`). Dalam 1 babak multi-shot, pertahankan `fase` identik agar `HeaderFase` menyambung halus tanpa animasi *spring* berulang.
   - **Anti-Spoiler:** Komponen solusi (menara, tiang pancang, rangka pengaku, TBM, gasket) **dilarang** sudah tampil atau disebut di narasi sebelum masalahnya selesai diceritakan.
   - **Narasi Wajib Lolos 3 Filter (`referensi/narasi-seri.md`):** gaya domino lisan pendek (3–10 kata/kalimat, `N1–N6` mode seri), filter `/antislop-copywriting`, dan filter `humanizer-indonesia` versi lisan (nol kalke, nol jargon fisika sebelum `"Ini namanya X."`, nol pembuka presentasi `"Solusinya,"`/`"Masalahnya,"`/`"Caranya,"`, nol em-dash).
3. **Sinematografi Blender Diorama: 6 Kuadran, 7 Gaya Gerak, Multi-Beat, Hero Anchor & Transisi (`referensi/sinematografi.md`, Wajib Lolos `K1-K7` di `cek:3d`):**
   - Dilarang menembak seluruh video dari koridor depan (`-25°..+25°`) pada ketinggian mata terus-menerus, dan **dilarang memakai `orbit` di setiap shot**. Rotasikan minimal **4 kuadran sudut** (*Front-Left/Right 3/4*, *Side Profile*, *High-Angle / Bird's-Eye ≥35°*, *True Low-Angle ≤0° + `roll`*, *Over-the-Shoulder ±135°*, dan *True Close-Up 2–4 m*). Dua shot berurutan wajib berbeda sudut/jarak nyata atau gaya gerak (`K3`).
   - Padukan **7 gaya gerak kamera (`K4`):** **Locked Hold (`diam`, opsional `"napas": false`)**, **Push-In / Punch-In (`zoom-in`, `"rentang": [0.25, 0.50]` + `"snappy"`)**, **Pull-Back / Crane-Out & Dolly-Zoom (`zoom-out` / `dolly-zoom`)**, **Truck / Pedestal (`geser`)**, **Aerial Flyover (`geser`)**, **Whip-Pan / Whip-Slide (`whip`, `"gaya_kamera": "whip"` + opsional `"motion_blur": true`)**, dan **Orbit Selektif (`orbit`, maks. `40%` shot & maks. `2` berturut-turut)**. Episode `>= 6` shot wajib memiliki minimal `3` gaya gerak berbeda termasuk `zoom-in`/`zoom-out`.
   - **Pacing Ramping & Multi-Beat (`K5`):** jaga jumlah scene di **12–18 scene** (nyaman 4–7 dtk/shot). Untuk babak penjelasan `> 8,5` dtk, pakai **multi-beat `jalur` (`>= 3` titik)** dalam 1 scene yang sama agar dinamis tanpa menambah waktu render; hindari `gaya_kamera: "snappy"` polos di klip `> 6` dtk; dan buat scene 1 (`hook`) langsung bergerak aktif sejak detik 1–2.
   - **Hero Anchor Angle (`K6`) & Transisi/Dutch Angle (`K7`):** tandai 1 sudut acuan 3/4 wide dengan `"jangkar": true` di `katalog.json` dan hadirkan di minimal **2–3 checkpoint non-berurutan** (episode `>= 8` shot) agar progres kumulatif terbaca. Beri ciri khas transisi lewat `3D whip` di Blender dan/atau 1–2 jenis `transition` Remotion (`'whip'`/`'zoom'`) di batas antar-babak (`!faseSama`), wajib hard cut (`'none'`) di intra-babak, dan kunci `roll` non-`whip` khusus shot masalah/krisis (`warna: 'merah'` / `tegang` / `mendung`).
   - Padukan 5 pola shot (**Diorama 3/4 & Low-Angle Scale `22–30mm`**, **Cutaway Vertikal/Horizontal `38–48mm`**, **True Close-Up + `dof` `42–58mm`, `"dof": 2.8`**, **X-Ray Transparan `bahan_tembus()`**, dan **Bird's-Eye / OTS / Scale Pull-Back `22–28mm`**), manfaatkan `rentang`, `jalur` (`roll`/`gaya` per titik), serta `getar_kamera()` dari `aset/efek.py`; pastikan set memakai panggung `keliling=True` (atau `dinding=3` di interior) agar bebas horizon kosong.
4. **Look-Dev Soft-Anime, Panggung Kaya, Proporsi 1:1 & 4-Layer Detail Sejak Draf Pertama:**
   - Default wajib episode baru: **`"lookdev": "anime"`** di `katalog.json` (Soft-Anime `ShaderToRGB` dengan bayangan biru-hangat bervolume + **Anime Atmospheric Depth Fog** outdoor `18–58 m`, *Fine Grease Pencil Line Art* `0.00095`, langit 3-stop `Is Camera Ray`, air 4D beranimasi, *camera breathing* halus, easing `ubah(..., gaya="snappy"|"membal"|"berat")`, dan **Motion Blur** *opt-in* via `"motion_blur": true` / `MOTION_BLUR_3D=1`; `"stylized"` tetap didukung hanya untuk set lama).
   - Geser **Lighting Mood Arc** mengikuti emosi babak lewat `entri.suasana` / `ubah_suasana()`: `siang` (setup cerah) → `tegang` / `mendung` (krisis struktur / badai hujan) → `studio` (analogi makro / interior terang) → `emas` (solusi berhasil / finale *golden hour*).
   - **Panggung Kaya (Anti-Floating-Stage) & Proporsi Dunia Nyata 1:1 (`aset/panggung.py`):** mulai setiap set dengan `panggung_alam()`, `panggung_laut()`, atau `panggung_ruangan(gaya="dapur"|"bengkel"|"studio")` agar tidak pernah ada latar hampa atau efek panggung mengambang. Wajib lolos ***Door Test*** mengacu tinggi `maskot.glb` (`1.74 m`): pakai 24 aset `.glb` lingkungan 1:1 (atau `impor_glb(..., skala_nyata=True)` untuk aset legacy), dudukkan prop dengan `duduk_di()`, dan kelompokkan dengan `klaster_props()` / `sebar_props(..., zona_larang=...)`.
   - **Standar Kepadatan Detail Sejak Draf Pertama (Anti-Kosong):** setiap shot luar/cutaway **wajib** langsung punya 4 lapis sejak iterasi pertama — **Hero berdetail** (bukan balok polos), **Contact Detail** (`buih_air()` untuk objek di air, baut/flange, kerikil/rumput), **Midground Props** (`kerucut_proyek`, `pembatas_jalan`, `lampu_kerja`, klaster vegetasi/perahu/kendaraan `.glb`), dan **Horizon Silhouette** (`pulau_cakrawala()`/`bukit_organik()` + `awan_gerak()` Ghibli).
   - Impor objek hero/kendaraan/bangunan/pohon dari `assets/3d/*.glb` atau `.blend` via `impor_glb()`/`impor_blend()`; khusus maskot wajib memakai `impor_maskot()` (rig bersendi 45-tulang) + aktifkan *acting* kepala/badan (`maskot_lihat`, `maskot_kaget`, `maskot_angguk`, `maskot_sorak`, `maskot_idle`, `maskot_dorong`, dll.).
5. **Aksi Fisik Nyata & Micro-Life Kontinu:**
   - Saat benda patah/runtuh, belah benar-benar menjadi segmen terpisah + `getar_kamera()` + cipratan/reruntuhan; kendaraan, awan, kipas, dan `maskot_idle()` bergerak kontinu sejak frame 0.
6. **Audio Fisika, Pacing Rapat & Diet Callout:**
   - Pasang `scene.sfx[]` (`crack`, `splash`, `wind`, `clank`, `rumble`, `switch`) tepat di kata pemicu aksi 3D, plus `music` BGM upbeat (`musicVolume: 0.14`, auto-ducking aktif). Mode `seri` memakai ekor rapat (`EKOR_SERI = 2` frame) agar narasi mengalir satu napas.
   - Pakai `callout` secara hemat (maks. 3–5 per episode: hanya untuk istilah baru, label komponen dalam, atau angka *wow* — hindari callout peringatan merah di setiap shot).
7. **Thumbnail Full-Bleed Ilustrasi AI Gaya 3D Blender Cerah (`gaya: 'cerah'`, Default Keras):**
   - **Wajib** selalu membuat ilustrasi AI 9:16 bergaya **3D Blender stylized full-bleed** (langit biru cerah di 36% atas, tanpa teks/panah/kubus melayang → simpan ke `public/latar/<slug>-thumb.png`), lalu pasang `thumbnail: {baris1, baris2, latar, gaya: 'cerah', panah}` di `<slug>.ts`. **Dilarang menanyakan atau menawarkan pilihan still scene Blender** kepada user (still `"penuh": true` hanya dipakai jika user sendiri yang memintanya). Lihat `referensi/thumbnail-3d.md`.
8. **Keselarasan Aktor–Verba & POV `"Kamu"` Perakit:**
   - POV `"kamu"` aktif sebagai **perakit diorama** (*"kamu pasang..."*, *"kamu tutup..."*, *"kamu rakit..."*, *"kamu suntik..."*) **sah** sepanjang di set 3D komponen tersebut benar-benar terpasang/beraksi sesuai `arti` gerak di `katalog.json` (`A3`).
   - Untuk verba kontak tubuh langsung (*mendorong, menarik, mengangkat, menekuk, menumpuk, memegang*), aktor `maskot` **wajib** memperagakannya lewat `impor_maskot()` + helper sendi (`maskot_dorong`, `maskot_tarik`, `maskot_pegang_benda`, dll., lolos `A4`) dengan arah hadap & kontak fisik akurat.
9. **Anti-Koplanar & Anti-Z-Fighting Geometri 3D:**
   - Dilarang membuat dua mesh (`tebing-tanah` vs `tebing-rumput`, `air-hulu` vs `air-hilir`, `jalan-tepi` vs `jalan-dek`) saling berbagi bidang dinding/datar di koordinat yang sama atau menembus kulit luar lapisan lain.
   - Wajib pakai `blok_tebing()` dari `aset/lookdev.py` untuk daratan/tebing berlapis tanah + rumput, dan beri offset/jarak minimal `0.02` m antar bidang terpisah (terutama material transparan `BLENDED` seperti `bahan_air` & `bahan_tembus`).

## Alur Kerja (6 Langkah + 2 Checkpoint Wajib)

1. **Riset, Narasi Domino, Peta Aksi & Draf Naskah (Sebelum Coding Blender):**
   - Catat fakta teknis & 1 angka/fakta *wow* di `src/explainer/data/<slug>.sumber.md`.
   - Susun narasi (`referensi/narasi-seri.md`): tulis dulu sebagai **1 cerita domino utuh yang mengalir satu napas** (Hook `Kalau kamu [primitif], kamu udah punya [X].` + *North Star Goal* → 5–7 putaran berantai `Tapi [masalah 3–9 kata + stakes permukaan] → Jadi, kamu [solusi tanpa jargon] → Ini namanya [istilah]` dengan pemecah pola `Terus gimana kalau...` & `Terakhir,...` + 1 *Mid-Video Wow Fact* → **Real-World Payoff** `Makanya kalau kamu...` + CTA `"Selamat, kamu udah bikin [X]. Besok mau bikin apa lagi?"`), lalu pecah ke shot mengikuti pergantian sudut kamera dan saring dengan `/antislop-copywriting` + `humanizer-indonesia` + `N1–N6`.
   - Tulis `src/explainer/data/<slug>.rencana.md` berisi daftar shot (wajib mencantumkan kolom **`Gaya Kamera`**, penanda **`Jangkar`** Hero Anchor, dan **`Transisi`** antar-babak untuk merencanakan `diam`/`zoom-in`/`zoom-out`/`geser`/`whip`/`orbit` serta multi-beat `jalur`), catatan *Causal Domino*, mood cahaya, dan tabel `## Peta Aksi` per klausa (`| Shot | Klausa Narasi | Aktor | Aksi & Kontak Fisik di 3D | Gerak | Kata Pemicu |`). Pastikan kata pemicu `di` berada di 40% awal kalimat.
   - Tulis `src/explainer/data/<slug>.ts` (`mode: 'seri'`, `gayaSubtitle: 'aktif'`, `youtube: {judul, deskripsi, tags}`, `fase`, `callout` hemat, `sfx[]`, `music`, `latarVideo: 'klip/<slug>/scene-NN.mp4'`, `thumbnail.latar: 'latar/<slug>-thumb.png'`), daftarkan di `src/explainer/daftar.ts`, lalu jalankan `npm run narasi -- <slug>` dan `npm run cek:explainer -- <slug> --pra-render` hingga 0 error. Standar `youtube`:
     - `judul`: ≤ 100 huruf, memancing penasaran konkret.
     - `deskripsi`: **2–4 paragraf teknis ringkas** yang melengkapi detail mekanisme & variasi dunia nyata + 1 kalimat *disclaimer* (*"Urutan masalah di video disusun bertahap untuk menjelaskan fungsi tiap bagian."*) + CTA komentar.
     - `tags`: 6–10 kata kunci relevan (3 tag pertama otomatis menjadi hashtag di `youtube.txt`).
   - **CHECKPOINT 1 (WAJIB BERHENTI — Sebelum VO & Sebelum Coding Set Blender):** Tampilkan ringkasan rantai domino + daftar shot + `Peta Aksi` + isi `narasi/<slug>/naskah-full.txt` + estimasi durasi ke user. **Berhenti dan tunggu** konfirmasi naskah serta **file audio VO eksternal dari user** — **dilarang menanyakan atau menawarkan `edge-tts`** kecuali user sendiri yang memintanya.
2. **Sinkronisasi Kata VO (`kata.json` Wajib Ada):**
   - Setelah file audio VO eksternal dari user masuk, jalankan `node scripts/potong-narasi.mjs <slug> "<file-audio>"`.
   - Wajib pastikan metode `whisper` berhasil dan `public/audio/<slug>/kata.json` terbentuk.
3. **Siapkan Aset, Set Blender & Rencana `<slug>.3d.json`:**
   - Cek `assets/3d/` (`referensi/aset-dan-audio.md`) dan `referensi/katalog.md`. Buat/update set Python di `scripts/blender/set/`, daftarkan di `scripts/blender/katalog.json` dengan `"lookdev": "anime"`, variasi sudut & gaya gerak kamera (`dari/ke`+`lihat_ke`, `rentang`, `whip`, `napas`, `motion_blur`, multi-beat `jalur` dengan `roll`/`gaya`, `"jangkar": true` untuk Hero Anchor, `orbit` selektif, `dof`), dan `dependensi` lengkap, lalu jalankan `npm run 3d:katalog`.
   - Tulis `src/explainer/data/<slug>.3d.json` (termasuk `suasana` per klip untuk *Lighting Mood Arc*), lalu jalankan `npm run cek:3d -- <slug>` hingga **0 error, 0 peringatan**.
4. **Visual Gate & Self-Critique Wajib (Sebelum CHECKPOINT 2):**
   - Jalankan `npm run 3d:uji -- <slug>` (1 sesi batch Blender cepat).
   - **Self-Critique Pass (Wajib sebelum melapor ke user):** Buka semua lembar kontak `out/3d/<slug>/scene-NN-uji.jpg` — audit sendiri kepadatan detail (apakah langit/laut/horizon masih hampa? subjek terlalu kecil/jauh? **lolos *Door Test* proporsi 1:1 & tidak ada *floating stage* / prop melayang?** buih air/kontak kurang? garis *Line Art* bersih? variasi sudut, anti-spoiler, margin 10–12%, bebas *Z-fighting*, aktor–verba). Jika ada shot yang masih polos/sepi/tidak proporsional, **langsung poles dan jalankan ulang `3d:uji` dulu** sebelum menunjukkannya ke user.
   - **CHECKPOINT 2 (Wajib untuk Set/Topik 3D Baru — Sebelum Render Penuh):** Tampilkan hasil Visual Gate yang sudah lolos *self-critique* ke user dulu sebelum render penuh 1080×1920.
5. **Render 3D Penuh & Kunci Validasi Final:**
   - Jalankan `npm run 3d:render -- <slug>`.
   - Ulangi validasi penuh: `npm run cek:3d -- <slug>` dan `npm run cek:explainer -- <slug>` hingga keduanya **0 error, 0 peringatan**.
6. **Render Remotion Final, Paket YouTube & Audit Visual:**
   - Render video final & bangun paket upload YouTube: `node scripts/render.mjs <slug> --final` dan `npm run paket -- <slug>`.
   - Buka `out/explainer/<slug>/thumbnail.jpg` & `thumbnail-kecil.jpg` (cek checklist `referensi/thumbnail-3d.md`), lalu jalankan `npm run cek-frame -- <slug>` dan periksa `out/cek/<slug>-lembar.jpg`.

## Aturan Berhenti Darurat

- Error validator atau Blender yang sama gagal **3 kali berturut-turut**: berhenti dan laporkan pesan error beserta bagian JSON/Python terkait.
- Blender gagal jalan atau tidak ditemukan: berhenti dan laporkan.
- `faster-whisper` tidak tersedia sehingga `kata.json` tidak terbentuk saat Langkah 2: berhenti dan laporkan ke user.
- Membutuhkan aset `.glb`/`.blend` rumit yang belum ada di `assets/3d/`: berhenti dan tanyakan apakah pakai starter prosedural atau impor file dari user.

## Referensi

- `referensi/narasi-seri.md`: panduan narasi domino mengalir (75–125 dtk), template 4-ketukan, *North Star Goal*, saringan `/antislop-copywriting` + `humanizer-indonesia` + `N1–N6`, dan penempatan kata pemicu `di`.
- `referensi/sinematografi.md`: identitas Blender Diorama, 6 kuadran sudut, 7 gaya gerak kamera, pacing multi-beat, Hero Anchor (`jangkar`), transisi & disiplin `roll` (`K1-K7`), 5 pola shot, resep `rentang`/`whip`/`napas`/`motion_blur`/`jalur`/`dof`/`getar_kamera()`, *Lighting Mood Arc*, 3-Layer Depth, disiplin `HeaderFase` & `callout`, dan checklist Visual Gate.
- `referensi/aset-dan-audio.md`: katalog `assets/3d/*.glb`, helper *acting* `aset/maskot.py`, props lapangan `aset/properti.py`, 7 preset `suasana`, 6 SFX fisika, BGM, dan VO.
- `referensi/thumbnail-3d.md`: standar thumbnail full-bleed gaya 3D Blender cerah (`gaya: 'cerah'` + `panah` + template prompt AI, atau fallback still Blender `"penuh": true`), aturan judul pertanyaan kontras, dan checklist uji 1 detik.
