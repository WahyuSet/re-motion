# Narasi Seri 3D Mengalir — Formula Domino (`video-seri-3d`)

Narasi seri 3D ditulis seperti mengajak teman merakit sesuatu dari nol dalam **1 tarikan cerita utuh** (**sudut pandang "kamu" aktif sebagai perakit**), memakai rantai sebab-akibat domino tanpa jargon fisika sebelum istilah, lalu disaring dengan **aturan lisan `N1–N6` (mode seri) + `/antislop-copywriting` + `humanizer-indonesia` (register santai)**.

---

## 1. Standar Durasi & Pacing (Default: Short Padat Mengalir 55–75 Detik)

Validator `DURASI_SERI` mengizinkan **`45–85 detik`** dengan ekor transisi rapat (`EKOR_SERI = 2` frame) agar suara mengalir satu napas antar shot dan durasi tidak membengkak mendekati 2 menit.

| Mode | Durasi Total | Jumlah Putaran Domino | Estimasi Shot | Total Kata |
|---|---|---|---|---|
| **Short Padat Mengalir (Default)** | **55–75 detik** | **4 putaran domino inti** | **9–12 shot** (nyaman 4–7 dtk/shot; babak > 8,5 dtk pakai multi-beat `jalur` >= 3 titik dalam 1 scene) | **±135–185 kata** |
| **Super Padat (`< 1 Menit`, Opsional)** | 45–58 detik | 3–4 putaran berantai | 8–10 shot (4–6 dtk/shot) | ±110–140 kata |

> **Transisi & Pacing Babak:** jangan memecah 1 gagasan singkat menjadi terlalu banyak klip 3 detik yang memperlambat render. Untuk babak solusi 9–12 detik, cukup **1 scene** dengan **multi-beat `jalur`** di Blender (atau pecah 2 scene berurutan dengan `fase` identik & hard cut `'none'` bila berganti panggung atau sudut cutaway internal). Pasang `transition: 'whip'` atau `'zoom'` hanya di **2–4 batas pergantian babak besar** (`!faseSama`), jangan di dalam babak yang sama.

---

## 2. Arsitektur Cerita Film Pendek Edukasi (4 Pilar Wajib)

1. **Hook Langsung Aksi (0–4 detik, maks. 14 kata `H1`):**
   - Pola utama paling mengalir: **`Kalau kamu [versi paling primitif 6–8 kata], kamu udah punya [X].`**
   - Contoh: *"Kalau kamu taruh dua batang bambu di atas parit, kamu udah punya jembatan."* / *"Kalau kamu gali lorong nembus bukit kecil, kamu udah punya terowongan."*
   - Hindari pembuka retoris berlapis (*"Bayangin... beres, kan? Sayangnya, enggak."*).
2. **Benang Merah Motivasi (*North Star Goal* + *Callback*):**
   - Bila topiknya punya tujuan praktis yang bisa tumbuh skalanya (mis. *bikin listrik sendiri* di bendungan, *bikin kereta lewat di bawah kota* di terowongan), tanam tujuan kecilnya di 10 detik pertama lalu *callback* di tengah dan finale (*"biar listriknya makin banyak..."*, *"kincirmu masih yang kecil..."*).
3. **Rantai *Causal Domino* (Anti "Daftar Fakta Terpisah"):**
   - Sebelum menulis naskah, uji setiap transisi putaran: **apakah Masalah `N+1` lahir langsung dari efek samping Solusi `N` atau eskalasi skala?**
   - *Contoh domino kuat:* TBM maju → *tabung bajanya ikut maju, belakangnya kosong & ambrol* → pasang cincin beton → *cincin lebih kecil dari lubang galian, gedung di atas retak* → suntik semen (`grouting`) → *sambungan beton masih rembes, terowongan kebanjiran* → pasang karet (`gasket`).
   - *Contoh lemah (hindari):* Atap melengkung → *(putus)* ganti topik ke TBM → *(putus)* ganti topik ke kipas jet.
