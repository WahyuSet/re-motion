# Narasi Seri 3D Mengalir — Hook Dinamis, 5-Beat Simulasi & Formula Domino (`video-seri-3d`)

Narasi seri 3D ditulis dalam **1 tarikan cerita lisan yang padat dan mengalir**, bebas jargon fisika sebelum istilah, lalu disaring dengan **aturan lisan `N1–N6` (mode seri) + `/antislop-copywriting` + `humanizer-indonesia` (register santai)**.

> **Prioritas saat bentrok:** `1. Topik & format eksplisit user` > `2. Alur lisan & urutan sebab-akibat fisik` > `3. Akurasi (nol angka karangan)` > `4. Optimasi hook / callout / angka wow` (tetap wajib lolos `cek:explainer` & `cek:3d`).

---

## 1. Standar Durasi & Pacing (Default: Short Padat Mengalir 55–75 Detik)

Validator `DURASI_SERI` mengizinkan **`45–85 detik`** dengan ekor transisi rapat (`EKOR_SERI = 2` frame) agar suara mengalir satu napas antar shot dan durasi tidak membengkak mendekati 2 menit.

| Mode | Durasi Total | Struktur Inti | Estimasi Shot | Total Kata |
|---|---|---|---|---|
| **Short Padat Mengalir (Default)** | **55–75 detik** | **4 putaran domino inti** (`bangun`) atau **4–5 beat simulasi/rahasia** (`bahaya`/`rahasia`/`eksperimen`) | **9–12 shot** (nyaman 4–7 dtk/shot; babak > 8,5 dtk pakai multi-beat `jalur` >= 3 titik dalam 1 scene) | **±135–185 kata** |
| **Super Padat (`< 1 Menit`, Opsional)** | 45–58 detik | 3–4 putaran/beat paling nendang | 8–10 shot (4–6 dtk/shot) | ±110–140 kata |

> **Transisi & Pacing Babak:** jangan memecah 1 gagasan singkat menjadi terlalu banyak klip 3 detik yang memperlambat render. Untuk babak penjelasan 9–12 detik, cukup **1 scene** dengan **multi-beat `jalur`** di Blender (atau pecah 2 scene berurutan dengan `fase` identik & hard cut `'none'` bila berganti panggung atau sudut cutaway internal). Pasang `transition: 'fade'`, `'whip'`, atau `'zoom'` hanya di **2–4 batas pergantian babak besar** (`!faseSama`), jangan di dalam babak yang sama.

---

## 2. Routing Jenis Topik User & Katalog Hook Dinamis (3 Format Utama + 2 Tambahan)

**User Intent Menang Mutlak:** ketiga rumpun utama (`bangun`, `rahasia`, `bahaya`/`eksperimen`) **setara**. Tentukan `niche` dan `formatHook` dari **jenis topik yang diminta user**, bukan dari strategi jadwal upload dan bukan dari kata perintah produksi (*"buat video 3D tentang..."* ≠ `bangun`).

| Jenis Topik User | Kunci `niche` | Kunci `formatHook` | Aturan Tegas |
|---|---|---|---|
| **Merakit / bikin [benda] dari nol** *(mis. "bikin AC", "rakit jembatan")* | `bangun` | `bikin` | Otomatis kunci ke `bangun` + `bikin`. **Dilarang menawarkan atau membelokkan ke `rahasia`/`akibat`.** |
| **Kenapa / rahasia / cara kerja [benda]** *(mis. "buat video 3D kenapa baja digulung")* | `rahasia` | `kenapa` / `rahasia` | Fokus fenomena & mekanisme nyata di balik keanehan/fakta. |
| **POV / bahaya / gimana kalau [kejadian]** *(mis. "bikin simulasi kabel lift putus")* | `bahaya` / `eksperimen` | `pov` / `akibat` | Fokus simulasi krisis, eksperimen, atau konsekuensi instan. |

### A. 3 Format Hook Utama

