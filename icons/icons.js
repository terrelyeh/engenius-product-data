/* 客製樣板共用圖示 v1.2（2026-12-07）。來源：產品 repo templates/_shared/icons/icons.js，用法與規則見同資料夾 README.md
 * 兩層：
 *   ICON  小圖示 24×24：線寬 1.6、圓角端點、只用 currentColor，放在清單、按鈕、標籤
 *   ILLUS 示意圖 96×96：同一套造型的放大版，有正面與頂面，填色用 --ill-fill，線條用 --ill-line
 * 造型規則：一律正面視角，圓角 2–2.5（小圖示），主體不加漸層與陰影，狀態燈只用一個實心點
 */
const ICON = {
  ap:      '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="11.2" r="3"/><circle cx="12" cy="17.3" r=".9" fill="currentColor" stroke="none"/>',
  switch:  '<rect x="2" y="5.5" width="20" height="13" rx="2.2"/><path d="M5 10h1.8M8.3 10h1.8M11.6 10h1.8M5 14h1.8M8.3 14h1.8M11.6 14h1.8" stroke-width="2.2"/><rect x="15.8" y="8.6" width="3.6" height="6.8" rx=".8"/>',
  gateway: '<rect x="3" y="4.5" width="18" height="13" rx="2.8"/><circle cx="8.3" cy="11" r="2.8"/><path d="M5.5 11h5.6M8.3 8.2c-1 .9-1 4.7 0 5.6M8.3 8.2c1 .9 1 4.7 0 5.6"/><path d="M13.4 14h1.6M16.4 14h1.6" stroke-width="2.2"/><circle cx="17.2" cy="8.3" r=".9" fill="currentColor" stroke="none"/><path d="M6.5 17.5v2M17.5 17.5v2"/>',
  camera:  '<rect x="4" y="4.5" width="16" height="3.2" rx="1.4"/><path d="M6 7.7v1.8a6 6 0 0 0 12 0V7.7"/><circle cx="12" cy="11.6" r="2.3"/><circle cx="12" cy="11.6" r=".6" fill="currentColor" stroke="none"/>',
  nvs:     '<rect x="4" y="3.5" width="16" height="17" rx="2.5"/><rect x="7" y="6.8" width="10" height="3.2" rx=".9"/><rect x="7" y="11.4" width="10" height="3.2" rx=".9"/><circle cx="8.6" cy="17.4" r=".8" fill="currentColor" stroke="none"/><path d="M12.5 17.4h3.5"/>',
  pdu:     '<rect x="2.5" y="6.5" width="19" height="11" rx="2.2"/><rect x="5" y="9.5" width="3.6" height="5" rx="1.1"/><rect x="10.2" y="9.5" width="3.6" height="5" rx="1.1"/><circle cx="18.2" cy="12" r="1.6"/>',
  org:     '<path d="M4 20.5V7l8-3.5v17M12 9.5h8v11M2.5 20.5h19"/><path d="M7 9.5h2M7 13h2M7 16.5h2M15 13h2M15 16.5h2"/>',
  network: '<circle cx="12" cy="5.5" r="2.3"/><circle cx="5.5" cy="18" r="2.3"/><circle cx="18.5" cy="18" r="2.3"/><path d="M10.9 7.6l-4.3 8.2M13.1 7.6l4.3 8.2M7.8 18h8.4"/>',
  license: '<rect x="3" y="6" width="18" height="12" rx="2.2"/><circle cx="8.3" cy="12" r="2.2"/><path d="M10.5 12h7.3M15.6 12v2.2M17.8 12v1.6"/>',
  user:    '<circle cx="12" cy="8.3" r="3.6"/><path d="M5 20c.8-3.6 3.6-5.6 7-5.6s6.2 2 7 5.6"/>',
  email:   '<rect x="3" y="5.5" width="18" height="13" rx="2.2"/><path d="M3.6 7.2 12 13l8.4-5.8"/>',
  device:  '<rect x="6" y="6" width="12" height="12" rx="2.2"/><path d="M9.5 3v3M14.5 3v3M9.5 18v3M14.5 18v3M3 9.5h3M3 14.5h3M18 9.5h3M18 14.5h3"/>',
  serial:  '<path d="M4 6v12M7 6v12M10.5 6v12M13 6v12M16.5 6v12M20 6v12" /><path d="M7 6v12M16.5 6v12" stroke-width="2.4"/>',
  poe:     '<path d="M13.5 2.5 5.5 13.5h6l-1 8 8-11h-6z"/>',
  'poe-off': '<path d="M13.5 2.5 5.5 13.5h6l-1 8 8-11h-6z"/><path d="M3.5 3.5l17 17"/>',
};
const icon = (k, size = 20, extra = '') => `<svg class="ic" viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" ${extra}>${ICON[k] || ICON.device}</svg>`;

