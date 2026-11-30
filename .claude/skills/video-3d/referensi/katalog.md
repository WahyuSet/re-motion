<!-- DIBUAT OTOMATIS oleh npm run 3d:katalog. Jangan diedit. -->

# Katalog klip 3D

Pilih hanya dari daftar ini. Kalau tidak ada set yang cocok, berhenti dan laporkan "butuh set baru".

## rumah-luar

Cocok untuk: benda di dinding luar rumah: jendela, engsel, bukaan atas.

Syarat kalau dipakai di scene 1: `awal`: `terbuka`

### Isi

| Kunci | Pilihan | Bawaan |
|---|---|---|
| `jendela` | `kebalik`, `biasa`, `dua` | `kebalik` |
| `awal` | `tertutup`, `terbuka` | `tertutup` |

### Kamera

| Nama | Boleh di scene 1 | Area subjek (kiri, atas, kanan, bawah, persen layar) |
|---|---|---|
| `depan-dua` | ya | 10, 36, 86, 64 |
| `dekat-jendela` | tidak | 14, 24, 84, 64 |
| `dekat-engsel` | tidak | 14, 24, 84, 64 |
| `serong-debu` | tidak | 14, 20, 84, 64 |
| `prop-jendela` | tidak | hanya untuk `gambar` |

### Gerak

| Nama | Detik | Arti | Butuh | Syarat isi | Terus sampai akhir |
|---|---|---|---|---|---|
| `buka-jendela` | 1.2 | daun jendela membuka sampai miring | - | `awal`: `tertutup` | tidak |
| `kayang` | 0.8 | daun jendela kebalik terdorong makin miring lalu memantul | - | `jendela`: `kebalik` / `dua` | tidak |
| `engsel-nyala` | 0.5 | engsel menyala terang | - | - | ya |
| `karung-datang` | 1 | karung melayang menuju celah atas | - | `jendela`: `kebalik`; `awal`: `terbuka` | tidak |
| `karung-nyangkut` | 0.8 | karung masuk celah lalu goyang | `karung-datang` | - | ya |
| `debu-masuk` | 1.5 | debu terbang masuk lewat celah atas | - | `jendela`: `kebalik`; `awal`: `terbuka` | ya |

## potongan-udara

Cocok untuk: aliran udara di dalam rumah, dilihat sebagai potongan.

Syarat kalau dipakai di scene 1: -

### Isi

Tidak ada pilihan isi. Tulis `"isi": {}`.

### Kamera

| Nama | Boleh di scene 1 | Area subjek (kiri, atas, kanan, bawah, persen layar) |
|---|---|---|
| `potongan-tengah` | tidak | 10, 30, 86, 62 |

### Gerak

| Nama | Detik | Arti | Butuh | Syarat isi | Terus sampai akhir |
|---|---|---|---|---|---|
| `panas-naik` | 1.5 | panah merah naik dari lantai ke atas | - | - | ya |
| `panas-keluar` | 1.5 | panah merah keluar lewat bukaan atas | `panas-naik` | - | ya |
| `sejuk-masuk` | 1.5 | panah biru masuk dari bawah | - | - | ya |

## potongan-keramik

Cocok untuk: lantai keramik dilihat sebagai potongan: lapisan, pemuaian, keramik terangkat.

Syarat kalau dipakai di scene 1: -

### Isi

| Kunci | Pilihan | Bawaan |
|---|---|---|
| `panah` | `ada`, `tanpa` | `ada` |

### Kamera

| Nama | Boleh di scene 1 | Area subjek (kiri, atas, kanan, bawah, persen layar) |
|---|---|---|
| `potongan-lantai` | ya | 12, 28, 86, 70 |

### Gerak

| Nama | Detik | Arti | Butuh | Syarat isi | Terus sampai akhir |
|---|---|---|---|---|---|
| `dorong-samping` | 1.2 | panah merah mendorong dari kedua sisi | - | `panah`: `ada` | tidak |
| `keramik-naik` | 1.5 | dua keramik tengah terangkat membentuk tenda | - | - | tidak |

## potongan-plafon

Cocok untuk: tinggi plafon dan panas di dalam rumah: potongan rumah plafon rendah dan plafon tinggi.

Syarat kalau dipakai di scene 1: -

### Isi

| Kunci | Pilihan | Bawaan |
|---|---|---|
| `plafon` | `dua`, `tinggi`, `rendah` | `dua` |

### Kamera

| Nama | Boleh di scene 1 | Area subjek (kiri, atas, kanan, bawah, persen layar) |
|---|---|---|
| `potongan-dua` | ya | 10, 28, 86, 72 |
| `dekat-tinggi` | tidak | 14, 22, 84, 68 |
| `dekat-rendah` | tidak | 14, 24, 84, 66 |
| `prop-potongan` | tidak | hanya untuk `gambar` |

### Gerak

