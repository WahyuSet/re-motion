// Render klip 3D. Pakai: npm run 3d:uji -- <slug>     lembar kontak + pratinjau thumbnail resolusi kecil
//                        npm run 3d:render -- <slug>  klip penuh, klip yang tidak berubah dilewati
//                        npm run 3d:render -- <slug> --paksa
// Opsi:  --scene 3,8   hanya scene itu (gambar/thumbnail dilewati)
//        --sekilas     (dengan 3d:uji) 3 frame per scene: awal, tengah, akhir, untuk coba framing cepat
// 3d:uji juga melewati scene yang rencana & file Blender-nya tidak berubah sejak uji terakhir (--paksa untuk ulang).
import {execFile} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {promisify} from 'node:util';
import sharp from 'sharp';
import {cek3d} from './cek.mjs';
import {bukaSesiBlender, cariBlender} from './lib/blender.mjs';
import {bacaLock, hashRencana, KANVAS, muatKonteks, namaKlip, rencanaGambar, rencanaKlip, tulisLock} from './lib/rencana.mjs';

const execFileAsync = promisify(execFile);
const LEBAR_SEL = 216;
const KOLOM = 6;

const encodeAsli = (folder, mp4, fps) =>
  execFileAsync('ffmpeg', [
    '-y',
    '-loglevel',
    'error',
    '-framerate',
    String(fps),
    '-start_number',
    '0',
    '-i',
    path.join(folder, '%05d.png'),
    '-c:v',
    'libx264',
    '-preset',
    'fast',
    '-pix_fmt',
    'yuv420p',
    '-crf',
    '18',
    mp4,
  ]);

const potongPngAsli = async (src, dst) => {
  fs.mkdirSync(path.dirname(dst), {recursive: true});
  await sharp(src).trim().png().toFile(dst);
};

const salinAsli = (src, dst) => {
  fs.mkdirSync(path.dirname(dst), {recursive: true});
  fs.copyFileSync(src, dst);
};

export const gambarUjiAsli = (src, dst) => {
  fs.mkdirSync(path.dirname(dst), {recursive: true});
  fs.copyFileSync(src, dst);
};

/** Tiap frame diberi persegi zona_subjek, supaya subjek yang keluar area langsung terlihat. */
export const lembarUjiAsli = async (folder, jpg, [kiri, atas, kanan, bawah]) => {
  const tinggiSel = Math.round((LEBAR_SEL * KANVAS.tinggi) / KANVAS.lebar);
  const persegi = Buffer.from(
    `<svg width="${LEBAR_SEL}" height="${tinggiSel}"><rect x="${(kiri / 100) * LEBAR_SEL}" y="${(atas / 100) * tinggiSel}" width="${((kanan - kiri) / 100) * LEBAR_SEL}" height="${((bawah - atas) / 100) * tinggiSel}" fill="none" stroke="#ff00aa" stroke-width="2"/></svg>`,
  );
  const frame = fs.readdirSync(folder).filter((f) => f.endsWith('.png')).sort();
  const sel = await Promise.all(
    frame.map((f) => sharp(path.join(folder, f)).resize(LEBAR_SEL, tinggiSel).composite([{input: persegi}]).png().toBuffer()),
  );
  const kolom = Math.min(KOLOM, sel.length);
  await sharp({create: {width: kolom * (LEBAR_SEL + 4), height: Math.ceil(sel.length / kolom) * (tinggiSel + 4), channels: 3, background: '#ffffff'}})
    .composite(sel.map((input, i) => ({input, left: (i % kolom) * (LEBAR_SEL + 4), top: Math.floor(i / kolom) * (tinggiSel + 4)})))
    .jpeg()
    .toFile(jpg);
};

export const buatAlat = (blender) => {
  let sesi = null;
  return {
    root: '.',
    konteks: muatKonteks,
    cek: cek3d,
    hash: hashRencana,
    render: (rencanaFile, folderFrame, uji) => {
      sesi ??= bukaSesiBlender({blender});
      return sesi.render(rencanaFile, folderFrame, uji);
    },
    tutup: async () => {
      if (!sesi) return;
      const s = sesi;
      sesi = null;
      await s.tutup();
    },
    encode: encodeAsli,
    potongPng: potongPngAsli,
    lembarUji: lembarUjiAsli,
    gambarUji: gambarUjiAsli,
    salin: salinAsli,
  };
};

const fileFrame = (folder) => fs.readdirSync(folder).filter((f) => f.endsWith('.png')).sort();

