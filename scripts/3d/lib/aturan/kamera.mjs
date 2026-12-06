// K1-K7: menjaga variasi sudut (K1-K3), variasi gaya gerak (K4), pacing multi-beat (K5), Hero Anchor (K6), serta transisi & Dutch angle (K7) pada mode seri.
import {KANVAS} from '../rencana.mjs';
import {durasiScene} from '../waktu.mjs';

const faseSama = (a, b) =>
  Boolean(a && b && a.label === b.label && a.judul === b.judul && (a.warna ?? 'biru') === (b.warna ?? 'biru'));

const durasiEfektifDetik = (ktx, sceneIdx) => {
  const scenes = ktx.script?.scenes ?? [];
  const scene = scenes[sceneIdx];
  if (!scene) return null;
  const terakhir = sceneIdx === scenes.length - 1;
  const raw = ktx.modul ? durasiScene(ktx.script, ktx.kataJson, sceneIdx, ktx.modul, KANVAS.fps) : null;
  const tahanAkhir = terakhir && ktx.modul ? ktx.modul.TAHAN_AKHIR : 0;
  const berikut = !terakhir && ktx.modul ? ktx.modul.kata.transitionFrames(scenes[sceneIdx + 1]?.transition ?? 'none') : 0;
  const efektif =
    raw !== null
      ? Math.max(0, raw - tahanAkhir - (scene.tahan ?? 0) - berikut)
      : Math.max(0, (scene.duration ?? 0) - (scene.tahan ?? 0));
  return efektif / KANVAS.fps;
};

const adaRollNonNol = (cam) => {
  if (cam.roll !== undefined) {
    const [r0, r1] = rentangAngka(cam.roll, 0);
    if (Math.max(Math.abs(r0), Math.abs(r1)) > 0.1) return true;
  }
  return Array.isArray(cam.jalur) && cam.jalur.some((pt) => Math.abs(Number(pt?.roll ?? 0)) > 0.1);
};

const rentangAngka = (nilai, bawaan = 0) => {
  if (Array.isArray(nilai) && nilai.length === 2) return [Number(nilai[0]), Number(nilai[1])];
  const v = Number(nilai ?? bawaan);
  return [v, v];
};

const jarakVec3 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

const titikOrbit = (orbit, t) => {
  const p0 = orbit.pusat;
  const p1 = orbit.pusat_ke ?? p0;
  const cx = p0[0] + (p1[0] - p0[0]) * t;
  const cy = p0[1] + (p1[1] - p0[1]) * t;
  const cz = p0[2] + (p1[2] - p0[2]) * t;
  const [r0, r1] = rentangAngka(orbit.radius, 8);
  const [a0, a1] = rentangAngka(orbit.sudut, 0);
  const [e0, e1] = rentangAngka(orbit.elevasi, 12).map((e) => Math.max(-82, Math.min(82, e)));
  const rad = r0 + (r1 - r0) * t;
  const az = ((a0 + (a1 - a0) * t) * Math.PI) / 180;
  const el = ((e0 + (e1 - e0) * t) * Math.PI) / 180;
  const h = rad * Math.cos(el);
  return {
    pos: [cx + h * Math.sin(az), cy - h * Math.cos(az), cz + rad * Math.sin(el)],
    lihat: [cx, cy, cz],
  };
};

const sudutDariVektor = (pos, lihat) => {
  const dx = pos[0] - lihat[0];
  const dy = pos[1] - lihat[1];
  const dz = pos[2] - lihat[2];
  const dist = Math.hypot(dx, dy, dz);
  const az = (Math.atan2(dx, -dy) * 180) / Math.PI;
  const el = (Math.atan2(dz, Math.hypot(dx, dy)) * 180) / Math.PI;
  return {az, el, dist};
};

export const deltaSudut = (a, b) => ((((b - a + 540) % 360) + 360) % 360) - 180;

