// Sintesis efek suara (SFX) komedi & explainer bebas lisensi (100% matematis di Node)
// ke public/sfx/*.wav (44.1 kHz, 16-bit mono PCM).
//
// Daftar SFX komedi:
// - boing.wav : bunyi per/kartun melenting saat objek lucu nongol (peek / pop komedi)
// - boom.wav  : bass drop meme (vine boom style) saat punchline / plot twist
// - womp.wav  : nada turun kecewa ("womp womp") saat potongan biaya / rugi / zonk
// - slap.wav  : bunyi tepok / gepeng saat objek ketiban beban
// - ding.wav  : lonceng ting! cerah saat solusi / poin benar muncul
//
// Pakai: node scripts/buat-sfx-explainer.mjs

import fs from 'node:fs/promises';
import path from 'node:path';

const SR = 44100;
const TAU = Math.PI * 2;

const prng = (seed) => () => {
  let t = (seed += 0x6d2b79f5);
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 2147483648 - 1;
};

const buatSamples = (durasi, fn) => {
  const n = Math.round(durasi * SR);
  const out = new Float64Array(n);
  let maks = 0;
  for (let i = 0; i < n; i++) {
    const v = fn(i / SR, i / n, i);
    out[i] = v;
    if (Math.abs(v) > maks) maks = Math.abs(v);
  }
  const skala = maks > 0 ? 0.85 / maks : 1;
  for (let i = 0; i < n; i++) out[i] *= skala;
  return out;
};

const tulisWav = async (file, samples) => {
  const dataSize = samples.length * 2;
  const buf = Buffer.alloc(44 + dataSize);
  buf.write('RIFF', 0);
  buf.writeUInt32LE(36 + dataSize, 4);
  buf.write('WAVEfmt ', 8);
  buf.writeUInt32LE(16, 16);
  buf.writeUInt16LE(1, 20);
  buf.writeUInt16LE(1, 22);
  buf.writeUInt32LE(SR, 24);
  buf.writeUInt32LE(SR * 2, 28);
  buf.writeUInt16LE(2, 32);
  buf.writeUInt16LE(16, 34);
  buf.write('data', 36);
  buf.writeUInt32LE(dataSize, 40);
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    buf.writeInt16LE(Math.round(s * 32767), 44 + i * 2);
  }
  await fs.writeFile(file, buf);
};

// 1. boing: per kartun melenting (frekuensi berayun naik-turun dengan vibrato cepat)
const buatBoing = () => {
  let phase = 0;
  return buatSamples(0.45, (t) => {
    const pitchGlide = 180 + 260 * (1 - Math.exp(-t * 10));
    const wobble = Math.sin(TAU * 19 * t) * 75 * Math.exp(-t * 4.5);
    const freq = pitchGlide + wobble;
    phase += (TAU * freq) / SR;
    const env = Math.min(1, t / 0.004) * Math.exp(-t * 5.8);
    return (Math.sin(phase) + 0.35 * Math.sin(phase * 2) + 0.15 * Math.sin(phase * 3)) * env;
  });
};

// 2. boom: vine-boom style sub-bass drop untuk punchline komedi
const buatBoom = () => {
  const rand = prng(303);
  let phase = 0;
  return buatSamples(0.65, (t) => {
    const freq = 38 + 140 * Math.exp(-t * 22);
    phase += (TAU * freq) / SR;
    const sub = Math.tanh(Math.sin(phase) * 2.2) * Math.exp(-t * 4.8);
    const punch = rand() * Math.exp(-t * 95) * 0.45;
    const attack = Math.min(1, t / 0.002);
    return (sub + punch) * attack;
  });
};

// 3. womp: 2 nada turun sedih/kecewa ("womp-womp" komedi saat rugi/zonk)
const buatWomp = () => {
  let phase = 0;
  return buatSamples(0.62, (t) => {
    const note2 = t >= 0.28;
    const localT = note2 ? t - 0.28 : t;
    const baseFreq = note2 ? 195 - 55 * (localT / 0.34) : 233 - 25 * (localT / 0.28);
    const vibrato = Math.sin(TAU * 7 * localT) * 4;
    phase += (TAU * (baseFreq + vibrato)) / SR;
    const gate = Math.min(1, localT / 0.012) * Math.exp(-localT * (note2 ? 4.5 : 3.2));
    return (Math.sin(phase) + 0.5 * Math.sin(phase * 2) + 0.25 * Math.sin(phase * 3)) * gate;
  });
};

