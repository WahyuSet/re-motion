// A1-A4: menjaga keselarasan narasi dan aksi visual 3D khusus mode seri.
import fs from 'node:fs';
import path from 'node:path';

const AKSI_KAMU = [
  ['dorong', ['dorong', 'mendorong', 'didorong', 'dorongan']],
  ['tarik', ['tarik', 'menarik', 'ketarik', 'ditarik']],
  ['angkat', ['angkat', 'mengangkat', 'diangkat', 'terangkat']],
  ['tekuk', ['tekuk', 'menekuk', 'ditekuk', 'lipat']],
  ['tumpuk', ['tumpuk', 'menumpuk', 'numpuk', 'ditumpuk']],
  ['tancap', ['tancap', 'menancap', 'menancapkan', 'tancapkan', 'ditancapkan', 'menembus']],
  ['putar', ['putar', 'memutar', 'muter', 'diputar', 'berputar']],
  ['buka', ['buka', 'membuka', 'dibuka', 'terbuka']],
  ['geser', ['geser', 'menggeser', 'digeser']],
  ['lempar', ['lempar', 'melempar', 'dilempar']],
  ['pukul', ['pukul', 'memukul', 'dipukul', 'hantam']],
  ['pasang', ['pasang', 'memasang', 'dipasang', 'terpasang']],
];

