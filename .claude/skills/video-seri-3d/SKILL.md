---
name: video-seri-3d
description: "Skill utama untuk SEMUA permintaan video 3D atau Blender (\"buat video 3D\", \"seri 3D\", \"bikin X dari nol\"). Format 9:16 Short padat 45-58 detik / 8-10 shot (atau panjang 65-110 detik) memakai Blender EEVEE stylized cepat (AgX, AO, 3-point lighting, half-res RT 10 sampel, aset .glb/.blend di assets/3d/) + overlay Remotion Fase 2 (HeaderFase, callout, subtitle active-word, scene.sfx[] fisika, BGM ducking, thumbnail full-bleed 3D). Terpisah total dari skill video-explainer 2D standar."
---

# Video Seri 3D Progresif ("Bikin X dari Nol")

Kerjakan 7 langkah secara berurutan. Jangan pernah merender video penuh sebelum **Visual Gate** (`3d:uji`) lolos pemeriksaan mata.

## Aturan Keras Sinematografi, Narasi & Visual

1. **Jangan sentuh `.claude/skills/video-explainer/`** atau video `@okesini-id` standar. Semua naskah seri wajib memasang `mode: 'seri'` dan `gayaSubtitle: 'aktif'`.
2. **Default Padat 45–58 Detik (8–10 Shot Pendek, 3–4 Putaran):**
   - Utamakan durasi **45–58 detik** (8–10 shot @ 4–6 detik) agar render 3D cepat (~10–15 menit) dan retensi tinggi; naikkan ke 65–110 detik (12–18 shot) hanya jika topik diminta lebih lengkap.
   - Pisahkan tegas scene **Masalah** (`warna: 'merah'`, visual gagal) vs **Analogi Close-Up** (`warna: 'biru'`) vs **Solusi** (`warna: 'biru'`, komponen baru muncul/dipasang) vs **Selesai** (`warna: 'hijau'`).
   - **Anti-Spoiler:** Komponen solusi (menara, tiang pancang, rangka pengaku) **dilarang** sudah tampil atau disebut di narasi sebelum masalahnya selesai diceritakan.
   - **Narasi Wajib Lolos 3 Filter (`referensi/narasi-seri.md`):** gaya lisan santai (`N1–N5`), filter `/antislop-copywriting`, dan filter `humanizer-indonesia` versi lisan (nol kalke, nol nominalisasi berat, variasi pembuka, nol em-dash).
3. **Kamera 3/4 Diagonal sebagai Default (Anti Side-View 2D):**
   - Dilarang menembak seluruh video dari sudut samping lurus (`-Y`) dengan blok abu-abu/tanah kosong menutupi >20% layar bawah.
   - Pakai variasi sudut antar shot: **3/4 perspektif diagonal** (jalan/objek memanjang menembus layar 9:16), **close-up makro** khusus untuk analogi (penggaris, penampang huruf `I`, sambungan siar muai), dan **cutaway bawah tanah/air hanya saat membahas pondasi/lapisan**.
4. **Hybrid Asset & Look-Dev Stylized Wajib:**
   - Pakai `"lookdev": "stylized"` di `katalog.json` (`AgX`, 3-point lighting, Shader AO, air reflektif beriak, jalan bermarka, kabut bukit).
   - Impor objek hero/kendaraan/bangunan/pohon dari `assets/3d/*.glb` atau `.blend` via `impor_glb()`/`impor_blend()`; khusus karakter maskot yang melakukan aksi fisik wajib memakai `impor_maskot()` (mengembalikan rig bersendi) bukan `impor_glb()` kaku; jangan bangun motor/mobil/kapal/rumah dari tumpukan `kotak()` polos.
5. **Aksi Fisik Nyata & Micro-Life:**
   - Saat benda patah, belah benar-benar menjadi 2 segmen (+ cipratan air jika jatuh ke air); kendaraan di jembatan harus melaju, bukan parkir diam.
