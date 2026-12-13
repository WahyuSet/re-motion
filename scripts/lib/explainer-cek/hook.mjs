// Aturan hook, judul, dan file rencana (H1-H6, R1-R3, T1) untuk naskah explainer.

export const KATA_KONTRAS = ['kok', 'kenapa', 'padahal', 'cuma', 'ternyata', 'malah', 'bukan'];
const MAX_BARIS = 28;
const MIN_KATA_HOOK = 7;
const MIN_KATA_HOOK_SERI_DINAMIS = 5;
const MAX_KATA_HOOK = 14;
const MIN_KANDIDAT = 5;
const MIN_SKOR = 7;
const PEMBUKA_BASI_HOOK = /^\s*(?:bayangin|pernah\s+(?:gak|ga|nggak|tidak)\s+sih|tahukah\s+kamu|mari\s+kita)\b/i;

const bersih = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
const punyaKontras = (teks) => teks.split(/\s+/).map(bersih).some((w) => KATA_KONTRAS.includes(w));

const cekBaris = (obj, where, lapor, {cekBaris2}) => {
  for (const field of ['baris1', 'baris2']) {
    const val = obj?.[field];
    if (typeof val === 'string' && val.trim().length > MAX_BARIS) {
      lapor.warn(
        where,
        `H3 ${field} "${val}" terlalu panjang (${val.trim().length} karakter, batas ${MAX_BARIS}).`,
        'Ringkas jadi 2-5 kata yang utuh secara logika agar tetap 1 baris.',
      );
    }
  }
  const b2 = obj?.baris2;
  if (cekBaris2 && typeof b2 === 'string' && b2.trim()) {
    const t = b2.trim();
    if (!t.endsWith('?') && !/\d/.test(t) && !punyaKontras(t)) {
      lapor.warn(
        where,
        `H4 baris2 "${t}" belum memancing penasaran.`,
        `Akhiri dengan "?", pakai angka, atau kata kontras (${KATA_KONTRAS.join(', ')}). Lihat referensi/hook-judul.md.`,
      );
    }
  }
};

export const cekHook = (script, kata, lapor, {legacy, profil = null, seri = false, hudBersih = false}) => {
  const scenes = script?.scenes ?? [];
  if (script?.thumbnail) cekBaris(script.thumbnail, 'thumbnail', lapor, {cekBaris2: !legacy && !seri});

  const seriBerformat = seri && Boolean(script?.formatHook);
  const hookDinamis = seriBerformat && script.formatHook !== 'bikin';

  for (const [i, scene] of scenes.entries()) {
    if (scene.type !== 'hook') continue;
    const where = `scene ${i + 1} (hook)`;
    if (!hudBersih && !scene.fase) cekBaris(scene, where, lapor, {cekBaris2: !legacy && !seri});
    if (!hudBersih && hookDinamis && scene.fase) {
      lapor.warn(
        where,
        `H7 formatHook "${script.formatHook}" masih memasang fase di scene 1 sehingga judul besar Frame 0 disembunyikan.`,
        'Kosongkan fase di scene 1 agar baris1/baris2 tampil sejak frame 0, lalu mulai HeaderFase di scene 2.',
      );
    }
    if (legacy || !scene.narasi?.trim()) continue;

    const kataNarasi = kata.parseWords(scene.narasi.trim());
    const n = kataNarasi.length;
    const long = profil?.format === 'landscape';
    const min = !long && seriBerformat ? MIN_KATA_HOOK_SERI_DINAMIS : (profil?.hookKata?.min ?? MIN_KATA_HOOK);
    const max = profil?.hookKata?.max ?? MAX_KATA_HOOK;
    const rumus = long
      ? `Pakai salah satu rumus di referensi/hook-judul.md; cold open video long ${min}-${max} kata (±5-20 detik).`
      : `Pakai salah satu pola hook, 1 kalimat ${min}-${max} kata.`;
    if (n > max) {
      lapor.warn(where, `H1 Hook narasi terlalu panjang (${n} kata, batas ${max} kata${long ? '' : ' / ~3-4 detik'}).`, rumus);
    } else if (n < min) {
      lapor.warn(where, `H1 Hook narasi terlalu pendek (${n} kata, minimal ${min}).`, rumus);
    }
    const polosNarasi = scene.narasi.replace(/\*/g, '');
    if (hookDinamis && PEMBUKA_BASI_HOOK.test(polosNarasi)) {
      lapor.warn(
        where,
        `H7 hook formatHook "${script.formatHook}" dibuka dengan kalimat pemanasan basi.`,
        'Langsung mulai dari situasi, pertanyaan konkret, atau kejadian pemicu di kata pertama.',
      );
    }
    if (scene.judulSampai && !kataNarasi.some((w) => bersih(w.word) === bersih(scene.judulSampai))) {
      lapor.warn(
        where,
        `H7 judulSampai "${scene.judulSampai}" tidak ditemukan di narasi hook.`,
        'Samakan kata judulSampai dengan salah satu kata di narasi scene 1, atau hapus field judulSampai.',
      );
    }
    if (!seri && !punyaKontras(polosNarasi)) {
      lapor.warn(where, 'H2 hook belum punya kata kontras.', `Masukkan salah satu: ${KATA_KONTRAS.join(', ')}.`);
    }
    if (!(seri && scene.latarVideo)) cekFrameNol(scene.utama, where, lapor);
  }
};

