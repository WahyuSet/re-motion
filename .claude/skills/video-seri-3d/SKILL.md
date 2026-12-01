---
name: video-seri-3d
description: "Skill utama untuk SEMUA permintaan video 3D atau Blender (\"buat video 3D\", \"seri 3D\", \"bikin X dari nol\"). Format 9:16 Short padat 45-58 detik / 8-10 shot (atau panjang 65-110 detik) memakai Blender EEVEE stylized cepat (AgX, shader AO 4 sampel, 3-point lighting, 8 sampel TAA, half-res RT selektif, shadow 0.5x, sesi batch Blender, aset .glb/.blend di assets/3d/) + overlay Remotion Fase 2 (HeaderFase, callout, subtitle active-word, scene.sfx[] fisika, BGM ducking, thumbnail full-bleed 3D). Terpisah total dari skill video-explainer 2D standar."
---

# Video Seri 3D Progresif ("Bikin X dari Nol")

Kerjakan 6 langkah secara berurutan. Jangan pernah menulis kode set Blender sebelum **CHECKPOINT 1** disetujui, dan jangan pernah merender video penuh sebelum **Visual Gate** (`3d:uji`) + **CHECKPOINT 2** lolos pemeriksaan mata.

## Aturan Keras Sinematografi, Narasi & Visual

1. **Jangan sentuh `.claude/skills/video-explainer/`** atau video `@okesini-id` standar. Semua naskah seri wajib memasang `mode: 'seri'` dan `gayaSubtitle: 'aktif'`.
2. **Default Padat 45–58 Detik (8–10 Shot Pendek, 3–4 Putaran):**
   - Utamakan durasi **45–58 detik** (8–10 shot @ 4–6 detik) agar render 3D cepat (~5–8 menit) dan retensi tinggi; naikkan ke 65–110 detik (12–18 shot) hanya jika topik diminta lebih lengkap.
   - Pisahkan tegas scene **Masalah** (`warna: 'merah'`, visual gagal) vs **Analogi Close-Up** (`warna: 'biru'`) vs **Solusi** (`warna: 'biru'`, komponen baru muncul/dipasang) vs **Selesai** (`warna: 'hijau'`).
   - **Anti-Spoiler:** Komponen solusi (menara, tiang pancang, rangka pengaku) **dilarang** sudah tampil atau disebut di narasi sebelum masalahnya selesai diceritakan.
   - **Narasi Wajib Lolos 3 Filter (`referensi/narasi-seri.md`):** gaya lisan santai (`N1–N6`), filter `/antislop-copywriting`, dan filter `humanizer-indonesia` versi lisan (nol kalke, nol nominalisasi berat, anti-penghubung formulaik, akurasi fisika & analogi lokal, nol em-dash).
3. **Kamera 3/4 Diagonal sebagai Default (Anti Side-View 2D):**
   - Dilarang menembak seluruh video dari sudut samping lurus (`-Y`) dengan blok abu-abu/tanah kosong menutupi >20% layar bawah.
   - Pakai variasi sudut antar shot: **3/4 perspektif diagonal** (jalan/objek memanjang menembus layar 9:16), **close-up makro** khusus untuk analogi (penggaris, penampang huruf `I`, sambungan siar muai), dan **cutaway bawah tanah/air hanya saat membahas pondasi/lapisan**.
4. **Hybrid Asset & Look-Dev Stylized "Bright Studio" Wajib:**
   - Pakai `"lookdev": "stylized"` di `katalog.json` (`AgX - Punchy` + `exposure +0.32`, 3-point lighting cerah, Shader AO `0.22` 4 sampel, 8 sampel TAA / bisa diubah lewat env `SAMPLES_3D`, half-res RT selektif untuk air reflektif beriak, jalan bermarka, kabut bukit). Interior cutaway wajib memakai dinding warna terang bersih (`#EAEFF5` / krem) agar objek dan maskot langsung menonjol.
   - Impor objek hero/kendaraan/bangunan/pohon dari `assets/3d/*.glb` atau `.blend` via `impor_glb()`/`impor_blend()`; khusus karakter maskot yang melakukan aksi fisik wajib memakai `impor_maskot()` (mengembalikan rig bersendi) bukan `impor_glb()` kaku; jangan bangun motor/mobil/kapal/rumah dari tumpukan `kotak()` polos.
