# Desain Singkat: Upgrade Visual Maskot 3D Gaya Anime Jepang

Tanggal: 2026-12-05
Ukuran pekerjaan: Perubahan kecil (2 script builder + regenerasi `assets/3d/maskot.glb` + verifikasi uji & render turntable).

## 1. Tujuan & Alasan
Memperbarui tampilan visual [maskot.glb](file:///g:/Project/remotion/assets/3d/maskot.glb) agar tidak lagi terlihat datar seperti tekstur cat di atas mesh polos Kenney, melainkan punya bentuk wajah anime Jepang yang bersih, rambut 3D bervolume yang ketangkap *Fine Line Art* Soft-Anime, dan outfit kasual minimalis yang rapi seperti referensi gaya pengguna.

## 2. Ruang Lingkup
- **Goals:**
  - Kepala 3D baru bergaya anime Jepang (dagu lebih tirus/oval halus, hidung 3D mungil, telinga 3D rapi, permukaan halus) yang beda karakter dari wajah referensi Pixar.
  - Rambut 3D berlapis dan bervolume (gaya cowok anime kasual: volume atas disisir lembut, poni ringan/side-swept, sisi samping & belakang rapi) berwarna cokelat tua/gelap.
  - Ekspresi wajah bergaya anime Jepang pada tekstur SVG (mata anime berkarakter dengan garis bulu mata atas, iris gelap + highlight bersih, alis rapi, senyum hangat natural).
  - Outfit kasual minimalis ala referensi: kaus oblong lengan pendek abu-hangat polos, celana panjang lurus charcoal, sneakers low-top putih-abu bertali dengan sol gelap.
  - Menjaga 100% kompatibilitas dengan seluruh episode dan 14 helper di [maskot.py](file:///g:/Project/remotion/scripts/blender/aset/maskot.py).
- **Non-Goals:**
  - Tidak mengubah bodi rig 45-tulang, tidak menambah/mengubah 6 klip NLA (`Idle`, `Walk`, `Run`, `Jump`, `Crouch`, `Death`), dan tidak mengubah fallback blocky `bangun_maskot()`.
  - Tidak membuat rig ekspresi wajah/blink terpisah (ekspresi tetap statis bersih seperti kontrak engine sekarang).
  - Tidak memodifikasi episode lama (semua episode otomatis memakai `maskot.glb` terbaru saat dirender ulang).
- **Anti-Goals:**
  - Wajah tidak boleh menjiplak wajah bergaya Pixar dari gambar referensi.
  - Tidak boleh ada celah leher saat kepala menoleh/mendongak (`maskot_lihat`, `maskot_angguk`).
  - Tidak boleh bikin render lambat (poligon tetap ringan, ramah batch `3d:uji` dan `AnimeLineArt`).

## 3. Batasan Teknis (Constraints)
- Wajib lolos penuh [maskot.test.mjs](file:///g:/Project/remotion/tests/3d/maskot.test.mjs):
  - Jumlah tulang tepat `45`, 6 aksi NLA utuh (`idle`, `walk`, `run`, `jump`, `crouch`, `death`).
  - Tinggi pose Idle di `1.68..1.80 m` (target `1.74 m`), lebar tidak terjebak T-pose (`dx < 1.0`), alas `min_z ~ 0.0`.
  - Mesh tunggal (semua geometri baru di-join ke mesh utama bertulang) dengan `materials[0]` tetap memakai node `TEX_IMAGE` ter-pack di dalam GLB.
- Harus tampak bersih di mode `lookdev: "anime"` (`_konversi_bahan_soft_anime` + Grease Pencil `AnimeLineArt`) maupun `stylized`.

## 4. Pendekatan yang Dipertimbangkan
1. **Opsi 1 (Dipilih): Ganti Kepala Anime 3D + Rambut 3D Berlapis di Atas Badan Rig 45-Tulang Eksisting**
   - *Trade-off:* Lipatan kain dan jari badan tetap low-poly stylized ala Kenney, tetapi siluet kepala dan rambut anime 3D langsung naik kelas, 100% prosedural lewat kode, cepat dirender, dan aman terhadap seluruh test & helper.
2. **Opsi 2: Sculpt Ringan Kepala Kenney + Rambut 3D + Tekstur Anime**
   - *Trade-off:* Paling ringan dan aman dari distorsi UV, tetapi profil samping kepala masih terasa bulat khas Kenney.
3. **Opsi 3: Import Model Anime Eksternal (VRoid `.vrm`/`.glb`) + Retarget Rig**
   - *Trade-off:* Detail anatomi dan kain paling tinggi, tetapi butuh aset eksternal, poligon berat untuk render + *Line Art*, dan kompleksitas retargeting 45-tulang tinggi.

Alasan pilihan: Opsi 1 dipilih pengguna karena memberi perubahan visual paling terasa pada wajah, rambut, dan outfit dengan biaya render rendah dan zero breaking change ke engine.

## 5. Keputusan Pengguna vs Keputusan Builder
- **Diputuskan pengguna:**
  - Target perbaikan: bentuk wajah, style rambut, dan outfit.
  - Referensi proporsi & gaya rambut/outfit dari gambar kasual minimalis, tetapi wajah diganti ke gaya anime Jepang (tidak sama dengan wajah referensi).
  - Pendekatan build: Opsi 1.
- **Keputusan builder (boleh dikoreksi sebelum eksekusi):**
  - **Palet warna default:** kulit hangat cerah khas anime (`#F8C9B0`), rambut cokelat-espresso gelap (`#2A2120`), kaus abu hangat (`#AAA59F`), celana charcoal (`#4A494D`), sneakers putih-abu (`#E6E8EC`) bersol gelap (`#32363C`).
  - **Struktur mesh & material:** kepala anime 3D (dagu oval-V lembut, hidung 3D mungil, telinga 3D) memakai UV depan rapi ke area wajah di `materials[0]` (`skin`, 1024x1024 PNG ter-pack), sedangkan rambut 3D berlapis memakai material slot kedua (`rambut`, matte-satin gelap) yang di-skin 100% ke tulang `Head` dan di-join ke mesh utama.
  - **Verifikasi visual:** selain lolos `tests/3d/maskot.test.mjs`, render 4 sudut turntable (depan, 3/4 kiri, samping, belakang) dengan mode `lookdev: "anime"` (`terapkan_panggung_anime`) agar pengguna bisa inspeksi langsung hasil akhir sebelum dipakai produksi.

## 6. Yang Diserahkan ke Implementasi
- Geometri eksak kurva rahang, hidung, telinga, dan susunan helaian rambut 3D di [bangun-maskot.py](file:///g:/Project/remotion/scripts/blender/bangun-maskot.py).
- Layout SVG mata anime, alis, mulut, kerah kaus lengan pendek, lipatan celana, dan detail tali sneakers di [buat-skin-maskot.mjs](file:///g:/Project/remotion/scripts/blender/buat-skin-maskot.mjs).