export const jalankanRender = async (slug, {uji = false, paksa = false, scene = null, sekilas = false} = {}, alat) => {
  const {errors} = await alat.cek(slug, {pasang: false});
  if (errors.length) throw new Error(`Render ditolak, cek:3d masih punya error:\n${errors.join('\n')}`);

  const ktx = await alat.konteks(slug);
  const dirData = path.join(alat.root, 'src/explainer/data');
  const dirOut = path.join(alat.root, 'out/3d', slug);
  fs.mkdirSync(dirOut, {recursive: true});
  const lock = bacaLock(slug, dirData) ?? {versi: 1, klip: {}, gambar: {}};
  // Sidik uji disimpan terpisah dari lock render penuh, di out/ (bukan di src/).
  const fileLockUji = path.join(dirOut, 'uji.lock.json');
  const lockUji = uji && fs.existsSync(fileLockUji) ? JSON.parse(fs.readFileSync(fileLockUji, 'utf8')) : {};
  const pilihScene = scene?.length ? new Set(scene) : null;
  if (pilihScene) {
    const ada = new Set(ktx.data.klip.map((k) => k.scene));
    const hilang = [...pilihScene].filter((n) => !ada.has(n));
    if (hilang.length) throw new Error(`Scene ${hilang.join(', ')} tidak ada di ${slug}.3d.json.`);
  }
  const hasil = {dirender: 0, dilewati: 0};
  const peringatanUji = [];
  const ulang = `npm run ${uji ? '3d:uji' : '3d:render'} -- ${slug}`;

  const renderSatu = async (nama, rencana) => {
    const rencanaFile = path.join(dirOut, `${nama}.json`);
    const folder = path.join(dirOut, nama);
    fs.writeFileSync(rencanaFile, `${JSON.stringify(rencana, null, 2)}\n`);
    fs.rmSync(folder, {recursive: true, force: true});
    const r = await alat.render(rencanaFile, folder, uji);
    if (r.status !== 0) throw new Error(`Render ${nama} gagal (kode ${r.status}).\n${r.ekor}\nUlangi: ${ulang}`);
    for (const p of r.peringatan ?? []) peringatanUji.push(`${nama}: ${p}`);
    const frame = fs.existsSync(folder) ? fileFrame(folder) : [];
    if (!uji && frame.length !== rencana.frame_akhir) {
      throw new Error(`Render ${nama} hanya menghasilkan ${frame.length} dari ${rencana.frame_akhir} frame.\nUlangi: ${ulang}`);
    }
    return {folder, frame};
  };

  const lewati = (hash, tersimpan, tujuan) => !paksa && tersimpan === hash && fs.existsSync(tujuan);
  let tugasEncode = null;
  const selesaikanEncode = async () => {
    if (!tugasEncode) return;
    const t = tugasEncode;
    tugasEncode = null;
    await t;
  };

  try {
    for (const entri of ktx.data.klip) {
      if (pilihScene && !pilihScene.has(entri.scene)) continue;
      const nama = namaKlip(entri.scene);
      const rencana = rencanaKlip(ktx, entri);
      const hash = alat.hash(rencana);
      const tujuan = path.join(alat.root, 'public/klip', slug, `${nama}.mp4`);
      if (!uji && lewati(hash, lock.klip[entri.scene], tujuan)) {
        hasil.dilewati++;
        continue;
      }
      const cam = ktx.katalog.set[entri.set].kamera[entri.kamera];
      const rencanaTulis = uji
        ? {
            ...rencana,
            ...(cam.zona_subjek ? {zona_subjek: cam.zona_subjek} : {}),
            gerak: rencana.gerak.map((g) => {
              const sumber = (entri.gerak ?? []).find((x) => x.jenis === g.jenis);
              const f = sumber?.fokus ?? ktx.katalog.set[entri.set].gerak[g.jenis]?.fokus;
              return f ? {...g, fokus: Array.isArray(f) ? f : [f]} : g;
            }),
            ...(sekilas ? {sekilas: true} : {}),
          }
        : rencana;
      if (uji) {
        const jpg = path.join(dirOut, `${nama}-uji.jpg`);
        const hashUji = alat.hash(rencanaTulis);
        const lama = lockUji[entri.scene];
        if (!paksa && lama?.hash === hashUji && fs.existsSync(jpg)) {
          hasil.dilewati++;
          for (const p of lama.peringatan ?? []) peringatanUji.push(`${nama}: ${p}`);
          continue;
        }
        const sebelum = peringatanUji.length;
        const {folder} = await renderSatu(nama, rencanaTulis);
        hasil.dirender++;
        await alat.lembarUji(folder, jpg, cam.zona_subjek);
        lockUji[entri.scene] = {hash: hashUji, peringatan: peringatanUji.slice(sebelum).map((p) => p.slice(nama.length + 2))};
        fs.writeFileSync(fileLockUji, `${JSON.stringify(lockUji, null, 2)}\n`);
        continue;
      }
      const {folder} = await renderSatu(nama, rencanaTulis);
      hasil.dirender++;
      await selesaikanEncode();
      const mp4 = path.join(dirOut, `${nama}.mp4`);
      // Jalankan encode & simpan lock sambil klip berikutnya dirender oleh Blender.
      tugasEncode = (async () => {
        await alat.encode(folder, mp4, rencana.fps);
        await alat.salin(mp4, tujuan);
        lock.klip[entri.scene] = hash;
        tulisLock(slug, lock, dirData);
      })();
    }

    await selesaikanEncode();

    for (const entri of pilihScene ? [] : (ktx.data.gambar ?? [])) {
      const rencana = rencanaGambar(ktx, entri);
      const hash = alat.hash(rencana);
      const folderTujuan = entri.penuh ? 'public/latar' : 'public/props';
      const tujuan = path.join(alat.root, folderTujuan, `${entri.nama}.png`);
      if (!uji && lewati(hash, lock.gambar[entri.nama], tujuan)) {
        hasil.dilewati++;
        continue;
      }
      const {folder, frame} = await renderSatu(entri.nama, rencana);
      hasil.dirender++;
      const sumber = path.join(folder, frame[frame.length - 1]);
      if (uji) {
        await (alat.gambarUji ?? gambarUjiAsli)(sumber, path.join(dirOut, `${entri.nama}-uji.png`));
        continue;
      }
      if (entri.penuh) {
        await alat.salin(sumber, tujuan);
      } else {
        await alat.potongPng(sumber, tujuan);
      }
      lock.gambar[entri.nama] = hash;
      tulisLock(slug, lock, dirData);
    }
    if (peringatanUji.length) hasil.peringatan = peringatanUji;
    return hasil;
  } catch (err) {
    await selesaikanEncode().catch(() => {});
    throw err;
  } finally {
    await alat.tutup?.();
  }
};

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);

