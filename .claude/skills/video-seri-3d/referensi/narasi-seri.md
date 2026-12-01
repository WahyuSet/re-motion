# Narasi Seri 3D Padat (`video-seri-3d`)

Narasi seri 3D ditulis seperti menjelaskan langsung ke teman sambil membangun sesuatu bersama (**sudut pandang "kamu"**), dipadatkan agar render cepat dan retensi penonton tinggi, lalu disaring dengan **aturan lisan `video-explainer` (`N1–N6`) + `/antislop-copywriting` + `humanizer-indonesia` (register santai)**.

---

## 1. Standar Durasi & Pacing (Default: Seri Padat 45–58 Detik)

Agar waktu render 3D tetap ringan (±10–15 menit per episode) sekaligus memaksimalkan *completion rate* Shorts:

| Mode | Durasi Total | Jumlah Shot | Putaran Masalah → Solusi | Total Kata |
|---|---|---|---|---|
| **Padat (Default)** | **45–58 detik** | **8–10 shot** (4–6 dtk/shot) | **3–4 putaran** paling kuat secara visual | **±110–145 kata** |
| **Panjang (Opsional)** | 65–110 detik | 12–18 shot (4–6 dtk/shot) | 5–7 putaran (hanya bila diminta / topik kompleks) | ±160–240 kata |

### Struktur Baku (Mode Padat 8–10 Shot)

| Shot | Peran | Gaya Kalimat | Jatah Kata |
|---|---|---|---|
| **1 (hook)** | Versi paling primitif + *open loop* | Pilih salah satu pola (utamakan 1 atau 2):<br>1. `Bayangin kamu mau bikin [X]. Tinggal [ide sederhana], beres, kan?`<br>2. `Kalau kamu [ide paling primitif], cukup gak buat bikin [X]?`<br>3. `Kalau kamu [ide paling primitif], kamu udah punya [X] versi paling dasar.` | 8–14 kata (maks. 14, `H1`) |
| **2 (masalah 1)** | **Masalah Pertama** (`warna: 'merah'`) | Reaksi natural (`Sayangnya, enggak.`, `Tapi pas...`) + kegagalan fisik pertama dengan sebab singkat & konsekuensi konkret/sedikit jenaka | 11–18 kata |
| **3 (transisi + analogi/solusi 1)** | **Ciri Khas `@okesini-id`** (`warna: 'biru'`) | Mulai dengan `Oke, *sini gue jelasin*.` tepat saat cut ke close-up maskot 3D / analogi pertama (tanpa layar kosong / meme kucing 2D), lalu langsung ke analogi lokal atau solusi | 13–20 kata |
| **4, 6...** | **Masalah Lanjutan** (`warna: 'merah'`) | Kegagalan skala lebih besar + konsekuensi visual konkret/kocak (*membal kayak pelampung, penuh kayak gudang las, motor nyemplung*). Selang-seling langsung ke kejadian tanpa label penghubung | 11–18 kata |
| **5, 7...** | **Solusi** (`warna: 'biru'`) | Solusi fisik + nama istilah teknik disebut **di akhir**. Selang-seling kalimat langsung ke aksi (`Di atap kabin ada pegas pengunci...`) dengan kata sambung (`Jadi...`, `Makanya...`) | 12–18 kata |
| **Terakhir** | **Real-World Payoff & CTA** (`warna: 'hijau'`) | 1 kalimat **Real-World Payoff** yang menyambungkan mekanisme ke hal nyata/fakta mengejutkan (*"Makanya kalau naik MRT, dindingnya bergaris-garis."*, *"Makanya kapal selam bisa berbulan-bulan tanpa muncul cari udara."*) + penutup jujur & terbuka:<br>- `Selamat, sekarang kamu paham cara kerja [X]. Besok mau bikin apa?`<br>- `Selamat, [X] versimu udah jalan. Besok mau bikin apa lagi?` | 14–20 kata |

### Alur Mengalir (Anti Gaya Slide Terpotong)