5. **Aksi Fisik Nyata & Micro-Life:**
   - Saat benda patah, belah benar-benar menjadi 2 segmen (+ cipratan air jika jatuh ke air); kendaraan di jembatan harus melaju, bukan parkir diam.
6. **Audio Fisika & Pacing:**
   - Pasang `scene.sfx[]` (`crack`, `splash`, `wind`, `clank`, `rumble`, `switch`) tepat di kata pemicu aksi 3D, plus `music` BGM upbeat (`musicVolume: 0.14`, auto-ducking aktif otomatis).
7. **Thumbnail Full-Bleed Gaya 3D Blender Cerah (`gaya: 'cerah'`):**
   - Utamakan ilustrasi AI 9:16 bergaya **3D Blender stylized full-bleed** (langit biru cerah di 36% atas, tanpa teks/panah/kubus melayang -> simpan ke `public/latar/<slug>-thumb.png`), lalu pasang `thumbnail: {baris1, baris2, latar, gaya: 'cerah', panah}` di `<slug>.ts` (fallback: still Blender `"penuh": true` di `<slug>.3d.json`). Lihat template prompt & checklist di `referensi/thumbnail-3d.md`.
8. **Keselarasan Aktor–Verba & Kejujuran Narasi (Anti Dekorasi Pasif):**
   - Setiap kata kerja aksi fisik di narasi (*mendorong, menarik, menumpuk, menekuk, mengangkat*) **wajib** diperagakan oleh aktornya (`impor_maskot()` + `maskot_dorong`/`maskot_tarik`/`maskot_tunjuk`/`maskot_pegang_benda`, dll.) dengan **arah hadap yang benar dan kontak fisik ke objek**, bukan maskot berdiri diam di pinggir jalan sementara benda bergerak sendiri.
   - **Aturan Kejujuran Narasi:** Jika suatu aksi fisik terlalu rumit dibuat animasi kontaknya di Blender, ubah kalimat narasinya agar jujur menggambarkan apa yang benar-benar tampil di layar.
9. **Anti-Koplanar & Anti-Z-Fighting Geometri 3D:**
   - Dilarang membuat dua mesh (`tebing-tanah` vs `tebing-rumput`, `air-hulu` vs `air-hilir`, `jalan-tepi` vs `jalan-dek`) saling berbagi bidang dinding/datar di koordinat yang sama atau menembus kulit luar lapisan lain.
   - Wajib pakai `blok_tebing()` dari `aset/lookdev.py` untuk daratan/tebing berlapis tanah + rumput, dan beri offset/jarak minimal `0.02` m antar bidang terpisah (terutama material transparan `BLENDED` seperti `bahan_air`).

## Alur Kerja (6 Langkah + 2 Checkpoint Wajib)