| Pasangan Hook (`formatHook`) | Cocok untuk `niche` | Panjang `H1` | Pola Pembuka & Contoh |
|---|---|---|---|
| **1. `kenapa` / `rahasia`** *(fenomena & mekanisme nyata)* | `rahasia`, `bahaya` | **5–14 kata** | `Kenapa [benda/fenomena akrab] [keanehan konkret]?` atau `[Fakta berlawanan intuisi]. Ini alasan sebenarnya.`<br>Contoh: *"Kenapa lembaran baja di truk dikirim digulung, padahal kelihatan serem banget?"* / *"Adegan lift jatuh bebas di film itu keliru. Ini yang sebenarnya terjadi."* |
| **2. `pov` / `akibat`** *(simulasi krisis & eksperimen)* | `bahaya`, `eksperimen` | **5–14 kata** | `POV: [situasi bahaya/relatable]. [Taruhan langsung]?` atau `Kamu [aksi/eksperimen], tapi/dan [akibat instan].`<br>Contoh: *"POV: kabel lift putus di lantai tiga puluh. Kamu langsung terjun bebas?"* / *"Kamu siram api minyak goreng pakai air, apinya malah meledak ke plafon."* |
| **3. `bikin`** *(bangun / rakit dari nol)* | `bangun` | **5–14 kata** | Pilih 1 dari **3 pola sah** sesuai jenis bendanya:<br>1) **Versi primitif** *(struktur/benda kuno)*: `Kalau kamu [versi primitif], kamu udah punya [X].` *(Contoh: "Kalau kamu taruh dua batang bambu di atas parit, kamu udah punya jembatan.")*<br>2) **Keterbatasan alat awal** *(alat modern/siklus)*: `[Alat/cara awal] cuma [batasnya], belum bisa [fungsi X].` *(Contoh: "Kipas angin cuma muter udara panas, belum bisa bikin kamar dingin.")*<br>3) **Tantangan ekstrem** *(proyek skala besar)*: `Kamu mau bikin [X ekstrem], tapi gimana caranya biar gak [kegagalan utama]?` *(Contoh: "Kamu mau bikin terowongan di bawah laut, tapi gimana biar gak banjir?")* |

### B. 2 Variasi Hook Tambahan (Situasional)

| Hook (`formatHook`) | Cocok untuk `niche` | Panjang `H1` | Pola Pembuka & Contoh |
|---|---|---|---|
| **4. `peringatan`** *(benda/kebiasaan harian)* | `bahaya`, `rahasia` | **5–14 kata** | `Kalau kamu [situasi harian], ini yang bikin kamu selamat / rugi.`<br>Contoh: *"Kalau kamu naik lift tiap hari, benda kecil ini yang nahan biar gak jatuh."* |
| **5. `hari-ke`** *(tantangan serial / returning viewers)* | `eksperimen`, `bangun` | **5–14 kata** | `Hari ke-[N] [tujuan serial konkret]: hari ini kita [tantangan].` *(wajib ada progres nyata antar episode, tetap bisa dipahami penonton baru)*.<br>Contoh: *"Hari ke-1 terdampar di pulau kosong: cara bikin air minum dari air laut."* |

> **Aturan Frame-0 Hook (`H7`, peringatan ringan):** untuk semua `formatHook` selain `'bikin'`, kosongkan `fase` pada Scene 1 agar judul besar 2 baris (`baris1`/`baris2`) langsung tampil di Frame 0 feed Shorts (engine otomatis melakukan fade-out 6 frame tepat sebelum `HeaderFase` Scene 2 masuk saat ada transisi). Untuk `formatHook: 'bikin'`, **fleksibel**: boleh pakai Judul Besar Frame-0 (direkomendasikan agar kuat saat feed mute) maupun `HeaderFase` sejak Scene 1 bila visual Scene 1 butuh ruang atas lega. Hindari pembuka basi (*"Bayangin..."*, *"Pernah gak sih..."*, *"Tahukah kamu..."*, *"Mari kita..."*).

---

## 3. Dua Arsitektur Cerita (Pilih Sesuai Niche)

### Jalur A — Template 5-Beat Simulasi / Rahasia (Default untuk `bahaya`, `rahasia`, `eksperimen`)

