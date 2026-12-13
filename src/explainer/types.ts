import type {TransitionType, WordTiming, YoutubeMeta} from '../types';

export type StageSymbolType =
  | 'larang'
  | 'centang'
  | 'silang'
  | 'panah'
  | 'tanya'
  | 'retak'
  | 'tetes-air'
  | 'gelombang-air';

export type StageEnterType =
  | 'pop'
  | 'drop'
  | 'slide-left'
  | 'slide-right'
  | 'slide-up'
  | 'grow-up'
  | 'fade'
  | 'none';

export type StageExitType =
  | 'fade'
  | 'pop-out'
  | 'slide-left'
  | 'slide-right'
  | 'slide-down'
  | 'none';

export type ExplainerSfxName =
  | 'whoosh'
  | 'dum'
  | 'tik'
  | 'pop'
  | 'swell'
  | 'boing'
  | 'boom'
  | 'womp'
  | 'slap'
  | 'ding'
  | 'fahh'
  | 'ack'
  | 'crack'
  | 'splash'
  | 'wind'
  | 'clank'
  | 'rumble'
  | 'switch'
  | 'wave';

export type SceneSfxEvent = {
  name: ExplainerSfxName;
  /** Kata di narasi saat SFX berbunyi (opsional; tanpa `di`, berbunyi di `delay`). */
  di?: string;
  delay?: number;
  volume?: number;
};

export type StageAction = {
  type: 'move' | 'peek' | 'grow' | 'dim' | 'shake' | 'pulse' | 'jump' | 'wiggle' | 'squash';
  di?: string;
  delay?: number;
  durasi?: number;
  sfx?: ExplainerSfxName | false;
  /** Untuk 'move' */
  toX?: number;
  toY?: number;
  toScale?: number;
  toRotate?: number;
  /** Untuk 'peek' */
  dx?: number;
  dy?: number;
  rotate?: number;
  tahan?: number;
  /** Untuk 'grow' */
  toScaleX?: number;
  toScaleY?: number;
  /** Untuk 'dim' */
  toOpacity?: number;
  /** Alias toOpacity untuk 'dim' */
  to?: number;
  /** Untuk 'shake' */
  intensitas?: number;
  /** Untuk 'pulse' */
  sampai?: string;
  skala?: number;
};

export type StageNempel = 'bawah' | 'kiri-bawah' | 'kanan-bawah';

export type CalloutStyle = 'label' | 'peringatan' | 'info' | 'aksen';

export type PhaseHeaderColor = 'biru' | 'merah' | 'hijau' | 'gelap';

export type PhaseHeader = {
  /** Kicker kapital di baris 1, contoh 'MASALAH: BAMBUNYA PATAH' atau 'SOLUSI'. */
  label: string;
  /** Judul tebal 2-4 kata; frasa di dalam *...* dibungkus kotak seleksi gaya Figma. */
  judul: string;
  warna?: PhaseHeaderColor;
};

/** Pengukur vertikal di sisi layar (kedalaman, tekanan, ketinggian air) untuk seri 3D. */
export type Pengukur = {
  /** Isi akhir 0..1 (0 = kosong, 1 = penuh). */
  ke: number;
  /** Isi awal 0..1, default 0. */
  dari?: number;
  /** Kata di narasi saat pengukur muncul dan mulai mengisi (default awal scene). */
  di?: string;
  /** Kata di narasi saat pengukur hilang (default akhir scene). */
  sampai?: string;
  sisi?: 'kiri' | 'kanan';
  /** Label kapital pendek di bawah tabung, contoh 'DALAM'. */
  label?: string;
  /** Warna isi, default biru air. */
  warna?: string;
};

/** Ikon ⏩ penanda lompatan waktu ("beberapa bulan kemudian"). */
export type LompatWaktu = {
  di?: string;
  sampai?: string;
};

export type StageItem = {
  kind?: 'prop' | 'teks' | 'simbol' | 'callout';
  /** Untuk kind 'prop': path di public/, contoh 'props/token-meteran.svg' */
  src?: string;
  bingkai?: boolean;
  /** Untuk kind 'teks' atau 'callout' */
  teks?: string;
  ukuran?: number;
  warna?: string;
  kotak?: string;
  /** Untuk kind 'callout': titik sasaran garis penunjuk pada objek 3D dalam persen layar (0..100). */
  targetX?: number;
  targetY?: number;
  gayaCallout?: CalloutStyle;
  /** Untuk kind 'simbol' */
  simbol?: StageSymbolType;
  /** Posisi tengah dalam persen layar (0..100) */
  x: number;
  y: number;
  width?: number;
  rotate?: number;
  zIndex?: number;
  float?: boolean;
  /**
   * Long: tempelkan sisi potongan gambar ke tepi layar (meme yang terpotong rata).
   * 'kiri-bawah' dan 'kanan-bawah' mengabaikan x dan y; 'bawah' mengabaikan y.
   */
  nempel?: StageNempel;
  /** Kata di narasi saat objek masuk */
  di?: string;
  delay?: number;
  /** Kata di narasi saat objek keluar */
  sampai?: string;
  endFrame?: number;
  masuk?: StageEnterType;
  keluar?: StageExitType;
  sfx?: ExplainerSfxName | false;
  aksi?: StageAction[];
};