6. **Audio Fisika & Pacing:**
   - Pasang `scene.sfx[]` (`crack`, `splash`, `wind`, `clank`, `rumble`, `switch`) tepat di kata pemicu aksi 3D, plus `music` BGM upbeat (`musicVolume: 0.14`, auto-ducking aktif otomatis).
7. **Thumbnail Full-Bleed 3D (Anti Kotak Hitam):**
   - Wajib pakai still 3D full-bleed (`"penuh": true` di `gambar` pada `<slug>.3d.json` -> `public/latar/<nama>.png` -> `thumbnail.latar` tanpa `src` kotak), sudut 3/4 hero, ruang langit atas 0%–28% bebas untuk judul (`referensi/thumbnail-3d.md`).
8. **Keselarasan Aktor–Verba & Kejujuran Narasi (Anti Dekorasi Pasif):**
   - Setiap kata kerja aksi fisik di narasi (*mendorong, menarik, menumpuk, menekuk, mengangkat*) **wajib** diperagakan oleh aktornya (`impor_maskot()` + `maskot_dorong`/`maskot_tarik`/`maskot_tunjuk`/`maskot_pegang_benda`, dll.) dengan **arah hadap yang benar dan kontak fisik ke objek**, bukan maskot berdiri diam di pinggir jalan sementara benda bergerak sendiri.
   - **Aturan Kejujuran Narasi:** Jika suatu aksi fisik terlalu rumit dibuat animasi kontaknya di Blender, ubah kalimat narasinya agar jujur menggambarkan apa yang benar-benar tampil di layar.
9. **Anti-Koplanar & Anti-Z-Fighting Geometri 3D:**
   - Dilarang membuat dua mesh (`tebing-tanah` vs `tebing-rumput`, `air-hulu` vs `air-hilir`, `jalan-tepi` vs `jalan-dek`) saling berbagi bidang dinding/datar di koordinat yang sama atau menembus kulit luar lapisan lain.
   - Wajib pakai `blok_tebing()` dari `aset/lookdev.py` untuk daratan/tebing berlapis tanah + rumput, dan beri offset/jarak minimal `0.02` m antar bidang terpisah (terutama material transparan `BLENDED` seperti `bahan_air`).

## Alur Kerja (7 Langkah + 2 Checkpoint Wajib)

1. **Riset, Peta Loop & Narasi (`referensi/narasi-seri.md`):** Catat fakta teknis di `src/explainer/data/<slug>.sumber.md`. Susun pembuka primitif (`Kalau kamu...`) -> Masalah 1 -> transisi ciri khas `Oke, *sini gue jelasin*.` di awal Shot 3 (close-up maskot 3D, tanpa scene `beat` kucing 2D) -> 3–4 putaran inti (*Coba -> Gagal -> Analogi -> Solusi -> Istilah*) -> penutup CTA terbuka (*"Selamat, kamu udah tahu bikin [X]. Besok mau bikin apa?"*), lalu saring dengan `/antislop-copywriting` + `humanizer-indonesia` + `N1–N5`.
2. **Breakdown Shot & Peta Aksi (`referensi/sinematografi.md`):** Tulis `src/explainer/data/<slug>.rencana.md` berisi daftar 8–10 shot (atau 12–18 untuk versi panjang) @ 4–6 detik dan tabel `## Peta Aksi` per klausa (`| Shot | Klausa Narasi | Aktor | Aksi & Kontak Fisik di 3D | Gerak (@gerak) | Kata Pemicu (di) |`). Pastikan tiap analogi punya shot close-up sendiri dan kata pemicu `di` berada di 40% awal kalimat.
3. **Siapkan Aset & Set Blender:** Cek `assets/3d/` (`referensi/aset-dan-audio.md`). Jika butuh set/shot baru, daftarkan di `scripts/blender/katalog.json` dengan `"lookdev": "stylized"` dan `dependensi` lengkap (termasuk `"aset/maskot.py"` bila memakai rig maskot), lalu jalankan `npm run 3d:katalog` (membaca/memperbarui `referensi/katalog.md`).
4. **Tulis Naskah, Rencana 3D & Ekspor Teks VO:** Tulis `src/explainer/data/<slug>.ts` (`mode: 'seri'`, `fase`, `callout`, `sfx[]`, `music`, `thumbnail.latar`) + `<slug>.3d.json` (termasuk 1 entri `gambar` dengan `"penuh": true` untuk thumbnail), daftarkan di `src/explainer/daftar.ts`, lalu jalankan `npm run narasi -- <slug>`.
   - **CHECKPOINT 1 (WAJIB BERHENTI — Sebelum VO & Render 3D):** Tampilkan ringkasan 8–10 shot + isi `narasi/<slug>/naskah-full.txt` + estimasi durasi ke user. **Berhenti dan tunggu** konfirmasi naskah serta file audio VO dari user (rekaman manusia / TTS luar) — jangan langsung generate `edge-tts` atau render 3D sebelum user menyetujui, karena durasi klip 3D dikunci ke `kata.json`.