| Beat | Peran | Jatah Waktu & Gaya | Contoh (`baja-digulung` / `lift-putus`) |
|---|---|---|---|
| **1. Hook Krisis / Kenapa** | Langsung melempar bahaya, keanehan nyata, atau eksperimen (Scene 1 tanpa `fase`) | 0–5 dtk (5–14 kata) | *"Kenapa lembaran baja di truk dikirim digulung, padahal kelihatan serem banget?"* |
| **2. Ekspektasi / Asal** | Gambaran awal yang dibayangkan penonton atau asal benda di dunia nyata | 5–16 dtk (1–2 shot) | *"Di pabrik, baja digilas tipis memanjang ratusan meter. Jelas gak muat ditaruh lurus di truk."* |
| **3. Mekanisme Inti + Kejutan Tengah** | Bedah cutaway/X-Ray mekanisme terpenting + 1 angka tunggal terverifikasi **atau** *twist* mekanisme tanpa angka | 16–36 dtk (2–3 shot) | *"Satu gulungan ini beratnya bisa sampai dua puluh ton. Setara belasan mobil ditumpuk sekaligus."* |
| **4. Eskalasi Bahaya / "Kalau Gagal?"** | Menjawab ketakutan paling ekstrem penonton agar retensi tetap naik | 36–52 dtk (2 shot) | *"Kalau lubangnya menghadap samping, pas truk ngerem mendadak gulungan siap menggelinding maju. Kabin sopir bisa langsung rata."* |
| **5. Solusi Aman & Penutup Tajam** | Cara aman di dunia nyata + **potong langsung** di pertanyaan pilihan perilaku nyata atau fakta pamungkas (tanpa outro panjang) | 52–65 dtk (2 shot) | *"Biar aman, gulungan ditaruh rebah menghadap ke atas... Kalau ketemu truk ini, kamu langsung nyalip?"* |

### Jalur B — Arsitektur 4 Putaran Domino Inti (Untuk `niche: 'bangun'`, *"Bikin X dari Nol"*)

1. **Hook Langsung Aksi:** pilih 1 dari 3 pola sah `bikin` (versi primitif, keterbatasan alat awal, atau tantangan ekstrem; 5–14 kata) + tanam 1 tujuan konkret (*North Star Goal*).
2. **Rantai *Causal Domino* (4 putaran inti, anti daftar terpisah):** setiap Masalah `N+1` harus lahir langsung dari efek samping Solusi `N`. Sesuaikan pola dominonya dengan sifat benda:
   - **Domino Struktur (eskalasi skala):** jembatan, bendungan, gedung, terowongan (masalah `N+1` = roboh, ambles, terpuntir saat ukuran/beban naik).
   - **Domino Mesin / Siklus (rantai fungsi):** AC, kulkas, pompa, mesin motor (masalah `N+1` = proses macet, panas/tekanan menumpuk, atau bahan habis; mis. pada AC: kipas cuma muter panas → butuh cairan penyerap panas di *evaporator* → gasnya habis/panas → butuh *kompresor* & buang panas di *kondensor* luar → cairan balik masih bertekanan tinggi → butuh *katup ekspansi* agar siklus berputar terus).
3. **1 Momen Kejutan Tengah (Detik 20–40, Angka Terverifikasi ATAU Twist Fisika):** sisipkan **angka tunggal terverifikasi** hanya jika nyata memperkuat cerita (`20 ton`, `500 kV`, *"seratus dua puluh lima tahun"*). Jika nilainya berupa rentang atau topiknya murni urutan kerja alat (mis. suhu kamar / tekanan gas AC), **dilarang mengarang atau mematok angka contoh** (seperti `30 °C` / `80 °C`); ganti dengan **twist mekanisme tanpa angka** (contoh: *"AC ternyata bukan nyemprot dingin, tapi nyedot panas keluar kamar."*).
4. **Real-World Payoff & CTA:** tutup dengan momen *"oh pantesan!"* dunia nyata (`Makanya kalau kamu naik MRT...`), lalu penutup: **`Selamat, kamu udah bikin [X]. Besok mau bikin apa lagi?`**

| Ketukan Domino | Peran | Gaya Bahasa & Jatah Kata | Contoh |
|---|---|---|---|
| **1. Masalah + Stakes** | Kegagalan fisik + **akibat konkret ke permukaan / manusia** | 1–3 kalimat pendek (**3–9 kata/kalimat**). Boleh diawali `Tapi...` | *"Tapi dasar sungainya lumpur. Pilarnya ambles sebelah. Jalannya ikut patah."* |
| **2. Solusi POV `"Kamu"`** | Aksi kamu merakit solusi + cara kerja fisiknya **langsung pada objek utama** (tanpa analogi, tanpa jargon) | 1–2 kalimat pendek (**6–12 kata**), aktif pakai `"kamu"`. Boleh diawali `Jadi, kamu...` | *"Jadi di bawah pilar kamu tancapkan tiang panjang sampai tanah keras."* |
| **3. Hadiah Istilah** | Menamai benda/prinsip **setelah** penonton paham kerjanya | 3–5 kata super bersih | *"Ini namanya tiang pancang."* |
| **4. Pemecah Pola** | Mencegah ritme `Tapi/Jadi` terasa monoton di titik balik | Pakai di babak tengah & pamungkas | Tengah: *"Terus gimana kalau..."* / *"Biar makin..."*<br>Pamungkas: *"Terakhir,..."* |