// 4. slap: bunyi tepok/gepeng komedi saat ketiban beban
const buatSlap = () => {
  const rand = prng(404);
  let phase = 0;
  return buatSamples(0.2, (t) => {
    const freq = 120 + 480 * Math.exp(-t * 65);
    phase += (TAU * freq) / SR;
    const snap = rand() * Math.exp(-t * 75) * 0.8;
    const body = Math.sin(phase) * Math.exp(-t * 35) * 0.7;
    return (snap + body) * Math.min(1, t / 0.0015);
  });
};

// 5. ding: lonceng kristal cerah saat ide/jawaban benar
const buatDing = () => {
  let p1 = 0, p2 = 0, p3 = 0;
  return buatSamples(0.55, (t) => {
    p1 += (TAU * 1567.98) / SR; // G6
    p2 += (TAU * 3135.96) / SR; // G7
    p3 += (TAU * 4703.94) / SR;
    const env = Math.min(1, t / 0.002) * Math.exp(-t * 7.5);
    return (Math.sin(p1) + 0.35 * Math.sin(p2) * Math.exp(-t * 14) + 0.12 * Math.sin(p3) * Math.exp(-t * 25)) * env;
  });
};

// 6. crack: bunyi patah kayu/bambu/beton (transient tajam ber-crackle + resonansi kayu)
const buatCrack = () => {
  const rand = prng(606);
  let lp = 0;
  let phase = 0;
  return buatSamples(0.36, (t) => {
    const snap1 = rand() * Math.exp(-t * 58);
    const snap2 = t > 0.045 ? rand() * Math.exp(-(t - 0.045) * 42) * 0.85 : 0;
    const raw = snap1 + snap2;
    lp += (raw - lp) * 0.35;
    const freq = 160 + 240 * Math.exp(-t * 28);
    phase += (TAU * freq) / SR;
    const body = Math.sin(phase) * Math.exp(-t * 26) * 0.45;
    return (raw - lp * 0.5 + body) * Math.min(1, t / 0.0015);
  });
};

// 7. splash: bunyi nyemplung air (plop naik cepat + semburan noise gelembung)
const buatSplash = () => {
  const rand = prng(707);
  let lp = 0;
  let phase = 0;
  return buatSamples(0.58, (t) => {
    const plopF = 240 + 520 * Math.min(1, t / 0.065);
    phase += (TAU * plopF) / SR;
    const plop = Math.sin(phase) * Math.exp(-t * 22) * 0.55;
    const n = rand();
    lp += (n - lp) * (0.14 + 0.12 * Math.exp(-t * 5));
    const spray = (lp * 1.4 + n * 0.25) * Math.min(1, t / 0.025) * Math.exp(-t * 5.2);
    return plop + spray;
  });
};

// 8. wind: hembusan angin kencang berayun
const buatWind = () => {
  const rand = prng(808);
  let lp1 = 0;
  let lp2 = 0;
  return buatSamples(1.15, (t, p) => {
    const n = rand();
    const cut = 0.04 + 0.07 * Math.sin(Math.PI * p);
    lp1 += (n - lp1) * cut;
    lp2 += (lp1 - lp2) * cut;
    const env = Math.sin(Math.PI * p) ** 1.3;
    return (lp1 - lp2) * 5.5 * env;
  });
};

// 9. clank: benturan baja / pemasangan rangka logam
const buatClank = () => {
  const rand = prng(909);
  const freqs = [310, 682, 1140, 1895, 2740];
  const ph = freqs.map(() => 0);
  return buatSamples(0.48, (t) => {
    let sig = rand() * Math.exp(-t * 110) * 0.55;
    for (let i = 0; i < freqs.length; i++) {
      ph[i] += (TAU * freqs[i]) / SR;
      sig += Math.sin(ph[i]) * Math.exp(-t * (8 + i * 5.5)) * (0.45 / (i + 1));
    }
    return sig * Math.min(1, t / 0.0012);
  });
};