1. **Tulis 1 cerita utuh dulu, baru pecah ke 8–10 shot:** jangan mengisi tabel shot baris per baris seperti membuat 9 *caption* terpisah. Tulis dulu seluruh narasi sebagai 1 paragraf lisan, baca keras-keras tanpa visual sampai terasa mengalir seperti teman bercerita, baru bagi mengikuti pergantian adegan 3D.
2. **Mainkan ritme panjang-pendek (*cadence*):** jangan semua shot berisi satu kalimat datar 14–16 kata. Padukan kalimat aksi/penjelasan (10–16 kata) dengan kalimat pendek 2–6 kata sebagai jeda napas atau penekanan (*"Beres, kan?"*, *"Sayangnya, enggak."*, *"Langsung tekor."*, *"Ini namanya pantograf."*).
3. **Sambung antar shot lewat sebab-akibat, bukan label penghubung:** biarkan akibat di ujung shot sebelumnya langsung dijawab atau ditanggapi shot berikutnya, alih-alih memulai tiap shot dengan label `Makanya,`, `Jadi,`, `Masalahnya,`, `Caranya,`.
4. **Sisipkan bumbu *slapstick* ringan di adegan Masalah:** hindari kalimat masalah yang datar seperti buku teks (*"susah menyelam"*, *"cepat habis"*). Gambarkan akibat fisiknya dengan perbandingan akrab atau sedikit kocak (*"malah membal ke atas kayak pelampung"*, *"kabin penuh sesak kayak gudang tukang las"*, *"dicangkul sampai tua gak kelar"*) agar terasa manusiawi dan memancing komentar.
5. **Tutup dengan *Real-World Payoff*, bukan paksaan visual malam:** sambungkan kesimpulan ke hal yang penonton pernah lihat sendiri atau fakta dunia nyata yang bikin *"oh pantesan!"*, lalu masuk natural ke CTA. **Dilarang** menyelipkan kata *"sampai malam"* hanya demi memicu efek lampu malam di 3D.

---

## 2. Aturan Sinkronisasi 3D & Anti-Spoiler

1. **Posisi kata pemicu (`di`) di 40% awal kalimat:**
   - Animasi 3D butuh `1,0–1,6 detik` untuk selesai sebelum shot berganti (dicek validator `W4`).
   - Taruh kata pemicu `gerak[].di` dan `scene.sfx[].di` di awal atau tengah kalimat, **jangan** di 2 kata terakhir.
2. **Anti-Spoiler:**
   - Scene **Masalah** dilarang menyebut nama komponen solusi sebelum shot Solusi muncul.
3. **Satu scene = 1 gagasan visual:**
   - Maksimal **18 kata per kalimat** (validator `N1`). Jika ada dua aksi terpisah, pecah jadi dua shot pendek atau dua kalimat pendek.
4. **Sinkronisasi Verba `"Kamu"` dengan Aktor 3D (Wajib Lulus `cek:3d` `A1–A4`):**
   - Pakai subjek aktif `"kamu <verba fisik>"` (mis. *"Saat kamu mendorong mobil"*, *"kamu menumpuk kayu"*) **hanya** jika di set Blender terdapat `@gerak` yang benar-benar menganimasikan `maskot` melakukan aksi + kontak fisik tersebut (`maskot_dorong`, `maskot_tarik`, `maskot_pegang_benda`, dll.).
   - Jika visual hanya menyorot benda tanpa aksi fisik maskot (mis. mobil mogok diam atau benda diuji mesin/alam), ubah narasinya ke fokus benda (*"Pas mobilnya mogok di tanjakan..."*, *"Begitu balok baja diberi beban..."*) agar tidak terjadi narasi dan visual yang bertolak belakang.
   - Setiap scene `stage` mode `seri` wajib punya minimal 1 `gerak` aktif di `<slug>.3d.json` dan dipetakan di `<slug>.rencana.md` bagian `## Peta Aksi`.

---

## 3. Filter Wajib: `/antislop-copywriting` + `humanizer-indonesia` + `N1–N6`

Setiap draf narasi wajib lolos tiga saringan berikut (tetap pakai **register lisan santai**, jangan dibuat kaku seperti teks jurnal):

### A. Saringan `/antislop-copywriting` (Anti Gaya AI Generik)
- **Nol kosakata AI hampa:** buang *revolusioner, mutakhir, game-changer, seamless, menakjubkan, luar biasa, era baru, solusi tepat guna*. Sebutkan kerja fisiknya secara konkret.
- **Nol signposting & pembuka basi:** buang *"Mari kita bedah..."*, *"Yuk kita cari tahu..."*, *"Pernah gak sih kamu..."*, *"Tahukah kamu..."*, *"Jujur aja?"*, *"Di era modern ini..."*. Langsung masuk ke aksi.
- **Nol paralelisme negatif & dramatisasi paksa:** buang *"Ini bukan sekadar X, tapi Y"*, *"Bukan cuma kuat, tapi juga..."*, *"Bayangkan itu."*, *"Intinya jelas:"*.
- **Nol triplet paksa (*Rule of Three*):** jangan memaksa daftar 3 hal kalau faktanya cuma 2.
- **Nol penutup chatbot:** buang *"Semoga bermanfaat"*, *"Jangan lupa like dan komen"*.
- **Jangan mengarang fakta/angka:** setiap fakta teknis harus nyata dan bisa dipertanggungjawabkan; jangan memoles teks sampai hilang suara manusianya.

### B. Saringan `humanizer-indonesia` (Alur Indonesia Natural)
- **Buang kalke (pinjam terjemah Inggris):**
  - *"membuat keputusan"* → *"memutuskan"*
  - *"bermain peran penting"* → *"penting"* / *"menahan..."*
  - *"pada akhirnya"* → *"ujungnya"*
  - *"dirancang untuk"* → *"dibikin biar"*
