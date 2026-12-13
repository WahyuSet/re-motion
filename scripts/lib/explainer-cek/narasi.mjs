// Aturan narasi lisan (N1-N6): naskah dibacakan TTS, jadi harus enak didengar,
// satu gagasan per kalimat, tanpa gaya buku pelajaran, tanpa rujukan kabur, dan tanpa pembuka template.

// Kalimat ±18 kata = ±7,5 detik TTS. Diagram boleh lebih panjang karena berisi daftar potongan berkoma.
const MAX_KATA_KALIMAT = {default: 18, diagram: 22};

/** Kata buku pelajaran -> pengganti lisan. Kunci boleh frasa. */
export const KATA_BUKU = {
  sehingga: 'jadi',
  maka: 'jadi, atau langsung ke aksi',
  akan: 'hapus saja, atau "bakal"',
  mengubah: 'bikin / ngubah',
  memiliki: 'punya',
  apabila: 'kalau',
  namun: 'tapi',
  idealnya: 'harusnya',
  luruh: 'lepas',
  'zat kimia': 'sebut zatnya, atau "zat dari plastik"',
  merupakan: 'hapus saja',
  dapat: 'bisa',
  'oleh karena itu': 'jadi',
  'karena itu': 'jadi',
  sangat: 'banget',
  yaitu: 'hapus, pakai koma',
  terhadap: 'ke / sama',
  melakukan: 'pakai kata kerjanya langsung',
};

/** Rujukan yang membuat penonton harus menebak bendanya. */
const RUJUKAN_KABUR = ['di situ', 'tadi', 'hal ini', 'hal itu', 'tersebut'];
const BIKIN_TANPA_OBJEK = /\bbikin (cepat|gampang|makin|lebih|tambah|jadi)\b/i;

/** Klaim mutlak yang sering tidak didukung sumber. */
const KLAIM_MUTLAK = ['semua', 'selalu', 'pasti', 'gak boleh', 'tidak boleh', 'gak pernah', 'tidak pernah', 'mustahil'];

const polos = (teks) => teks.replace(/\*/g, '');
const ada = (teks, frasa) => new RegExp(`(^|[^\\p{L}])${frasa}([^\\p{L}]|$)`, 'iu').test(teks);
const hitung = (teks, frasa) => (teks.match(new RegExp(`(^|[^\\p{L}])${frasa}(?=[^\\p{L}]|$)`, 'giu')) ?? []).length;

export const pecahKalimat = (teks) =>
  polos(teks)
    .split(/(?<=[.?!])\s+/)
    .map((k) => k.trim())
    .filter(Boolean);

export const cekNarasiScene = (scene, where, lapor) => {
  const narasi = scene.narasi ?? '';
  if (!narasi.trim()) return;
  const teks = polos(narasi);

  // N1
  const batas = MAX_KATA_KALIMAT[scene.type] ?? MAX_KATA_KALIMAT.default;
  for (const kalimat of pecahKalimat(narasi)) {
    const n = kalimat.split(/\s+/).length;
    if (n > batas) {
      lapor.warn(
        where,
        `N1 kalimat ${n} kata (batas ${batas}): "${kalimat}"`,
        'Pecah jadi dua kalimat, satu gagasan per kalimat. Cara cepat: potong di "sehingga", "dan", atau koma kedua.',
      );
    }
  }

  // N2
  for (const [kata, ganti] of Object.entries(KATA_BUKU)) {
    if (ada(teks, kata)) {
      lapor.warn(where, `N2 "${kata}" terdengar seperti buku pelajaran.`, `Ganti: ${ganti}.`);
    }
  }

  // N4
  for (const frasa of RUJUKAN_KABUR) {
    if (ada(teks, frasa)) {
      lapor.warn(where, `N4 rujukan kabur "${frasa}".`, 'Sebut bendanya langsung, contoh "lewat pori itu" jadi "lewat pori cangkang".');
    }
  }
  const bikin = teks.match(BIKIN_TANPA_OBJEK);
  if (bikin) {
    lapor.warn(where, `N4 "${bikin[0]}" tanpa menyebut apa yang berubah.`, 'Sebut bendanya, contoh "bikin cepat rusak" jadi "bikin telur cepat rusak".');
  }

  // N5
  for (const frasa of KLAIM_MUTLAK) {
    if (ada(teks, frasa)) {
      lapor.warn(where, `N5 klaim mutlak "${frasa}".`, 'Pastikan sumber memang bilang begitu; kalau tidak, lunakkan ("kebanyakan", "sering", "gak disarankan").');
    }
  }
};