// 10. rumble: gemuruh rendah tanah ambles / beban berat
const buatRumble = () => {
  const rand = prng(1010);
  let lp = 0;
  let phase = 0;
  return buatSamples(0.75, (t, p) => {
    const n = rand();
    lp += (n - lp) * 0.035;
    phase += (TAU * (52 - 14 * p)) / SR;
    const env = Math.min(1, t / 0.04) * Math.exp(-t * 3.2);
    return (lp * 3.8 + Math.sin(phase) * 0.55) * env;
  });
};

// 11. switch: klik saklar mekanis untuk lampu sorot malam
const buatSwitch = () => {
  const rand = prng(1111);
  let phase = 0;
  return buatSamples(0.24, (t) => {
    const click = rand() * Math.exp(-t * 140) * 0.9;
    phase += (TAU * 920) / SR;
    const relay = Math.sin(phase) * Math.exp(-t * 55) * 0.5;
    const hum = Math.sin(TAU * 120 * t) * Math.min(1, t / 0.02) * Math.exp(-t * 14) * 0.18;
    return (click + relay + hum) * Math.min(1, t / 0.001);
  });
};

// 12. wave: gulungan ombak laut naik, pecah berbuih, lalu surut alami
const buatWave = () => {
  const rand = prng(1212);
  let lpSub = 0;
  let lpMid = 0;
  let lpHi = 0;
  return buatSamples(1.65, (t, p) => {
    const n = rand();
    // Envelope gulungan naik cepat -> puncak pecah di ~38% -> surut panjang alami.
    const swellEnv = Math.sin(Math.PI * Math.pow(p, 0.72)) ** 1.35;
    const crestEnv = Math.exp(-(((p - 0.42) / 0.17) ** 2)) * 0.95 + Math.exp(-Math.max(0, p - 0.42) * 3.8) * 0.55 * (p > 0.30 ? Math.min(1, (p - 0.30) / 0.12) : 0);
    const churn = 0.86 + 0.14 * Math.sin(TAU * 4.2 * t + 0.7 * Math.sin(TAU * 1.6 * t));

    const cutSub = 0.016 + 0.018 * swellEnv;
    lpSub += (n - lpSub) * cutSub;

    const cutMid = 0.09 + 0.18 * Math.min(1, crestEnv);
    lpMid += (n - lpMid) * cutMid;
    lpHi += (lpMid - lpHi) * 0.032;
    const foam = (lpMid - lpHi) * crestEnv * churn;

    const tailFade = p > 0.86 ? (1 - p) / 0.14 : 1;
    const headFade = Math.min(1, t / 0.06);
    return (lpSub * 4.2 * swellEnv + foam * 2.1) * headFade * tailFade;
  });
};

const outDir = path.resolve('public/sfx');
await fs.mkdir(outDir, {recursive: true});

const daftar = [
  ['boing.wav', buatBoing()],
  ['boom.wav', buatBoom()],
  ['womp.wav', buatWomp()],
  ['slap.wav', buatSlap()],
  ['ding.wav', buatDing()],
  ['crack.wav', buatCrack()],
  ['splash.wav', buatSplash()],
  ['wind.wav', buatWind()],
  ['clank.wav', buatClank()],
  ['rumble.wav', buatRumble()],
  ['switch.wav', buatSwitch()],
  ['wave.wav', buatWave()],
];

const timpa = process.argv.includes('--timpa');
for (const [nama, samples] of daftar) {
  const file = path.join(outDir, nama);
  const ada = await fs.access(file).then(() => true, () => false);
  if (ada && !timpa) {
    console.log(`  lewat public/sfx/${nama} (sudah ada; pakai --timpa untuk menimpa)`);
    continue;
  }
  await tulisWav(file, samples);
  const {size} = await fs.stat(file);
  console.log(`  public/sfx/${nama} (${(samples.length / SR).toFixed(2)} dtk, ${Math.round(size / 1024)} KB)`);
}
console.log(`Selesai memeriksa ${daftar.length} SFX komedi & fisika di public/sfx/.`);
