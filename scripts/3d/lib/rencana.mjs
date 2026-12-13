// Gabungkan <slug>.3d.json, katalog, dan waktu kata menjadi rencana jadi. Hanya rencana jadi yang dibaca Python.
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import {muatUkuran} from '../../lib/explainer-cek/kotak.mjs';
import {loadScript} from '../../lib/load-script.mjs';
import {isiLengkap, muatKatalog} from './katalog.mjs';
import {cariKata, durasiScene, kataScene, muatKataJson, muatModulWaktu} from './waktu.mjs';

export const KANVAS = {fps: 30, lebar: 1080, tinggi: 1920};
/** Nilai `lookdev` yang boleh ditulis di <slug>.3d.json untuk menimpa look set ber-lookdev anime. */
export const LOOKDEV_VIDEO = ['anime', 'matte'];
/** Frame tambahan di akhir klip, supaya klip tidak habis sebelum scene berganti. */
export const CADANGAN_FRAME = 15;

const DIR_DATA = 'src/explainer/data';
const DIR_BLENDER = 'scripts/blender';

export const namaKlip = (scene) => `scene-${String(scene).padStart(2, '0')}`;

export const fileData = (slug, dir = DIR_DATA) => ({
  json: path.join(dir, `${slug}.3d.json`),
  lock: path.join(dir, `${slug}.3d.lock.json`),
});

export const bacaLock = (slug, dir = DIR_DATA) => {
  const {lock} = fileData(slug, dir);
  return fs.existsSync(lock) ? JSON.parse(fs.readFileSync(lock, 'utf8')) : null;
};

export const tulisLock = (slug, lock, dir = DIR_DATA) => {
  const tujuan = fileData(slug, dir).lock;
  const sementara = `${tujuan}.tmp`;
  fs.writeFileSync(sementara, `${JSON.stringify(lock, null, 2)}\n`);
  fs.renameSync(sementara, tujuan);
};

export const muatKonteks = async (slug) => {
  const {json} = fileData(slug);
  const teks = fs.existsSync(json) ? fs.readFileSync(json, 'utf8') : null;
  let data = null;
  let galatParse = null;
  if (teks !== null) {
    try {
      data = JSON.parse(teks);
    } catch (e) {
      galatParse = e.message;
    }
  }
  const script = await loadScript(slug).catch(() => null);
  const fileRencana = path.join(DIR_DATA, `${slug}.rencana.md`);
  return {
    slug,
    teks,
    data,
    galatParse,
    katalog: muatKatalog(),
    script,
    kataJson: muatKataJson(script),
    modul: await muatModulWaktu(),
    lock: bacaLock(slug),
    ukuran: await muatUkuran(script),
    rencanaMd: fs.existsSync(fileRencana) ? fs.readFileSync(fileRencana, 'utf8') : null,
  };
};

const dasarRencana = (ktx, entri) => {
  const set = ktx.katalog.set[entri.set];
  const cam = set.kamera[entri.kamera];
  const kamera = {
    ...(cam.dari ? {dari: cam.dari} : {}),
    ...(cam.ke ? {ke: cam.ke} : {}),
    ...(cam.lihat ? {lihat: cam.lihat} : {}),
    lensa: cam.lensa,
    ...(cam.lihat_ke ? {lihat_ke: cam.lihat_ke} : {}),
    ...(cam.jalur ? {jalur: cam.jalur} : {}),
    ...(cam.orbit ? {orbit: cam.orbit} : {}),
    ...(cam.roll !== undefined ? {roll: cam.roll} : {}),
    ...(cam.gaya_kamera ? {gaya_kamera: cam.gaya_kamera} : {}),
    ...(cam.rentang ? {rentang: cam.rentang} : {}),
    ...(cam.napas !== undefined ? {napas: cam.napas} : {}),
    ...(cam.motion_blur !== undefined ? {motion_blur: cam.motion_blur} : {}),
    ...(cam.dof !== undefined ? {dof: cam.dof} : {}),
  };
  const suasana = entri.suasana ?? cam.suasana ?? set.suasana;
  // `matte` adalah varian jalur `anime`, jadi hanya bisa menimpa set ber-lookdev anime.
  const lookdev = set.lookdev === 'anime' && LOOKDEV_VIDEO.includes(ktx.data?.lookdev) ? ktx.data.lookdev : set.lookdev;
  return {
    set: entri.set,
    file: set.file,
    fps: KANVAS.fps,
    lebar: KANVAS.lebar,
    tinggi: KANVAS.tinggi,
    langit: cam.langit ?? set.langit,
    ...(suasana ? {suasana} : {}),
    ...(lookdev ? {lookdev} : {}),
    ...(set.dependensi?.length ? {dependensi: set.dependensi} : {}),
    kamera,
    isi: isiLengkap(set, entri.isi),
  };
};

/** Frame mulai dan selesai satu gerak klip. */
export const waktuGerak = (ktx, entri, g) => {
  const def = ktx.katalog.set[entri.set].gerak[g.jenis];
  const kata = kataScene(ktx.script, ktx.kataJson, entri.scene - 1, ktx.modul, KANVAS.fps);
  const mulai = cariKata(kata, g.di, g.ke ?? 1, ktx.modul).frame;
  return {jenis: g.jenis, mulai, selesai: mulai + Math.round(def.detik * KANVAS.fps), terus: Boolean(def.terus)};
};

export const rencanaKlip = (ktx, entri) => {
  const dasar = dasarRencana(ktx, entri);
  const durasi = durasiScene(ktx.script, ktx.kataJson, entri.scene - 1, ktx.modul, KANVAS.fps);
  return {
    ...dasar,
    frame_akhir: durasi + CADANGAN_FRAME,
    transparan: false,
    gerak: (entri.gerak ?? []).map((g) => waktuGerak(ktx, entri, g)).sort((a, b) => a.mulai - b.mulai),
  };
};

export const rencanaGambar = (ktx, entri) => ({
  ...dasarRencana(ktx, entri),
  frame_akhir: 1,
  transparan: !entri.penuh,
  gerak: [],
});

/** Sidik klip: rencana jadi ditambah Python yang merendernya. Akhir baris dinormalkan. */
export const hashRencana = (rencana, baca = fs.readFileSync) => {
  const hash = createHash('sha256').update(JSON.stringify(rencana));
  const berkas = ['utama.py', 'inti.py', path.join('set', rencana.file), ...(rencana.dependensi ?? [])];
  for (const file of berkas) {
    const jalur = file.startsWith('assets/') || file.startsWith('assets\\') ? file : path.join(DIR_BLENDER, file);
    if (file.endsWith('.glb') || file.endsWith('.blend')) {
      hash.update(baca(jalur));
    } else {
      hash.update(String(baca(jalur, 'utf8')).replaceAll('\r\n', '\n'));
    }
  }
  return hash.digest('hex');
};