4. **1 *Mid-Video Wow Fact* + *Real-World Payoff* Wajib:**
   - **Di pertengahan video (detik 20–45):** sisipkan 1 fakta/angka tak terduga (*"nunggu dinginnya bisa sampai seratus dua puluh lima tahun"*, *"dicangkul sampai tua gak kelar"*) atau *Chekhov's Gun* (komponen awal dipakai lagi di babak akhir) sebagai lonjakan retensi.
   - **Di penutup sebelum CTA:** wajib tutup dengan **momen "oh pantesan!" dunia nyata** (`Makanya kalau kamu naik MRT, dinding terowongannya bergaris-garis...` / `Ini namanya jembatan kabel kayak Suramadu.`), baru masuk penutup jujur: **`Selamat, kamu udah bikin [X]. Besok mau bikin apa lagi?`**
   - *(Opsional)* Catchphrase `Oke, sini gue jelasin.` bersifat **opsional** — default-nya tidak perlu diselipkan di Shot 3 agar tidak memotong rantai domino awal.

---

## 3. Template 4-Ketukan Per Putaran Domino

| Ketukan | Peran | Gaya Bahasa & Jatah Kata | Contoh |
|---|---|---|---|
| **1. Masalah + Stakes** | Kegagalan fisik + **akibat konkret ke permukaan / manusia** | 1–3 kalimat pendek (**3–9 kata/kalimat**). Boleh diawali `Tapi...` | *"Tapi dasar sungainya lumpur. Pilarnya ambles sebelah. Jalannya ikut patah."* |
| **2. Solusi POV `"Kamu"`** | Aksi kamu merakit solusi + cara kerja fisiknya **langsung pada objek utama** (tanpa analogi, tanpa jargon) | 1–2 kalimat pendek (**6–12 kata**), aktif pakai `"kamu"`. Boleh diawali `Jadi, kamu...` | *"Jadi di bawah pilar kamu tancapkan tiang panjang sampai tanah keras."* |
| **3. Hadiah Istilah** | Menamai benda/prinsip **setelah** penonton paham kerjanya | 3–5 kata super bersih | *"Ini namanya tiang pancang."* |
| **4. Pemecah Pola** | Mencegah ritme `Tapi/Jadi` terasa monoton di titik balik | Pakai di babak tengah & pamungkas | Tengah: *"Terus gimana kalau..."* / *"Biar makin..."*<br>Pamungkas: *"Terakhir,..."* |

### Aturan Ritme Lisan ("Langsung Klik" untuk Orang Awam)
- **Disiplin 4 putaran inti (~14–20 kata/shot):** pilih 4 rantai masalah-solusi paling berdampak agar tiap ~5–7 detik selalu ada eskalasi visual baru. Simpan mekanisme sekunder (putaran ke-5+) ke deskripsi YouTube atau *pinned comment*, jangan dipaksa masuk narasi Short.
- **Tanpa analogi (narasi & visual tetap urut):** dilarang menyelipkan analogi atau shot eksperimen benda lain (mis. *hand sanitizer*, *mangkuk baja*, *sedotan*, *"sama kayak..."*, *"ingat rasa..."*). Terangkan sebab-akibat fisiknya langsung pada objek utama yang sedang dibangun agar cerita mengalir dan evolusi visualnya tetap berurutan.
- **Kalimat pendek beruntun (3–10 kata):** pecah mekanisme ganda jadi dua kalimat pendek. Jangan jejalkan 2 aksi besar ke dalam 1 kalimat 16 kata.
- **Nol jargon fisika sebelum `"Ini namanya X."`:** ganti istilah buku teks dengan kerja fisik konkret langsung pada objeknya:
  - *distribusi gaya tekan* → *"gak numpuk di tengah, tapi dialirin ke pinggir"*
  - *tekanan hidrostatis* → *"makin dalam, air mendorong dindingnya makin kuat"*
  - *torsi angin* → *"goyang-goyang dan terpuntir sampai orang di atasnya oleng"*
- **Frasa ritmis pengunci:** gunakan kalimat super pendek 2–5 kata untuk menancapkan memori (*"Rakit lagi, dorong lagi."*, *"Terowonganmu kebanjiran."*, *"Gedung di atasnya retak."*).
- **Wajib tulis 1 cerita utuh dulu, baru pecah ke shot:** baca keras-keras tanpa visual; bila terasa ada jeda canggung atau seperti pindah slide PowerPoint, perbaiki sambungan sebab-akibatnya sebelum dipecah ke scene.

---

## 4. Sinkronisasi 3D, POV `"Kamu"` & Anti-Spoiler

1. **Posisi kata pemicu (`di`) di 40% awal kalimat:**
   - Animasi 3D butuh `1,0–1,6 detik` untuk selesai sebelum shot berganti (dicek validator `W4`). Taruh kata pemicu `gerak[].di` dan `scene.sfx[].di` di awal/tengah kalimat, jangan di 2 kata terakhir.