/* 示意圖 96×96：頂面＝--ill-top，正面＝--ill-fill，線＝--ill-line，細節＝--ill-detail，燈號＝--ill-led */
const ILLUS = {
  ap: `
    <path d="M18 62v4a16 16 0 0 0 16 16h28a16 16 0 0 0 16-16v-4" fill="var(--ill-top)"/>
    <rect x="18" y="14" width="60" height="62" rx="16" fill="var(--ill-fill)"/>
    <circle cx="48" cy="42" r="12" stroke="var(--ill-detail)"/>
    <circle cx="48" cy="42" r="5" stroke="var(--ill-detail)"/>
    <path d="M42 64h12" stroke="var(--ill-led)" stroke-width="3"/>`,
  switch: `
    <path d="M10 36 16 28h64l6 8z" fill="var(--ill-top)"/>
    <rect x="6" y="36" width="84" height="26" rx="3" fill="var(--ill-fill)"/>
    ${[0,1,2,3,4,5,6,7].map(i => `<rect x="${13 + i * 7.2}" y="41" width="5" height="4.2" rx=".8" stroke="var(--ill-detail)"/><rect x="${13 + i * 7.2}" y="50" width="5" height="4.2" rx=".8" stroke="var(--ill-detail)"/>`).join('')}
    <rect x="73" y="41" width="5.5" height="13" rx=".9" stroke="var(--ill-detail)"/><rect x="80.5" y="41" width="5.5" height="13" rx=".9" stroke="var(--ill-detail)"/>
    <circle cx="13" cy="58" r="1.2" fill="var(--ill-led)" stroke="none"/>
    <path d="M10 62v4M86 62v4"/>`,
  gateway: `
    <path d="M16 38 22 30h52l6 8z" fill="var(--ill-top)"/>
    <rect x="12" y="38" width="72" height="28" rx="5" fill="var(--ill-fill)"/>
    <circle cx="29" cy="52" r="7.5" stroke="var(--ill-detail)"/>
    <path d="M21.5 52h15M29 44.5c-3 2.6-3 12.4 0 15M29 44.5c3 2.6 3 12.4 0 15" stroke="var(--ill-detail)"/>
    ${[0,1,2,3].map(i => `<rect x="${44 + i * 8.5}" y="54" width="6" height="5" rx=".9" stroke="var(--ill-detail)"/>`).join('')}
    <circle cx="76" cy="45" r="1.6" fill="var(--ill-led)" stroke="none"/>
    <path d="M22 66v5M74 66v5"/>`,
  camera: `
    <ellipse cx="48" cy="24" rx="32" ry="7" fill="var(--ill-top)"/>
    <path d="M16 24v5c0 3.9 14.3 7 32 7s32-3.1 32-7v-5" fill="var(--ill-fill)"/>
    <path d="M24 34v6a24 24 0 0 0 48 0v-6" fill="var(--ill-fill)"/>
    <path d="M24 40c4 3 14 5 24 5s20-2 24-5" stroke="var(--ill-detail)"/>
    <circle cx="48" cy="52" r="8.5" stroke="var(--ill-detail)"/>
    <circle cx="48" cy="52" r="3.2" fill="var(--ill-line)" stroke="none"/>
    <circle cx="66" cy="44" r="1.4" fill="var(--ill-led)" stroke="none"/>`,
  nvs: `
    <path d="M26 20 32 13h38l-6 7z" fill="var(--ill-top)"/>
    <path d="M64 20 70 13v58l-6 7z" fill="var(--ill-top)"/>
    <rect x="26" y="20" width="38" height="58" rx="4" fill="var(--ill-fill)"/>
    <rect x="31" y="27" width="28" height="9" rx="2" stroke="var(--ill-detail)"/>
    <rect x="31" y="40" width="28" height="9" rx="2" stroke="var(--ill-detail)"/>
    <path d="M35 31.5h10M35 44.5h10" stroke="var(--ill-detail)"/>
    <circle cx="33" cy="69" r="1.6" fill="var(--ill-led)" stroke="none"/>
    <path d="M40 69h16" stroke="var(--ill-detail)"/>`,
  pdu: `
    <path d="M8 40 14 33h68l6 7z" fill="var(--ill-top)"/>
    <rect x="4" y="40" width="88" height="20" rx="3" fill="var(--ill-fill)"/>
    ${[0,1,2,3,4,5].map(i => `<rect x="${12 + i * 11}" y="44.5" width="7" height="11" rx="2" stroke="var(--ill-detail)"/><path d="M${14.3 + i * 11} 48v2.5M${16.7 + i * 11} 48v2.5" stroke="var(--ill-detail)"/>`).join('')}
    <circle cx="82" cy="50" r="4" stroke="var(--ill-detail)"/><circle cx="82" cy="50" r="1.3" fill="var(--ill-led)" stroke="none"/>`,
  device: `
    <path d="M22 36 28 28h40l6 8z" fill="var(--ill-top)"/>
    <rect x="18" y="36" width="60" height="32" rx="5" fill="var(--ill-fill)"/>
    <rect x="28" y="44" width="16" height="16" rx="3" stroke="var(--ill-detail)"/>
    <circle cx="68" cy="44" r="1.6" fill="var(--ill-led)" stroke="none"/>`,
};
const illus = (k, size = 96) => `<svg class="ill" viewBox="0 0 96 96" width="${size}" height="${size}" fill="none" stroke="var(--ill-line)" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ILLUS[k] || ILLUS.device}</svg>`;