// H6: hampir semua penonton Shorts datang dari feed dan memutuskan geser di detik pertama,
// jadi frame 0 hook harus sudah lengkap: judul (statis di HookScene) + prop utama tanpa animasi masuk.
const cekFrameNol = (u, where, lapor) => {
  const fix = "Pakai masuk: 'none' dan delay: 0 tanpa di; pindahkan gerakan ke aksi (wiggle, pulse, shake) yang terikat kata.";
  if (!u) {
    lapor.warn(where, 'H6 hook belum punya utama, frame 0 belum menampilkan subjek.', `Tambah utama: {kind: 'prop', src: '<prop subjek>', ...}. ${fix}`);
    return;
  }
  const masuk = u.masuk ?? 'pop';
  if (masuk !== 'none' || u.di || (u.delay ?? 0) > 0) {
    const sebab = [`masuk '${masuk}'`, u.di ? `di '${u.di}'` : '', u.delay ? `delay ${u.delay}` : ''].filter(Boolean).join(', ');
    lapor.warn(where, `H6 prop utama hook belum tampil penuh di frame 0 (${sebab}).`, fix);
  }
};

export const bacaTabelHook = (teks) => {
  const isi = teks.replace(/\r\n?/g, '\n');
  const m = isi.match(/^## Hook[^\n]*\n([\s\S]*?)(?=^## |(?![\s\S]))/m);
  if (!m) return [];
  const hasil = [];
  for (const line of m[1].split('\n')) {
    const l = line.trim();
    if (!l.startsWith('|') || /^\|\s*-/.test(l)) continue;
    const sel = l.split('|').slice(1, -1).map((c) => c.trim());
    const no = Number(sel[0]);
    if (!sel.length || sel[0] === '#' || !Number.isFinite(no) || sel[0] === '') continue;
    hasil.push({no, total: Number(sel[sel.length - 1])});
  }
  return hasil;
};

export const cekRencana = (teks, lapor) => {
  const where = 'rencana.md';
  if (teks === null || teks === undefined) {
    lapor.warn(where, 'R1 file rencana belum ada.', 'Buat src/explainer/data/<slug>.rencana.md (hook, narasi, peta visual) sebelum menulis naskah.');
    return;
  }
  if (/TODO/.test(teks)) {
    lapor.warn(where, 'R1 rencana masih berisi TODO.', 'Lengkapi semua bagian rencana (hook, narasi, peta visual).');
  }

  const baris = bacaTabelHook(teks).filter((b) => Number.isFinite(b.total));
  if (baris.length < MIN_KANDIDAT) {
    lapor.warn(where, `R2 tabel Hook baru berisi ${baris.length} kandidat bernilai (minimal ${MIN_KANDIDAT}).`, 'Tulis 1 kandidat dari tiap rumus dan isi kolom Total dengan angka.');
  }
  const pilih = teks.match(/Terpilih:\s*#?(\d+)/);
  if (!pilih) {
    lapor.warn(where, 'R2 baris "Terpilih: #N" belum ada.', 'Tulis nomor kandidat dengan Total tertinggi.');
    return;
  }
  const no = Number(pilih[1]);
  const kandidat = baris.find((b) => b.no === no);
  if (!kandidat) {
    lapor.warn(where, `R2 kandidat #${no} tidak ada di tabel Hook.`, 'Samakan nomor Terpilih dengan nomor di tabel.');
  } else if (kandidat.total < MIN_SKOR) {
    lapor.warn(where, `R2 kandidat terpilih #${no} skornya ${kandidat.total} (minimal ${MIN_SKOR}).`, 'Perbaiki hook sampai skor >= 7 atau pilih kandidat lain.');
  }
};

// Bagian "## Thumbnail" di rencana: subjek lengkap judul dan gambar thumbnail yang dipilih sengaja.
const KATA_PENGISI = new Set(['di', 'ke', 'dari', 'yang', 'ada', 'itu', 'ini', 'dan', 'atau', 'buat', 'untuk', 'si', 'para', 'sang', 'kok', 'nya']);
const normal = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');

export const bacaThumbnail = (teks) => {
  const isi = teks.replace(/\r\n?/g, '\n');
  const m = isi.match(/^## Thumbnail[^\n]*\n([\s\S]*?)(?=^## |(?![\s\S]))/m);
  if (!m) return null;
  const ambil = (label) => m[1].match(new RegExp(`^${label}:\s*(.+)$`, 'mi'))?.[1].trim() ?? '';
  return {subjek: ambil('Subjek lengkap'), gambar: ambil('Gambar'), uji: ambil('Uji 1 detik')};
};

export const cekThumbnail = (script, teksRencana, props, lapor) => {
  if (teksRencana === null || teksRencana === undefined) return; // sudah dilaporkan R1
  const thumb = bacaThumbnail(teksRencana);
  if (!thumb || !thumb.subjek || /TODO/.test(thumb.subjek)) {
    lapor.warn(
      'rencana.md',
      'R3 bagian "## Thumbnail" (Subjek lengkap, Gambar, Uji 1 detik) belum diisi.',
      'Tulis subjek judul selengkapnya (benda + tempat), contoh "rak telur di pintu kulkas", lalu file gambar thumbnail.',
    );
    return;
  }

  // H5: setiap kata penting subjek muncul di judul thumbnail dan judul hook.
  const kataSubjek = thumb.subjek.split(/\s+/).map(normal).filter((w) => w && !KATA_PENGISI.has(w));
  const judul = [['thumbnail', script?.thumbnail], ...(script?.scenes ?? []).map((s, i) => [`scene ${i + 1} (hook)`, s.type === 'hook' ? s : null])];
  for (const [where, obj] of judul) {
    if (!obj) continue;
    const kataJudul = new Set(`${obj.baris1 ?? ''} ${obj.baris2 ?? ''}`.split(/\s+/).map(normal));
    const hilang = kataSubjek.filter((w) => !kataJudul.has(w));
    if (hilang.length) {
      lapor.warn(
        where,
        `H5 judul belum memuat "${hilang.join('", "')}" dari subjek "${thumb.subjek}".`,
        'Judul harus bisa dipahami tanpa video. Kalau kepanjangan, buang kata pengisi (ADA, YANG, ITU), jangan buang kata konteks.',
      );
    }
  }

  // T1: gambar thumbnail dipilih sengaja dan berupa prop yang digenerate untuk video ini.
  const src = script?.thumbnail?.src;
  if (src !== thumb.gambar) {
    lapor.warn('thumbnail', `T1 thumbnail.src "${src}" berbeda dengan Gambar di rencana "${thumb.gambar}".`, 'Samakan, dan pastikan gambar itu menampilkan subjek lengkap judul.');
  }
  const daftar = new Set((props ?? []).map((p) => `props/${p?.name}.png`));
  if (thumb.gambar && !daftar.has(thumb.gambar)) {
    lapor.warn(
      'thumbnail',
      `T1 Gambar thumbnail "${thumb.gambar}" bukan prop di props.json.`,
      'Generate prop khusus yang menampilkan subjek lengkap (benda + tempatnya), jangan pakai meme atau potongan benda.',
    );
  }
};
