# Analisa video referensi seri 3D

Tujuan: mengukur apa yang sudah bisa dibuat skill `video-seri-3d` + engine Blender, dan apa yang perlu dibangun.

Label: ✅ sudah bisa · 🟡 engine mendukung, perlu set/aset/efek baru · ❌ perlu fitur engine baru.

## 1. howcome — "Kalau Tersesat di Hutan, Bisa Bikin Rumah Pohon?"

- Link: https://www.youtube.com/shorts/mMLtDfoQg_g (@howcomeidyt), 96 detik.
- Dianalisa: 2026-12-12.

**Struktur.** Narasi "kamu" POV. Dibuka dengan 2 kegagalan (neduh di bawah pohon tetap tembus hujan, manjat pohon kecil dahannya patah). Lalu langkah yang benar: pohon sehat dan besar, gelagar dibaut (bukan dipaku rapat, karena luka rapat bikin batang mati), penyangga miring, susun papan, celah di sekeliling batang (batang terus membesar sampai lantai bisa retak), dinding, atap, tangga. Selingan lucu: "kebetulan di tas ada gergaji", "di tas ada kulkas". Penutup: rumah pohon jadi di tengah hujan + pancingan episode berikutnya ("habis ini mau kita bongkar"). Deskripsi memuat sumber.

**Overlay.** Minim: subtitle 1–2 kata putih tebal di tengah layar, label kecil "Rumah pohon" di akhir. Tanpa judul hook, header fase, atau callout. Easter egg merek "HOWCOME" di kulkas dan lantai.

| Elemen | Status | Catatan |
|---|---|---|
| Narasi POV "kamu", Wrong Turn, 96 detik | ✅ | `formatHook: pov`, Wrong Turn, Extended Domino 80–110 dtk |
| Bangun bertahap | ✅ | Progres Kumulatif, Master World |
| Hujan | ✅ | `hujan`, `tetes_meresap` |
| Potongan batang + baut | 🟡 | `potong_cutaway` ada; perlu tekstur cincin kayu + model baut |
| Batang membesar, lantai retak | 🟡 | Perlu efek tumbuh + retak |
| Teks merek di properti | ✅ | `teks_3d`, `papan_merek` |
| Gergaji, palu, kotak perkakas, tangga | 🟡 | Kulkas sudah ada di set lain |
| Subtitle aktif di tengah | ✅ | `gayaSubtitle: 'aktif'` |
| Karakter manusia proporsi realis | ❌ | Maskot/warga 45 tulang berproporsi kartun |
| Animasi panjat, palu, gergaji, berbaring, berlutut, bersandar | ❌ | Baru ada 19 aksi `maskot_*` |
| Visual semi-realis (PBR kulit kayu, hutan rapat, god rays, basah) | ❌ | Gap terbesar; kita `anime`/`stylized` low-poly |

## Biaya render kalau meniru visual semi-realis

Diukur 2026-12-12 di PC ini: GPU GTX 1660 Super 6 GB (tanpa RT core).

- Sekarang (`lookdev: anime`, raytracing mati, ±16 sampel): bikin-jembatan scene-03 = 311 frame dalam 132 dtk, **±0,4 dtk/frame**, satu video ±30 menit.
- Perkiraan (belum diukur):

| Tingkat | Per frame | Satu video |
|---|---|---|
| Semi-realis ringan (PBR 1K–2K, instancing hutan, kabut tipis, god rays palsu, raytracing mati) | ~1–1,5 dtk | ~1–1,5 jam |
| Semi-realis penuh (raytracing, volumetrik asli, 32–64 sampel, vegetasi rapat) | ~3–8 dtk | ~2,5–6 jam |
| Cycles | 30–120 dtk | tidak realistis |

Risiko lain: VRAM 6 GB bisa crash dengan tekstur besar (batasi 2K, pakai instancing dan foliage card), render uji ikut lambat, repo membengkak oleh pustaka tekstur.

Saran: target **semi-realis ringan** di GPU ini. Buktikan dulu dengan satu adegan uji (hutan + pohon + karakter) dan ukur dtk/frame serta VRAM sebelum memutuskan.

