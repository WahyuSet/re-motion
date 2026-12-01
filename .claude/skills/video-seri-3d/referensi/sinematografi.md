# Sinematografi 3D & Pacing Seri "Bikin X dari Nol"

## 1. Pola 4 Jenis Shot (Wajib Bervariasi Antar Scene)

| Jenis Shot | Fungsi | Sudut Kamera 9:16 | Contoh |
|---|---|---|---|
| **3/4 Diagonal Establishing** | Menampilkan skala, kedalaman jalan/sungai, dan kendaraan melaju | Miring 28–45° dari sumbu objek (`dari: [-11, -13, 6.5]`), jalan memanjang diagonal menembus layar vertikal | Parit bambu, jembatan kabel Suramadu, stadion penuh |
| **Macro / Close-Up Analogi** | Menjelaskan prinsip fisika dalam 1 detik tanpa perlu tebak-tebakan | Dekat subjek (`lensa: 40–50mm`), subjek mengisi 50–70% tengah frame | Maskot tekuk penggaris tidur vs berdiri; penampang ujung balok huruf `I`; celah bergigi siar muai |
| **3/4 Dive Cutaway** | Memperlihatkan lapisan bawah tanah/air **hanya** saat membahas pondasi/drainase | Mulai permukaan, `lihat_ke` menukik ke bawah air/tanah | Pilar ambles di lumpur -> tiang pancang menembus tanah keras; pipa drainase bawah rumput |
| **Hero Finale / Payoff** | Klimaks visual + kesimpulan mekanisme sebelum CTA | Pilih sesuai topik:<br>- **Orbit / Pull-Back Siang–Sore *(default)*:** kamera mundur memperlihatkan seluruh sistem bekerja mulus.<br>- **Recap Cutaway:** memperlihatkan semua komponen solusi bekerja serempak.<br>- **Sore / Malam *(opsional)*:** hanya jika topiknya memang berkaitan dengan penerangan/malam. | Mobil melaju lancar & kapal lewat di bawah menara; KRL melaju mulus masuk peron; lift naik-turun halus |

> **Aturan Narasi Memimpin Visual:** visual penutup selalu mengikuti kalimat kesimpulan narasi. **Dilarang** menyelipkan frasa *"sampai malam"* di akhir narasi hanya demi memicu gerak `malam-nyala` atau SFX `switch` di Blender.

## 2. Aturan Anti-Area Mati, Palet Cerah & Detail Sekunder (9:16)

- **Jangan** membuat blok tanah/batu polos menutup >20% bagian bawah layar pada shot permukaan biasa.
- **Jangan** menaruh subjek penting di pinggir kanan (>86% lebar) karena tertutup tombol Like/Komen YouTube Shorts, atau di atas 26% (area `HeaderFase`), atau di bawah 74% (area subtitle *active-word*).
- **Margin Tepi Kiri/Kanan (Anti-Potong Maskot):** sisakan jarak aman minimal **10–12%** dari tepi kiri dan kanan frame pada shot close-up analogi agar badan/lengan maskot dan alat peraga tidak pernah terpotong tepi layar 9:16.
- **Palet Terang Interior Cutaway:** dinding dalam kabin, ruang mesin, dan penampang cutaway wajib memakai warna terang bersih (`#EAEFF5`, `#F3F1EA`, abu muda), bukan abu tua/gelap, supaya maskot, meteran, gelembung, dan indikator warna langsung menonjol. Lapisan tanah cutaway memakai gradasi warna hangat bertingkat (topsoil, cokelat, terakota, pasir/kerikil), bukan 1 blok warna polos.
- **Detail Sekunder (*Secondary Detail*):** hindari membangun mesin, gedung, atau kabin hanya dari 1–2 balok polos. Tambahkan detail kecil pemecah siluet (panel pintu, bingkai jendela, strip warna, baut/rivet, pipa penghubung, katup, atau jarum meteran) agar tetap terasa rapi dan bernilai produksi tinggi meski bergaya low-poly.
- **Branding Organik 3D (`papan_merek`):** selipkan 1 papan nama channel yang menyatu dengan dunia 3D di shot establishing (mis. `DERMAGA OKE SINI`, `STASIUN OKE SINI`, `KOPI OKE SINI` lewat `papan_merek()` dari `aset/properti.py`) sebagai *easter egg* identitas channel yang tidak mengganggu fokus utama.
- Setiap kali berpindah dari *Masalah* ke *Solusi*, **ganti scene & sudut kamera** (atau animasikan komponen solusi *pop-in* tepat di kata solusi — tidak boleh sudah muncul sejak frame 0).

