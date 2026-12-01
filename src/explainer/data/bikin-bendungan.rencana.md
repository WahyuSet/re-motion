# Rencana Episode Seri 3D — Bikin Bendungan dari Nol (`bikin-bendungan`)

- **Format:** Short 9:16 padat (`mode: 'seri'`, 9 shot, ±52–55 detik, 3 putaran Masalah → Analogi/Solusi + Selesai).
- **Set Blender:** `bendungan-nol` (`scripts/blender/set/bendungan_nol.py`, `lookdev: stylized`, `impor_maskot()` + `blok_tebing()`).
- **Narasi:** Tetap sesuai `src/explainer/data/bikin-bendungan.ts` dan rekaman VO `narasi/bikin-bendungan/vo-raw.wav`.

## Daftar Shot

1. **Shot 1 (Hook — `sungai-awal`, `tahap: tanggul`):** Pembuka primitif 3/4 sungai; maskot di batu pijakan tepi arus menumpuk batang kayu ke aliran sungai hingga air hulu tertahan naik.
2. **Shot 2 (Masalah 1 — `sungai-dekat`, `tahap: tanggul`):** Air banjir mendorong dan menjebol tumpukan kayu disertai cipratan; maskot oleng di tepi arus.
3. **Shot 3 (Transisi + Analogi — `analogi-tangki`, `tahap: analogi`):** Close-up makro tangki air transparan 3 nozel; maskot menunjuk pancuran lubang bawah yang paling jauh.
4. **Shot 4 (Solusi 1 — `lembah-dinding`, `tahap: dinding`):** Kaki beton miring melebar (bendungan gravitasi) muncul menopang dinding tegak sementara maskot menunjuk struktur baru.
5. **Shot 5 (Masalah 2 — `cutaway-bawah`, `tahap: rembes`):** Cutaway 3/4 bawah tanah; air merembes lewat lapisan pasir hingga fondasi beton ambles miring.
6. **Shot 6 (Solusi 2 — `cutaway-fondasi`, `tahap: fondasi`):** Tirai kedap air ditancapkan menembus pasir sampai lapisan batu keras hingga rembesan tertahan dan dinding tegak kembali.
7. **Shot 7 (Masalah 3 — `hulu-penuh`, `tahap: luap`):** Hujan deras mengisi waduk sampai air meluap melewati puncak bendungan menghantam kaki hilir.
8. **Shot 8 (Solusi 3 — `pelimpah-dekat`, `tahap: pelimpah`):** Pintu air saluran pelimpah bertangga terbuka mengalirkan kelebihan air secara terkendali ke hilir.
9. **Shot 9 (Selesai & CTA — `lembah-hero`, `tahap: selesai`):** Bendungan lengkap dengan mobil melintas di jalan puncak, turbin PLTA berputar menyala, lalu suasana beralih ke malam dengan lampu sorot dan jendela desa menyala.

## Peta Aksi

| Shot | Klausa Narasi | Aktor | Aksi & Kontak Fisik di 3D | Gerak | Kata Pemicu |
|---|---|---|---|---|---|
| 1 | Kalau kamu numpuk batang kayu di sungai, kamu udah punya bendungan. | maskot (`impor_maskot`) + kayu + air hulu | Maskot berdiri di batu tepi arus, mencondongkan badan & mendorong (`maskot_dorong`) sambil 3 batang kayu tersusun melintang sungai sehingga air hulu naik tertahan. | `tumpuk-kayu` | `numpuk` |
| 2 | Tapi pas air banjir datang, tumpukan kayunya langsung jebol keseret arus. | air banjir + kayu + maskot | Arus banjir menekan dan merobohkan 5 batang kayu dengan cipratan air, permukaan hulu turun dan hilir naik tanpa tumpang-tindih bidang air, maskot oleng (`maskot_oleng`). | `tanggul-jebol` | `banjir` |
| 3 | Oke, sini gue jelasin. Liat tangki ini, lubang bawah muncrat paling jauh karena tekanan air di dasar paling gede. | maskot (`impor_maskot`) + tangki 3 nozel | Maskot berputar menghadap tangki dan menunjuk ke nozel (`maskot_tunjuk`) saat 3 tingkat pancuran memancar, dengan pancuran bawah terjauh. | `tekanan-tangki` | `Liat` |
| 4 | Makanya dinding beton dibikin lebar di bawah biar beratnya nahan dorongan air. Namanya bendungan gravitasi. | dinding beton + kaki trapesium + maskot | Kaki beton miring melebar ke bawah muncul menopang dinding hingga tegak sementara maskot menunjuk (`maskot_tunjuk`) dari tepi tebing. | `dinding-lebar` | `dinding` |
| 5 | Eh, air masih bisa merembes lewat pasir di bawah dinding, bikin fondasi ambles miring. | air rembesan + dinding bendungan (cutaway) | Tetesan & panah air merembes menembus lapisan pasir di bawah dasar bendungan, membentuk kantong erosi sehingga dinding beton ambles miring. | `rembes-ambles` | `merembes` |
| 6 | Jadi kamu tancapkan dinding beton menembus pasir sampai batu keras biar rembesan air ketahan rapat. | tirai beton kedap + dinding bendungan (cutaway) | Tirai beton kedap turun menembus pasir hingga tertanam di lapisan batu keras, memblokir panah rembesan dan menegakkan kembali bendungan. | `tancap-tirai` | `tancapkan` |
| 7 | Masalahnya, pas hujan deras tanpa henti, waduk penuh dan air meluap ngehantam kaki dinding. | hujan + air waduk | Hujan turun mengisi waduk hingga muka air naik dan lembaran air meluap melewati puncak bendungan disertai cipratan di kaki hilir. | `luap-banjir` | `hujan` |
| 8 | Jadi kamu pasang pintu air di samping buat buang kelebihan air. Namanya saluran pelimpah. | pintu air + saluran pelimpah bertangga | Pintu air baja terangkat membuka celah dan aliran air turun bertahap melewati 5 anak tangga saluran pelimpah menuju hilir. | `pintu-buka` | `pasang` |
| 9 | Airnya juga muter turbin jadi listrik warga sampai malam. Selamat, kamu udah tahu bikin bendungan. Besok mau bikin apa? | mobil + turbin PLTA + lampu & desa | Mobil melintas di jalan puncak, turbin PLTA berputar menyala biru (`turbin-listrik`), lalu langit beralih ke malam dan lampu sorot serta jendela rumah warga menyala hangat (`malam-nyala`). | `turbin-listrik`, `malam-nyala` | `muter`, `listrik` |
