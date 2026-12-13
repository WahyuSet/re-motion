# Video Short Seri 3D — Blender + Remotion

Video short 9:16 (1080×1920, 30fps) seri 3D: klip dirender di Blender EEVEE (3D Stylized Diorama, Soft-PBR), lalu diberi overlay Remotion: hook 2 baris di frame 0, header fase per babak, callout, subtitle active-word, SFX fisika, BGM dengan ducking, dan thumbnail full-bleed 3D.

Panduan lengkap (juga dipakai AI agent sebagai skill): [.claude/skills/video-seri-3d/SKILL.md](.claude/skills/video-seri-3d/SKILL.md).

## Perintah

```bash
npm run dev        # Remotion Studio (preview + edit live) di http://localhost:3000
npm run typecheck  # cek TypeScript
```

## Alur kerja video seri 3D

| Langkah | Perintah | Hasil |
|---|---|---|
| 1. Naskah | tulis `src/explainer/data/<slug>.ts` (`mode: 'seri'`), daftarkan di `src/explainer/daftar.ts` | |
| 2. Teks TTS | `npm run narasi -- <slug>` | `narasi/<slug>/naskah-full.txt` |
| 3. Validasi naskah | `npm run cek:explainer -- <slug> --pra-render` | daftar error + cara memperbaiki |
| 4. Potong VO | `npm run potong-narasi -- <slug> "<audio.wav>"` | `public/audio/<slug>/NN.wav` + `kata.json` |
| 5. Set & katalog 3D | set Python di `scripts/blender/set/`, daftar di `scripts/blender/katalog.json`, lalu `npm run 3d:katalog` | `referensi/katalog.md` skill diperbarui |
| 6. Rencana klip | tulis `src/explainer/data/<slug>.3d.json`, lalu `npm run cek:3d -- <slug>` | 0 error, 0 peringatan |
| 7. Uji & render klip | `npm run 3d:uji -- <slug>` lalu `npm run 3d:render -- <slug>` | `public/klip/<slug>/scene-NN.mp4` |
| 8. Render & paket | `npm run render:final -- <slug>` lalu `npm run paket -- <slug>` | `out/<slug>.mp4` + paket upload YouTube |
| 9. Cek frame | `npm run cek-frame -- <slug>` | `out/cek/<slug>-lembar.jpg` |

## Uji

```bash
node --test tests/          # unit test validator, aturan 3D, dan skill
npm run uji -- --simpan     # SEBELUM mengubah engine: simpan frame acuan ke out/baseline/
npm run uji                 # SETELAH mengubah engine: bandingkan pixel, harus "0 pixel beda"
```

## Struktur

```
scripts/
  3d/                 cek, katalog, dan render klip 3D (cek:3d, 3d:katalog, 3d:uji, 3d:render)
  blender/            set Python, aset, look-dev, dan katalog.json
  blender.mjs         render klip Blender headless dari rencana JSON
  cek-explainer.mjs   validasi naskah (narasi, hook, layout, skema)
  narasi.mjs          ekspor naskah narasi untuk TTS
  potong-narasi.mjs   potong VO utuh jadi audio per scene + kata.json (faster-whisper)
  buat-sfx-explainer.mjs  sintesis SFX ke public/sfx/
  render.mjs          render --preview dan --final (-14 LUFS + versi 720p)
  paket-youtube.mjs   paket upload: thumbnail, judul, deskripsi, tags, subtitle SRT
  cek-frame.mjs       lembar kontak frame kunci tiap scene
  storyboard.mjs      storyboard per scene sebelum render
  uji-regresi.mjs     uji regresi pixel setelah engine diubah
src/
  explainer/          engine overlay (ExplainerVideo, Stage, thumbnail) + data/ naskah video
  lib/ components/    timing kata, narasi, area aman, SFX, transisi
public/
  klip/ audio/ sfx/ music/ latar/
```

Engine `src/explainer/` juga masih menjalankan video explainer 2D cutout (skill `video-explainer`).