## 3. Contoh Peta Shot

### A. Mode Padat Default: 9 Shot (~50 Detik, 3 Putaran Inti)

1. `01` (5 dtk) — **Hook** (`3/4 parit`): *"Bayangin kamu mau bikin jembatan. Tinggal taruh dua batang bambu di parit, beres, kan?"* — maskot menaruh bambu + rumah kampung.
2. `02` (5 dtk) — **Masalah 1** (`3/4 dekat parit`, `warna: 'merah'`): motor lewat, bambu patah dua, motor nyemplung + cipratan (`crack`, `splash`).
3. `03` (6 dtk) — **Transisi + Analogi 1** (`close-up penggaris`, `warna: 'biru'`): dibuka tepat dengan `Oke, *sini gue jelasin*.` saat cut ke close-up maskot menekuk penggaris tidur vs berdiri (`switch`).
4. `04` (5 dtk) — **Solusi 1** (`close-up profil I`, `warna: 'biru'`): balok baja melebar atas-bawah jadi huruf `I` (*gelagar*, `clank`).
5. `05` (6 dtk) — **Masalah 2** (`3/4 cutaway lumpur`, `warna: 'merah'`): bentang sungai lebar + pilar beton ambles miring di dasar lumpur (`rumble`, `crack`).
6. `06` (6 dtk) — **Solusi 2** (`3/4 cutaway lumpur`, `warna: 'biru'`): tiang pancang menembus lumpur sampai tanah keras, pilar tegak lagi (`clank`).
7. `07` (6 dtk) — **Masalah 3** (`3/4 selat + kapal`, `warna: 'merah'`): kapal kontainer besar terhalang pilar tengah (`rumble`).
8. `08` (6 dtk) — **Solusi 3** (`3/4 selat kabel`, `warna: 'biru'`): pilar hilang, dua menara tinggi + kabel miring seimbang menahan dek, kapal melaju mulus (`clank`).
9. `09` (5 dtk) — **Payoff, Kesimpulan & CTA** (`hero payoff 3/4`, `warna: 'hijau'`): kamera orbit/pull-back siang–sore memperlihatkan mobil melaju lancar di dek dan kapal lewat di bawah menara (`ding`) + kesimpulan singkat + *"Selamat, sekarang kamu paham cara kerja jembatan. Besok mau bikin apa?"*.

### B. Mode Panjang Opsional: 16 Shot (~90 Detik)

