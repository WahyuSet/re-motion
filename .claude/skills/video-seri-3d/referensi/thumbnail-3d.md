# Panduan Thumbnail Khusus Video Seri 3D (`video-seri-3d`)

Thumbnail untuk video 3D berbeda dengan video cutout 2D biasa: karena seluruh dunia dibangun di Blender, **jangan** menempelkan potongan adegan persegi di atas latar hitam polos. Pakai **Mode Full-Bleed 3D (`"penuh": true`)** sebagai standar utama.

---

## 1. Standar Utama: Thumbnail Full-Bleed 3D (`thumbnail.latar`)

Gunakan 1 still render 1080×1920 penuh dengan langit, lingkungan, air reflektif, dan pencahayaan `lookdev: "stylized"` (`AgX` + 3-point lighting), lalu timpa judul besar `baris1` + stabilo kuning `baris2` dari `ExplainerThumb.tsx`.

### Cara Pasang di `<slug>.3d.json`
Tambahkan entri di array `gambar` dengan `"penuh": true` dan pilih **kamera hero 3/4 diagonal** (bukan kamera `prop`):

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

- Saat `npm run 3d:render -- <slug>` dijalankan, engine otomatis merender 1 frame penuh (`transparan: false`, lingkungan aktif, tanpa crop) ke **`public/latar/<nama>.png`**.
- Kamu juga boleh menambah `"suasana": "malam"` atau `"sore"` jika ingin kontras dramatis.

### Cara Pasang di `src/explainer/data/<slug>.ts`
Pasang ke `thumbnail.latar` dan **kosongkan `thumbnail.src`** (supaya tidak ada kotak tempelan menumpuk di tengah):

```ts
thumbnail: {
  baris1: 'BIKIN JEMBATAN',
  baris2: 'DARI NOL!',
  latar: 'latar/bikin-jembatan-thumb.png',
},
```

Lalu render thumbnail dengan:
```bash
npx remotion still <CompositionId>Thumb out/<slug>-thumb.png
```

---

## 2. Kapan Memakai Mode Cutout Transparan (`"penuh"` tidak diisi)?

Pakai mode transparan (`public/props/<nama>.png` -> `thumbnail.src`) **hanya** jika objek 3D benar-benar berdiri tunggal tanpa tanah/air luas (misalnya 1 unit jendela, 1 mesin, atau 1 model diorama yang terpotong rapi). Jika kamera `prop` tetap memperlihatkan bidang tanah/air sampai pinggir layar, hasilnya akan menjadi kotak persegi panjang di atas latar hitam — **dilarang**, ganti ke `"penuh": true`.

---

## 3. Checklist Komposisi & Uji 1 Detik (Wajib Cek Mata)

Setelah merender `out/<slug>-thumb.png`, buka gambarnya dan pastikan semua 5 poin lolos:

1. **Ruang Langit Atas Aman (0%–28% vertikal):** Subjek 3D utama (menara jembatan, atap stadion, puncak gedung) **tidak tertabrak** oleh `baris1` dan kotak kuning `baris2`. Puncak subjek idealnya mulai di 30%–35% dari atas.
2. **Sudut 3/4 Diagonal & Skala Nyata:** Tampilkan wujud puncak/hasil akhir yang paling megah (atau momen kegagalan paling dramatis) dari sudut 3/4 dengan pembanding skala nyata (mobil, kapal, maskot, rumah).
3. **Uji 1 Detik Tanpa Teks:** Tutup judulnya — dalam 1 detik penonton langsung tahu ini video tentang objek apa (jembatan, stadion, rel kereta, bendungan).
4. **Judul Singkat & Kontras:**
   - `baris1`: ≤ 18 karakter (subjek inti, mis. `BIKIN JEMBATAN`, `BIKIN STADION`, `RAHASIA JEMBATAN`).
   - `baris2`: 2–4 kata pemantik penasaran di stabilo kuning (mis. `DARI NOL!`, `KOK BISA KUAT?`, `ANTI AMBLES?`).
5. **Bebas Area Hitam Kosong:** Seluruh bidang 1080×1920 terisi visual 3D penuh dari tepi ke tepi (`edge-to-edge`), tanpa bingkai kotak di tengah layar gelap.