type BaseExplainerScene = {
  /**
   * Durasi perkiraan (frame). Untuk scene bernarasi diabaikan: engine menghitung dari kata terakhir
   * narasi + jeda pendek. Dipakai hanya untuk scene tanpa narasi.
   */
  duration: number;
  /** Jeda tambahan (frame) setelah narasi scene ini selesai, misalnya jeda ketawa setelah punchline. */
  tahan?: number;
  transition?: TransitionType;
  narasi?: string;
  kata?: WordTiming[];
  accentColor?: string;
  bab?: string;
  /** Path gambar latar lokasi hybrid di public/ (contoh: 'latar/token-kos.png') */
  latar?: string;
  /**
   * Opsional, hanya kalau diminta: klip video di public/ sebagai latar scene (contoh: render Blender
   * 'klip/keramik/01.mp4'). Kalau diisi, menggantikan `latar` di layar. Klip harus minimal sepanjang scene.
   */
  latarVideo?: string;
  /** Opsional: header fase kiri atas + gradasi pengaman atas untuk seri "Bikin X dari Nol". */
  fase?: PhaseHeader;
  /** Opsional: pemicu SFX fisika/aksi 3D sinkron kata tanpa harus memasang prop 2D. */
  sfx?: SceneSfxEvent[];
  /** Opsional (seri 3D): pengukur vertikal di sisi layar. */
  pengukur?: Pengukur;
  /** Opsional (seri 3D): ikon ⏩ lompatan waktu. `true` = sepanjang scene. */
  lompatWaktu?: LompatWaktu | true;
};

export type SeriNiche = 'bahaya' | 'rahasia' | 'bangun' | 'eksperimen';

export type SeriHookFormat =
  | 'pov'
  | 'akibat'
  | 'kenapa'
  | 'peringatan'
  | 'rahasia'
  | 'hari-ke'
  | 'bikin';

export type HookScene = BaseExplainerScene & {
  type: 'hook';
  baris1: string;
  baris2?: string;
  /** Opsional: kata di narasi saat judul Frame-0 fade-out halus (bila kosong, tampil penuh sepanjang scene). */
  judulSampai?: string;
  utama?: StageItem;
  items?: StageItem[];
};

export type BeatScene = BaseExplainerScene & {
  type: 'beat';
  teks: string;
  di?: string;
  items?: StageItem[];
};

export type StageScene = BaseExplainerScene & {
  type: 'stage';
  judul?: string;
  judulDi?: string;
  items: StageItem[];
};

export type DiagramPotonganStep = {
  label: string;
  potong: string;
  sisa: string;
  di?: string;
  warna?: string;
};

export type DiagramPotonganScene = BaseExplainerScene & {
  type: 'diagram';
  mode: 'potongan';
  judul?: string;
  awal: {label: string; nilai: string};
  langkah: DiagramPotonganStep[];
  pembagi?: {label: string; nilai: string; di?: string};
  hasil: {label: string; nilai: string; di?: string};
  items?: StageItem[];
};

export type DiagramBataScene = BaseExplainerScene & {
  type: 'diagram';
  mode: 'grid-bata';
  judul?: string;
  pola: 'zigzag' | 'sejajar';
  baris?: number;
  kolom?: number;
  x?: number;
  y?: number;
  width?: number;
  rakitDi?: string;
  beban?: {
    nilai: number;
    satuan?: string;
    di?: string;
    angkaDi?: string;
  };
  items?: StageItem[];
};

export type DiagramScene = DiagramPotonganScene | DiagramBataScene;

export type ExplainerScene = HookScene | BeatScene | StageScene | DiagramScene;

export type ExplainerThumbArrow = {
  /** Titik awal panah dalam persen kanvas (0..100). */
  dariX: number;
  dariY: number;
  /** Titik ujung panah menunjuk misteri dalam persen kanvas (0..100). */
  keX: number;
  keY: number;
  /** Warna panah (default '#EA580C' oranye-merah ber-outline putih). */
  warna?: string;
};

export type ExplainerThumbData = {
  baris1: string;
  baris2?: string;
  src?: string;
  latar?: string;
  stabilo?: string;
  /** 'gelap' (default, scrim gelap + outline putih) atau 'cerah' (langit cerah 3D full-bleed, teks hitam + pill kuning berbingkai). */
  gaya?: 'gelap' | 'cerah';
  /** Panah lengkung penunjuk titik misteri di thumbnail. */
  panah?: ExplainerThumbArrow;
  items?: StageItem[];
};

export type ExplainerScript = {
  format?: 'short' | 'landscape';
  /** Mode produksi: 'standar' (default @okesini-id) atau 'seri' (Short 3D padat 55-75 dtk / Extended Domino 80-110 dtk, batas validator 45-110 dtk). */
  mode?: 'standar' | 'seri';
  /** Opsional (mode seri): rumpun niche episode untuk panduan produksi & validasi. */
  niche?: SeriNiche;
  /** Opsional (mode seri): pola hook utama/tambahan episode (selaras dengan katalog hook). */
  formatHook?: SeriHookFormat;
  bg?: string;
  watermark?: string | false;
  /** Gaya item teks panggung: 'kotak' (default) atau 'stiker' (die-cut, pinggiran putih, miring). */
  gayaTeks?: 'kotak' | 'stiker';
  /** Gaya subtitle: 'kotak' (default) atau 'aktif' (teks putih outline gelap, sorot otomatis kata yang sedang diucapkan). */
  gayaSubtitle?: 'kotak' | 'aktif';
  /** Gaya HUD atas: 'lengkap' (default, HeaderFase + judul Frame-0) atau 'bersih' (full 3D tanpa HeaderFase & judul Frame-0). */
  gayaHud?: 'lengkap' | 'bersih';
  scenes: ExplainerScene[];
  music?: string;
  musicVolume?: number;
  sfx?: boolean;
  voiceover?: string;
  narasiAudio?: string;
  narasiExt?: 'mp3' | 'wav' | 'm4a';
  youtube?: YoutubeMeta;
  thumbnail?: ExplainerThumbData;
};
