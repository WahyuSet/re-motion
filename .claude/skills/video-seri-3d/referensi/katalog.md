<!-- DIBUAT OTOMATIS oleh npm run 3d:katalog. Jangan diedit. -->

# Katalog klip 3D

Pilih dari daftar ini, atau daftarkan set baru di `scripts/blender/katalog.json` lalu jalankan `npm run 3d:katalog`.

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

Suasana bawaan: `siang` (opsional di klip: `siang`, `sore`, `malam`, `tegang`, `mendung`, `studio`, `emas`).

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

## bendungan-nol

Cocok untuk: seri progresif stylized bikin bendungan dari nol: 3/4 tanggul sungai, analogi tangki tekanan air, dinding miring gravitasi, cutaway rembesan & tirai kedap, luapan, saluran pelimpah, PLTA malam.

Suasana bawaan: `siang` (opsional di klip: `siang`, `sore`, `malam`, `tegang`, `mendung`, `studio`, `emas`).

Syarat kalau dipakai di scene 1: `tahap`: `tanggul`

### Isi

| Kunci | Pilihan | Bawaan |
|---|---|---|
| `tahap` | `tanggul`, `analogi`, `dinding`, `rembes`, `fondasi`, `luap`, `pelimpah`, `selesai` | `tanggul` |

### Kamera

| Nama | Boleh di scene 1 | Area subjek (kiri, atas, kanan, bawah, persen layar) |
|---|---|---|
| `sungai-awal` | ya | 10, 28, 86, 68 |
| `sungai-dekat` | tidak | 12, 26, 84, 68 |
| `analogi-tangki` | tidak | 12, 26, 84, 70 |
| `lembah-dinding` | tidak | 10, 26, 86, 70 |
| `cutaway-bawah` | tidak | 10, 26, 86, 70 |
| `cutaway-fondasi` | tidak | 10, 26, 86, 70 |
| `hulu-penuh` | tidak | 10, 26, 86, 70 |
| `pelimpah-dekat` | tidak | 10, 26, 86, 70 |
| `lembah-hero` | tidak | 8, 28, 86, 70 |

### Gerak

| Nama | Detik | Arti | Butuh | Syarat isi | Terus sampai akhir |
|---|---|---|---|---|---|
| `tumpuk-kayu` | 1.3 | maskot menumpuk batang kayu ke aliran sungai sehingga air hulu tertahan naik | - | `tahap`: `tanggul` | tidak |
| `tanggul-jebol` | 1.6 | air hulu mendorong dan merobohkan tanggul kayu beserta cipratan air | - | `tahap`: `tanggul` | tidak |
| `tekanan-tangki` | 1.5 | tiga pancuran air memancar dari tangki, lubang paling bawah paling jauh | - | `tahap`: `analogi` | tidak |
| `dinding-lebar` | 1.2 | kaki beton miring melebar ke bawah muncul menopang dinding tegak | - | `tahap`: `dinding` | tidak |
| `rembes-ambles` | 1.5 | air merembes melalui lapisan pasir bawah fondasi dan dinding beton miring ambles | - | `tahap`: `rembes` | ya |
| `tancap-tirai` | 1.4 | tirai beton kedap air menembus pasir hingga batuan keras dan menahan rembesan | - | `tahap`: `fondasi` | tidak |
| `luap-banjir` | 1.6 | hujan mengisi waduk hingga air meluap melewati puncak bendungan | - | `tahap`: `luap` | ya |
| `pintu-buka` | 1.3 | pintu air terpasang dan terangkat sehingga aliran keluar terkendali melalui saluran pelimpah bertangga | - | `tahap`: `pelimpah` | ya |
| `turbin-listrik` | 1.5 | mobil melintas di puncak dan turbin pembangkit listrik berputar menyala | - | `tahap`: `selesai` | ya |
| `malam-nyala` | 1.5 | suasana beralih ke malam hari dan lampu bendungan serta rumah warga menyala | - | `tahap`: `pelimpah` / `selesai` | tidak |

## terowongan-nol

Cocok untuk: seri progresif stylized bikin terowongan nembus gunung: 3/4 portal kotak, atap ambruk, close-up analogi cangkang telur, portal pelengkung, cutaway galian & TBM cincin beton, cutaway asap & kipas jet plafon, hero siang cerah.

Suasana bawaan: `siang` (opsional di klip: `siang`, `sore`, `malam`, `tegang`, `mendung`, `studio`, `emas`).

Syarat kalau dipakai di scene 1: `tahap`: `kotak`

### Isi

| Kunci | Pilihan | Bawaan |
|---|---|---|
| `tahap` | `kotak`, `analogi`, `lengkung`, `gali`, `tbm`, `asap`, `kipas`, `selesai` | `kotak` |

### Kamera

| Nama | Boleh di scene 1 | Area subjek (kiri, atas, kanan, bawah, persen layar) |
|---|---|---|
| `portal-awal` | ya | 10, 28, 86, 70 |
| `portal-dekat` | tidak | 10, 26, 86, 70 |
| `analogi-telur` | tidak | 14, 24, 86, 72 |
| `portal-lengkung` | tidak | 10, 26, 86, 70 |
| `cutaway-gali` | tidak | 10, 26, 86, 70 |
| `cutaway-tbm` | tidak | 10, 26, 86, 70 |
| `cutaway-asap` | tidak | 10, 26, 86, 70 |
| `cutaway-kipas` | tidak | 10, 26, 86, 70 |
| `hero-terowongan` | tidak | 8, 28, 86, 70 |

### Gerak

| Nama | Detik | Arti | Butuh | Syarat isi | Terus sampai akhir |
|---|---|---|---|---|---|
| `gali-kotak` | 1.3 | maskot menunjuk mulut lubang kotak saat ekskavator maju mengeruk kaki gunung | - | `tahap`: `kotak` | tidak |
| `atap-ambruk` | 1.5 | atap kotak retak dan ambruk bersama batu runtuh sementara maskot oleng mundur | - | `tahap`: `kotak` | tidak |
| `remas-telur` | 1.5 | maskot meremas ujung telur makro dengan kedua lengan dan panah gaya menyebar merata ke samping | - | `tahap`: `analogi` | tidak |
| `bentuk-lengkung` | 1.3 | struktur pelengkung beton muncul kokoh dan panah beban mengalir ke tanah sementara maskot menunjuk | - | `tahap`: `lengkung` | tidak |
| `gali-longsor` | 1.5 | ekskavator bergetar menggerus batu keras lalu bongkahan tanah atap ambrol longsor | - | `tahap`: `gali` | tidak |
| `tbm-maju` | 1.5 | mesin bor TBM maju dengan kepala bor berputar dan cincin beton pracetak terpasang bertahap | - | `tahap`: `tbm` | tidak |
| `asap-terjebak` | 1.4 | mobil, taksi, dan truk melintas ramai sementara asap knalpot terjebak di atap dan maskot oleng | - | `tahap`: `asap` | ya |
| `kipas-nyala` | 1.4 | tiga kipas jet plafon muncul berputar mendorong asap keluar dengan panah udara segar sementara maskot menunjuk | - | `tahap`: `kipas` | ya |
| `terowongan-lancar` | 1.5 | kendaraan melintas lancar di terowongan pelengkung dengan kipas jet berputar dan maskot menunjuk portal | - | `tahap`: `selesai` | ya |