### Bank Ide Niche (`bangun`, `bahaya`, & `rahasia`)
Ketiga rumpun niche (`bangun`, `rahasia`, `bahaya`/`eksperimen`) **setara** dan bebas dipilih sesuai fokus user. Rumus cepat cari ide `bahaya`/`rahasia`: **`[Benda atau situasi akrab di hidup penonton] + [1 hal paling ditakuti / kesalahan paling fatal]`**; rumus ide `bangun`: **`[Benda struktur atau mesin akrab] -> mulai dari versi primitif atau keterbatasan alat awal`**.
1. **Transportasi & jalan raya:** gulungan baja di truk, mobil tenggelam ke sungai, rem truk blong & jalur pasir tol, ban pecah di tol, pintu pesawat di udara.
2. **Dapur & listrik rumah:** siram api minyak goreng pakai air, sakelar lampu saat gas bocor, sendok logam di microwave, kabel rol digulung saat beban berat.
3. **Gedung & tempat umum:** kabel lift putus di lantai 30, tali sepatu kejepit eskalator, kaca jembatan retak, kipas jet kebakaran terowongan.
4. **Alam, cuaca, & survival:** mobil disambar petir, arus balik (*rip current*) pantai, gedung bergoyang saat gempa, pasir hisap.
5. **Tubuh & keselamatan harian (aman non-gore):** tersedak sendirian, telinga budek di pesawat, minum air laut saat terdampar.
6. **Eksperimen *What If*:** jatuhkan koin dari gedung tinggi, mesin pesawat mati satu, tarik rem darurat kereta.

> **Keamanan Monetisasi YouTube:** hindari istilah sensitif di narasi/subtitle/judul (mis. jangan pakai *"bunuh diri"* untuk *suicide coil*; ganti menjadi **"gulungan maut"**).

### Aturan Ritme Lisan ("Langsung Klik" untuk Orang Awam)
- **Disiplin 4 putaran inti (~14–20 kata/shot):** pilih 4 rantai masalah-solusi paling berdampak agar tiap ~5–7 detik selalu ada eskalasi visual baru. Simpan mekanisme sekunder (putaran ke-5+) ke deskripsi YouTube atau *pinned comment*, jangan dipaksa masuk narasi Short.
- **Tanpa analogi (narasi & visual tetap urut):** dilarang menyelipkan analogi atau shot eksperimen benda lain (mis. *hand sanitizer*, *mangkuk baja*, *sedotan*, *"sama kayak..."*, *"ingat rasa..."*). Terangkan sebab-akibat fisiknya langsung pada objek utama yang sedang dibangun agar cerita mengalir dan evolusi visualnya tetap berurutan.
- **Kalimat pendek beruntun (3–10 kata):** pecah mekanisme ganda jadi dua kalimat pendek. Jangan jejalkan 2 aksi besar ke dalam 1 kalimat 16 kata.
- **Nol jargon fisika sebelum `"Ini namanya X."`:** ganti istilah buku teks dengan kerja fisik konkret langsung pada objeknya:
  - *distribusi gaya tekan* → *"gak numpuk di tengah, tapi dialirin ke pinggir"*
  - *tekanan hidrostatis* → *"makin dalam, air mendorong dindingnya makin kuat"*
  - *torsi angin* → *"goyang-goyang dan terpuntir sampai orang di atasnya oleng"*
- **Frasa ritmis pengunci:** gunakan kalimat super pendek 2–5 kata untuk menancapkan memori (*"Rakit lagi, dorong lagi."*, *"Terowonganmu kebanjiran."*, *"Gedung di atasnya retak."*).
- **Wajib tulis 1 cerita utuh dulu, baru pecah ke shot:** baca keras-keras tanpa visual dan pastikan lolos 2 aturan jaga sebelum memikirkan kamera/3D:
  - **Uji Rantai Benda (Anti-Lompat Komponen Inti):** setiap komponen inti mekanisme di kalimat ke-N wajib sudah dipasang atau lahir dari akibat kalimat sebelumnya (mencegah lompatan tiba-tiba seperti baru pasang pipa langsung menyebut *"kipas indoor"* tanpa diperkenalkan dulu).
  - **Batas Video Referensi:** bila user memberi video referensi, ambil struktur/ritme atau gaya visualnya saja; jangan memasukkan sub-topik di luar fokus topik user (seperti servis AC / freon bocor pada topik *"Bikin AC"*), **kecuali diminta eksplisit oleh user**.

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
