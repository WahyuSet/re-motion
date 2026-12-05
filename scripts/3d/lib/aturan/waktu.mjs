// W1-W6: setiap gerak terikat pada kata narasi, muat di dalam scene, dan sinkron antar-beat mode seri.
import {KANVAS, waktuGerak} from '../rencana.mjs';
import {cariKata, durasiScene, kataScene} from '../waktu.mjs';

const BATAS_JEDA_SFX_FRAME = 54; // 1.8 dtk di 30 fps
const BATAS_SCENE_PANJANG_FRAME = 225; // 7.5 dtk
const BATAS_SISA_NARASI_FRAME = 105; // 3.5 dtk

const jumlahKalimat = (teks) =>
  String(teks ?? '')
    .replace(/\*/g, '')
    .split(/[.!?]+/)
    .map((s) => s.trim())
    .filter(Boolean).length;

const cekSinkronBeatSeri = (ktx, entri, scene, kata, durasi, waktu, where, lapor) => {
  if (ktx.script?.mode !== 'seri' || waktu.size !== 1 || !kata.length) return;
  const satu = waktu.values().next().value;
  let sfxAkhir = null;
  for (const ev of scene?.sfx ?? []) {
    if (!ev?.di || ev.name === 'ding') continue;
    const f = cariKata(kata, String(ev.di), 1, ktx.modul).frame;
    if (f !== null && (sfxAkhir === null || f > sfxAkhir.frame)) sfxAkhir = {frame: f, kata: ev.di};
  }
  if (sfxAkhir && sfxAkhir.frame - satu.mulai >= BATAS_JEDA_SFX_FRAME) {
    const jeda = ((sfxAkhir.frame - satu.mulai) / KANVAS.fps).toFixed(1);
    lapor.warn(
      where,
      `W6 hanya 1 gerak ("${satu.jenis}" di frame ${satu.mulai}), padahal SFX fisik pada kata "${sfxAkhir.kata}" baru terjadi ${jeda} dtk kemudian (frame ${sfxAkhir.frame}).`,
      `Pecah tahapan kejadian di Python menjadi @gerak terpisah dan picu di kata "${sfxAkhir.kata}" pada ${ktx.slug}.3d.json agar visual tidak mendahului narasi.`,
    );
    return;
  }
  const akhirKata = kata[kata.length - 1]?.start ?? 0;
  if (durasi >= BATAS_SCENE_PANJANG_FRAME && jumlahKalimat(scene?.narasi) >= 2 && akhirKata - satu.selesai >= BATAS_SISA_NARASI_FRAME) {
    const sisa = ((akhirKata - satu.selesai) / KANVAS.fps).toFixed(1);
    lapor.warn(
      where,
      `W6 scene panjang multi-kalimat (${(durasi / KANVAS.fps).toFixed(1)} dtk) hanya punya 1 gerak ("${satu.jenis}", selesai di frame ${satu.selesai}), menyisakan ${sisa} dtk narasi tanpa pemicu visual baru.`,
      `Pecah beat visual berikutnya ke @gerak terpisah dengan kata pemicu "di" sesuai kalimat lanjutannya di ${ktx.slug}.3d.json.`,
    );
  }
};

const cekKataScene = (ktx, entri, where, lapor) => {
  const i = entri.scene - 1;
  const scene = ktx.script.scenes[i];
  if (!scene.narasi) return true;
  const audio = `public/${ktx.script.narasiAudio ?? `audio/${ktx.slug}`}/kata.json`;
  const fix = `Buat ulang ${audio} dari audio scene ini, lalu ulangi cek.`;
  if (!ktx.kataJson) {
    lapor.err(where, `W1 ${audio} belum ada.`, fix);
    return false;
  }
  const kata = ktx.kataJson[String(i)];
  if (!kata?.length) {
    lapor.err(where, `W1 ${audio} tidak punya entri "${i}" untuk scene ini.`, fix);
    return false;
  }
  const jumlah = ktx.modul.kata.parseWords(scene.narasi.trim()).length;
  if (kata.length !== jumlah) {
    lapor.err(where, `W1 narasi punya ${jumlah} kata, tetapi kata.json punya ${kata.length}.`, fix);
    return false;
  }
  return true;
};

export const cekWaktu = (ktx, klip, lapor) =>
  klip.filter((entri) => {
    const where = `klip scene ${entri.scene}`;
    if (!cekKataScene(ktx, entri, where, lapor)) return false;
    const kata = kataScene(ktx.script, ktx.kataJson, entri.scene - 1, ktx.modul, KANVAS.fps);
    const daftarKata = kata.map((w) => ktx.modul.kata.normalizeWord(w.word)).join(' ');
    let sah = true;
    const err = (msg, fix) => {
      sah = false;
      lapor.err(where, msg, fix);
    };

    const terbaca = (entri.gerak ?? []).filter((g) => {
      const hasil = cariKata(kata, String(g.di ?? ''), g.ke ?? 1, ktx.modul);
      if (!hasil.jumlah) {
        err(`W2 kata "${g.di ?? ''}" untuk gerak "${g.jenis}" tidak ada di narasi.`, `Pilih kata dari: ${daftarKata}.`);
        return false;
      }
      if (hasil.idx < 0) {
        err(`W3 kata "${g.di}" hanya muncul ${hasil.jumlah} kali, "ke" tertulis ${g.ke}.`, `Isi "ke" antara 1 dan ${hasil.jumlah}.`);
        return false;
      }
      return true;
    });

    const durasi = durasiScene(ktx.script, ktx.kataJson, entri.scene - 1, ktx.modul, KANVAS.fps);
    const waktu = new Map(terbaca.map((g) => [g.jenis, waktuGerak(ktx, entri, g)]));
    for (const [jenis, w] of waktu) {
      if (w.selesai > durasi) {
        err(`W4 gerak "${jenis}" selesai di frame ${w.selesai}, scene berakhir di frame ${durasi}.`, 'Pilih kata pemicu yang lebih awal.');
      }
      for (const b of ktx.katalog.set[entri.set].gerak[jenis].butuh ?? []) {
        const dulu = waktu.get(b);
        if (dulu && w.mulai < dulu.selesai) {
          err(`W5 gerak "${jenis}" mulai di frame ${w.mulai}, sebelum "${b}" selesai di frame ${dulu.selesai}.`, `Pilih kata pemicu yang lebih akhir untuk "${jenis}" atau lebih awal untuk "${b}".`);
        }
      }
    }
    if (sah) cekSinkronBeatSeri(ktx, entri, ktx.script.scenes[entri.scene - 1], kata, durasi, waktu, where, lapor);
    return sah;
  });