1. `01` (4 dtk) — **Mulai** (`3/4 parit`): 2 bambu di parit sawah + rumah kampung + maskot.
2. `02` (5 dtk) — **Masalah** (`3/4 dekat parit`): motor lewat, bambu patah 2, motor nyemplung + cipratan (`crack`, `splash`).
3. `03` (5 dtk) — **Analogi** (`close-up penggaris`): maskot tekuk penggaris tidur (melengkung) vs berdiri (kaku).
4. `04` (5 dtk) — **Solusi** (`close-up profil I`): balok baja menghadap kamera, atas-bawah melebar jadi huruf `I` (`clank`).
5. `05` (5 dtk) — **Masalah** (`3/4 sungai lebar`): bentang melebar, gelagar melendut kena berat sendiri (`rumble`).
6. `06` (5 dtk) — **Solusi** (`3/4 sungai`): pilar beton didirikan di tengah sungai (`clank`).
7. `07` (6 dtk) — **Masalah** (`3/4 cutaway lumpur`): dasar sungai lumpur, pilar ambles miring, dek patah (`rumble`, `crack`).
8. `08` (6 dtk) — **Solusi** (`3/4 cutaway lumpur`): tiang pancang menembus lumpur sampai tanah keras (`clank`, `ding`).
9. `09` (5 dtk) — **Masalah** (`3/4 selat + pilar`): kapal kontainer besar melaju mendekati pilar tengah (`womp`).
10. `10` (6 dtk) — **Solusi** (`3/4 selat lebar`): pilar hilang, 2 menara tinggi + kabel miring muncul, kapal lewat mulus (`clank`).
11. `11` (6 dtk) — **Masalah** (`3/4 selat penuh mobil`): mobil melaju padat, kabel dalam menyala kuning, menara ketarik miring (`rumble`).
12. `12` (5 dtk) — **Solusi** (`3/4 selat`): kabel belakang muncul menyeimbangkan tarikan ala Suramadu (`clank`, `ding`).
13. `13` (5 dtk) — **Masalah** (`close-up siar muai`): siang terik, baja memuai, ujung retak (`crack`).
14. `14` (5 dtk) — **Solusi** (`close-up siar muai`): celah bergigi merenggang-merapat + bantalan karet (`clank`).
15. `15` (6 dtk) — **Masalah -> Solusi** (`3/4 angin`): angin kencang memuntir dek + maskot oleng (`wind`) -> rangka pengaku segitiga mengunci (`clank`).
16. `16` (6 dtk) — **Payoff & Kesimpulan** (`hero payoff 3/4`): kamera pull-back/orbit memperlihatkan jembatan kokoh dilalui mobil dan kapal (`ding`) + kesimpulan singkat + CTA terbuka.

## 4. Checklist Visual Gate (`3d:uji`) Sebelum Render Penuh

- [ ] Tidak ada adegan permukaan yang didominasi blok abu-abu polos di bawah layar.
- [ ] Aset `.glb` (maskot, kendaraan, kapal, rumah, pohon) tampak utuh dengan margin aman 10–12% dan tidak terpotong tepi layar.
- [ ] Dinding interior/cutaway memakai warna terang bersih (bukan abu tua kusam) dan objek utama memiliki detail sekunder (panel, trim, baut, pipa, atau meteran).
- [ ] Analogi (penggaris, huruf `I`, siar muai) terbaca langsung tanpa mendengar suara.
- [ ] Header `• MASALAH` hanya muncul di scene kegagalan, `• SOLUSI` di scene solusi, `• SELESAI` di penutup.
- [ ] Semua `callout` kontras tinggi dan garis penunjuknya mengenai objek 3D yang tepat.
- [ ] **Kesesuaian Aktor–Verba:** Baca narasi tiap shot sambil memeriksa sel `scene-NN-uji.jpg`; aktor (`maskot`, kendaraan, angin, air) benar-benar melakukan kata kerja di narasi, bukan berdiri pasif di pinggir jalan.
- [ ] **Orientasi & Kontak Fisik:** Aktor menghadap ke target (bukan membelakangi) dan tangan/kaki/roda menyentuh objek target tanpa celah jauh atau tembus badan.
- [ ] **Perubahan Pose Antar-Frame:** Sel sebelum vs sesudah kata pemicu `di` memperlihatkan perubahan pose/posisi yang jelas (inspeksi frame PNG di `out/3d/<slug>/scene-NN/` bila sel `216px` kurang detail).
- [ ] **Pratinjau Thumbnail (`<nama>-uji.png`):** Cek ruang langit atas 0%–28% bebas dari puncak subjek utama dan komposisi 3/4 terbaca dalam 1 detik.
- [ ] **Bebas Koplanar / *Z-Fighting*:** Periksa batas tepi tanah–rumput (`blok_tebing()`), jalan–dek, dan pertemuan dua blok air (`BLENDED`) pada beberapa frame berurutan agar tidak muncul kedipan acak yang sering terlewat di sampling `frame_step=15`.