if (isMain) {
  const args = process.argv.slice(2);
  const uji = args.includes('--uji');
  const iScene = args.indexOf('--scene');
  const scene = iScene >= 0 ? String(args[iScene + 1] ?? '').split(',').map(Number).filter(Number.isInteger) : null;
  const slug = args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--scene');
  if (!slug || (iScene >= 0 && !scene.length)) {
    console.error('Pakai: npm run 3d:uji -- <slug> [--scene 3,8] [--sekilas]  atau  npm run 3d:render -- <slug> [--scene 3,8] [--paksa]');
    process.exit(1);
  }
  const blender = cariBlender();
  if (!blender) {
    console.error('✗ Blender tidak ditemukan. Pasang dengan: winget install BlenderFoundation.Blender, atau isi env BLENDER.');
    process.exit(1);
  }
  try {
    const hasil = await jalankanRender(slug, {uji, paksa: args.includes('--paksa'), scene, sekilas: args.includes('--sekilas')}, buatAlat(blender));
    console.log(`✓ ${hasil.dirender} dirender, ${hasil.dilewati} dilewati.`);
    for (const p of hasil.peringatan ?? []) {
      const fix = p.includes('fokus gerak')
        ? 'Arahkan jalur kamera (pan/tilt/whip) ke objek fokus saat gerak berjalan, perbesar/dekatkan framing, atau pecah jadi 2 shot.'
        : 'Geser posisi/jalur kamera atau pindahkan kabel/prop agar lensa bersih dari halangan dekat.';
      console.log(`  ⚠ ${p} → PERBAIKI: ${fix}`);
    }
    if (uji) {
      console.log(`Lihat lembar kontak: out/3d/${slug}/scene-NN-uji.jpg dan pratinjau gambar: out/3d/${slug}/<nama>-uji.png.`);
    } else {
      const {data} = await muatKonteks(slug);
      for (const {scene} of data.klip) console.log(`scene ${scene}: latarVideo: 'klip/${slug}/${namaKlip(scene)}.mp4'`);
    }
  } catch (e) {
    console.error(`✗ ${e.message}`);
    process.exit(1);
  }
}