export const metrikKamera = (cam) => {
  const [lDef0, lDef1] = rentangAngka(cam.lensa, 30);
  const adaWhipBase = cam.gaya_kamera === 'whip';

  if (cam.orbit && !cam.jalur) {
    const [r0, r1] = rentangAngka(cam.orbit.radius, 8);
    const [az0, az1] = rentangAngka(cam.orbit.sudut, 0);
    const [el0, el1] = rentangAngka(cam.orbit.elevasi, 12).map((e) => Math.max(-82, Math.min(82, e)));
    const awal = titikOrbit(cam.orbit, 0);
    const akhir = titikOrbit(cam.orbit, 1);
    const rasioDist = r1 / Math.max(0.1, r0);
    const rasioLensa = lDef1 / Math.max(1, lDef0);
    return {
      az0,
      az1,
      el0,
      el1,
      dist0: r0,
      dist1: r1,
      sapuan: Math.abs(az1 - az0),
      dEl: Math.abs(el1 - el0),
      lensa0: lDef0,
      lensa1: lDef1,
      geserPos: jarakVec3(awal.pos, akhir.pos),
      geserTarget: jarakVec3(awal.lihat, akhir.lihat),
      rasioDist,
      rasioLensa,
      zoomFaktor: rasioLensa / rasioDist,
      adaWhip: adaWhipBase,
    };
  }

  let posisiTitik;
  let lihatTitik;
  let lensa0 = lDef0;
  let lensa1 = lDef1;
  let adaWhip = adaWhipBase;

  if (Array.isArray(cam.jalur) && cam.jalur.length > 0) {
    posisiTitik = cam.jalur.map((pt) => pt.posisi);
    let lihatKini = cam.lihat ?? [0, 0, 0];
    lihatTitik = cam.jalur.map((pt) => {
      if (pt.lihat) lihatKini = pt.lihat;
      return lihatKini;
    });
    const adaLensaJalur = cam.jalur.some((pt) => pt?.lensa !== undefined);
    if (adaLensaJalur) {
      let lensaKini = lDef0;
      const lensaTitik = cam.jalur.map((pt) => {
        if (pt?.lensa !== undefined) lensaKini = Number(pt.lensa);
        return lensaKini;
      });
      lensa0 = lensaTitik[0];
      lensa1 = lensaTitik[lensaTitik.length - 1];
    }
    adaWhip = adaWhipBase || cam.jalur.some((pt) => pt?.gaya === 'whip');
  } else {
    const p0 = cam.dari ?? [0, -8, 2];
    const p1 = cam.ke ?? p0;
    const l0 = cam.lihat ?? [0, 0, 0];
    const l1 = cam.lihat_ke ?? l0;
    posisiTitik = [p0, p1];
    lihatTitik = [l0, l1];
  }

  const sudutTitik = posisiTitik.map((p, i) => sudutDariVektor(p, lihatTitik[i]));
  const s0 = sudutTitik[0];
  const s1 = sudutTitik[sudutTitik.length - 1];
  let sapuan = Math.abs(deltaSudut(s0.az, s1.az));
  let geserPos = 0;
  let geserTarget = 0;
  if (sudutTitik.length > 2) {
    let sapuanTotal = 0;
    for (let i = 1; i < sudutTitik.length; i++) {
      sapuanTotal += Math.abs(deltaSudut(sudutTitik[i - 1].az, sudutTitik[i].az));
    }
    sapuan = Math.max(sapuan, sapuanTotal);
  }
  for (let i = 1; i < posisiTitik.length; i++) {
    geserPos += jarakVec3(posisiTitik[i - 1], posisiTitik[i]);
    geserTarget += jarakVec3(lihatTitik[i - 1], lihatTitik[i]);
  }
  const rasioDist = s1.dist / Math.max(0.1, s0.dist);
  const rasioLensa = lensa1 / Math.max(1, lensa0);
  return {
    az0: s0.az,
    az1: s1.az,
    el0: s0.el,
    el1: s1.el,
    dist0: s0.dist,
    dist1: s1.dist,
    sapuan,
    dEl: Math.abs(s1.el - s0.el),
    lensa0,
    lensa1,
    geserPos,
    geserTarget,
    rasioDist,
    rasioLensa,
    zoomFaktor: rasioLensa / rasioDist,
    adaWhip,
  };
};

