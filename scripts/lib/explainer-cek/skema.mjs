// Pagar skema naskah explainer (S1, S2): nilai enum dan field aksi harus dikenal engine.
// Daftar di sini wajib sama dengan union type di src/explainer/types.ts
// dan field yang benar-benar dibaca hitungTransformItem di src/explainer/timing.ts.

export const MASUK = ['pop', 'drop', 'slide-left', 'slide-right', 'slide-up', 'grow-up', 'fade', 'none'];
export const KELUAR = ['fade', 'pop-out', 'slide-left', 'slide-right', 'slide-down', 'none'];
export const SIMBOL = ['larang', 'centang', 'silang', 'panah', 'tanya', 'retak', 'tetes-air', 'gelombang-air'];
export const SFX = ['whoosh', 'dum', 'tik', 'pop', 'swell', 'boing', 'boom', 'womp', 'slap', 'ding', 'fahh', 'ack', 'crack', 'splash', 'wind', 'clank', 'rumble', 'switch', 'wave'];
export const GAYA_TEKS = ['kotak', 'stiker'];
export const GAYA_SUBTITLE = ['kotak', 'aktif'];
export const GAYA_HUD = ['lengkap', 'bersih'];
export const MODE = ['standar', 'seri'];
export const NICHE = ['bahaya', 'rahasia', 'bangun', 'eksperimen'];
export const FORMAT_HOOK = ['pov', 'akibat', 'kenapa', 'peringatan', 'rahasia', 'hari-ke', 'bikin'];
export const KIND = ['prop', 'teks', 'simbol', 'callout'];
export const GAYA_CALLOUT = ['label', 'peringatan', 'info', 'aksen'];
export const WARNA_FASE = ['biru', 'merah', 'hijau', 'gelap'];
export const FORMAT = ['short', 'landscape'];
export const TRANSISI = ['none', 'whip', 'zoom', 'dorong', 'kartu', 'slide', 'wipe', 'fade'];
export const NEMPEL = ['bawah', 'kiri-bawah', 'kanan-bawah'];
export const TIPE_AKSI =['move', 'peek', 'grow', 'dim', 'shake', 'pulse', 'jump', 'wiggle', 'squash'];

const FIELD_UMUM = ['type', 'di', 'delay', 'durasi', 'sfx'];

export const FIELD_AKSI = {
  move: ['toX', 'toY', 'toScale', 'toRotate'],
  peek: ['dx', 'dy', 'rotate', 'tahan'],
  grow: ['toScale', 'toScaleX', 'toScaleY'],
  dim: ['toOpacity', 'to'],
  shake: ['intensitas'],
  pulse: ['sampai', 'skala'],
  jump: ['dy'],
  wiggle: ['rotate'],
  squash: [],
};

const cekEnum = (nilai, daftar, nama, where, lapor) => {
  if (nilai === undefined) return;
  if (!daftar.includes(nilai)) {
    lapor.err(where, `S1 ${nama} "${nilai}" tidak dikenal engine.`, `Pilih salah satu: ${daftar.join(', ')}`);
  }
};

const cekSfx = (nilai, where, lapor) => {
  if (nilai === undefined || nilai === false) return;
  cekEnum(nilai, SFX, 'sfx', where, lapor);
};

/** Field tingkat naskah (ExplainerScript) yang punya nilai enum. */
export const cekSkemaNaskah = (script, lapor) => {
  cekEnum(script?.format, FORMAT, 'format', 'naskah', lapor);
  cekEnum(script?.mode, MODE, 'mode', 'naskah', lapor);
  cekEnum(script?.niche, NICHE, 'niche', 'naskah', lapor);
  cekEnum(script?.formatHook, FORMAT_HOOK, 'formatHook', 'naskah', lapor);
  cekEnum(script?.gayaTeks, GAYA_TEKS, 'gayaTeks', 'naskah', lapor);
  cekEnum(script?.gayaSubtitle, GAYA_SUBTITLE, 'gayaSubtitle', 'naskah', lapor);
  cekEnum(script?.gayaHud, GAYA_HUD, 'gayaHud', 'naskah', lapor);
};

export const cekSkemaItem = (item, where, lapor) => {
  cekEnum(item.kind, KIND, 'kind', where, lapor);
  cekEnum(item.gayaCallout, GAYA_CALLOUT, 'gayaCallout', where, lapor);
  cekEnum(item.masuk, MASUK, 'masuk', where, lapor);
  cekEnum(item.keluar, KELUAR, 'keluar', where, lapor);
  cekEnum(item.simbol, SIMBOL, 'simbol', where, lapor);
  cekEnum(item.nempel, NEMPEL, 'nempel', where, lapor);
  cekSfx(item.sfx, where, lapor);

  for (const [ai, aksi] of (item.aksi ?? []).entries()) {
    const whereAksi = `${where} aksi[${ai + 1}]`;
    if (!TIPE_AKSI.includes(aksi.type)) {
      lapor.err(whereAksi, `S1 type "${aksi.type}" tidak dikenal engine.`, `Pilih salah satu: ${TIPE_AKSI.join(', ')}`);
      continue;
    }
    cekSfx(aksi.sfx, whereAksi, lapor);
    const boleh = [...FIELD_UMUM, ...FIELD_AKSI[aksi.type]];
    for (const field of Object.keys(aksi)) {
      if (!boleh.includes(field)) {
        lapor.warn(
          whereAksi,
          `S2 field '${field}' diabaikan engine untuk aksi type '${aksi.type}'.`,
          `Field yang dibaca untuk '${aksi.type}': ${boleh.join(', ')}`,
        );
      }
    }
  }
};