| Nama | Detik | Arti | Butuh | Syarat isi | Terus sampai akhir |
|---|---|---|---|---|---|
| `panas-naik` | 1.5 | panah merah naik dari lantai ke bawah plafon di setiap ruang | - | - | ya |
| `panas-menumpuk` | 2 | lapisan panas merah menebal di bawah plafon; di plafon rendah turun sampai garis kepala | `panas-naik` | - | ya |
| `garis-kepala` | 0.5 | garis putus-putus muncul setinggi kepala orang dewasa | - | - | tidak |
| `genteng-panas` | 1 | atap berpendar merah, panah oranye panas turun dari plafon | - | - | ya |
| `lubang-angin` | 1 | lubang angin di dinding atas ruang tinggi terbuka, panah merah keluar | `panas-naik` | `plafon`: `tinggi` / `dua` | ya |
| `sejuk-masuk` | 1.5 | panah biru masuk lewat pintu di bagian bawah | - | - | ya |

## ruang-primitif

Cocok untuk: ruangan sederhana dengan meja, kursi, dan benda yang bergerak.

Syarat kalau dipakai di scene 1: -

### Isi

Tidak ada pilihan isi. Tulis `"isi": {}`.

### Kamera

| Nama | Boleh di scene 1 | Area subjek (kiri, atas, kanan, bawah, persen layar) |
|---|---|---|
| `sudut-ruang` | ya | 12, 30, 86, 66 |

### Gerak

| Nama | Detik | Arti | Butuh | Syarat isi | Terus sampai akhir |
|---|---|---|---|---|---|
| `bola-gelinding` | 1.5 | bola menggelinding di lantai | - | - | tidak |
| `kardus-jatuh` | 0.8 | kardus jatuh dari meja | - | - | tidak |

## jembatan-nol

Cocok untuk: seri progresif stylized bikin jembatan dari nol: 3/4 parit bambu, close-up analogi penggaris & balok I, cutaway 3/4 tiang pancang, jembatan kabel 3/4, rangka pengaku.

Suasana bawaan: `siang` (opsional di klip: `siang`, `sore`, `malam`).

Syarat kalau dipakai di scene 1: `tahap`: `bambu`

### Isi

| Kunci | Pilihan | Bawaan |
|---|---|---|
| `tahap` | `bambu`, `analogi`, `gelagar`, `pilar`, `kabel`, `pengaku`, `selesai` | `bambu` |

### Kamera

| Nama | Boleh di scene 1 | Area subjek (kiri, atas, kanan, bawah, persen layar) |
|---|---|---|
| `parit-bambu` | ya | 10, 32, 86, 68 |
| `analogi-gelagar` | tidak | 10, 26, 86, 70 |
| `analogi-balok-i` | tidak | 14, 28, 84, 70 |
| `gelagar-depan` | tidak | 10, 28, 86, 68 |
| `cutaway-lumpur` | tidak | 10, 24, 86, 72 |
| `cutaway-pancang` | tidak | 10, 24, 86, 72 |
| `selat-kabel` | tidak | 8, 26, 86, 70 |
| `menara-atas` | tidak | 10, 24, 86, 70 |
| `dek-close` | tidak | 10, 26, 86, 70 |
| `bawah-dek` | tidak | 10, 26, 86, 70 |
| `prop-jembatan` | tidak | hanya untuk `gambar` |

### Gerak

| Nama | Detik | Arti | Butuh | Syarat isi | Terus sampai akhir |
|---|---|---|---|---|---|
| `bambu-patah` | 1.6 | motor lewat, bambu terbelah dua patah dan motor nyemplung dengan cipratan air | - | `tahap`: `bambu` | tidak |
| `penggaris-tekuk` | 1.6 | penggaris kuning melengkung saat tidur lalu diputar berdiri tegak di dekat balok huruf I | - | `tahap`: `analogi` | tidak |
| `gelagar-lentur` | 1.4 | balok baja huruf I melendut di bentang lebar saat mobil melaju | - | `tahap`: `gelagar` | tidak |
| `pilar-ambles` | 1.2 | pilar beton ambles dan miring di lapisan lumpur | - | `tahap`: `pilar` | tidak |
| `pasang-pancang` | 1.4 | tiang pancang muncul menembus lumpur sampai tanah keras, pilar tegak lagi | - | `tahap`: `pilar` | tidak |
| `kapal-lewat` | 1.8 | kapal kontainer berhaluan lancip melintas di bawah bentang tinggi saat mobil melaju | - | `tahap`: `kabel` / `pengaku` / `selesai` | tidak |
| `menara-ketarik` | 1.4 | menara ketarik miring ke tengah dan kabel menyala kuning | - | `tahap`: `kabel` | tidak |
| `kabel-seimbang` | 1.4 | kabel belakang muncul menyeimbangkan tarikan sehingga menara tegak lagi | - | `tahap`: `kabel` | tidak |
| `angin-puntir` | 1.5 | angin samping memuntir lantai jembatan dan maskot oleng | - | `tahap`: `pengaku` | ya |
| `pasang-rangka` | 1 | rangka pengaku segitiga muncul di bawah lantai jalan | - | `tahap`: `pengaku` | tidak |
| `malam-nyala` | 1.5 | suasana berubah menjadi malam dan lampu sorot menara menyala | - | `tahap`: `pengaku` / `selesai` | tidak |