export const klasifikasiGerakKamera = (cam) => {
  const m = metrikKamera(cam);
  if (m.sapuan < 6 && m.dEl < 5 && m.geserPos < 0.25 && m.geserTarget < 0.2 && Math.abs(m.rasioLensa - 1) < 0.06) {
    return 'diam';
  }
  if (m.adaWhip && (m.sapuan >= 12 || m.geserPos >= 0.8 || m.geserTarget >= 0.6 || Math.abs(m.zoomFaktor - 1) >= 0.15)) {
    return 'whip';
  }
  if (m.sapuan < 20 && ((m.rasioDist <= 0.85 && m.rasioLensa <= 0.87) || (m.rasioDist >= 1.18 && m.rasioLensa >= 1.15))) {
    return 'dolly-zoom';
  }
  if ((m.zoomFaktor >= 1.22 || m.rasioDist <= 0.82 || m.rasioLensa >= 1.22) && (m.sapuan < 18 || (m.zoomFaktor >= 1.45 && m.sapuan < 25))) {
    return 'zoom-in';
  }
  if ((m.zoomFaktor <= 0.82 || m.rasioDist >= 1.22 || m.rasioLensa <= 0.82) && (m.sapuan < 18 || (m.zoomFaktor <= 0.68 && m.sapuan < 25))) {
    return 'zoom-out';
  }
  if (m.sapuan >= 18 || (m.sapuan >= 14 && m.geserTarget < 0.8 && Math.abs(m.rasioDist - 1) < 0.25)) {
    return 'orbit';
  }
  if (m.sapuan < 8 && m.dEl < 8 && m.geserTarget < 0.25) {
    if (m.zoomFaktor >= 1.12) return 'zoom-in';
    if (m.zoomFaktor <= 0.89) return 'zoom-out';
  }
  if (m.geserTarget >= 0.45 || m.dEl >= 10 || m.geserPos >= 0.6) {
    return 'geser';
  }
  if (m.sapuan >= 10) return 'orbit';
  if (m.zoomFaktor > 1.06) return 'zoom-in';
  if (m.zoomFaktor < 0.94) return 'zoom-out';
  return 'geser';
};