const NEGASI = /\b(?:tidak|tak|gak|ga|nggak|enggak|bukan|jangan)\b/i;
const VERBA_SENDI = /(dorong|tarik|angkat|tekuk|tumpuk|tunjuk|pegang|jalan)/;
const HELPER_SENDI =
  /maskot_(?:dorong|tarik|tunjuk|angkat_tangan|jalan|oleng|jatuh|lompat|pegang_benda|lihat|kaget|angguk|sorak|idle)\s*\(|["'](?:lengan_(?:kiri|kanan)|kaki_(?:kiri|kanan)|tangan_(?:kiri|kanan)|badan|kepala)["']/;

const bacaOpsional = (jalur) => (fs.existsSync(jalur) ? fs.readFileSync(jalur, 'utf8') : null);

const daftarShot = (teksSel) => {
  const hasil = [];
  for (const m of (teksSel ?? '').matchAll(/(\d+)\s*[-–]\s*(\d+)|(\d+)/g)) {
    if (m[1] && m[2]) {
      const awal = Number(m[1]);
      const akhir = Number(m[2]);
      for (let n = Math.min(awal, akhir); n <= Math.max(awal, akhir); n++) hasil.push(n);
    } else {
      hasil.push(Number(m[3]));
    }
  }
  return hasil;
};

const ambilPetaAksi = (teks) => {
  const isi = teks.replace(/\r\n?/g, '\n');
  const m = isi.match(/^## Peta Aksi[^\n]*\n([\s\S]*?)(?=^## |(?![\s\S]))/m);
  if (!m) return null;
  const baris = new Map();
  for (const line of m[1].split('\n')) {
    const l = line.trim();
    if (!l.startsWith('|') || /^\|\s*-/.test(l)) continue;
    const sel = l.split('|').slice(1, -1).map((c) => c.trim());
    const shots = daftarShot(sel[0]);
    if (!shots.length) continue;
    for (const shot of shots) {
      baris.set(shot, `${baris.get(shot) ?? ''} ${l}`.toLowerCase());
    }
  }
  return baris;
};

const cekRencanaSeri = (ktx, klip, lapor) => {
  const rencana = ktx.rencanaMd !== undefined ? ktx.rencanaMd : bacaOpsional(path.join('src/explainer/data', `${ktx.slug}.rencana.md`));
  if (rencana === null) {
    lapor.warn('rencana.md', 'A2 file rencana belum ada untuk mode seri.', `Buat src/explainer/data/${ktx.slug}.rencana.md berisi daftar shot dan tabel ## Peta Aksi.`);
    return;
  }
  if (/\bTODO\b/.test(rencana)) {
    lapor.warn('rencana.md', 'A2 rencana masih berisi TODO.', 'Lengkapi semua bagian termasuk ## Peta Aksi.');
  }
  const peta = ambilPetaAksi(rencana);
  if (!peta) {
    lapor.warn('rencana.md', 'A2 bagian "## Peta Aksi" belum ada.', 'Tambahkan tabel | Shot | Klausa Narasi | Aktor | Aksi & Kontak Fisik di 3D | Gerak | Kata Pemicu |.');
    return;
  }
  for (const entri of klip) {
    const where = `klip scene ${entri.scene}`;
    const teks = peta.get(entri.scene);
    if (!teks) {
      lapor.warn(where, `A2 scene ${entri.scene} belum tercatat di ## Peta Aksi.`, `Tambahkan baris untuk shot ${entri.scene} di ${ktx.slug}.rencana.md.`);
      continue;
    }
    for (const g of entri.gerak ?? []) {
      if (!teks.includes(g.jenis.toLowerCase())) {
        lapor.warn(where, `A2 gerak "${g.jenis}" belum tercantum di ## Peta Aksi.`, `Catat "${g.jenis}" dan kontak fisiknya pada baris shot ${entri.scene} di ${ktx.slug}.rencana.md.`);
      }
    }
  }
};

const cariAksiKamu = (narasi) => {
  const polos = (narasi ?? '').replace(/\*/g, '').toLowerCase();
  const hasil = [];
  for (const [akar, varian] of AKSI_KAMU) {
    const pola = new RegExp(`\\bkamu\\b((?:\\s+[\\p{L}\\p{N}]+){0,2})\\s+(${varian.join('|')})\\b`, 'iu');
    const cocok = pola.exec(polos);
    if (cocok && !NEGASI.test(cocok[1])) hasil.push({akar, kata: cocok[2], varian});
  }
  return hasil;
};

const bersihkanKomentarPython = (kode) =>
  kode
    .replace(/^\s*(?:"""[\s\S]*?"""|'''[\s\S]*?''')/gm, '')
    .replace(/(["'])(?:\\.|(?!\1)[^\\\n])*\1|#[^\n]*/g, (m, q) => (q ? m : ''));

const blokGerakPython = (kode, jenis) => {
  for (const kutip of ['"', "'"]) {
    const tag = `@gerak(${kutip}${jenis}${kutip})`;
    const idx = kode.indexOf(tag);
    if (idx < 0) continue;
    const mulaiDef = kode.indexOf('\ndef ', idx + tag.length);
    if (mulaiDef < 0) continue;
    const sisa = kode.slice(mulaiDef + 1);
    const batas = sisa.slice(4).search(/\r?\n(?=@gerak\(|def\s)/);
    return batas >= 0 ? sisa.slice(0, batas + 4) : sisa;
  }
  return null;
};

const kodeSet = (ktx, file) => {
  if (ktx.pythonSet && file in ktx.pythonSet) return ktx.pythonSet[file];
  return bacaOpsional(path.join('scripts/blender/set', file));
};

export const cekAksi = (ktx, klip, lapor) => {
  if (ktx.script?.mode !== 'seri') return;
  cekRencanaSeri(ktx, klip, lapor);

  for (const entri of klip) {
    const where = `klip scene ${entri.scene}`;
    const scene = ktx.script.scenes[entri.scene - 1];
    if (!scene) continue;
    const gerak = entri.gerak ?? [];
    const set = ktx.katalog.set[entri.set];

    if (scene.type === 'stage' && !gerak.length) {
      lapor.err(where, 'A1 scene stage mode seri belum punya gerak 3D (visual membeku).', `Tambahkan minimal 1 gerak pada scene ini di ${ktx.slug}.3d.json.`);
    }

    const daftarArti = gerak.map((g) => `${g.jenis} ${set?.gerak[g.jenis]?.arti ?? ''}`.toLowerCase()).join(' | ');
    const aksiKamu = cariAksiKamu(scene.narasi);
    for (const {kata, varian} of aksiKamu) {
      if (!varian.some((v) => new RegExp(`\\b${v}\\b`, 'i').test(daftarArti))) {
        lapor.err(
          where,
          `A3 narasi menyebut aksi "${kata}" (subjek "kamu"), tetapi tidak ada gerak di scene ini yang mencerminkan aksi tersebut.`,
          `Tambahkan/perbaiki @gerak yang menganimasikan aktor melakukan "${kata}" dengan kontak fisik, atau ubah kalimat narasi agar sesuai visual.`,
        );
      }
    }

    const kode = set ? kodeSet(ktx, set.file) : null;
    if (!kode) continue;
    const butuhMaskotNarasi = aksiKamu.some((a) => VERBA_SENDI.test(a.akar)) && bersihkanKomentarPython(kode).includes('maskot');
    let adaGerakMaskot = false;
    let adaSendiMaskot = false;
    let sudahDilaporkan = false;
    for (const g of gerak) {
      const arti = (set.gerak[g.jenis]?.arti ?? '').toLowerCase();
      const blok = blokGerakPython(kode, g.jenis);
      const blokBersih = blok ? bersihkanKomentarPython(blok) : '';
      const gerakkanMaskot = blokBersih.includes('maskot');
      const pakaiSendi = gerakkanMaskot && HELPER_SENDI.test(blokBersih);
      if (gerakkanMaskot) adaGerakMaskot = true;
      if (pakaiSendi) adaSendiMaskot = true;

      const aktorMaskot = set.gerak[g.jenis]?.aktor === 'maskot' || arti.includes('maskot');
      if (!aktorMaskot || !blok) continue;
      if (!gerakkanMaskot) {
        sudahDilaporkan = true;
        lapor.warn(where, `A4 fungsi Python @gerak("${g.jenis}") tidak menggerakkan maskot walau narasi/arti menuntut aksi aktor.`, `Tambahkan animasi pose/sendi maskot (mis. maskot_dorong, maskot_tunjuk) di ${set.file}.`);
      } else if ((VERBA_SENDI.test(arti) || butuhMaskotNarasi) && !pakaiSendi) {
        sudahDilaporkan = true;
        lapor.warn(where, `A4 fungsi Python @gerak("${g.jenis}") hanya menggeser maskot kaku tanpa helper sendi/pose.`, `Gunakan impor_maskot() dan helper sendi seperti maskot_dorong/maskot_tarik/maskot_pegang_benda di ${set.file}.`);
      }
    }
    if (butuhMaskotNarasi && gerak.length && !adaSendiMaskot && !sudahDilaporkan) {
      const daftar = gerak.map((g) => g.jenis).join(', ');
      lapor.warn(
        where,
        adaGerakMaskot
          ? `A4 gerak (${daftar}) hanya menggeser maskot kaku tanpa helper sendi/pose.`
          : `A4 tidak ada fungsi Python @gerak (${daftar}) yang menggerakkan maskot walau narasi menuntut aksi aktor.`,
        `Gunakan impor_maskot() dan helper sendi seperti maskot_dorong/maskot_tarik/maskot_pegang_benda di ${set.file}.`,
      );
    }
  }
};