/** Kata pembuka penghubung formulaik yang terasa seperti template jika beruntun atau diulang. */
export const PEMBUKA_PENGHUBUNG = new Set([
  'tapi',
  'jadi',
  'makanya',
  'maka',
  'masalahnya',
  'caranya',
  'padahal',
  'apalagi',
  'nah',
]);

/** Mode seri domino: "tapi" dan "jadi" sah sebagai rantai ritmis; pembuka gaya presentasi langsung ditandai ("masalahnya" masuk penghubung terbatas maks. 1x). */
const PEMBUKA_PRESENTASI_SERI = new Set(['solusinya', 'caranya']);
const PEMBUKA_PENGHUBUNG_SERI = new Set(['masalahnya', 'makanya', 'maka', 'padahal', 'apalagi', 'nah']);

const pembukaScene = (narasi) => {
  const m = polos(narasi ?? '').trim().match(/^[\p{L}]+/u);
  return m ? m[0].toLowerCase() : '';
};

/** Narasi dikelompokkan per segmen: short = 1 segmen (seluruh video), landscape = 1 segmen per bab. */
const segmenNarasi = (script, profil) => {
  const scenes = script?.scenes ?? [];
  if (profil?.format !== 'landscape') {
    return [{
      where: 'video',
      teks: scenes.map((s) => polos(s.narasi ?? '')).join(' '),
      scenes: scenes.map((s, i) => ({no: i + 1, narasi: s.narasi ?? ''})),
    }];
  }
  const segmen = [];
  for (const [i, s] of scenes.entries()) {
    const judul = typeof s.bab === 'string' ? s.bab.trim() : '';
    if (judul || !segmen.length) segmen.push({where: judul ? `bab "${judul}"` : 'video', teks: '', scenes: []});
    const aktif = segmen[segmen.length - 1];
    aktif.teks += ` ${polos(s.narasi ?? '')}`;
    aktif.scenes.push({no: i + 1, narasi: s.narasi ?? ''});
  }
  return segmen;
};

export const cekNarasiVideo = (script, lapor, profil = null) => {
  const perBab = profil?.format === 'landscape';
  const lingkup = perBab ? ' dalam satu bab' : '';
  for (const {where, teks, scenes} of segmenNarasi(script, profil)) {
    for (const frasa of ['padahal', 'banyak yang ngira']) {
      const n = hitung(teks, frasa);
      if (n > 1) {
        lapor.warn(where, `N3 "${frasa}" dipakai ${n} kali${lingkup}.`, `Pakai sekali saja${perBab ? ' per bab' : ''} untuk salah kaprah utama. "Padahal" hanya untuk kebalikan; untuk sebab pakai "masalahnya", untuk kesimpulan pakai "jadi".`);
      }
    }

    // N6: anti-penghubung formulaik di awal scene (beruntun >= 3 atau pembuka sama >= 2).
    // Khusus mode seri: rantai domino "tapi"/"jadi" diizinkan, "masalahnya" maks. 1x, pembuka presentasi ("solusinya", "caranya") ditolak sejak awal.
    const seri = script?.mode === 'seri';
    const daftarPenghubung = seri ? PEMBUKA_PENGHUBUNG_SERI : PEMBUKA_PENGHUBUNG;
    const hitungan = new Map();
    let beruntun = [];
    const laporBeruntun = () => {
      if (beruntun.length >= 3) {
        const rentang = `scene ${beruntun[0].no}–${beruntun[beruntun.length - 1].no}`;
        const daftar = beruntun.map((r) => r.kata).join(' → ');
        lapor.warn(
          where,
          `N6 ${beruntun.length} scene berturut-turut (${rentang}) diawali kata penghubung (${daftar}).`,
          'Langsung masuk ke subjek atau kejadian di salah satu scene biar tidak terasa template.',
        );
      }
      beruntun = [];
    };

    for (const s of scenes) {
      const kata = pembukaScene(s.narasi);
      if (seri && PEMBUKA_PRESENTASI_SERI.has(kata)) {
        lapor.warn(
          where,
          `N6 pembuka presentasi "${kata}" di scene ${s.no} terasa kaku seperti slide.`,
          'Langsung masuk ke kejadian atau pakai rantai lisan "Tapi..." / "Jadi, kamu...".',
        );
      }
      if (daftarPenghubung.has(kata)) {
        beruntun.push({no: s.no, kata});
        hitungan.set(kata, (hitungan.get(kata) ?? 0) + 1);
      } else {
        laporBeruntun();
      }
    }
    laporBeruntun();

    for (const [kata, n] of hitungan) {
      if (n >= 2) {
        lapor.warn(
          where,
          `N6 pembuka "${kata}" dipakai di awal ${n} scene${lingkup}.`,
          'Variasikan pembuka atau hapus kata sambungnya dan langsung masuk ke visual/kejadian.',
        );
      }
    }
  }
};

