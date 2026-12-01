// Cari Blender dan jalankan utama.py / sesi.py untuk rencana jadi.
import {execFileSync, spawn, spawnSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const ROOT_WINDOWS = 'C:\\Program Files\\Blender Foundation';
const SKRIP = 'scripts/blender/utama.py';
const SKRIP_SESI = 'scripts/blender/sesi.py';
const PENANDA_SESI = '__SESI_HASIL__ ';
const BARIS_EKOR = 20;

const whereAsli = () => {
  try {
    const perintah = process.platform === 'win32' ? 'where' : 'which';
    return execFileSync(perintah, ['blender'], {encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore']}).split(/\r?\n/)[0].trim() || null;
  } catch {
    return null;
  }
};

const versiAsli = () => (fs.existsSync(ROOT_WINDOWS) ? fs.readdirSync(ROOT_WINDOWS) : []);

export const cariBlender = ({env = process.env, ada = fs.existsSync, where = whereAsli, daftarVersi = versiAsli} = {}) => {
  if (env.BLENDER && ada(env.BLENDER)) return env.BLENDER;
  const dariPath = where();
  if (dariPath) return dariPath;
  const versi = daftarVersi()
    .map((d) => path.join(ROOT_WINDOWS, d, 'blender.exe'))
    .filter((f) => ada(f))
    .sort((a, b) => b.localeCompare(a, undefined, {numeric: true}));
  return versi[0] ?? null;
};

export const jalankanBlender = ({blender, rencanaFile, folderFrame, uji = false}) => {
  // Tanpa --python-exit-code, error Python tetap membuat Blender keluar dengan kode 0.
  const args = ['-b', '--factory-startup', '--python-exit-code', '1', '-P', path.resolve(SKRIP), '--', path.resolve(rencanaFile), path.resolve(folderFrame), ...(uji ? ['uji'] : [])];
  const r = spawnSync(blender, args, {encoding: 'utf8', maxBuffer: 64 * 1024 * 1024});
  const ekor = `${r.stdout ?? ''}\n${r.stderr ?? ''}`.trim().split(/\r?\n/).slice(-BARIS_EKOR).join('\n');
  return {status: r.status ?? 1, ekor: ekor || String(r.error?.message ?? '')};
};

/** Buka satu proses Blender persisten untuk merender beberapa klip/gambar berurutan tanpa cold startup berulang. */
export const bukaSesiBlender = ({blender}) => {
  const args = ['-b', '--factory-startup', '--python-exit-code', '1', '-P', path.resolve(SKRIP_SESI)];
  const proc = spawn(blender, args, {stdio: ['pipe', 'pipe', 'pipe']});
  let sisaStdout = '';
  const jejak = [];
  let menunggu = null;
  let mati = null;

  const catat = (teks) => {
    for (const baris of teks.split(/\r?\n/)) {
      if (!baris) continue;
      jejak.push(baris);
      if (jejak.length > BARIS_EKOR) jejak.shift();
    }
  };

  proc.stdout.setEncoding('utf8');
  proc.stderr.setEncoding('utf8');
  proc.stderr.on('data', catat);
  proc.stdout.on('data', (potong) => {
    sisaStdout += potong;
    let idx;
    while ((idx = sisaStdout.indexOf('\n')) >= 0) {
      const baris = sisaStdout.slice(0, idx).replace(/\r$/, '');
      sisaStdout = sisaStdout.slice(idx + 1);
      if (baris.startsWith(PENANDA_SESI)) {
        const res = JSON.parse(baris.slice(PENANDA_SESI.length));
        const cb = menunggu;
        menunggu = null;
        if (cb) cb(res);
      } else {
        catat(baris);
      }
    }
  });

  const selesai = (kode, err) => {
    if (mati) return;
    const ekor = jejak.join('\n') || String(err?.message ?? '');
    mati = {status: kode && kode !== 0 ? kode : 1, ekor};
    const cb = menunggu;
    menunggu = null;
    if (cb) cb(mati);
  };
  proc.on('error', (err) => selesai(1, err));
  proc.on('close', (kode) => selesai(kode));

  const render = (rencanaFile, folderFrame, uji = false) => {
    if (mati) return Promise.resolve(mati);
    return new Promise((resolve) => {
      menunggu = resolve;
      jejak.length = 0;
      const baris = `${JSON.stringify({rencana: path.resolve(rencanaFile), folder: path.resolve(folderFrame), uji})}\n`;
      proc.stdin.write(baris);
    });
  };

  const tutup = () =>
    new Promise((resolve) => {
      if (mati) return resolve();
      const batas = setTimeout(() => {
        try {
          proc.kill();
        } catch {}
        resolve();
      }, 5000);
      proc.once('close', () => {
        clearTimeout(batas);
        resolve();
      });
      try {
        proc.stdin.end();
      } catch {
        clearTimeout(batas);
        resolve();
      }
    });

  return {render, tutup};
};