2. **Anti-Spoiler:**
   - Scene **Masalah** dilarang menyebut atau menampilkan komponen solusi sebelum shot Solusi dimulai.
3. **POV `"Kamu"` Perakit vs Kontak Fisik Tubuh (`cek:3d` `A1–A4`):**
   - **POV `"kamu"` perakit diorama sah penuh** untuk aksi konstruksi (*"kamu pasang cincin beton"*, *"kamu tutup depan mesin"*, *"kamu tancapkan tiang"*, *"kamu suntik semen"*) asalkan gerak di `katalog.json` benar-benar menampilkan komponen tersebut dipasang/bekerja (`A3`).
   - **Khusus verba kontak fisik tubuh langsung** (*mendorong, menarik, mengangkat, menekuk, menumpuk, memegang*), aktor `maskot` di Blender wajib memperagakannya via `impor_maskot()` + helper sendi (`maskot_dorong`, `maskot_tarik`, `maskot_pegang_benda`, dll., lolos `A4`).
   - Setiap scene `stage` mode `seri` wajib punya minimal 1 `gerak` aktif di `<slug>.3d.json` dan dipetakan di `<slug>.rencana.md` bagian `## Peta Aksi`.

---

## 5. Filter Wajib: `/antislop-copywriting` + `humanizer-indonesia` + `N1–N6`

### A. Saringan `/antislop-copywriting`
- **Nol kosakata AI hampa:** buang *revolusioner, mutakhir, game-changer, seamless, menakjubkan, luar biasa, era baru, solusi tepat guna*.
- **Nol signposting & pembuka basi:** buang *"Mari kita bedah..."*, *"Yuk kita cari tahu..."*, *"Pernah gak sih kamu..."*, *"Tahukah kamu..."*, *"Di era modern ini..."*.
- **Nol paralelisme negatif & dramatisasi paksa:** buang *"Ini bukan sekadar X, tapi Y"*, *"Bukan cuma kuat, tapi juga..."*.
- **Nol penutup chatbot:** buang *"Semoga bermanfaat"*, *"Jangan lupa like dan komen"*.

### B. Saringan `humanizer-indonesia` & `N6` Mode Seri
- **Buang kalke & nominalisasi berat:** *membuat keputusan* → *memutuskan*; *bermain peran penting* → *penting/menahan*; *penggunaan/pemasangan/penerapan* → *pakai/pasang/tancapkan*.
- **Aturan `N6` Khusus Mode Seri:**
  - **Dilarang keras** membuka scene dengan kata presentasi kaku: **`Solusinya,`**, **`Masalahnya,`**, **`Caranya,`** (langsung diperingatkan validator `N6`).
  - **Diizinkan** memakai rantai lisan ritmis **`Tapi...`** dan **`Jadi, kamu...`** antar putaran domino, asalkan divariasikan dengan pemecah pola (*"Terus gimana kalau..."*, *"Biar makin..."*, *"Terakhir,..."*) dan kalimat langsung ke kejadian.
  - Penghubung lain (`makanya`, `padahal`, `apalagi`, `nah`) tetap dibatasi agar tidak beruntun/diulang berlebihan.
- **Nol em dash (`—`) dan en dash (`–`):** gunakan titik atau koma agar jeda VO & TTS bersih.

### C. Saringan Lisan `N1–N5` & Teknis TTS
- **Batas `N1`:** maksimal 18 kata per kalimat (target ideal seri: **3–10 kata/kalimat**).
- **Kamus buku pelajaran → lisan (`N2`):** `sehingga` → `jadi` | `maka` → `jadi` | `namun` → `tapi` | `apabila` → `kalau` | `dapat` → `bisa` | `memiliki` → `punya` | `sangat` → `banget` | `akan` → `bakal` | `mengubah` → `bikin` | `merupakan / yaitu` → hapus.
- **Subjek & objek jelas (`N4`):** hindari rujukan kabur (*di situ, tadi, hal ini, tersebut*).
- **Hindari klaim mutlak tanpa bukti (`N5`):** cek ulang *semua, selalu, pasti, gak pernah*.
- **Teknis TTS/Whisper:** semua angka ditulis dengan huruf (*seratus dua puluh lima*, bukan `125`), nol singkatan (*dll., yg, dsb.*), tanda `*bintang*` selalu berpasangan.