// D3/D4: total durasi video. Dari kata.json kalau audio sudah dipotong, kalau belum dari perkiraan
// 2,4 kata per detik (sama dengan scripts/narasi.mjs), plus jeda sekitar 0,5 detik per scene.
const KATA_PER_DETIK = 2.4;
const JEDA_SCENE = 0.5;
const JEDA_SCENE_SERI = 0.3;
/** Batas kalau profil tidak diberikan (= short). */
const DURASI_SHORT = {min: 0, max: 60};
/** Batas Short seri 3D: 45-150 dtk (default padat 55-75 dtk; Extended Domino 5-6 putaran 80-110 dtk; Domino Panjang 7-9 putaran 110-150 dtk). */
const DURASI_SERI = {min: 45, max: 150};

/** Perkiraan durasi tiap scene (detik), memakai kata.json kalau ada. */
export const detikScene = (script, kataJson) => {
  const jeda = script?.mode === 'seri' ? JEDA_SCENE_SERI : JEDA_SCENE;
  return (script?.scenes ?? []).map((s, i) => {
    const kata = kataJson?.[i];
    const detik = Array.isArray(kata) && kata.length ? kata[kata.length - 1][1] : polos(s.narasi ?? '').split(/\s+/).filter(Boolean).length / KATA_PER_DETIK;
    return detik + jeda;
  });
};

export const perkiraanDurasi = (script, kataJson) => detikScene(script, kataJson).reduce((a, b) => a + b, 0);

export const cekDurasi = (script, kataJson, lapor, profil = null) => {
  const seri = script?.mode === 'seri' && (profil?.format ?? 'short') === 'short';
  const {min, max} = seri ? DURASI_SERI : (profil?.durasi ?? DURASI_SHORT);
  const detik = perkiraanDurasi(script, kataJson);
  const jenis = kataJson ? 'durasi' : 'perkiraan durasi';
  if (detik > max) {
    lapor.warn(
      'video',
      `D3 ${jenis} ${Math.ceil(detik)} detik (batas ${max}).`,
      seri
        ? 'Pangkas ke 4 putaran domino inti (55-75 dtk), Extended Domino 5-6 putaran (80-110 dtk), atau Domino Panjang 7-9 putaran (110-150 dtk), dan pindahkan detail sekunder ke deskripsi YouTube.'
        : 'Pangkas narasi: buang kalimat yang tidak membawa fakta baru, atau gabungkan dua scene fakta.',
    );
  } else if (detik < min) {
    lapor.warn(
      'video',
      `D4 ${jenis} ${Math.floor(detik)} detik terlalu pendek untuk ${seri ? 'mode seri' : 'video long'} (minimal ${min}).`,
      seri ? 'Tambah 1 beat simulasi / putaran domino (target 55-75 dtk), atau pakai mode standar.' : 'Tambah bab, atau pakai format short.',
    );
  }
};