1. **Riset, Narasi, Peta Aksi & Draf Naskah (Sebelum Coding Blender):**
   - Catat fakta teknis di `src/explainer/data/<slug>.sumber.md`.
   - Susun narasi (`referensi/narasi-seri.md`): tulis dulu sebagai **1 cerita utuh yang mengalir** (mainkan ritme panjang-pendek, sambungan sebab-akibat, dan bumbu *slapstick* ringan di adegan Masalah), baru pecah ke 8–10 shot: hook *open loop* -> Masalah 1 -> transisi `Oke, *sini gue jelasin*.` di awal Shot 3 (close-up maskot 3D / analogi lokal pertama, tanpa scene `beat` kucing 2D) -> 3–4 putaran inti (*Coba -> Gagal -> Analogi -> Solusi -> Istilah*) -> **Real-World Payoff** (*"Makanya..."* yang menyambungkan ke fakta/pengalaman nyata, jangan memaksa *"sampai malam"*) + CTA terbuka (*"Selamat, sekarang kamu paham cara kerja [X]. Besok mau bikin apa?"* atau *"Selamat, [X] versimu udah jalan. Besok mau bikin apa lagi?"*), lalu saring dengan `/antislop-copywriting` + `humanizer-indonesia` + `N1–N6`.
   - Tulis `src/explainer/data/<slug>.rencana.md` berisi daftar 8–10 shot (atau 12–18 untuk versi panjang) @ 4–6 detik dan tabel `## Peta Aksi` per klausa (`| Shot | Klausa Narasi | Aktor | Aksi & Kontak Fisik di 3D | Gerak (@gerak) | Kata Pemicu (di) |`). Pastikan tiap analogi punya shot close-up sendiri dan kata pemicu `di` berada di 40% awal kalimat.
   - Tulis `src/explainer/data/<slug>.ts` (`mode: 'seri'`, `gayaSubtitle: 'aktif'`, `youtube: {judul, deskripsi, tags}`, `fase`, `callout`, `sfx[]`, `music`, `latarVideo: 'klip/<slug>/scene-NN.mp4'`, `thumbnail.latar: 'latar/<slug>-thumb.png'`), daftarkan di `src/explainer/daftar.ts`, lalu jalankan `npm run narasi -- <slug>` dan `npm run cek:explainer -- <slug> --pra-render` hingga 0 error (hanya peringatan `kata.json` belum ada yang wajar sebelum VO masuk). Standar `youtube`:
     - `judul`: ≤ 100 huruf, memancing penasaran konkret.
     - `deskripsi`: **2–4 paragraf teknis ringkas** yang melengkapi detail mekanisme & variasi dunia nyata (untuk meredam komentar *nitpicking* teknis dan memperkuat SEO) + 1 kalimat *disclaimer* (*"Urutan masalah di video disusun bertahap untuk menjelaskan fungsi tiap bagian."*) + CTA komentar (*"Besok mau kita bahas cara kerja apa lagi? Tulis di komentar!"*).
     - `tags`: 6–10 kata kunci relevan (3 tag pertama otomatis menjadi hashtag di `youtube.txt`).
   - **CHECKPOINT 1 (WAJIB BERHENTI — Sebelum VO & Sebelum Coding Set Blender):** Tampilkan ringkasan 8–10 shot + `Peta Aksi` + isi `narasi/<slug>/naskah-full.txt` + estimasi durasi ke user. **Berhenti dan tunggu** konfirmasi naskah serta file audio VO dari user (rekaman manusia / TTS luar) — jangan langsung generate `edge-tts`, menulis set Python Blender, atau merender 3D sebelum user menyetujui.
2. **Sinkronisasi Kata VO (`kata.json` Wajib Ada):**
   - Setelah file audio masuk (atau user menyetujui prototipe `edge-tts`), jalankan `node scripts/potong-narasi.mjs <slug> "<file-audio>"`.
   - Wajib pastikan metode `whisper` berhasil dan `public/audio/<slug>/kata.json` terbentuk (metode fallback `jeda` menghapus `kata.json` sehingga tidak cukup untuk `cek:3d`).
3. **Siapkan Aset, Set Blender & Rencana `<slug>.3d.json`:**
   - Cek `assets/3d/` (`referensi/aset-dan-audio.md`) dan `referensi/katalog.md`. Jika butuh set/shot baru, buat file Python di `scripts/blender/set/`, daftarkan di `scripts/blender/katalog.json` dengan `"lookdev": "stylized"` dan `dependensi` lengkap (termasuk `"aset/maskot.py"` bila memakai rig maskot), lalu jalankan `npm run 3d:katalog`.
   - Tulis `src/explainer/data/<slug>.3d.json` (seluruh klip; tambahkan 1 entri `gambar` dengan `"penuh": true` hanya jika memakai fallback still Blender untuk thumbnail — jika memakai thumbnail AI gaya 3D Blender di `public/latar/<slug>-thumb.png`, `gambar` boleh kosong), lalu jalankan `npm run cek:3d -- <slug>` hingga **0 error, 0 peringatan**.