5. **Sinkronisasi Kata VO:** Setelah file audio masuk (atau user menyetujui prototipe `edge-tts`), jalankan `node scripts/potong-narasi.mjs <slug> "<file-audio>"`.
6. **Visual Gate (Wajib Cek Mata):** Jalankan `npm run cek:3d -- <slug>`, `npm run cek:explainer -- <slug>`, lalu `npm run 3d:uji -- <slug>`. Buka lembar kontak `out/3d/<slug>/scene-NN-uji.jpg` — pastikan komposisi 3/4 mengisi frame, tidak ada objek terpotong tepi layar, tidak ada spoiler solusi, tidak ada kamera menabrak tebing/dinding, serta **lolos uji aktor–verba & kontak fisik** (cek langsung frame PNG di `out/3d/<slug>/scene-NN/` bila detail kontak atau batas tebing kurang terlihat di sel `216px` `frame_step=15`).
   - **CHECKPOINT 2 (Wajib untuk Set/Topik 3D Baru — Sebelum Render Penuh):** Jika memakai set Blender atau aset `.glb` baru, tampilkan hasil Visual Gate (atau 2–3 frame kunci 1080×1920) ke user dulu sebelum memulai render penuh 1080×1920.
7. **Render Final & Cek Thumbnail:** Jalankan `npm run 3d:render -- <slug>`, ulangi `cek:3d` + `cek:explainer` hingga **0 error, 0 peringatan**, lalu render `npx remotion render <Id> out/<slug>.mp4` dan `npx remotion still <Id>Thumb out/<slug>-thumb.png` (buka PNG thumbnail & cek checklist `referensi/thumbnail-3d.md` + ekstrak strip audit visual MP4).

## Aturan Berhenti Darurat

- Error validator atau Blender yang sama gagal **3 kali berturut-turut**: berhenti dan laporkan pesan error beserta bagian JSON/Python terkait.
- Blender gagal jalan atau tidak ditemukan: berhenti dan laporkan.
- Membutuhkan aset `.glb`/`.blend` rumit yang belum ada di `assets/3d/`: berhenti dan tanyakan apakah pakai starter prosedural atau impor file dari user.

## Referensi

- `referensi/narasi-seri.md`: panduan narasi seri 3D padat (45–58 dtk), saringan `/antislop-copywriting` + `humanizer-indonesia` (register lisan) + `N1–N5`, dan penempatan kata pemicu `di`.
- `referensi/sinematografi.md`: resep kamera 3/4, close-up analogi, cutaway, dan checklist Visual Gate.
- `referensi/aset-dan-audio.md`: katalog `assets/3d/*.glb`, cara swap aset Kenney/Quaternius/`.blend`, 6 SFX fisika, BGM, dan VO.
- `referensi/thumbnail-3d.md`: standar thumbnail full-bleed 3D (`"penuh": true` -> `thumbnail.latar`), aturan judul, dan checklist uji 1 detik.
