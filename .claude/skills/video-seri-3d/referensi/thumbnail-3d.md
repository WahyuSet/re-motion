# Panduan Thumbnail Khusus Video Seri 3D (`video-seri-3d`)

Thumbnail seri 3D `@okesini-id` memakai **Gaya 3D Blender Full-Bleed Cerah (`gaya: 'cerah'`)**: visual penuh tepi-ke-tepi bergaya *chunky beveled low-poly* yang menyatu dengan dunia 3D video (bukan kotak cutout di atas layar hitam, dan **bukan** kubus diorama melayang di latar krem ala kompetitor).

---

## 1. Standar Utama: Ilustrasi AI Bergaya 3D Blender Full-Bleed (`thumbnail.latar` + `gaya: 'cerah'`)

Untuk thumbnail diam di feed Shorts, ilustrasi AI bergaya **3D Blender stylized** menghasilkan detail & daya klik jauh lebih tinggi dibanding 1 frame still mentah, sekaligus tetap 100% selaras dengan visual video 3D Blender kita.

### Template Prompt Baku (Tanpa Teks, Tanpa Panah, Tanpa Kubus Melayang)
Generate gambar 9:16 lewat `image-generator` (atau Google Flow `generate-props --utuh`) lalu simpan sebagai **`public/latar/<slug>-thumb.png`** (atau `.jpg`):

```text
Full-bleed 9:16 vertical stylized 3D Blender render (chunky beveled low-poly / Kenney toy-like miniature aesthetic, soft matte-satin materials, bright warm studio sunlight, clean soft ambient occlusion, NO hyper-realistic dirt/grime, NO floating isometric cube or cream museum backdrop).
Top 36% of the frame: completely clean airy bright soft sky-blue to pale white-blue gradient sky with huge empty negative space for a headline (only 1-2 tiny low-poly clouds pushed far to the edges).
Middle-to-bottom 64%: edge-to-edge cross-section / hero cutaway showing [SUBJEK + RAHASIA MEKANISME SECARA KONKRET, contoh: a chunky yellow-and-white pipelaying barge on a turquoise ocean surface lowering a dark-gray steel pipe in a gentle diagonal curve down to a yellow underwater trencher on layered golden-sand, terracotta, and slate-rock seabed].
STRICT NEGATIVE: NO text, NO letters, NO numbers, NO arrows, NO UI, NO watermark, NO floating pedestal cube, NO borders.
```

> **Catatan akurasi prompt:** hindari frasa literal seperti *"S-curve"* yang sering digambar AI terlalu meliuk; tulis *"gentle diagonal curve sloping smoothly downward"* atau deskripsikan bentuk fisiknya secara konkret.

### Cara Pasang di `src/explainer/data/<slug>.ts`
Pasang `gaya: 'cerah'`, `latar`, judul **pertanyaan kontras** (lebih klikabel daripada *"Bikin X dari Nol"*), dan opsional **`panah`** lengkung oranye-merah untuk menunjuk tepat ke titik misterinya:

```ts
thumbnail: {
  baris1: 'Pipa gas di laut,',
  baris2: 'gimana pasangnya?',
  latar: 'latar/pasang-pipa-gas-thumb.png',
  gaya: 'cerah',
  panah: {dariX: 30, dariY: 57, keX: 54, keY: 62},
},
```

- Teks `baris1` (hitam pekat), pill `baris2` (stabilo kuning `#F5C518` berbingkai hitam khas `@okesini-id`), panah lengkung ber-outline putih, dan watermark `@okesini-id` bawah dirender 100% tajam dan bebas typo oleh `ExplainerThumb.tsx`.
- Render thumbnail & paket upload lewat `npm run paket -- <slug>` (`out/explainer/<slug>/thumbnail.jpg` dan `thumbnail-kecil.jpg`).

---

## 2. Alternatif Fallback: Still Render Langsung dari Blender (`"penuh": true`)

Jika sedang tidak memakai AI image generator (atau ingin 100% dari set Blender), tambahkan 1 entri `gambar` di `<slug>.3d.json` dengan `"penuh": true` dan kamera hero 3/4 diagonal:

```json
"gambar": [
  {
    "nama": "bikin-jembatan-thumb",
    "set": "jembatan-nol",
    "kamera": "selat-kabel",
    "isi": {"tahap": "selesai"},
    "penuh": true
  }
]
```

- Saat `npm run 3d:render -- <slug>` dijalankan, engine otomatis merender 1 frame 1080×1920 ke **`public/latar/<nama>.png`**.
- Tetap pasang ke `thumbnail.latar` (kosongkan `thumbnail.src`). Pakai `gaya: 'cerah'` jika langit atasnya terang, atau biarkan default (`'gelap'`) jika latar atasnya gelap/bawah laut pekat.

---

## 3. Checklist Komposisi & Uji 1 Detik (Wajib Cek Mata)

Setelah menghasilkan `out/explainer/<slug>/thumbnail.jpg` & `thumbnail-kecil.jpg`, buka keduanya dan pastikan 6 poin ini lolos:

1. **Ruang Langit Atas Bersih (0%–35% vertikal):** Subjek utama tidak tertabrak `baris1` dan pill kuning `baris2`.
2. **Nyatu Gaya 3D Blender & Bebas Kubus Kompetitor:** Visual bergaya *chunky beveled low-poly* penuh tepi-ke-tepi (`edge-to-edge`), bukan kubus diorama melayang di latar krem dan bukan kotak di atas latar hitam.
3. **Uji 1 Detik Tanpa Teks:** Tutup judulnya — dalam 1 detik penonton langsung menangkap subjek & misteri visualnya.
4. **Rumus Judul Thumbnail (Pilih Sesuai `formatHook`):**
   - **Format `kenapa` / `rahasia` (utama):** `baris1` subjek konkret (`KENAPA BAJA DI TRUK`, `Pipa gas di laut,`), `baris2` pertanyaan pemicu di pill kuning (`DIKIRIM DIGULUNG?`, `gimana pasangnya?`).
   - **Format `pov` / `akibat` (utama):** `baris1` skenario krisis (`POV: KABEL LIFT PUTUS`, `API MINYAK DISIRAM AIR`), `baris2` taruhan/akibat di pill kuning (`LANGSUNG JATUH BEBAS?`, `SATU DAPUR MELEDAK?`).
   - **Format `bikin` / `peringatan` / `hari-ke` (termasuk Pola Hibrida):** buat judul **dinamis mengikuti topik** — pakai pola pertanyaan rasa penasaran (`Kenapa...?`, `Kok bisa...?`, `Gimana...?`) atau fakta kontras bila paling klikabel (bukan dipaksa format *"Bikin X dari Nol"*); jaga `baris1` ≤ 18–24 karakter + `baris2` 2–4 kata kontras/pertanyaan di pill kuning.
5. **Panah Tepat Sasaran (jika dipakai):** Ujung panah menunjuk tepat ke titik misteri/mekanisme utama, tidak menutup wajah maskot atau teks.
6. **Terbaca di `thumbnail-kecil.jpg` (180×320):** Judul dan objek tetap jelas di ukuran kecil seperti di grid channel HP.