export const cekKamera = (ktx, klip, lapor) => {
  if (ktx.script?.mode !== 'seri' || klip.length < 4) return;
  const urut = [...klip].sort((a, b) => a.scene - b.scene);
  const info = urut.map((entri) => {
    const cam = ktx.katalog.set[entri.set]?.kamera[entri.kamera];
    return {entri, cam, m: metrikKamera(cam), jenis: klasifikasiGerakKamera(cam)};
  });

  // K1: >= 75% shot terkumpul di koridor depan sempit (-25°..+25°).
  const depan = info.filter(
    ({m}) => Math.abs(deltaSudut(0, m.az0)) <= 25 && Math.abs(deltaSudut(0, m.az1)) <= 25 && m.sapuan <= 50,
  ).length;
  if (depan / info.length >= 0.75) {
    lapor.warn(
      'kamera',
      `K1 ${depan} dari ${info.length} shot hanya menembak dari koridor depan (-25°..+25°).`,
      'Variasikan kuadran sudut lewat kamera samping (+45°..+90° / -45°..-90°), OTS/belakang (±135°), atau mode orbit di katalog.json.',
    );
  }

  // K2: pada episode >= 6 shot, wajib ada variasi elevasi vertikal nyata & minimal 1 shot high-angle (>= 35°).
  if (info.length >= 6) {
    const semuaEl = info.flatMap(({m}) => [m.el0, m.el1]);
    const elMin = Math.min(...semuaEl);
    const elMax = Math.max(...semuaEl);
    if (elMax - elMin < 25 || elMax < 35) {
      lapor.warn(
        'kamera',
        `K2 rentang elevasi kamera terlalu datar (${Math.round(elMin)}°..${Math.round(elMax)}°).`,
        'Tambahkan minimal 1 shot high-angle / bird\'s-eye (>= 35°, mis. +55°) dan low-angle mendongak (<= 0°) agar sudut vertikal bervariasi.',
      );
    }
  }

  // K3: dua shot berurutan tidak boleh kembar (sudut, jarak, & gaya gerak identik tanpa sapuan orbit).
  for (let i = 1; i < info.length; i++) {
    const a = info[i - 1];
    const b = info[i];
    const dAz = Math.abs(deltaSudut(a.m.az0, b.m.az0));
    const dEl = Math.abs(b.m.el0 - a.m.el0);
    const dDist = Math.abs(b.m.dist0 - a.m.dist0) / Math.max(0.5, a.m.dist0, b.m.dist0);
    const sapuan = Math.max(a.m.sapuan, b.m.sapuan);
    if (dAz < 15 && dEl < 10 && dDist < 0.25 && sapuan < 20 && a.jenis === b.jenis) {
      lapor.warn(
        `klip scene ${b.entri.scene}`,
        `K3 sudut kamera terlalu mirip dengan scene ${a.entri.scene} (Δaz=${Math.round(dAz)}°, Δel=${Math.round(dEl)}°).`,
        `Geser sudut azimuth (>= 15°), ubah elevasi (>= 10°), ubah jarak (>= 25%), atau ganti gaya gerak kamera "${b.entri.kamera}".`,
      );
    }
  }

  // K4: cegah overuse orbit ("muter-muter") dan wajibkan variasi gaya gerak kamera.
  const jumlahOrbit = info.filter(({jenis}) => jenis === 'orbit').length;
  let streak = 0;
  let maksStreakOrbit = 0;
  for (const {jenis} of info) {
    streak = jenis === 'orbit' ? streak + 1 : 0;
    maksStreakOrbit = Math.max(maksStreakOrbit, streak);
  }
  if (jumlahOrbit / info.length > 0.4 || maksStreakOrbit >= 3) {
    lapor.warn(
      'kamera',
      `K4 terlalu banyak gerak orbit (${jumlahOrbit} dari ${info.length} shot orbit; maks. berurutan ${maksStreakOrbit}).`,
      'Batasi orbit <= 40% total shot & maks. 2 berturut-turut; ganti sebagian dengan diam (locked), zoom-in/punch-in, zoom-out, geser (truck/pedestal), atau whip.',
    );
  }
  if (info.length >= 6) {
    const jenisUnik = new Set(info.map(({jenis}) => jenis));
    const adaZoom = info.some(({jenis}) => jenis === 'zoom-in' || jenis === 'zoom-out' || jenis === 'dolly-zoom');
    if (jenisUnik.size < 3 || !adaZoom) {
      lapor.warn(
        'kamera',
        `K4 variasi gaya gerak kamera kurang (${jenisUnik.size} jenis: ${[...jenisUnik].join(', ')}${adaZoom ? '' : '; belum ada zoom-in/zoom-out'}).`,
        'Padukan minimal 3 gaya gerak berbeda (mis. diam, zoom-in/zoom-out, geser, whip, dan orbit selektif).',
      );
    }
  }

  // K5: pacing shot (babak > 8,5 dtk wajib multi-beat jalur), anti-dead-tail snappy > 6 dtk, & hook aktif.
  for (const {entri, cam, m, jenis} of info) {
    const sceneIdx = entri.scene - 1;
    const scene = ktx.script.scenes[sceneIdx];
    const detik = durasiEfektifDetik(ktx, sceneIdx);
    const multiBeat = Array.isArray(cam.jalur) && cam.jalur.length >= 3;
    if (detik !== null && detik > 8.5 && !multiBeat) {
      lapor.warn(
        `klip scene ${entri.scene}`,
        `K5 shot tunggal berdurasi ${detik.toFixed(1)} detik (> 8,5 dtk) tanpa multi-beat jalur.`,
        'Tambahkan 2-3 beat kamera di jalur (>= 3 titik) dalam scene yang sama agar tetap dinamis tanpa menambah waktu render, atau pecah jadi 2 shot (fase identik) bila ganti tahap.',
      );
    }
    if (detik !== null && detik > 6.0 && cam.gaya_kamera === 'snappy' && !cam.rentang && !multiBeat) {
      lapor.warn(
        `klip scene ${entri.scene}`,
        `K5 gaya_kamera "snappy" penuh pada klip ${detik.toFixed(1)} detik (> 6 dtk) membuat paruh akhir nyaris berhenti.`,
        'Tambahkan "rentang": [t0, t1], ubah ke jalur multi-beat (>= 3 titik), atau pakai gaya "halus"/"berat".',
      );
    }
    if (scene?.type === 'hook' && (jenis === 'diam' || (m.geserPos < 0.8 && m.sapuan < 12 && Math.abs(m.zoomFaktor - 1) < 0.12))) {
      lapor.warn(
        `klip scene ${entri.scene}`,
        'K5 hook pembuka (scene 1) nyaris statis.',
        'Beri gerak pembuka aktif sejak detik 1-2 (mis. push-in rentang [0, 0.35] + snappy, crane-down, atau orbit pembuka).',
      );
    }
  }

  // K6: Hero Anchor Angle ("jangkar": true) konsisten & muncul di minimal 2 titik non-berurutan untuk episode >= 8 shot.
  const jangkar = info.map((item, idx) => ({...item, idx})).filter(({cam}) => cam.jangkar === true);
  for (const j of jangkar) {
    const maksDist = Math.max(j.m.dist0, j.m.dist1);
    if (maksDist < 5.0) {
      lapor.warn(
        `klip scene ${j.entri.scene}`,
        `K6 kamera jangkar "${j.entri.kamera}" terlalu dekat (${maksDist.toFixed(1)} m < 5 m).`,
        'Pakai sudut wide 3/4 (jarak >= 5 m) sebagai Hero Anchor agar perubahan keseluruhan objek terlihat.',
      );
    }
  }
  if (jangkar.length >= 2) {
    const acuan = jangkar[0];
    for (const j of jangkar.slice(1)) {
      const dAz = Math.abs(deltaSudut(acuan.m.az0, j.m.az0));
      const dEl = Math.abs(j.m.el0 - acuan.m.el0);
      if (dAz > 15 || dEl > 10) {
        lapor.warn(
          `klip scene ${j.entri.scene}`,
          `K6 sudut kamera jangkar menyimpang dari jangkar scene ${acuan.entri.scene} (Δaz=${Math.round(dAz)}°, Δel=${Math.round(dEl)}°).`,
          'Samakan kuadran sudut awal (|Δaz| <= 15°, |Δel| <= 10°) antar shot Hero Anchor.',
        );
      }
    }
  }
  if (info.length >= 8 && (jangkar.length < 2 || jangkar[jangkar.length - 1].idx - jangkar[0].idx < 2)) {
    lapor.warn(
      'kamera',
      `K6 episode seri (${info.length} shot) belum memiliki minimal 2 shot Hero Anchor ("jangkar": true) non-berurutan.`,
      'Tandai 2-3 checkpoint progres (mis. awal, pertengahan, payoff) di sudut 3/4 konsisten dengan "jangkar": true di katalog.json.',
    );
  }

  // K7: transisi ciri khas antar-babak (Remotion fade/whip/zoom atau 3D whip) & disiplin Dutch angle (roll) khusus krisis.
  let jumlahBatasBabak = 0;
  const transBatasBabak = [];
  const semuaTrans = [];
  for (const {entri, cam, jenis} of info) {
    const sceneIdx = entri.scene - 1;
    const currScene = ktx.script.scenes[sceneIdx];
    const prevScene = sceneIdx > 0 ? ktx.script.scenes[sceneIdx - 1] : null;
    const trans = currScene?.transition ?? 'none';
    if (sceneIdx > 0 && trans !== 'none') semuaTrans.push(trans);
    if (prevScene && currScene?.fase && prevScene?.fase) {
      if (faseSama(prevScene.fase, currScene.fase)) {
        if (trans !== 'none') {
          lapor.warn(
            `klip scene ${entri.scene}`,
            `K7 transition "${trans}" dipakai di dalam babak fase yang sama dengan scene ${entri.scene - 1}.`,
            'Pakai hard cut (hapus transition / "none") di intra-babak agar HeaderFase tetap tenang.',
          );
        }
      } else {
        jumlahBatasBabak++;
        if (trans !== 'none') transBatasBabak.push(trans);
      }
    } else if (prevScene && currScene?.fase && !prevScene?.fase) {
      jumlahBatasBabak++;
      if (trans !== 'none') transBatasBabak.push(trans);
    }

    const warnaFase = currScene?.fase?.warna;
    const suasana = entri.suasana ?? cam.suasana ?? ktx.katalog.set[entri.set]?.suasana;
    if (
      adaRollNonNol(cam) &&
      jenis !== 'whip' &&
      (warnaFase === 'biru' || warnaFase === 'hijau') &&
      suasana !== 'tegang' &&
      suasana !== 'mendung'
    ) {
      lapor.warn(
        `klip scene ${entri.scene}`,
        `K7 Dutch angle (roll) dipakai pada shot ${warnaFase === 'hijau' ? 'selesai' : 'solusi'} (fase ${warnaFase}).`,
        'Hapus roll pada shot solusi/selesai; simpan Dutch angle khusus untuk puncak masalah/krisis (warna: "merah" / suasana tegang atau mendung).',
      );
    }
  }
  if (info.length >= 6 && jumlahBatasBabak >= 3) {
    const ada3dWhip = info.some(({jenis}) => jenis === 'whip');
    if (transBatasBabak.length === 0 && !ada3dWhip) {
      lapor.warn(
        'kamera',
        'K7 belum ada transisi ciri khas antar-babak (0 transisi Remotion & 0 shot 3D whip).',
        'Pasang 1 transisi ciri khas ("fade" cross-dissolve halus, atau "whip"/"zoom" selektif) di 2-4 batas pergantian babak utama, atau gunakan shot 3D whip (gaya_kamera: "whip").',
      );
    }
    const jenisTrans = new Set(semuaTrans);
    if (jenisTrans.size > 2) {
      lapor.warn(
        'kamera',
        `K7 memakai ${jenisTrans.size} jenis transisi berbeda (${[...jenisTrans].join(', ')}).`,
        'Batasi 1-2 jenis transisi ciri khas (mis. "fade", "whip", atau "zoom") agar identitas seri konsisten.',
      );
    }
  }
};