4. **Visual Gate Klip + Thumbnail (Wajib Cek Mata):**
   - Jalankan `npm run 3d:uji -- <slug>` (berjalan dalam 1 sesi batch Blender cepat untuk semua klip + pratinjau thumbnail).
   - Buka semua lembar kontak `out/3d/<slug>/scene-NN-uji.jpg` **dan** pratinjau thumbnail `out/3d/<slug>/<nama>-uji.png` — pastikan komposisi 3/4 mengisi frame, tidak ada objek terpotong tepi layar, tidak ada spoiler solusi, tidak ada kamera menabrak tebing/dinding, ruang langit atas thumbnail 0%–28% bebas judul, serta **lolos uji aktor–verba & kontak fisik** (inspeksi langsung PNG di `out/3d/<slug>/scene-NN/` bila detail kontak atau batas tebing kurang terlihat di sel `216px` `frame_step=15`).
   - **CHECKPOINT 2 (Wajib untuk Set/Topik 3D Baru — Sebelum Render Penuh):** Tampilkan hasil Visual Gate (`scene-NN-uji.jpg` + `<nama>-uji.png`) ke user dulu sebelum memulai render penuh 1080×1920.
5. **Render 3D Penuh & Kunci Validasi Final:**
   - Jalankan `npm run 3d:render -- <slug>` (1 sesi batch Blender + encode H.264 paralel).
   - Ulangi validasi penuh tanpa flag pra-render: `npm run cek:3d -- <slug>` dan `npm run cek:explainer -- <slug>` hingga keduanya **0 error, 0 peringatan**.
6. **Render Remotion Final, Paket YouTube & Audit Visual:**
   - Render video final & bangun paket upload YouTube: `node scripts/render.mjs <slug> --final` dan `npm run paket -- <slug>`. Semua hasil tersimpan di `out/explainer/<slug>/`: `<slug>.mp4`, `youtube.txt` (`=== JUDUL ===`, `=== DESKRIPSI ===`, `=== TAGS ===`, hashtag & kredit musik otomatis), `subtitle.id.srt`, `thumbnail.jpg`, dan `thumbnail-kecil.jpg`.
   - Buka `out/explainer/<slug>/thumbnail.jpg` & `thumbnail-kecil.jpg` (cek checklist `referensi/thumbnail-3d.md`), lalu jalankan `npm run cek-frame -- <slug>` dan periksa `out/cek/<slug>-lembar.jpg` untuk memastikan overlay `HeaderFase`, `callout`, dan subtitle sinkron bersih di atas klip 3D.

## Aturan Berhenti Darurat

- Error validator atau Blender yang sama gagal **3 kali berturut-turut**: berhenti dan laporkan pesan error beserta bagian JSON/Python terkait.
- Blender gagal jalan atau tidak ditemukan: berhenti dan laporkan.
- `faster-whisper` tidak tersedia sehingga `kata.json` tidak terbentuk saat Langkah 2: berhenti dan laporkan ke user.
- Membutuhkan aset `.glb`/`.blend` rumit yang belum ada di `assets/3d/`: berhenti dan tanyakan apakah pakai starter prosedural atau impor file dari user.

## Referensi

- `referensi/narasi-seri.md`: panduan narasi seri 3D padat (45–58 dtk), saringan `/antislop-copywriting` + `humanizer-indonesia` (register lisan) + `N1–N6`, dan penempatan kata pemicu `di`.
- `referensi/sinematografi.md`: resep kamera 3/4, contoh peta 9 shot default & 16 shot panjang, close-up analogi, cutaway, dan checklist Visual Gate.
- `referensi/aset-dan-audio.md`: katalog `assets/3d/*.glb`, cara swap aset Kenney/Quaternius/`.blend`, 6 SFX fisika, BGM, dan VO.
- `referensi/thumbnail-3d.md`: standar thumbnail full-bleed gaya 3D Blender cerah (`gaya: 'cerah'` + `panah` + template prompt AI, atau fallback still Blender `"penuh": true`), aturan judul pertanyaan kontras, dan checklist uji 1 detik.
