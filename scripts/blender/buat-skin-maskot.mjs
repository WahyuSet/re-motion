// Generator tekstur skin 1024x1024 maskot casual (@okesini-id) untuk UV character-medium.glb (Kenney CC0).
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import sharp from 'sharp';

export const SVG_SKIN_MASKOT = `<svg width="1024" height="1024" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="skinGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#F6A484"/>
      <stop offset="1" stop-color="#F1926E"/>
    </linearGradient>
    <linearGradient id="jeansGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#224D78"/>
      <stop offset="1" stop-color="#193A5C"/>
    </linearGradient>
    <linearGradient id="jacketGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#EE6734"/>
      <stop offset="1" stop-color="#DC5220"/>
    </linearGradient>
  </defs>

  <!-- ===== KEPALA, LEHER & RAMBUT HITAM RAPI SISIR SAMPING (0..639, 0..490) ===== -->
  <rect x="0" y="0" width="639" height="490" fill="url(#skinGrad)"/>
  <path fill="#EC8662" opacity="0.5" d="M321.5 479 L247.8 472.05 Q199.85 273.75 282.15 295.2 298.25 299.35 321.5 299.55 344.75 299.35 360.85 295.2 443.15 273.75 395.2 472.05 L321.5 479"/>
  <path fill="#EA7B5E" d="M183.45 220.7 L188.95 218.55 193.4 219.75 186.35 223.85 180.45 230.8 178.85 239.2 181.15 246.25 185.5 251.2 191.4 254.8 195.9 257.2 194.2 258.4 185.55 256.7 177.8 251.05 173.4 242.75 172.85 236.95 174.35 230.55 178 224.9 Z M195.75 237.6 Q196.2 240.65 195.4 242.95 194.5 245.3 192.8 245.6 191.15 245.85 189.65 243.8 188.1 241.9 187.65 238.85 187.15 235.75 188.05 233.4 188.9 231.1 190.55 230.85 192.25 230.55 193.8 232.55 195.25 234.5 195.75 237.6 Z"/>
  <path fill="#EA7B5E" d="M443.25 237.6 Q443.75 234.5 445.2 232.55 446.75 230.55 448.45 230.85 450.1 231.1 450.95 233.4 451.85 235.75 451.35 238.85 450.9 241.9 449.35 243.8 447.85 245.85 446.2 245.6 444.5 245.3 443.6 242.95 442.8 240.65 443.25 237.6 M455.55 220.7 L462.25 226.4 465.6 233.5 466.15 239.35 464.65 245.7 460.95 251.4 453.3 256.8 444.8 258.4 442.8 257.2 446.35 255.3 453.3 251.35 458.5 246.2 460.15 239.2 458.2 230.2 452.65 223.85 445.6 219.75 449.75 218.5 Z"/>

  <!-- Rambut hitam rapi disisir ke samping -->
  <path fill="#1E2028" d="M0 0 L639 0 L639 318 Q585 304 542 280 Q502 254 465 214 Q455 204 443 210 Q435 218 430 232 Q424 242 405 235 Q396 225 400 198 Q402 172 390 156 Q370 176 322 178 Q290 178 274 166 Q266 156 268 148 Q252 152 244 168 Q239 182 242 208 Q244 228 232 236 Q216 242 208 232 Q203 218 195 210 Q183 204 173 214 Q136 254 96 280 Q53 304 0 318 Z"/>
  <path fill="#14161C" d="M266 130 Q268 156 292 172 Q338 184 388 156 Q364 146 318 146 Q282 146 266 130 Z"/>
  <path fill="#313544" opacity="0.7" d="M278 134 Q326 116 382 138 Q350 144 300 142 Z"/>
  <path fill="#313544" opacity="0.55" d="M286 154 Q334 156 376 146 Q356 164 314 166 Z"/>

  <!-- Mata ramah, alis gelap, hidung, senyum hangat -->
  <ellipse cx="286" cy="218" rx="9" ry="9.5" fill="#18181B"/>
  <ellipse cx="356" cy="218" rx="9" ry="9.5" fill="#18181B"/>
  <circle cx="283.5" cy="214.5" r="2.6" fill="#FFFFFF" opacity="0.88"/>
  <circle cx="353.5" cy="214.5" r="2.6" fill="#FFFFFF" opacity="0.88"/>
  <path fill="none" stroke="#1E2028" stroke-width="10" stroke-linecap="round" d="M271 196 Q285 190 299 196"/>
  <path fill="none" stroke="#1E2028" stroke-width="10" stroke-linecap="round" d="M343 196 Q357 190 371 196"/>
  <path fill="#E57A58" d="M313 244 Q310 241 312 238 L331 238 Q333 241 330 244 Q322 248 313 244 Z"/>
  <ellipse cx="272" cy="242" rx="14" ry="8" fill="#F07D63" opacity="0.20"/>
  <ellipse cx="370" cy="242" rx="14" ry="8" fill="#F07D63" opacity="0.20"/>
  <path fill="none" stroke="#5A2A20" stroke-width="8" stroke-linecap="round" d="M304 263 Q321 275 339 262"/>

  <!-- ===== BADAN: JAKET ORANYE KASUAL + KAUS PUTIH + BADGE KUNING (0..639, 490..1024) ===== -->
  <rect x="0" y="490" width="639" height="534" fill="url(#jacketGrad)"/>
  <rect x="0" y="998" width="160" height="26" fill="#C94617"/>
  <rect x="483" y="998" width="156" height="26" fill="#C94617"/>
  <path fill="#F8FAFC" d="M294 755 L350 755 L348 1024 L296 1024 Z"/>
  <rect x="285" y="755" width="9" height="269" fill="#BA3E12"/>
  <rect x="350" y="755" width="9" height="269" fill="#BA3E12"/>
  <path fill="#F6A484" d="M302 742 Q322 778 342 742 Z"/>
  <rect x="307" y="852" width="30" height="10" rx="5" fill="#F5C518"/>
  <rect x="260" y="936" width="20" height="6" rx="3" fill="#BA3E12" opacity="0.7"/>
  <rect x="364" y="936" width="20" height="6" rx="3" fill="#BA3E12" opacity="0.7"/>

  <!-- ===== SEPATU SNEAKERS, LENGAN GULUNG & TELAPAK TANGAN (639..1024, 0..764) ===== -->
  <rect x="639" y="0" width="385" height="134" fill="#D47452"/>
  <rect x="639" y="134" width="185" height="390" fill="#E2E8F0"/>
  <path fill="#1E293B" d="M652 150 L800 150 L778 278 Q726 308 674 278 Z"/>
  <path fill="#F8FAFC" d="M686 150 L766 150 L756 208 Q726 220 696 208 Z"/>
  <rect x="708" y="220" width="36" height="5" rx="2.5" fill="#F8FAFC"/>
  <rect x="708" y="232" width="36" height="5" rx="2.5" fill="#F8FAFC"/>
  <rect x="708" y="244" width="36" height="5" rx="2.5" fill="#F8FAFC"/>

  <path fill="#1E293B" d="M652 325 L800 325 L778 453 Q726 483 674 453 Z"/>
  <path fill="#F8FAFC" d="M686 325 L766 325 L756 383 Q726 395 696 383 Z"/>
  <rect x="708" y="395" width="36" height="5" rx="2.5" fill="#F8FAFC"/>
  <rect x="708" y="407" width="36" height="5" rx="2.5" fill="#F8FAFC"/>
  <rect x="708" y="419" width="36" height="5" rx="2.5" fill="#F8FAFC"/>

  <rect x="824" y="134" width="200" height="390" fill="url(#skinGrad)"/>
  <rect x="639" y="524" width="385" height="240" fill="url(#skinGrad)"/>
  <rect x="639" y="524" width="385" height="62" fill="#EE6734"/>
  <rect x="639" y="582" width="385" height="10" fill="#BA3E12"/>

  <!-- ===== CELANA CHINO NAVY + IKAT PINGGANG (611..1024, 764..1024) ===== -->
  <rect x="611" y="764" width="413" height="260" fill="url(#jeansGrad)"/>
  <rect x="611" y="776" width="413" height="18" fill="#1E293B"/>
  <rect x="794" y="775" width="28" height="20" rx="3" fill="#94A3B8"/>
  <rect x="611" y="992" width="413" height="12" fill="#142E4A"/>
</svg>`;

export const buatSkinMaskot = async (outPath = path.join(os.tmpdir(), 'okesini-maskot-skin.png')) => {
  fs.mkdirSync(path.dirname(outPath), {recursive: true});
  await sharp(Buffer.from(SVG_SKIN_MASKOT)).resize(1024, 1024).png().toFile(outPath);
  return outPath;
};

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const idx = process.argv.indexOf('--out');
  const target = idx >= 0 && process.argv[idx + 1] ? path.resolve(process.argv[idx + 1]) : undefined;
  const hasil = await buatSkinMaskot(target);
  console.log(hasil);
}