- **Kurangi nominalisasi berat:** ganti *penggunaan, pemasangan, penempatan, penerapan* dengan kata kerja aktif (*pakai, pasang, taruh, tancapkan*).
- **Anti-penghubung formulaik (dicek validator `N6`):** jangan memulai **3 scene berturut-turut** dengan kata penghubung (`tapi`, `jadi`, `makanya`, `maka`, `masalahnya`, `caranya`, `padahal`, `apalagi`, `nah`), dan jangan mengulang pembuka penghubung yang **sama persis** lebih dari 1 kali per video. Selang-seling dengan kalimat yang langsung masuk ke subjek atau kejadian visual (*"Di atap kabin ada pegas pengunci..."*, *"Pas gerbong penuh..."*).
- **Akurasi fisika & analogi lokal Indonesia:** penyederhanaan tidak boleh mengorbankan kebenaran mekanisme (mis. tulis *"listrik gak bakal ngalir kalau jalurnya buntu, arusnya butuh jalan pulang"*, bukan *"satu kabel gak cukup muter motor"*). Untuk analogi, pakai istilah yang akrab di telinga penonton Indonesia (*bom-bom car*, *jungkat-jungkit*, *penggaris*), bukan terjemahan kaku (*mobil senggol*) dan bukan benda yang mekanismenya berbeda.
- **Nol em dash (`—`) dan en dash (`–`)** di narasi lisan: pakai titik atau koma agar jeda napas VO & TTS bersih.
- **Hindari personifikasi benda mati yang aneh:** jangan tulis *"baja mengerti bebannya"* atau *"kabel menginginkan keseimbangan"* — tulis kerja fisiknya (*"baja menahan beban"*, *"kabel menarik menara"*).

### C. Saringan Lisan `video-explainer` (`N1–N6`) & Teknis TTS
- **Kamus buku pelajaran → lisan (`N2`):**
  `sehingga` → `jadi` | `maka` → `jadi` (atau langsung ke aksi) | `namun` → `tapi` | `apabila` → `kalau` | `dapat` → `bisa` | `memiliki` → `punya` | `sangat` → `banget` | `akan` → `bakal` (atau hapus) | `mengubah` → `bikin` | `merupakan / yaitu` → hapus.
- **Subjek & objek jelas (`N4`):** hindari rujukan kabur (*di situ, tadi, hal ini, tersebut*).
- **Hindari klaim mutlak tanpa bukti (`N5`):** cek ulang kata *semua, selalu, pasti, gak pernah*.
- **Teknis TTS/Whisper:** semua angka ditulis dengan huruf (*dua*, bukan `2`), nol singkatan (*dll., yg, dsb.*), tanda `*bintang*` selalu berpasangan untuk kata yang disorot.
- **Komedi & rasa manusia:** sisipkan jeda reaksi alami (*"Eh,..."*) atau perbandingan benda dekat (*penggaris, payung kebalik, jembatan Suramadu*).

---

## 4. Contoh Pemangkasan (80 dtk → 50 dtk Padat & Natural)

| Versi Kaku / Kepanjangan | Masalah | Versi Padat (Lolos 3 Filter) |
|---|---|---|
| Apabila sepeda motor melintas, bambu tersebut akan melengkung sehingga patah di bagian tengah dan mengubah perjalanan menjadi berbahaya. | 21 kata, buku pelajaran (*apabila, tersebut, akan, sehingga, mengubah*), lambat | Tapi pas *motor* lewat, bambunya melengkung, *patah* di tengah, lalu *nyemplung* ke parit. |
| Ini bukan sekadar potongan baja biasa, melainkan solusi mutakhir berbentuk huruf I yang memainkan peran penting dalam menahan beban. | Paralelisme negatif, kosakata AI (*mutakhir*), kalke (*memainkan peran penting*) | Baja dibentuk *huruf* I biar kaku menahan beban berat. Namanya *gelagar*. |
| *Shot 6:* Jadi kabel listriknya dibentang zigzag. *Shot 7:* Masalahnya, satu kabel gak cukup muter motor. *Shot 8:* Caranya, rel baja jadi jalur balik. *Shot 9:* Sekarang KRL melaju sampai malam. | Kaku seperti 4 slide terpisah, 3 penghubung beruntun (`N6`), fisika kurang tepat, penutup *"sampai malam"* maksa | *Shot 6:* Biar awet, kabelnya dibentang *zigzag* supaya gesekannya rata kiri-kanan. *Shot 7:* Cuma, listrik gak bakal ngalir kalau jalurnya buntu. Arusnya butuh jalan *pulang*. *Shot 8:* Lewat roda dan *rel* baja, arus mengalir balik ke *gardu* traksi. *Shot 9:* Sirkuit nyambung penuh, KRL pun melaju *halus*. Selamat, sekarang kamu paham cara kerja KRL. Besok mau bikin apa? |