## 2. Kalau Boleh Tau — "Bendungan Segede Ini, Kok Nggak Jebol?"

- Link: https://www.youtube.com/shorts/TxrwGkgjoQI (@KalauBolehTau), 143 detik.
- Dianalisa: 2026-12-12. Channel yang sama sudah dibedah di `docs/analisa-kalau-boleh-tau.md` (stadion & jembatan); seri 3D kita memang meniru format ini. Topiknya sama dengan video kita `bikin-bendungan` (dirender 2026-12-01, sebelum upgrade look-dev 2026-12-09).

**Struktur.** "Bikin bendungan dari nol", POV "kamu", sekitar 9 putaran MASALAH → SOLUSI: tumpuk batu di kali + kincir + dinamo → air lolos lewat celah → isi semen jadi beton → beton kebawa arus → kali dibelokkan lewat terowongan, lalu cor → bagian bawah kedorong (makin dalam makin kuat) → tebal & melengkung → rembes lewat tebing → tirai injeksi → bendungan raksasa → beton panas retak (125 tahun dingin) → cor per kotak + pipa dingin → meluap → pelimpah → kincir kekecilan → pipa ke turbin → turbin & generator → "kayak di Hoover Dam" → ajakan komentar "mau bikin apa?". Deskripsi panjang berisi angka dan penjelasan.

**Overlay.** Header kiri atas: label kecil (`• BIKIN BENDUNGAN DARI NOL`, `• MASALAH`, `• SOLUSI`, `• SELESAI`) + judul 2–3 kata dengan satu kata disorot kotak biru. Subtitle active-word di tengah dengan kotak biru. Ikon ⏩ untuk lompatan waktu. Pengukur kedalaman/air vertikal di kiri saat bahas tekanan.

**Visual.** Low-poly bertekstur matte: tanah pasir berbintik, tebing berlapis, batu bersegi, batuan voronoi di potongan tanah, beton dengan garis panel dan noda, air bergaris dengan buih. Banyak potongan melintang 2.5D (panah tekanan putih/biru/merah, garis putus-putus tirai injeksi, gradasi panas di dalam beton). Kamera lebar ala drone untuk skala raksasa, plus close-up tangan maskot.

| Elemen | Status | Catatan |
|---|---|---|
| Format "bikin dari nol", POV, MASALAH/SOLUSI berantai | ✅ | Inti skill seri 3D (domino, Delayed Title Payoff) |
| Maskot kecil, aksi tumpuk/dorong/tunjuk | ✅ | `maskot_*` |
| Header fase + kata disorot, subtitle active-word | ✅ | HeaderFase, `gayaSubtitle: 'aktif'` |
| Air, banjir, luap, pipa, turbin, hujan | ✅ | `air_banjir_naik`, `fluida_pipa`, `hujan`, set `bendungan_nol` & `plta_nol` |
| Panah tekanan, cutaway tanah | ✅ | `aliran_panah`, `panah_gaya`, `potong_cutaway` |
| Gradasi panas di dalam beton | 🟡 | Ada `gelombang_panas`; perlu varian heatmap di permukaan potongan |
| Garis putus-putus tirai injeksi, batuan voronoi | 🟡 | Perlu material/garis baru |
| Pengukur kedalaman, ikon ⏩ lompat waktu | 🟡 | Overlay Remotion kecil, belum ada |
| Durasi 143 dtk, ~9 putaran | ❌ (aturan) | Validator membatasi seri 45–110 dtk (`scripts/lib/explainer-cek/narasi.mjs:201`) |
| Look tekstur matte (pasir berbintik, tebing berlapis, beton panel, air bergaris) | 🟡 | Pustaka `bahan_*` sudah ada (`bahan_tanah_lapis`, `bahan_beton`, `bahan_air`, `bahan_batu_lumut`), tapi render kita masih lebih flat dan saturasi tinggi (`anime`). Perlu preset look-dev "matte" + palet lebih kalem |
| Biaya render | ✅ | Tetap low-poly; tekstur prosedural ringan, perkiraan masih di ±0,4–0,6 dtk/frame |
