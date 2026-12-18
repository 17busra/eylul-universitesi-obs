/* Eylül Üniversitesi — Öğrenci Bilgilendirme Sistemi (ön yüz) */
'use strict';

// ---------------------------------------------------------------- SVG ikonlar (emojisiz)
const IC_PATH = {
  home: '<path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V20h14V9.5"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 20c1.5-4 5-6 8-6s6.5 2 8 6"/>',
  users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c1-3.5 3.5-5 6.5-5s5.5 1.5 6.5 5"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14.5c2 0 3.8 1 4.5 3.5"/>',
  chat: '<path d="M21 12a8 8 0 0 1-11.7 7L4 20l1.2-4.6A8 8 0 1 1 21 12z"/>',
  phone: '<path d="M22 16.9v3a2 2 0 0 1-2.2 2A19.8 19.8 0 0 1 3 5.2 2 2 0 0 1 5 3h3a2 2 0 0 1 2 1.7c.1 1 .4 2 .7 2.8a2 2 0 0 1-.4 2.1L9 10.9a16 16 0 0 0 4.1 4.1l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7A2 2 0 0 1 22 16.9z"/>',
  calendar: '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
  check: '<path d="M20 6L9 17l-5-5"/>',
  checkCircle: '<circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>',
  book: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
  edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
  award: '<circle cx="12" cy="9" r="5"/><path d="M8.5 13.5L7 22l5-2.5L17 22l-1.5-8.5"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  chart: '<path d="M3 20h18"/><path d="M7 16v-5M12 16V7M17 16v-8"/>',
  calc: '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M9 6h6M9 11h1M14 11h1M9 15h1M14 15h1M9 18h6"/>',
  gift: '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M5 12v9h14v-9"/>',
  mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
  card: '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
  wallet: '<path d="M20 7H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2z"/><path d="M16 14h.01M6 7V5a2 2 0 0 1 2-2h9"/>',
  receipt: '<path d="M5 2v20l3-2 2 2 2-2 2 2 2-2 3 2V2l-3 2-2-2-2 2-2-2-2 2z"/><path d="M9 9h6M9 13h6"/>',
  clipboard: '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 2h6v4H9zM9 11h6M9 15h4"/>',
  logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5M21 12H9"/>',
  key: '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M17 6l3 3"/>',
  trash: '<path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14"/>',
  eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7-10-7-10-7z"/><circle cx="12" cy="12" r="3"/>',
  download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="M7 10l5 5 5-5M12 15V3"/>',
  upload: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="M17 8l-5-5-5 5M12 3v12"/>',
  print: '<path d="M6 9V3h12v6"/><rect x="4" y="9" width="16" height="8" rx="2"/><path d="M6 17v4h12v-4"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  send: '<path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4z"/>',
  caret: '<path d="M6 9l6 6 6-6"/>',
  shield: '<path d="M12 3l8 4v5c0 5-3.5 8-8 9-4.5-1-8-4-8-9V7l8-4z"/>',
  alert: '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
  bell: '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
  qr: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3h-3zM18 18h3v3h-3zM14 20h2M20 14h1"/>',
  briefcase: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18"/>',
  x: '<path d="M18 6L6 18M6 6l12 12"/>',
  heart: '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/>',
};
const ic = (name, cls = '') => `<svg class="svg-ic ${cls}" viewBox="0 0 24 24" aria-hidden="true">${IC_PATH[name] || IC_PATH.file}</svg>`;

// ---------------------------------------------------------------- yardımcılar
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const money = n => new Intl.NumberFormat('tr-TR', { style: 'currency', currency: 'TRY' }).format(n || 0);
const tarih = d => d ? new Date(d + 'T00:00:00').toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', year: 'numeric' }) : '—';
const tarihKisa = d => d ? new Date(d + 'T00:00:00').toLocaleDateString('tr-TR', { day: '2-digit', month: '2-digit', year: 'numeric' }) : '—';
const tarihSaat = ts => {
  if (!ts) return '';
  const dt = new Date(ts);
  return dt.toLocaleDateString('tr-TR', { day: 'numeric', month: 'short' }) + ' · ' + dt.toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit' });
};
const gunAdi = d => new Date(d + 'T00:00:00').toLocaleDateString('tr-TR', { weekday: 'long' });
const sayi = (n, k = 2) => (n === null || n === undefined) ? '—' : Number(n).toLocaleString('tr-TR', { minimumFractionDigits: k, maximumFractionDigits: k });
const GUNLER = ['', 'Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma'];
const PAL = ['#d95287', '#7c5fd1', '#3f8f74', '#3b78c2', '#d86b57', '#9c64a6'];
const renkOf = kod => PAL[[...kod].reduce((a, c) => a + c.charCodeAt(0), 0) % PAL.length];
const gradeCls = h => ({ AA: 'hi', BA: 'hi', YT: 'hi', DC: 'lo', DD: 'lo', EK: 'lo', FD: 'ff', FF: 'ff', DZ: 'ff', KP: 'ff', YZ: 'ff' }[h] || '');
const grade = h => h ? `<span class="grade ${gradeCls(h)}">${esc(h)}</span>` : '<span class="muted">—</span>';
const badge = (t, c) => `<span class="badge b-${c}">${esc(t)}</span>`;
const durumRenk = { 'Ödendi': 'ok', 'Gecikmiş': 'bad', 'Bekliyor': 'warn', 'Tamamlandı': 'ok', 'Onaylandı': 'ok', 'Kabul Edildi': 'ok', 'Reddedildi': 'bad', 'İnceleniyor': 'warn', 'Başvuru İnceleniyor': 'warn', 'Defter İnceleniyor': 'info', 'Onay Bekliyor': 'warn', 'Taslak': 'grey',
  'Güvenli': 'ok', 'Dikkat': 'warn', 'Kritik': 'bad', 'Devamsızlıktan kaldı': 'bad', 'Teslim edildi': 'info', 'Notlandırıldı': 'ok', 'Teslim edilmedi': 'bad',
  'Süresi doldu': 'grey', 'Başarılı': 'ok', 'Başarısız': 'bad', 'Engel var': 'bad', 'Süreç devam ediyor': 'warn', 'Engel': 'bad',
  'Aktif': 'bad', 'Müdahale Edildi': 'ok', 'Çözüldü': 'ok', 'İptal Edildi': 'grey' };
const durumBadge = d => badge(d, durumRenk[d] || 'grey');
const empty = (ikon, mesaj) => `<div class="empty"><span class="big">${ic(ikon, 'lg')}</span><div>${esc(mesaj)}</div></div>`;
const spinner = '<div class="spinner" aria-label="Yükleniyor"></div>';
const fotoImg = (foto, ad, cls = '') => foto
  ? `<img class="avatar-img ${cls}" src="${esc(foto)}" alt="${esc(ad || 'Kimlik fotoğrafı')}">`
  : `<div class="ph-ic" style="width:36px;height:36px">${ic('user')}</div>`;
const ogrFotoBtn = (oid, foto, ad, cls = 'sm') =>
  `<button type="button" class="photo-btn" data-ogr-info="${oid}" title="${esc(ad)} — Öğrenci bilgilerini görüntüle">${fotoImg(foto, ad, cls)}</button>`;

const TEMALAR = [
  ['gul', 'Gül', 'linear-gradient(135deg,#e86698,#bc72d6)', 'aydinlik'],
  ['adacayi', 'Adaçayı', 'linear-gradient(135deg,#439b7e,#4f8fa6)', 'aydinlik'],
  ['okyanus', 'Okyanus', 'linear-gradient(135deg,#4384d1,#6b74ce)', 'aydinlik'],
  ['gece', 'Gece Moru', 'linear-gradient(135deg,#2b2548,#7c5fd1)', 'karanlik'],
  ['zumrut-gece', 'Orman Gecesi', 'linear-gradient(135deg,#14362d,#38b087)', 'karanlik'],
  ['bordo-gece', 'Bordo Gece', 'linear-gradient(135deg,#41182c,#d85a89)', 'karanlik'],
];

const state = {
  token: localStorage.getItem('token'),
  rol: localStorage.getItem('rol') || 'ogrenci',
  tema: localStorage.getItem('tema') || 'gul',
  me: null,
};

function temaUygula(t) {
  state.tema = TEMALAR.some(([k]) => k === t) ? t : 'gul';
  localStorage.setItem('tema', state.tema);
  if (state.tema === 'gul') document.documentElement.removeAttribute('data-theme');
  else document.documentElement.setAttribute('data-theme', state.tema);
  $$('.theme-opt').forEach(b => b.classList.toggle('on', b.dataset.tema === state.tema));
}
temaUygula(state.tema);

const bildirimRozetGuncelle = n => {
  const b = $('#bellBtn');
  if (!b) return;
  let c = $('.bell-cnt', b);
  if (n > 0) {
    if (!c) { c = document.createElement('span'); c.className = 'bell-cnt'; b.appendChild(c); }
    c.textContent = n;
  } else if (c) c.remove();
};

const mesajRozetGuncelle = n => {
  if (state.me) state.me.okunmamis_mesaj = n;
  const link = $(`.nav a[data-id="${state.rol === 'personel' ? 'p-mesajlar' : 'mesajlar'}"]`);
  if (!link) return;
  let b = $('.nav-badge', link);
  if (n > 0) {
    if (!b) { b = document.createElement('span'); b.className = 'nav-badge'; link.appendChild(b); }
    b.textContent = n;
  } else if (b) b.remove();
};

async function api(path, { method = 'GET', body } = {}) {
  const isFD = typeof FormData !== 'undefined' && body instanceof FormData;
  const headers = { ...(state.token ? { Authorization: 'Bearer ' + state.token } : {}) };
  if (!isFD && body !== undefined) headers['Content-Type'] = 'application/json';
  const res = await fetch(path, {
    method, headers,
    body: body === undefined ? undefined : (isFD ? body : JSON.stringify(body)),
  });
  if (res.status === 401 && !path.endsWith('/giris')) { cikisYap(false); throw new Error('Oturum süresi doldu.'); }
  if (!res.ok) {
    let m = 'Bir hata oluştu.';
    try { m = (await res.json()).hata || m; } catch { /* yoksay */ }
    throw new Error(m);
  }
  return res.json();
}

async function apiIndir(url, varsayilanAd = 'dosya') {
  const r = await fetch(url, { headers: state.token ? { Authorization: 'Bearer ' + state.token } : {} });
  if (!r.ok) {
    let m = 'Dosya indirilemedi.';
    try { m = (await r.json()).hata || m; } catch { /* yoksay */ }
    throw new Error(m);
  }
  const cd = r.headers.get('Content-Disposition') || '';
  const ad = decodeURIComponent((cd.split("filename*=UTF-8''")[1]) || varsayilanAd);
  const blobUrl = URL.createObjectURL(await r.blob());
  const a = document.createElement('a'); a.href = blobUrl; a.download = ad; a.click();
  setTimeout(() => URL.revokeObjectURL(blobUrl), 1000);
}

function toast(msg, error = false) {
  const t = document.createElement('div');
  t.className = 'toast' + (error ? ' error' : '');
  t.textContent = msg;
  $('#toasts').appendChild(t);
  setTimeout(() => t.remove(), 3600);
}

function modal(html, { wide = false } = {}) {
  const ov = document.createElement('div');
  ov.className = 'overlay';
  ov.innerHTML = `<div class="modal ${wide ? 'wide' : ''}" role="dialog" aria-modal="true">${html}</div>`;
  const kapat = () => ov.remove();
  ov.addEventListener('mousedown', e => { if (e.target === ov) kapat(); });
  document.addEventListener('keydown', function esc_(e) { if (e.key === 'Escape') { kapat(); document.removeEventListener('keydown', esc_); } });
  document.body.appendChild(ov);
  $$('[data-kapat]', ov).forEach(b => b.addEventListener('click', kapat));
  return { el: ov, kapat, $: s => $(s, ov), $$: s => $$(s, ov) };
}

function formVeri(form) {
  const o = {};
  new FormData(form).forEach((v, k) => { o[k] = typeof v === 'string' ? v.trim() : v; });
  return o;
}

async function guvenli(fn, btn) {
  if (btn) btn.disabled = true;
  try { return await fn(); } catch (e) { toast(e.message, true); } finally { if (btn) btn.disabled = false; }
}

// Personel ekranlarında herhangi bir öğrenci fotoğrafına tıklanınca öğrenci bilgileri penceresi açılır
async function ogrenciDetayAc(oid) {
  const o = await api('/api/personel/ogrenci/' + oid);
  const satir = (k, v) => `<dt>${k}</dt><dd>${esc(v || '—')}</dd>`;
  modal(`<div class="profile" style="margin-bottom:16px">
      <div class="id-photo-box"><img class="id-photo" src="${esc(o.foto)}" alt="${esc(o.ad + ' ' + o.soyad)}"></div>
      <div><h3 style="margin:0 0 4px">${esc(o.ad)} ${esc(o.soyad)}</h3>
        <div class="small muted">${esc(o.bolum)} · ${esc(o.fakulte)}</div>
        <div style="margin-top:6px">${badge('No: ' + o.ogrenci_no, 'rose')} ${badge(o.sinif + '. Sınıf', 'info')} ${o.burs_adi ? badge(o.burs_adi + ' %' + o.burs_orani, 'ok') : ''}</div>
        <div class="rank-pills">
          <div class="rank-pill">Bölüm Sıralaması: <b>${o.bolum_sira}.</b> / ${o.bolum_toplam}</div>
          <div class="rank-pill">GANO: <b>${sayi(o.gano)}</b></div>
        </div>
      </div>
    </div>
    <dl class="kv">
      ${satir('T.C. Kimlik No', o.tc_maskeli)}${satir('Doğum Tarihi / Yeri', tarih(o.dogum_tarihi) + ' · ' + o.dogum_yeri)}
      ${satir('Cinsiyet / Kan Grubu', o.cinsiyet + ' · ' + o.kan_grubu)}${satir('E-posta', o.eposta)}
      ${satir('Telefon', o.telefon)}${satir('Adres', o.adres)}
      ${satir('Akademik Danışman', o.danisman)}${satir('Kazanılan AKTS', o.kazanilan_akts)}
    </dl>
    ${o.acil_kisiler?.length ? `<div style="margin-top:16px;padding-top:12px;border-top:1px dashed var(--line)"><div class="small muted" style="font-weight:700;margin-bottom:6px">Acil Durum İletişim</div>
      ${o.acil_kisiler.map(a => `<div class="small"><b>${esc(a.ad_soyad)}</b> (${esc(a.yakinlik)}) · ${esc(a.telefon)}</div>`).join('')}</div>` : ''}
    <div class="actions"><button type="button" class="btn sm" data-kapat>Kapat</button></div>`, { wide: true });
}

// ---------------------------------------------------------------- sayfa tanımları
const MENU = [
  ['', [['ana', 'home', 'Ana Sayfa']]],
  ['Kişisel', [['kimlik-belge', 'qr', 'Dijital Kimlik & Belge'], ['e-imzali-belgeler', 'file', 'E-İmzalı Belgeler'], ['mesajlar', 'chat', 'Mesajlarım'], ['acil-durum', 'phone', 'Acil Durum İletişim Telefonu'], ['sinif', 'users', 'Sınıf Bilgilerim']]],
  ['Dersler', [['ders-secimi', 'plus', 'Ders Seçimi (Kayıt)'], ['program', 'calendar', 'Haftalık Ders Programı'], ['devamsizlik', 'checkCircle', 'Ders Devamsızlık Durumu'], ['materyaller', 'book', 'Ders Materyalleri'],
    ['odevler', 'edit', 'Ödev Sistemi'], ['icerikler', 'file', 'Ders İçerikleri']]],
  ['Sınav ve Notlar', [['sinav-sonuclari', 'award', 'Sınav Sonuçları'], ['sinav-takvimi', 'clock', 'Sınav ve Gözetmenlik Takvimi'],
    ['transkript-ogrenci', 'chart', 'Transkript (Öğrenci)'], ['transkript-kontrol', 'shield', 'Transkript (Kontrol)'], ['transkript', 'file', 'Transkript'],
    ['transkript-sanal', 'calc', 'Transkript (Sanal)']]],
  ['Muafiyet', [['muaf', 'gift', 'Muaf Olduğum Dersler'], ['muafiyet-talepleri', 'mail', 'Ders Muafiyet Talepleri']]],
  ['Hazırlık', [['hazirlik-sinav', 'globe', 'Hazırlık Yeterlilik Sınavı'], ['hazirlik-notlar', 'award', 'Hazırlık Notları'], ['hazirlik-yoklama', 'list', 'Hazırlık Yoklama Listesi']]],
  ['Mali İşler', [['hesaplar', 'card', 'Banka Hesaplarım'], ['ucretler', 'wallet', 'Ücret ve Ödeme Bilgileri'], ['faturalar', 'receipt', 'Faturalarım']]],
  ['Diğer', [['kampus-yasam', 'calendar', 'Akademik Takvim & Kampüs'], ['saglik', 'heart', 'Sağlık / Revir & PDR'], ['engelsiz-sos', 'alert', 'Engelsiz Kampüs & SOS'], ['staj', 'briefcase', 'Staj Takip'], ['anketler', 'clipboard', 'Anketlerim'], ['iliski-kesme', 'logout', 'İlişik Kesme']]],
];
const BASLIK = {
  'ogrenci-bilgileri': { ik: 'user', t: 'Öğrenci Bilgileri', g: 'Profil' },
  'duyurular': { ik: 'bell', t: 'Duyurular & Bildirimler', g: 'Ana Sayfa' },
};
MENU.forEach(([g, items]) => items.forEach(([id, ik, t]) => BASLIK[id] = { ik, t, g }));
const PERSONEL_MENU = [
  ['', [['p-ozet', 'home', 'Yönetim Özeti'], ['p-duyurular', 'bell', 'Duyuru (Mail & SMS)'], ['p-mesajlar', 'chat', 'Öğrenci Mesajları']]],
  ['Akademik', [['p-notlar', 'award', 'Not Yönetimi'], ['p-yoklama', 'checkCircle', 'Yoklama Girişi'], ['p-odevler', 'edit', 'Ödev & Puanlama'], ['p-materyaller', 'book', 'Materyal Yükleme'], ['p-itirazlar', 'alert', 'Not İtirazları'], ['p-analitik', 'chart', 'Ders Analitiği'], ['p-ders-secimi', 'plus', 'Ders Seçimi Onayları'], ['p-staj', 'briefcase', 'Staj Onayları']]],
  ['İdari İşlemler', [['p-belgeler', 'file', 'E-İmzalı Belgeler'], ['p-saglik', 'heart', 'Sağlık / Revir Onayları'], ['p-muafiyet', 'mail', 'Muafiyet Talepleri'], ['p-iliski', 'logout', 'İlişik Kesme Onayları'], ['p-guvenlik', 'shield', 'Kampüs Güvenlik / QR']]],
];
const PBASLIK = {
  'p-bilgilerim': { ik: 'user', t: 'Bilgilerim', g: 'Profil' },
};
PERSONEL_MENU.forEach(([g, items]) => items.forEach(([id, ik, t]) => PBASLIK[id] = { ik, t, g }));
const pages = {};
const pPages = {};

// ---------------------------------------------------------------- oturum / iskelet
function girisEkrani(varsayilanRol = 'ogrenci') {
  let aktifRol = varsayilanRol;
  const ciz = () => {
    const ogr = aktifRol === 'ogrenci';
    $('#root').innerHTML = `
    <div class="login-wrap"><div class="login-card">
      <div class="logo">E</div>
      <h1>Eylül Üniversitesi</h1>
      <p class="sub">${ogr ? 'Öğrenci Bilgilendirme Sistemi' : 'Akademisyen & Yönetici Paneli'}</p>
      <div class="login-tabs">
        <button type="button" class="login-tab ${ogr ? 'active' : ''}" data-rol="ogrenci">Öğrenci</button>
        <button type="button" class="login-tab ${!ogr ? 'active' : ''}" data-rol="personel">Personel / Hoca</button>
      </div>
      <form id="giris">
        <div class="err hidden" id="hata"></div>
        ${ogr
          ? `<div class="field"><label for="no">Öğrenci Numarası</label><input id="no" name="ogrenci_no" type="text" inputmode="numeric" autocomplete="username" required placeholder="2023xxxx"></div>`
          : `<div class="field"><label for="ka">Kullanıcı Adı</label><input id="ka" name="kullanici_adi" type="text" autocomplete="username" required placeholder="rektor, guvenlik veya hoca"></div>`}
        <div class="field"><label for="sf">Şifre</label><input id="sf" name="sifre" type="password" autocomplete="current-password" required placeholder="••••••••"></div>
        <button class="btn block" type="submit">Giriş Yap</button>
      </form>
      <div class="demo-box">${ogr
        ? `<b>Demo öğrenci:</b> Öğrenci No <b>20230001</b> · Şifre <b>ogrenci123</b><br>(20230001 – 20230034 arası tüm numaralar aynı şifreyle çalışır)`
        : `<b>Rektör:</b> <b>rektor</b> / <b>rektor123</b><br><b>Güvenlik:</b> <b>guvenlik</b> / <b>guvenlik123</b><br><b>Hocalar:</b> <b>hoca</b> (BIL301), <b>aral</b> (BIL305), <b>yazgan</b> (BIL307) · şifre <b>hoca123</b>`}</div>
    </div></div>`;
    $$('.login-tab').forEach(b => b.onclick = () => { aktifRol = b.dataset.rol; ciz(); });
    $('#giris').addEventListener('submit', async e => {
      e.preventDefault();
      const btn = $('button[type=submit]', e.target); btn.disabled = true;
      try {
        const yol = ogr ? '/api/giris' : '/api/personel/giris';
        const r = await api(yol, { method: 'POST', body: formVeri(e.target) });
        state.token = r.token; state.rol = aktifRol;
        localStorage.setItem('token', r.token); localStorage.setItem('rol', aktifRol);
        location.hash = ogr ? '#/ana' : '#/p-ozet';
        await baslat();
      } catch (err) { const h = $('#hata'); h.textContent = err.message; h.classList.remove('hidden'); btn.disabled = false; }
    });
  };
  ciz();
}

let idleUyariTimer = null, idleCikisTimer = null, idleModal = null, idleDinleyiciKurulu = false;

function idleTemizle() {
  clearTimeout(idleUyariTimer);
  clearTimeout(idleCikisTimer);
  if (idleModal) { idleModal.kapat(); idleModal = null; }
}

function idleBaslat() {
  const dk = (state.me && state.me.oturum_zaman_asimi_dk) || 15;
  const toplamMs = dk * 60 * 1000;
  const uyariMs = Math.max(10000, toplamMs - 60 * 1000);
  const sifirla = () => {
    if (!state.token || idleModal) return;
    clearTimeout(idleUyariTimer);
    clearTimeout(idleCikisTimer);
    idleUyariTimer = setTimeout(() => {
      if (!state.token) return;
      idleModal = modal(`<h3>${ic('clock')} Oturum Zaman Aşımı Uyarısı</h3>
        <p class="small">Güvenliğiniz için <b>${dk} dakika</b> boyunca işlem yapılmadığında oturumunuz otomatik olarak kapatılır. Oturumunuz <b>1 dakika</b> içinde sonlandırılacaktır.</p>
        <div class="actions">
          <button type="button" class="btn ghost" id="idleCikBtn">Çıkış Yap</button>
          <button type="button" class="btn" id="idleUzatBtn">Oturumu Sürdür</button>
        </div>`);
      idleModal.$('#idleCikBtn').onclick = () => { idleTemizle(); cikisYap(true); };
      idleModal.$('#idleUzatBtn').onclick = async () => {
        try { await api(state.rol === 'personel' ? '/api/personel/oturum/uzat' : '/api/oturum/uzat', { method: 'POST' }); } catch { /* yoksay */ }
        idleTemizle();
        sifirla();
        toast('Oturumunuz yenilendi.');
      };
    }, uyariMs);
    idleCikisTimer = setTimeout(() => {
      if (!state.token) return;
      idleTemizle();
      cikisYap(true);
      toast(`${dk} dakika işlem yapılmadığı için oturumunuz güvenlik nedeniyle kapatıldı.`, true);
    }, toplamMs);
  };
  if (!idleDinleyiciKurulu) {
    idleDinleyiciKurulu = true;
    let son = 0;
    const tetik = () => {
      const now = Date.now();
      if (now - son < 1500) return;
      son = now;
      sifirla();
    };
    ['mousemove', 'mousedown', 'keydown', 'touchstart', 'scroll', 'click'].forEach(ev =>
      window.addEventListener(ev, tetik, { passive: true }));
  }
  sifirla();
}

async function cikisYap(sunucuya = true) {
  idleTemizle();
  const eskiRol = state.rol;
  if (sunucuya && state.token) {
    try { await api(eskiRol === 'personel' ? '/api/personel/cikis' : '/api/cikis', { method: 'POST' }); } catch { /* yoksay */ }
  }
  state.token = null; state.me = null; localStorage.removeItem('token');
  girisEkrani(eskiRol);
}

function iskelet() {
  const m = state.me, pers = state.rol === 'personel', yon = pers && m.rol === 'yonetici', guv = pers && m.rol === 'guvenlik';
  const menu = pers
    ? (guv ? [['Güvenlik', [['p-guvenlik', 'shield', 'Kampüs Güvenlik / QR']]]] : PERSONEL_MENU.filter(([g]) => yon || g !== 'İdari İşlemler'))
    : MENU;
  const ad = pers ? m.ad_soyad : `${m.ad} ${m.soyad}`;
  const alt = pers ? m.unvan : m.ogrenci_no;
  const profilHash = pers ? '#/p-bilgilerim' : '#/ogrenci-bilgileri';
  const kapali = localStorage.getItem('sidebarKapali') === '1';
  const kayitliW = Math.min(440, Math.max(210, parseInt(localStorage.getItem('sidebarGenislik') || '286', 10) || 286));
  $('#root').innerHTML = `
  <div class="app ${kapali ? 'collapsed' : ''}" id="appShell" style="--side-w:${kayitliW}px">
    <div class="sidebar-backdrop" id="sideBackdrop"></div>
    <aside class="sidebar" id="sidebar">
      <div class="brand"><div class="mark">E</div><div><div class="t1">Eylül Üniversitesi</div><div class="t2">${pers ? (yon ? 'Rektörlük Paneli' : (guv ? 'Kampüs Güvenlik Paneli' : 'Akademisyen Paneli')) : 'Öğrenci Portalı'}</div></div><button type="button" class="side-close-mobile" id="sideCloseMobile" title="Yan paneli kapat" aria-label="Yan paneli kapat">${ic('x')}</button></div>
      <nav class="nav">${menu.map(([g, items]) => `<div class="nav-group">${g ? `<h5>${g}</h5>` : ''}${items.map(([id, ik, t]) =>
        `<a href="#/${id}" data-id="${id}"><span class="ic">${ic(ik)}</span>${t}</a>`).join('')}</div>`).join('')}</nav>
      <div class="side-resizer" id="sideResizer" title="Genişliği ayarlamak için sürükleyin (sıfırlamak için çift tıklayın)"></div>
    </aside>
    <main class="main">
      <div class="topbar">
        <div class="left"><button class="menu-btn" id="menuBtn" title="${kapali ? 'Yan paneli aç' : 'Yan paneli kapat'}" aria-label="Yan paneli aç/kapat" aria-expanded="${!kapali}">☰</button>
          <div><div class="crumb" id="crumb"></div><h1 class="page-title" id="baslik"></h1></div></div>
        <div class="right-tools">
          ${pers ? '' : `<button class="bell-btn" id="bellBtn" title="Duyurular ve Bildirimler" aria-label="Duyurular ve Bildirimler">${ic('bell')}</button>`}
          <div class="user-chip" id="chip">
          <div class="who" id="chipWho" title="Bilgilerim"><div class="nm">${esc(ad)}</div><div class="no">${esc(alt)}</div></div>
          <button class="avatar" id="profilePhotoBtn" title="${pers ? 'Bilgilerim' : 'Öğrenci Bilgileri'}" aria-label="Profil bilgileri">${m.foto ? `<img src="${esc(m.foto)}" alt="${esc(ad)}">` : ic('user')}</button>
          <button class="chip-caret" id="chipBtn" title="Tema ve hesap menüsü" aria-label="Hesap menüsü">${ic('caret')}</button>
          <div class="menu-pop hidden" id="pop">
            <div class="theme-block"><div class="t-lbl">Tema Rengi</div>
              <div class="theme-sub">Aydınlık</div>
              <div class="theme-grid">${TEMALAR.filter(x => x[3] === 'aydinlik').map(([k, lbl, grad]) =>
                `<button type="button" class="theme-opt ${state.tema === k ? 'on' : ''}" data-tema="${k}"><span class="theme-swatch" style="background:${grad}"></span>${lbl}</button>`).join('')}
              </div>
              <div class="theme-sub">Karanlık</div>
              <div class="theme-grid">${TEMALAR.filter(x => x[3] === 'karanlik').map(([k, lbl, grad]) =>
                `<button type="button" class="theme-opt ${state.tema === k ? 'on' : ''}" data-tema="${k}"><span class="theme-swatch" style="background:${grad}"></span>${lbl}</button>`).join('')}
              </div></div>
            <button id="profilBtn">${ic('user')} ${pers ? 'Bilgilerim' : 'Öğrenci Bilgileri'}</button>
            <button id="sifreBtn">${ic('key')} Şifre Değiştir</button>
            <button id="cikisBtn">${ic('logout')} Çıkış Yap</button>
          </div></div>
        </div>
      </div>
      <div id="sayfa"></div>
    </main>
  </div>`;
  const mobilKapat = () => {
    if (window.innerWidth <= 860) {
      $('#sidebar').classList.remove('open');
      $('#sideBackdrop').classList.remove('show');
    } else {
      $('#appShell').classList.add('collapsed');
      localStorage.setItem('sidebarKapali', '1');
    }
    panelGuncelle();
  };
  const panelGuncelle = () => {
    const mobil = window.innerWidth <= 860;
    const acik = mobil ? $('#sidebar').classList.contains('open') : !$('#appShell').classList.contains('collapsed');
    $('#menuBtn').setAttribute('aria-expanded', String(acik));
    $('#menuBtn').title = acik ? 'Yan paneli kapat' : 'Yan paneli aç';
    $('#sideBackdrop').classList.toggle('show', mobil && acik);
  };
  $('#menuBtn').onclick = () => {
    if (window.innerWidth <= 860) {
      $('#sidebar').classList.toggle('open');
    } else {
      const k = $('#appShell').classList.toggle('collapsed');
      localStorage.setItem('sidebarKapali', k ? '1' : '0');
    }
    panelGuncelle();
  };
  $('#sideCloseMobile').onclick = mobilKapat;
  $('#sideBackdrop').onclick = mobilKapat;
  const resizer = $('#sideResizer');
  const masaustuMu = () => window.matchMedia('(min-width: 861px) and (hover: hover) and (pointer: fine)').matches;
  resizer.addEventListener('mousedown', e => {
    if (!masaustuMu() || $('#appShell').classList.contains('collapsed')) return;
    e.preventDefault();
    const shell = $('#appShell');
    shell.classList.add('resizing');
    const hareket = ev => {
      const w = Math.min(440, Math.max(210, Math.round(ev.clientX)));
      shell.style.setProperty('--side-w', w + 'px');
      localStorage.setItem('sidebarGenislik', String(w));
    };
    const bitir = () => {
      shell.classList.remove('resizing');
      window.removeEventListener('mousemove', hareket);
      window.removeEventListener('mouseup', bitir);
    };
    window.addEventListener('mousemove', hareket);
    window.addEventListener('mouseup', bitir);
  });
  resizer.addEventListener('dblclick', () => {
    if (!masaustuMu()) return;
    $('#appShell').style.setProperty('--side-w', '286px');
    localStorage.setItem('sidebarGenislik', '286');
  });
  $('#bellBtn')?.addEventListener('click', () => {
    if (location.hash === '#/ana') {
      $('#anaDuyurular')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } else {
      location.hash = '#/ana';
      setTimeout(() => $('#anaDuyurular')?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 250);
    }
  });
  $('#profilePhotoBtn').onclick = () => { location.hash = profilHash; };
  $('#chipWho').onclick = () => { location.hash = profilHash; };
  $('#profilBtn').onclick = () => { $('#pop').classList.add('hidden'); location.hash = profilHash; };
  $('#chipBtn').onclick = e => { e.stopPropagation(); $('#pop').classList.toggle('hidden'); };
  $$('.theme-opt').forEach(b => b.onclick = e => { e.stopPropagation(); temaUygula(b.dataset.tema); toast('Tema değiştirildi.'); });
  document.addEventListener('click', () => $('#pop')?.classList.add('hidden'));
  $('#cikisBtn').onclick = () => cikisYap();
  $('#sifreBtn').onclick = sifreModal;
  $('#sayfa').addEventListener('click', e => {
    $('#sidebar').classList.remove('open');
    panelGuncelle();
    const pb = e.target.closest('[data-ogr-info]');
    if (pb && state.rol === 'personel') guvenli(() => ogrenciDetayAc(pb.dataset.ogrInfo));
  });
  $$('.nav a').forEach(a => a.addEventListener('click', () => { if (window.innerWidth <= 860) { $('#sidebar').classList.remove('open'); panelGuncelle(); } }));
  mesajRozetGuncelle(m.okunmamis_mesaj || 0);
  bildirimRozetGuncelle(m.okunmamis_bildirim || 0);
}

function sifreModal() {
  const yol = state.rol === 'personel' ? '/api/personel/sifre-degistir' : '/api/sifre-degistir';
  const md = modal(`<h3>${ic('key')} Şifre Değiştir</h3><form id="sf"><div class="err hidden" id="e"></div>
    <div class="field"><label>Mevcut şifre</label><input type="password" name="eski" required autocomplete="current-password"></div>
    <div class="field"><label>Yeni şifre (en az 8 karakter, harf ve rakam)</label><input type="password" name="yeni" required autocomplete="new-password"></div>
    <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn">Kaydet</button></div></form>`);
  md.$('#sf').addEventListener('submit', async e => {
    e.preventDefault();
    try { await api(yol, { method: 'POST', body: formVeri(e.target) }); md.kapat(); toast('Şifreniz güncellendi.'); }
    catch (err) { const h = md.$('#e'); h.textContent = err.message; h.classList.remove('hidden'); }
  });
}

async function yonlendir() {
  if (!state.me) return;
  const pers = state.rol === 'personel';
  const guv = pers && state.me.rol === 'guvenlik';
  const def = pers ? (guv ? 'p-guvenlik' : 'p-ozet') : 'ana';
  const map = pers ? pPages : pages;
  const bMap = pers ? PBASLIK : BASLIK;
  let id = location.hash.replace(/^#\//, '') || def;
  if (guv && id !== 'p-guvenlik' && id !== 'p-bilgilerim') {
    location.hash = '#/p-guvenlik';
    return;
  }
  if (pers && state.me.rol !== 'yonetici' && (id === 'p-muafiyet' || id === 'p-iliski' || id === 'p-belgeler' || id === 'p-saglik' || (!guv && id === 'p-guvenlik'))) {
    toast('Bu sayfa yalnızca yöneticilere açıktır.', true);
    location.hash = '#/p-ozet';
    return;
  }
  if (!map[id]) id = def;
  const b = bMap[id];
  $$('.nav a').forEach(a => a.classList.toggle('active', a.dataset.id === id));
  $('#baslik').textContent = b.t;
  $('#crumb').textContent = (b.g ? b.g + ' · ' : '') + state.me.donem + ' dönemi';
  document.title = b.t + ' · Eylül Üniversitesi';
  const wrap = $('#sayfa');
  const el = document.createElement('div');
  el.innerHTML = spinner;
  wrap.replaceChildren(el);
  window.scrollTo(0, 0);
  try { await map[id](el); } catch (e) { if (el.isConnected) el.innerHTML = `<div class="card">${empty('alert', e.message)}</div>`; }
}

async function baslat() {
  if (!state.token) return girisEkrani(state.rol);
  try {
    state.me = await api(state.rol === 'personel' ? '/api/personel/ben' : '/api/ben');
  } catch { return girisEkrani(state.rol); }
  iskelet();
  idleBaslat();
  yonlendir();
}
window.addEventListener('hashchange', yonlendir);

function bildirimDetayAc({ baslik, metin, tarihStr = '', rozetHtml = '', altBilgi = '' }) {
  modal(`<h3>${ic('bell')} ${esc(baslik)}</h3>
    ${rozetHtml || tarihStr ? `<div class="row-actions" style="margin:-6px 0 12px">${rozetHtml}${tarihStr ? `<span class="small muted">${esc(tarihStr)}</span>` : ''}</div>` : ''}
    ${altBilgi ? `<div class="small muted" style="margin-bottom:10px">${esc(altBilgi)}</div>` : ''}
    <div class="notif-body">${esc(metin || 'İçerik bulunmuyor.')}</div>
    <div class="actions"><button type="button" class="btn sm" data-kapat>Kapat</button></div>`, { wide: true });
}

// ---------------------------------------------------------------- ANA SAYFA
pages.ana = async el => {
  const [o, duy] = await Promise.all([api('/api/ozet'), api('/api/duyurular')]);
  const m = state.me;
  bildirimRozetGuncelle(duy.okunmamis || 0);
  const saat = new Date().getHours();
  const selam = saat < 6 ? 'İyi geceler' : saat < 12 ? 'Günaydın' : saat < 18 ? 'Tünaydın' : 'İyi akşamlar';
  const yuzde = Math.round(o.kazanilan_akts * 100 / o.program_akts);
  let sekme = 'duyuru';

  el.innerHTML = `
  <div class="hero"><h2>${selam}, ${esc(m.ad.split(' ')[0])}</h2>
    <p>${tarih(o.bugun)}, ${gunAdi(o.bugun)} · ${esc(m.bolum)} ${m.sinif}. sınıf</p></div>
  <div class="grid g4" style="margin-bottom:20px">
    <div class="card stat"><div class="ico ico-rose">${ic('award', 'lg')}</div><div><div class="v">${sayi(o.gano)}</div><div class="l">Genel Not Ortalaması</div></div></div>
    <div class="card stat"><div class="ico ico-lilac">${ic('book', 'lg')}</div><div><div class="v">${o.kazanilan_akts}<small style="font-size:15px"> / ${o.program_akts}</small></div><div class="l">Tamamlanan AKTS (%${yuzde})</div></div></div>
    <div class="card stat"><div class="ico ico-peach">${ic('calendar', 'lg')}</div><div><div class="v">${o.ders_sayisi}</div><div class="l">Bu dönem aldığım ders</div></div></div>
    <div class="card stat"><div class="ico ${o.kalan_borc ? 'ico-rose' : 'ico-mint'}">${ic('wallet', 'lg')}</div><div><div class="v">${money(o.kalan_borc)}</div><div class="l">Kalan ödeme</div></div></div>
  </div>
  <div class="card" id="anaDuyurular" style="margin-bottom:20px"></div>
  <div class="grid g2">
    <div class="card"><h3>${ic('calendar')} Bugünkü Derslerim</h3>
      ${o.bugun_dersler.length ? o.bugun_dersler.map(d => `<div class="list-item"><div class="time">${d.baslangic}–${d.bitis}</div><div><b>${esc(d.ad)}</b><div class="small muted">${esc(d.kod)} · ${esc(d.derslik)}</div></div></div>`).join('') : empty('calendar', 'Bugün dersiniz bulunmuyor.')}</div>
    <div class="card"><h3>${ic('edit')} Yaklaşan Ödevler</h3>
      ${o.odevler.length ? o.odevler.map(d => `<div class="list-item"><div class="time">${tarihKisa(d.son_tarih)}</div><div><b>${esc(d.baslik)}</b><div class="small muted">Teslim bekliyor</div></div></div>`).join('') + '<a class="btn soft sm" href="#/odevler">Ödev sistemine git</a>' : empty('checkCircle', 'Bekleyen ödeviniz yok.')}</div>
    <div class="card"><h3>${ic('clock')} Yaklaşan Sınavlar</h3>
      ${o.sinavlar.length ? o.sinavlar.map(s => `<div class="list-item"><div class="time">${tarihKisa(s.tarih)}<div class="small muted">${s.saat}</div></div><div><b>${esc(s.ad)}</b><div class="small muted">${esc(s.tur)} · ${esc(s.derslik)}</div></div></div>`).join('') : empty('clock', 'Yaklaşan sınav bulunmuyor.')}</div>
    <div class="card"><h3>${ic('checkCircle')} Devamsızlık Uyarıları</h3>
      ${o.devamsizlik_uyarilari.length ? o.devamsizlik_uyarilari.map(u => `<div class="list-item"><div style="flex:1"><b>${esc(u.ad)}</b><div class="small muted">${u.devamsiz} / ${u.limit} saat kullanıldı</div></div>${durumBadge(u.durum)}</div>`).join('') : empty('checkCircle', 'Devamsızlık durumunuz sınırlar dahilinde.')}
      ${o.sonraki_odeme ? `<div class="list-item" style="margin-top:8px"><div style="flex:1"><b>Sıradaki ödeme</b><div class="small muted">${esc(o.sonraki_odeme.aciklama)} · Son gün ${tarihKisa(o.sonraki_odeme.vade)}</div></div><b>${money(o.sonraki_odeme.tutar)}</b></div>` : ''}</div>
  </div>`;

  const duyuruCiz = () => {
    const kutu = $('#anaDuyurular', el);
    if (!kutu) return;
    kutu.innerHTML = `
      <div class="card-head">
        <h3>${ic('bell')} Duyurular & Bildirimler</h3>
        <div class="row-actions">
          ${duy.okunmamis > 0 ? `<button type="button" class="btn soft sm" id="anaOkunduBtn">Tümünü Okundu İşaretle (${duy.okunmamis})</button>` : badge('Güncel', 'ok')}
        </div>
      </div>
      <div class="chips" style="margin-bottom:14px">
        <button type="button" class="chip ${sekme === 'duyuru' ? 'active' : ''}" data-ds="duyuru">Duyurular (${duy.duyurular.length})</button>
        <button type="button" class="chip ${sekme === 'bildirim' ? 'active' : ''}" data-ds="bildirim">Bildirimlerim (${duy.bildirimler.length})</button>
        <button type="button" class="chip ${sekme === 'iletim' ? 'active' : ''}" data-ds="iletim">E-posta & SMS (${duy.iletimler.length})</button>
      </div>
      ${sekme === 'duyuru' ? (duy.duyurular.length ? duy.duyurular.slice(0, 6).map((x, idx) => `<div class="list-item clickable-item" data-duy-idx="${idx}" title="Tamamını görmek için tıklayın" style="align-items:flex-start;flex-direction:column;gap:5px">
        <div style="display:flex;justify-content:space-between;gap:8px;width:100%;flex-wrap:wrap;align-items:center">
          <div><b>${esc(x.baslik)}</b> ${x.kapsam === 'genel' ? badge('Genel', 'rose') : badge(x.ders_kod || 'Ders', 'info')}</div>
          <div class="row-actions">${x.mail_gonderildi ? badge('E-posta', 'ok') : ''}${x.sms_gonderildi ? badge('SMS', 'ok') : ''}<span class="small muted">${tarihSaat(x.tarih)}</span></div>
        </div>
        <div class="small clamp-2" style="line-height:1.5">${esc(x.icerik)}</div>
        <div class="small muted">${esc(x.gonderen_unvan || '')} ${esc(x.gonderen_ad || '')} · <span>Detay için tıklayın</span></div>
      </div>`).join('') : empty('bell', 'Henüz duyuru bulunmuyor.'))
      : sekme === 'bildirim' ? (duy.bildirimler.length ? duy.bildirimler.slice(0, 8).map((b, idx) => `<div class="list-item clickable-item" data-bild-idx="${idx}" title="Tamamını görmek için tıklayın" style="align-items:flex-start">
        <div style="flex:1;min-width:0"><b>${esc(b.baslik)}</b> ${!b.okundu ? badge('Yeni', 'rose') : ''} ${badge(b.tur.toUpperCase(), 'grey')}
          <div class="small clamp-2" style="margin-top:4px">${esc(b.mesaj || b.icerik || '')}</div></div>
        <span class="small muted" style="white-space:nowrap">${tarihSaat(b.tarih)}</span>
      </div>`).join('') : empty('bell', 'Bildirim bulunmuyor.'))
      : (duy.iletimler.length ? `<div class="table-wrap"><table><thead><tr><th>Kanal</th><th>Alıcı</th><th>Konu</th><th>Tarih</th><th class="center">Durum</th></tr></thead><tbody>
        ${duy.iletimler.slice(0, 10).map((i, idx) => `<tr class="clickable-item" data-il-idx="${idx}" title="Detay için tıklayın">
          <td>${badge(i.kanal, i.kanal === 'SMS' ? 'info' : 'rose')}</td>
          <td class="small">${esc(i.alici || i.hedef || '')}</td>
          <td class="small"><b>${esc(i.konu)}</b></td>
          <td class="small muted" style="white-space:nowrap">${tarihSaat(i.tarih)}</td>
          <td class="center">${badge(i.durum, 'ok')}</td>
        </tr>`).join('')}</tbody></table></div>` : empty('mail', 'Henüz E-posta veya SMS kaydı bulunmuyor.'))}`;
    $$('[data-ds]', kutu).forEach(b => b.onclick = () => { sekme = b.dataset.ds; duyuruCiz(); });
    $$('[data-duy-idx]', kutu).forEach(el_ => el_.onclick = async () => {
      const x = duy.duyurular[+el_.dataset.duyIdx];
      const esles = duy.bildirimler.find(b => !b.okundu && b.baslik === x.baslik);
      if (esles) {
        esles.okundu = 1;
        try {
          const r = await api(`/api/bildirimler/${esles.id}/okundu`, { method: 'POST' });
          duy.okunmamis = r.okunmamis;
          bildirimRozetGuncelle(duy.okunmamis);
          duyuruCiz();
        } catch { /* yoksay */ }
      }
      bildirimDetayAc({
        baslik: x.baslik, metin: x.icerik, tarihStr: tarihSaat(x.tarih),
        rozetHtml: (x.kapsam === 'genel' ? badge('Genel Duyuru', 'rose') : badge(x.ders_kod || 'Ders', 'info')) + (x.mail_gonderildi ? badge('E-posta', 'ok') : '') + (x.sms_gonderildi ? badge('SMS', 'ok') : ''),
        altBilgi: `${x.gonderen_unvan || ''} ${x.gonderen_ad || ''}${x.ders_adi ? ' · ' + x.ders_adi : ''}`.trim(),
      });
    });
    $$('[data-bild-idx]', kutu).forEach(el_ => el_.onclick = async () => {
      const b = duy.bildirimler[+el_.dataset.bildIdx];
      if (!b.okundu) {
        b.okundu = 1;
        try {
          const r = await api(`/api/bildirimler/${b.id}/okundu`, { method: 'POST' });
          duy.okunmamis = r.okunmamis;
          bildirimRozetGuncelle(duy.okunmamis);
          duyuruCiz();
        } catch { /* yoksay */ }
      }
      bildirimDetayAc({
        baslik: b.baslik, metin: b.mesaj || b.icerik || '', tarihStr: tarihSaat(b.tarih),
        rozetHtml: badge(b.tur.toUpperCase(), 'info') + (b.kanal ? badge(b.kanal, 'grey') : ''),
      });
    });
    $$('[data-il-idx]', kutu).forEach(el_ => el_.onclick = () => {
      const i = duy.iletimler[+el_.dataset.ilIdx];
      const esles = duy.bildirimler.find(b => b.baslik === i.konu) || duy.duyurular.find(d_ => d_.baslik === i.konu);
      bildirimDetayAc({
        baslik: i.konu,
        metin: i.icerik || (esles && (esles.mesaj || esles.icerik)) || `${i.kanal} iletimi başarıyla gönderildi.`,
        tarihStr: tarihSaat(i.tarih),
        rozetHtml: badge(i.kanal, i.kanal === 'SMS' ? 'info' : 'rose') + badge(i.durum, 'ok'),
        altBilgi: `Alıcı: ${i.alici || i.hedef || ''}`,
      });
    });
    $('#anaOkunduBtn', kutu)?.addEventListener('click', () => guvenli(async () => {
      await api('/api/bildirimler/okundu', { method: 'POST' });
      duy.okunmamis = 0;
      duy.bildirimler.forEach(b => b.okundu = 1);
      bildirimRozetGuncelle(0);
      toast('Tüm bildirimler okundu olarak işaretlendi.');
      duyuruCiz();
    }));
  };
  duyuruCiz();
};

// ---------------------------------------------------------------- ÖĞRENCİ BİLGİLERİ
pages['ogrenci-bilgileri'] = async el => {
  const o = await api('/api/ben');
  state.me = o;
  const satir = (k, v) => `<dt>${k}</dt><dd>${esc(v || '—')}</dd>`;
  el.innerHTML = `
  <div class="card"><div class="profile">
    <div class="id-photo-box"><img class="id-photo" src="${esc(o.foto)}" alt="${esc(o.ad + ' ' + o.soyad)}"><span class="id-tag">Kimlik Fotoğrafı</span></div>
    <div style="flex:1;min-width:220px"><h2>${esc(o.ad)} ${esc(o.soyad)}</h2>
      <div class="muted">${esc(o.bolum)} · ${esc(o.fakulte)}</div>
      <div style="margin-top:8px">${badge('No: ' + o.ogrenci_no, 'rose')} ${badge(o.sinif + '. Sınıf', 'info')} ${o.burs_adi ? badge(o.burs_adi + ' %' + o.burs_orani, 'ok') : ''}</div>
      <div class="rank-pills">
        <div class="rank-pill">Bölüm Sıralaması: <b>${o.bolum_sira}.</b> / ${o.bolum_toplam}</div>
        <div class="rank-pill">GANO: <b>${sayi(o.gano)}</b></div>
      </div>
    </div></div></div>
  <div class="grid g2" style="margin-top:20px">
    <div class="card"><h3>${ic('user')} Kimlik ve Kayıt Bilgileri</h3><dl class="kv">
      ${satir('T.C. Kimlik No', o.tc_maskeli)}${satir('Doğum Tarihi', tarih(o.dogum_tarihi))}${satir('Doğum Yeri', o.dogum_yeri)}${satir('Cinsiyet', o.cinsiyet)}${satir('Kan Grubu', o.kan_grubu)}
      ${satir('Kayıt Tarihi', tarih(o.kayit_tarihi))}${satir('Kayıt Türü', o.kayit_turu)}${satir('Öğrenim Türü', o.ogrenim_turu)}${satir('Akademik Danışman', o.danisman)}
      ${satir('Genel Not Ortalaması', sayi(o.gano))}${satir('Kazanılan AKTS', o.kazanilan_akts)}
      ${satir('Bölüm Sıralaması', `${o.bolum_sira}. / ${o.bolum_toplam} öğrenci`)}</dl></div>
    <div class="card"><h3>${ic('mail')} İletişim Bilgilerim</h3>
      <form id="iletisim"><div class="err hidden" id="e"></div>
        <div class="field"><label>E-posta</label><input type="email" name="eposta" value="${esc(o.eposta)}" required></div>
        <div class="field"><label>Cep Telefonu</label><input type="tel" name="telefon" value="${esc(o.telefon)}" required></div>
        <div class="field"><label>Adres</label><textarea name="adres" required>${esc(o.adres)}</textarea></div>
        <button class="btn">Bilgilerimi Güncelle</button></form></div>
  </div>`;
  $('#iletisim').addEventListener('submit', async e => {
    e.preventDefault();
    try { await api('/api/ben', { method: 'PUT', body: formVeri(e.target) }); toast('İletişim bilgileriniz güncellendi.'); }
    catch (err) { const h = $('#e'); h.textContent = err.message; h.classList.remove('hidden'); }
  });
};

// ---------------------------------------------------------------- ACİL DURUM
pages['acil-durum'] = async el => {
  const cizer = d => {
    el.innerHTML = `
    <div class="card"><div class="card-head"><h3>${ic('phone')} Acil Durumda Aranacak Kişilerim</h3>
      <button class="btn sm" id="ekle" ${d.kisiler.length >= 5 ? 'disabled' : ''}>${ic('plus')} Kişi Ekle</button></div>
      <p class="muted small" style="margin-top:-6px">Acil bir durumda üniversitemiz bu kişilere öncelik sırasına göre ulaşır. En az 1, en fazla 5 kişi kaydedebilirsiniz.</p>
      <div class="grid auto">${d.kisiler.map(k => `<div class="contact"><div class="ph-ic">${esc((k.ad_soyad || '?')[0].toUpperCase())}</div>
        <div class="info"><div class="nm">${esc(k.ad_soyad)}</div><div class="small muted">${esc(k.yakinlik)} · ${k.oncelik}. öncelik</div><a class="tel" href="tel:${esc(k.telefon.replace(/\s/g, ''))}">${esc(k.telefon)}</a></div>
        <div class="acts"><button class="icon-btn" data-d="${k.id}" title="Düzenle">${ic('edit')}</button><button class="icon-btn" data-s="${k.id}" title="Sil">${ic('trash')}</button></div></div>`).join('')}</div></div>
    <div class="card"><h3>${ic('alert')} Acil Durum Numaraları</h3><div class="grid auto">${d.kurum.map(k => `<div class="contact ${/^\d{3}$/.test(k.telefon) ? 'sos' : ''}"><div class="ph-ic">${ic('phone')}</div>
      <div class="info"><div class="nm">${esc(k.ad)}</div><div class="small muted">${esc(k.aciklama)}</div><a class="tel" href="tel:${esc(k.telefon.replace(/\s/g, ''))}">${esc(k.telefon)}</a></div></div>`).join('')}</div></div>`;
    $('#ekle').onclick = () => form();
    $$('[data-d]').forEach(b => b.onclick = () => form(d.kisiler.find(k => k.id == b.dataset.d)));
    $$('[data-s]').forEach(b => b.onclick = () => guvenli(async () => {
      if (!confirm('Bu kişiyi silmek istediğinize emin misiniz?')) return;
      cizer(await api('/api/acil/' + b.dataset.s, { method: 'DELETE' })); toast('Kişi silindi.');
    }));
  };
  const form = k => {
    const md = modal(`<h3>${k ? 'Kişiyi Düzenle' : 'Yeni Acil Durum Kişisi'}</h3><form id="f"><div class="err hidden" id="e"></div>
      <div class="field"><label>Ad Soyad</label><input type="text" name="ad_soyad" value="${esc(k?.ad_soyad)}" required maxlength="80"></div>
      <div class="row2"><div class="field"><label>Yakınlık</label><select name="yakinlik">${['Anne', 'Baba', 'Kardeş', 'Teyze', 'Hala', 'Amca', 'Dayı', 'Büyükanne', 'Büyükbaba', 'Eş', 'Arkadaş', 'Diğer'].map(y => `<option ${k?.yakinlik === y ? 'selected' : ''}>${y}</option>`).join('')}</select></div>
      <div class="field"><label>Telefon</label><input type="tel" name="telefon" value="${esc(k?.telefon)}" placeholder="05xx xxx xx xx" required></div></div>
      <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn">Kaydet</button></div></form>`);
    md.$('#f').addEventListener('submit', async e => {
      e.preventDefault();
      try {
        cizer(await api('/api/acil' + (k ? '/' + k.id : ''), { method: k ? 'PUT' : 'POST', body: formVeri(e.target) }));
        md.kapat(); toast('Acil durum kişisi kaydedildi.');
      } catch (err) { const h = md.$('#e'); h.textContent = err.message; h.classList.remove('hidden'); }
    });
  };
  cizer(await api('/api/acil'));
};

// ---------------------------------------------------------------- PROGRAM
pages.program = async el => {
  const d = await api('/api/program');
  const bugunGun = new Date().getDay();
  el.innerHTML = `<div class="card" style="margin-bottom:20px"><div class="card-head"><h3>${ic('calendar')} ${esc(d.donem)} · Haftalık Ders Programım</h3>
    <div class="row-actions">${badge('Haftalık ' + d.haftalik_saat + ' ders saati', 'rose')}<button class="btn soft sm" id="icsBtn">${ic('download')} Takvime Aktar (.ics)</button></div></div>
    <div class="week">${[1, 2, 3, 4, 5].map(g => `<div class="day-col ${bugunGun === g ? 'today' : ''}"><h4>${GUNLER[g]}${bugunGun === g ? ' · bugün' : ''}</h4>
      ${d.dersler.filter(x => x.gun === g).map(x => `<div class="slot" style="--c:${renkOf(x.kod)}"><div class="tm">${x.baslangic} – ${x.bitis}</div><div class="nm">${esc(x.ad)}</div><div class="loc">${esc(x.derslik)} · ${esc(x.kod)}</div></div>`).join('') || '<div class="muted small center" style="padding:14px 0">Ders yok</div>'}</div>`).join('')}</div></div>
    <div class="card"><h3>${ic('users')} Dersler ve Öğretim Elemanları</h3><div class="table-wrap"><table><thead><tr><th>Kod</th><th>Ders</th><th>Öğretim Elemanı</th><th>Türü</th></tr></thead><tbody>
    ${[...new Map(d.dersler.map(x => [x.kod, x])).values()].map(x => `<tr><td><b>${esc(x.kod)}</b></td><td>${esc(x.ad)}</td><td>${esc(x.hoca)}</td><td>${badge(x.tur, x.tur === 'Zorunlu' ? 'rose' : 'info')}</td></tr>`).join('')}</tbody></table></div></div>`;
  $('#icsBtn').onclick = () => guvenli(() => apiIndir('/api/program/ics', 'ders_programi.ics'), $('#icsBtn'));
};

// ---------------------------------------------------------------- SINIF
pages.sinif = async el => {
  const d = await api('/api/sinif'), s = d.sinif;
  el.innerHTML = `<div class="grid g2"><div class="card"><h3>${ic('users')} Sınıf Bilgilerim</h3><dl class="kv">
    <dt>Bölüm</dt><dd>${esc(s.bolum)}</dd><dt>Fakülte</dt><dd>${esc(s.fakulte)}</dd><dt>Sınıf</dt><dd>${s.sinif}. Sınıf</dd>
    <dt>Öğretim Yılı</dt><dd>${esc(s.ogretim_yili)}</dd><dt>Sınıf Danışmanı</dt><dd>${esc(s.danisman)}<div class="small muted">${esc(s.danisman_eposta)}</div></dd>
    <dt>Ana Derslik</dt><dd>${esc(s.ana_derslik)} — ${esc(s.ana_bina)}, ${s.ana_kat}. kat (${s.ana_kapasite} kişilik)</dd><dt>Sınıf Mevcudu</dt><dd>${d.arkadaslar.length} öğrenci</dd></dl></div>
    <div class="card"><h3>${ic('home')} Bu Dönem Kullandığım Derslikler</h3><div class="table-wrap"><table><thead><tr><th>Derslik</th><th>Bina</th><th>Kat</th><th>Kapasite</th></tr></thead><tbody>
    ${d.derslikler.map(r => `<tr><td><b>${esc(r.kod)}</b><div class="small muted">${esc(r.tur)}</div></td><td>${esc(r.bina)}</td><td>${r.kat}</td><td>${r.kapasite}</td></tr>`).join('')}</tbody></table></div></div></div>
    <div class="card" style="margin-top:20px"><h3>${ic('users')} Sınıf Arkadaşlarım</h3><div class="grid auto" style="grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px">
    ${d.arkadaslar.map(a => `<div class="contact" style="padding:10px 14px;${a.ben ? 'border-color:var(--rose);background:var(--rose-softer)' : ''}">${fotoImg(a.foto, a.ad + ' ' + a.soyad, 'md')}
      <div class="info"><div class="nm">${esc(a.ad)} ${esc(a.soyad)}</div><div class="small muted">${a.ogrenci_no}</div></div>${a.baskan ? badge('Başkan', 'rose') : ''}${a.ben ? badge('Ben', 'info') : ''}</div>`).join('')}</div></div>`;
};

// ---------------------------------------------------------------- DEVAMSIZLIK
pages.devamsizlik = async el => {
  const d = await api('/api/devamsizlik');
  const sinif = x => x.durum === 'Güvenli' ? 'ok' : x.durum === 'Dikkat' ? 'warn' : 'bad';
  el.innerHTML = `<div class="card" style="margin-bottom:20px"><p style="margin:0"><b>${esc(d.donem)}</b> dönemi için devamsızlık sınırı, dönem toplam ders saatinin <b>%${d.oran}</b>'idir. Raporlu devamsızlıklar sınıra dahil edilmez.</p></div>
  <div class="grid g2">${d.dersler.map(x => `<div class="card course-card"><header><div><div class="code">${esc(x.kod)}</div><div class="name">${esc(x.ad)}</div><div class="small muted">${esc(x.hoca)}</div></div>${durumBadge(x.durum)}</header>
    <div class="progress ${sinif(x)}"><i style="width:${Math.min(100, x.limit ? x.devamsiz_saat * 100 / x.limit : 0)}%"></i></div>
    <div style="display:flex;justify-content:space-between;margin-top:8px" class="small"><span><b>${x.devamsiz_saat}</b> / ${x.limit} saat devamsızlık</span><span class="muted">Kalan hak: <b>${x.kalan_hak}</b> saat</span></div>
    <div class="small muted" style="margin-top:4px">Şu ana kadar ${x.yapilan_saat} saat ders işlendi · ${x.raporlu_saat} saat raporlu</div>
    <details><summary>Yoklama kayıtlarını göster (${x.kayitlar.length})</summary><div class="chiplist">${x.kayitlar.map(k => `<span class="mini ${k.durum === 'Katıldı' ? 'k' : k.durum === 'Devamsız' ? 'd' : 'r'}" title="${esc(k.durum)}">${tarihKisa(k.tarih).slice(0, 5)} ${k.durum === 'Katıldı' ? '✓' : k.durum === 'Devamsız' ? '✗' : 'R'}</span>`).join('')}</div></details></div>`).join('')}</div>`;
};

// ---------------------------------------------------------------- MATERYALLER
pages.materyaller = async el => {
  const d = await api('/api/materyaller');
  let secili = d.dersler[0]?.id;
  const onizle = async id => {
    const m = await api(`/api/materyaller/${id}/onizle`);
    let govde = `<pre class="preview-pre">${esc(m.icerik || 'İçerik bulunmuyor.')}</pre>`;
    let blobUrl = null;
    if (m.dosya_var && ((m.dosya_tipi || '').includes('pdf') || (m.dosya_tipi || '').startsWith('image/'))) {
      const r = await fetch(`/api/materyaller/${id}/indir?inline=1`, { headers: { Authorization: 'Bearer ' + state.token } });
      if (r.ok) {
        blobUrl = URL.createObjectURL(await r.blob());
        govde = (m.dosya_tipi || '').startsWith('image/')
          ? `<div class="center"><img src="${blobUrl}" alt="${esc(m.baslik)}" style="max-width:100%;max-height:60vh;border-radius:16px"></div>`
          : `<iframe class="preview-frame" src="${blobUrl}" title="${esc(m.baslik)}"></iframe>`;
      }
    }
    const md = modal(`<h3>${ic('eye')} ${esc(m.baslik)}</h3>
      <div class="small muted" style="margin:-8px 0 14px">${esc(m.kod)} · ${esc(m.ders_adi)} · ${esc(m.tur)} · ${tarih(m.tarih)}${m.dosya_adi ? ' · ' + esc(m.dosya_adi) : ''}</div>
      ${govde}
      <div class="actions"><button type="button" class="btn ghost" data-kapat>Kapat</button><button type="button" class="btn sm" id="mdInd">${ic('download')} İndir</button></div>`, { wide: true });
    md.$('#mdInd').onclick = () => guvenli(() => apiIndir(`/api/materyaller/${id}/indir`, m.dosya_adi || 'materyal.txt'), md.$('#mdInd'));
    if (blobUrl) {
      const eskiKapat = md.kapat;
      md.kapat = () => { URL.revokeObjectURL(blobUrl); eskiKapat(); };
    }
  };
  const ciz = () => {
    const ders = d.dersler.find(x => x.id === secili);
    el.innerHTML = `<div class="chips">${d.dersler.map(x => `<button class="chip ${x.id === secili ? 'active' : ''}" data-id="${x.id}">${esc(x.kod)}</button>`).join('')}</div>
    <div class="card"><div class="card-head"><div><h3 style="margin:0">${ic('book')} ${esc(ders.ad)}</h3><div class="small muted">${esc(ders.hoca)}</div></div>${badge(ders.materyaller.length + ' materyal', 'rose')}</div>
    ${ders.materyaller.map(m => `<div class="list-item"><div class="ph-ic" style="width:40px;height:40px;border-radius:14px;display:grid;place-items:center;background:var(--lilac-soft);color:var(--lilac)">${ic('file')}</div>
      <div style="flex:1;min-width:0"><b>${esc(m.baslik)}</b><div class="small muted">${esc(m.tur)} · ${tarih(m.tarih)}${m.dosya_adi ? ` · ${badge(m.dosya_adi, 'info')}` : ''}</div></div>
      <div class="row-actions"><button class="btn ghost sm" data-on="${m.id}">${ic('eye')} Önizle</button><button class="btn soft sm" data-ind="${m.id}">${ic('download')} İndir</button></div></div>`).join('') || empty('book', 'Henüz materyal yüklenmemiş.')}</div>`;
    $$('.chip').forEach(c => c.onclick = () => { secili = +c.dataset.id; ciz(); });
    $$('[data-on]').forEach(b => b.onclick = () => guvenli(() => onizle(b.dataset.on), b));
    $$('[data-ind]').forEach(b => b.onclick = () => guvenli(() => apiIndir(`/api/materyaller/${b.dataset.ind}/indir`, 'materyal.txt'), b));
  };
  ciz();
};

// ---------------------------------------------------------------- ÖDEVLER
pages.odevler = async el => {
  let liste = await api('/api/odevler'), filtre = 'hepsi';
  const ciz = () => {
    const f = liste.filter(o => filtre === 'hepsi' || (filtre === 'bekleyen' && o.durum === 'Bekliyor') || (filtre === 'teslim' && ['Teslim edildi', 'Notlandırıldı'].includes(o.durum)) || (filtre === 'gecmis' && o.durum === 'Teslim edilmedi'));
    el.innerHTML = `<div class="chips">${[['hepsi', 'Tümü'], ['bekleyen', 'Bekleyen'], ['teslim', 'Teslim edilen'], ['gecmis', 'Süresi geçen']].map(([k, t]) => `<button class="chip ${filtre === k ? 'active' : ''}" data-f="${k}">${t}</button>`).join('')}</div>
    <div class="grid g2">${f.map(o => `<div class="card course-card" style="border-top:5px solid ${renkOf(o.kod)}"><header><div><div class="code">${esc(o.kod)} · ${esc(o.ders_adi)}</div><div class="name">${esc(o.baslik)}</div></div>${durumBadge(o.durum)}</header>
      <p style="margin:0 0 10px">${esc(o.aciklama)}</p><div class="small muted">Son teslim: <b>${tarih(o.son_tarih)}</b> · Ağırlık %${o.agirlik}</div>
      ${o.teslim_tarihi ? `<div class="card" style="background:var(--rose-softer);box-shadow:none;margin-top:12px;padding:12px 14px"><div class="small muted">Teslim: ${tarih(o.teslim_tarihi)}</div>${o.metin ? `<div class="small">${esc(o.metin)}</div>` : ''}${o.baglanti ? `<div><a class="small" href="${esc(o.baglanti)}" target="_blank" rel="noopener noreferrer">${esc(o.baglanti)}</a></div>` : ''}
        ${o.dosya_adi ? `<div class="file-pill"><span>${esc(o.dosya_adi)}</span><button type="button" class="btn soft sm" style="padding:3px 10px;font-size:12px" data-dl="${o.id}">İndir</button></div>` : ''}
        ${o.puan !== null ? `<div style="margin-top:8px"><b>Puan: ${o.puan}</b> <span class="small muted">— ${esc(o.geri_bildirim || '')}</span></div>` : ''}</div>` : ''}
      <div style="margin-top:14px;display:flex;gap:8px;flex-wrap:wrap">${o.puan === null && !o.suresi_gecti ? `<button class="btn sm" data-t="${o.id}">${ic('upload')} ${o.teslim_tarihi ? 'Teslimi Güncelle' : 'Teslim Et'}</button>` : ''}${o.teslim_tarihi && o.puan === null && !o.suresi_gecti ? `<button class="btn danger sm" data-g="${o.id}">Geri Çek</button>` : ''}</div></div>`).join('') || `<div class="card" style="grid-column:1/-1">${empty('checkCircle', 'Bu filtrede ödev yok.')}</div>`}</div>`;
    $$('[data-f]').forEach(b => b.onclick = () => { filtre = b.dataset.f; ciz(); });
    $$('[data-t]').forEach(b => b.onclick = () => teslim(liste.find(x => x.id == b.dataset.t)));
    $$('[data-dl]').forEach(b => b.onclick = () => guvenli(() => apiIndir(`/api/odevler/${b.dataset.dl}/dosya`, 'odev_dosyasi'), b));
    $$('[data-g]').forEach(b => b.onclick = () => guvenli(async () => {
      if (!confirm('Teslimi geri çekmek istiyor musunuz?')) return;
      await api(`/api/odevler/${b.dataset.g}/teslim`, { method: 'DELETE' }); liste = await api('/api/odevler'); ciz(); toast('Teslim geri çekildi.');
    }));
  };
  const teslim = o => {
    const md = modal(`<h3>${ic('upload')} ${esc(o.baslik)}</h3><form id="f"><div class="err hidden" id="e"></div>
      <div class="field"><label>Açıklama / Cevap</label><textarea name="metin" placeholder="Çözümlerinizi veya notunuzu buraya yazabilirsiniz...">${esc(o.metin)}</textarea></div>
      <div class="field"><label>Dosya yükle (PDF, DOCX, ZIP, PNG, TXT — en fazla 10 MB)</label>
        <div class="file-box"><input type="file" name="dosya" accept=".pdf,.docx,.doc,.zip,.rar,.txt,.png,.jpg,.jpeg,.pptx,.xlsx,.csv,.md">
          ${o.dosya_adi ? `<div class="small muted" style="margin-top:8px">Mevcut dosya: <b>${esc(o.dosya_adi)}</b> · <label style="display:inline;cursor:pointer"><input type="checkbox" name="dosya_kaldir" value="1" style="width:auto"> Mevcut dosyayı kaldır</label></div>` : ''}</div></div>
      <div class="field"><label>veya Dosya bağlantısı (Drive, GitHub vb.)</label><input type="url" name="baglanti" value="${esc(o.baglanti)}" placeholder="https://"></div>
      <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn">Gönder</button></div></form>`);
    md.$('#f').addEventListener('submit', async e => {
      e.preventDefault();
      const fd = new FormData(e.target);
      try { await api(`/api/odevler/${o.id}/teslim`, { method: 'POST', body: fd }); md.kapat(); liste = await api('/api/odevler'); ciz(); toast('Ödeviniz teslim edildi.'); }
      catch (err) { const h = md.$('#e'); h.textContent = err.message; h.classList.remove('hidden'); }
    });
  };
  ciz();
};

// ---------------------------------------------------------------- İÇERİKLER
pages.icerikler = async el => {
  const d = await api('/api/icerikler');
  const ciz = ara => {
    const f = d.filter(x => !ara || (x.kod + x.ad + x.hoca).toLowerCase().includes(ara.toLowerCase()));
    const gruplar = {}; f.forEach(x => (gruplar[x.donem] = gruplar[x.donem] || []).push(x));
    $('#liste').innerHTML = Object.entries(gruplar).map(([dn, ds]) => `<h3 style="margin:18px 0 12px">${esc(dn)}</h3><div class="grid g2">${ds.map(x => `<div class="card course-card"><header><div><div class="code">${esc(x.kod)} · ${x.akts} AKTS · ${x.kredi} kredi</div><div class="name">${esc(x.ad)}</div><div class="small muted">${esc(x.hoca)}</div></div>${badge(x.tur, x.tur === 'Zorunlu' ? 'rose' : 'info')}</header>
      <p style="margin:0 0 6px">${esc(x.aciklama)}</p><div class="small muted">Değerlendirme: ${esc(x.degerlendirme)}</div>
      <details><summary>${x.konular.length >= 10 ? 'Haftalık ders planı' : 'Ana konular'}</summary><ol style="margin:10px 0 0;padding-left:22px">${x.konular.map(k => `<li>${esc(k)}</li>`).join('')}</ol></details></div>`).join('')}</div>`).join('') || empty('file', 'Sonuç bulunamadı.');
  };
  el.innerHTML = `<div class="field"><input type="text" id="ara" placeholder="Ders kodu, adı veya öğretim elemanı ara..."></div><div id="liste"></div>`;
  $('#ara').oninput = e => ciz(e.target.value);
  ciz('');
};

// ---------------------------------------------------------------- SINAV SONUÇLARI (+ NOT İTİRAZI / BÜTÜNLEME)
pages['sinav-sonuclari'] = async el => {
  const yukle = async () => {
    const [d, itirazlar] = await Promise.all([api('/api/sinav-sonuclari'), api('/api/not-itirazlari')]);
    el.innerHTML = d.map(dn => `<div class="card"><div class="card-head"><h3>${ic('award')} ${esc(dn.donem)}</h3>${dn.aktif ? badge('Devam eden dönem', 'rose') : ''}</div>
      <div class="table-wrap"><table><thead><tr><th>Ders</th><th class="center">AKTS</th><th>Vize</th><th>Final</th><th class="center">Ortalama</th><th class="center">Harf</th></tr></thead><tbody>
      ${dn.dersler.map(x => {
        const v = x.sinavlar.find(s => s.tur === 'Vize'), f = x.sinavlar.find(s => s.tur === 'Final');
        const hucre = s => s && s.puan !== null
          ? `<div class="row-actions"><span><b>${s.puan}</b> <span class="small muted">(ort. ${sayi(s.ortalama, 1)})</span></span>
             ${s.itiraz_acik
               ? `<button type="button" class="btn ghost sm" style="padding:3px 9px;font-size:11.5px" title="Not girişinden itibaren ilk 5 gün içinde itiraz edilebilir (Kalan: ${s.itiraz_kalan_gun} gün)" data-itiraz="${s.id}" data-etiket="${esc(x.kod + ' ' + s.tur + ' (' + s.puan + ')')}">İtiraz / Büt</button>`
               : `<span class="small muted" style="font-size:11px">İtiraz süresi doldu (5 gün)</span>`}</div>`
          : `<span class="muted small">Açıklanmadı${s ? ' · ' + tarihKisa(s.tarih) : ''}</span>`;
        return `<tr><td><b>${esc(x.kod)}</b> ${esc(x.ad)}</td><td class="center">${x.akts}</td><td>${hucre(v)}</td><td>${hucre(f)}</td><td class="center">${x.puan !== null ? '<b>' + sayi(x.puan, 1) + '</b>' : '—'}</td><td class="center">${x.harf ? grade(x.harf) : badge('Bekleniyor', 'grey')}</td></tr>`;
      }).join('')}</tbody></table></div></div>`).join('<div style="height:20px"></div>')
      + `<div class="card" style="margin-top:20px"><div class="card-head"><h3>${ic('alert')} Not İtirazı ve Bütünleme Taleplerim</h3>${badge(itirazlar.length + ' talep', 'info')}</div>
        ${itirazlar.length ? itirazlar.map(i => `<div class="list-item" style="align-items:flex-start"><div style="flex:1">
          <b>${esc(i.kod)} · ${esc(i.sinav_turu)}</b> — ${esc(i.talep_turu)} ${durumBadge(i.durum)}
          <div class="small muted">${tarih(i.tarih)}${i.mevcut_puan !== null ? ' · Mevcut puan: ' + i.mevcut_puan : ''}${i.yeni_puan !== null ? ' · Yeni puan: ' + i.yeni_puan : ''}</div>
          <div class="small" style="margin-top:4px">${esc(i.aciklama)}</div>
          ${i.yanit ? `<div class="small" style="margin-top:6px;padding:8px 12px;background:var(--lilac-soft);border-radius:12px"><b>Öğretim Elemanı Yanıtı:</b> ${esc(i.yanit)}</div>` : ''}
        </div></div>`).join('') : empty('alert', 'Henüz not itirazı veya bütünleme talebiniz bulunmuyor.')}</div>`;

    $$('[data-itiraz]').forEach(b => b.onclick = () => {
      const md = modal(`<h3>${ic('alert')} Not İtirazı / Bütünleme Talebi</h3><p class="muted small">${esc(b.dataset.etiket)}</p>
        <form id="itf"><div class="err hidden" id="ite"></div>
          <div class="field"><label>Talep Türü</label><select name="talep_turu"><option>Maddi Hata İtirazı</option><option>Bütünleme Talebi</option></select></div>
          <div class="field"><label>Gerekçe / Açıklama</label><textarea name="aciklama" required maxlength="800" placeholder="İtiraz gerekçenizi veya bütünleme talebinizi yazınız..."></textarea></div>
          <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn">Talebi Gönder</button></div></form>`);
      md.$('#itf').onsubmit = async e => {
        e.preventDefault();
        const v = formVeri(e.target); v.sinav_id = +b.dataset.itiraz;
        try { await api('/api/not-itirazlari', { method: 'POST', body: v }); md.kapat(); toast('Talebiniz ders hocasına iletildi.'); yukle(); }
        catch (err) { const h = md.$('#ite'); h.textContent = err.message; h.classList.remove('hidden'); }
      };
    });
  };
  await yukle();
};

// ---------------------------------------------------------------- SINAV TAKVİMİ
pages['sinav-takvimi'] = async el => {
  const d = await api('/api/sinav-takvimi');
  const gel = d.sinavlar.filter(s => !s.gecti), gec = d.sinavlar.filter(s => s.gecti);
  const kart = s => `<div class="tl-item ${s.gecti ? 'past' : ''}"><div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap"><div><span class="date">${tarih(s.tarih)}, ${gunAdi(s.tarih)}</span> · <b>${s.saat}</b> <span class="muted small">(${s.sure} dk)</span></div>
    ${s.gecti ? badge('Tamamlandı', 'grey') : badge(s.kalan_gun === 0 ? 'Bugün' : s.kalan_gun + ' gün kaldı', s.kalan_gun <= 7 ? 'bad' : 'rose')}</div>
    <div style="margin-top:4px"><b>${esc(s.kod)} — ${esc(s.ad)}</b> ${badge(s.tur, s.tur === 'Final' ? 'info' : 'warn')}</div>
    <div class="small muted" style="margin-top:4px">${esc(s.derslik)} (${esc(s.bina)}) · Gözetmen: ${esc(s.gozetmen)}</div></div>`;
  el.innerHTML = `<div class="card-head no-print"><span></span><button class="btn soft sm" onclick="window.print()">${ic('print')} Yazdır</button></div>
  <div class="card"><h3>${ic('clock')} Yaklaşan Sınavlar · ${esc(d.donem)}</h3><div class="timeline">${gel.map(kart).join('') || empty('clock', 'Yaklaşan sınav bulunmuyor.')}</div></div>
  ${gec.length ? `<div class="card"><h3>Geçmiş Sınavlar</h3><div class="timeline">${gec.map(kart).join('')}</div></div>` : ''}`;
};

// ---------------------------------------------------------------- TRANSKRİPT
const trendSvg = donemler => {
  const p = donemler.filter(d => d.gano !== null);
  if (p.length < 2) return '';
  const W = 600, H = 170, px = 40, py = 20;
  const x = i => px + i * (W - 2 * px) / (p.length - 1), y = v => H - py - (v / 4) * (H - 2 * py);
  const pts = p.map((d, i) => `${x(i)},${y(d.gano)}`).join(' ');
  return `<svg class="trend" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Not ortalaması grafiği">
    ${[0, 1, 2, 3, 4].map(v => `<line x1="${px}" x2="${W - px}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)" stroke-dasharray="4"/><text x="8" y="${y(v) + 4}" font-size="11" fill="var(--ink-soft)">${v}</text>`).join('')}
    <polyline points="${pts}" fill="none" stroke="var(--rose)" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
    ${p.map((d, i) => `<circle cx="${x(i)}" cy="${y(d.gano)}" r="6" fill="var(--surface)" stroke="var(--lilac)" stroke-width="3"/><text x="${x(i)}" y="${y(d.gano) - 12}" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">${sayi(d.gano)}</text>`).join('')}</svg>`;
};
const KISALTMALAR = [
  ['AKTS', 'Avrupa Kredi Transfer Sistemi'], ['DNO', 'Dönem Not Ortalaması'], ['G', 'Geçti'],
  ['GNO', 'Genel Not Ortalaması'], ['S', 'Seçmeli'], ['SG', 'Sorumlu Geçti'],
  ['T', 'Teorik Ders Saati'], ['TAKTS', 'Toplam AKTS'], ['TUK', 'Toplam Ulusal Kredi'],
  ['U', 'Uygulama Ders Saati'], ['UK', 'Ulusal Kredi'], ['Z', 'Zorunlu'],
];
const NOT_BAREMI = [
  ['90-100', 'AA', '4.00', 'Üstün Başarı'], ['85-89', 'BA', '3.50', 'Çok İyi'], ['80-84', 'BB', '3.00', 'İyi'],
  ['75-79', 'CB', '2.50', 'Orta'], ['70-74', 'CC', '2.00', 'Yeterli'], ['60-69', 'DC', '1.50', 'Şartlı Başarılı'],
  ['50-59', 'DD', '1.00', 'Şartlı Başarılı'], ['40-49', 'FD', '.50', 'Başarısız'], ['00-39', 'FF', '.00', 'Başarısız'],
  ['00-00', 'DZ', '.00', 'Devamsız'], ['00-00', 'KP', '.00', 'Kopya'], ['00-00', 'TR', '.00', 'Transfer'],
  ['00-00', 'YT', '.00', 'Yeterli'], ['00-00', 'YZ', '.00', 'Yetersiz'], ['00-00', 'EK', '.00', 'Eksik'],
  ['00-00', 'MU', '.00', 'Muaf'], ['00-00', 'DV', '.00', 'Devam Ediyor'], ['00-00', 'ÇK', '.00', 'Dersten Çekilme'],
];
const transkriptAltBilgi = () => `<div class="card tr-footer">
  <div class="tr-grid">
    <div>
      <h4 style="margin-bottom:8px">Açıklamalar</h4>
      <p class="small muted" style="margin:0 0 14px">Ders kodunun başında <b>*</b> olan dersler genel not ortalamasına dahil edilmeyen derslerdir.<br>Kısaltmalar not bareminde yer alan kısaltmaları içermemektedir. Harf notlarına ilişkin açıklamalar ilgili kısımda verilmiştir.</p>
      <h4 style="margin-bottom:8px">Kısaltmalar</h4>
      <div class="table-wrap"><table class="tr-table"><thead><tr><th>Kısaltma</th><th>Açıklama</th></tr></thead><tbody>
        ${KISALTMALAR.map(([k, v]) => `<tr><td><b>${k}</b></td><td>${v}</td></tr>`).join('')}
      </tbody></table></div>
    </div>
    <div>
      <h4 style="margin-bottom:8px">Not Baremi</h4>
      <div class="table-wrap"><table class="tr-table"><thead><tr><th>Puanlar</th><th class="center">Harf Notu</th><th class="center">Katsayılar</th><th>Açıklamalar</th></tr></thead><tbody>
        ${NOT_BAREMI.map(([p, h, k, a]) => `<tr><td class="nowrap">${p}</td><td class="center"><b>${h}</b></td><td class="center">${k}</td><td>${a}</td></tr>`).join('')}
      </tbody></table></div>
    </div>
  </div>
</div>`;

const donemTablo = d => `<div class="table-wrap"><table><thead><tr><th>Kod</th><th>Ders Adı</th><th class="center">AKTS</th><th class="center">Puan</th><th class="center">Harf</th><th class="center">Katsayı</th></tr></thead><tbody>
  ${d.dersler.map(x => `<tr><td><b>${x.ortalama_disi ? '*' : ''}${esc(x.kod)}</b></td><td>${esc(x.ad)}</td><td class="center">${x.akts}</td><td class="center">${x.puan !== null ? sayi(x.puan, 1) : '—'}</td><td class="center">${x.harf ? grade(x.harf) : badge('Devam ediyor', 'info')}</td><td class="center">${x.katsayi !== null ? sayi(x.katsayi, 2) : '—'}</td></tr>`).join('')}</tbody>
  <tfoot><tr><td colspan="2">Dönem Toplamı</td><td class="center">${d.akts}</td><td colspan="2" class="right">DNO: ${sayi(d.dano)}</td><td class="center">GNO: ${sayi(d.gano)}</td></tr></tfoot></table></div>`;

pages['transkript-ogrenci'] = async el => {
  const t = await api('/api/transkript');
  el.innerHTML = `<div class="grid g3" style="margin-bottom:20px">
    <div class="card stat"><div class="ico ico-rose">${ic('award', 'lg')}</div><div><div class="v">${sayi(t.gano)}</div><div class="l">Genel Not Ortalaması (4.00)</div></div></div>
    <div class="card stat"><div class="ico ico-lilac">${ic('checkCircle', 'lg')}</div><div><div class="v">${t.kazanilan_akts}</div><div class="l">Kazanılan AKTS (muaf ${t.muaf_akts} dahil)</div></div></div>
    <div class="card stat"><div class="ico ico-peach">${ic('clock', 'lg')}</div><div><div class="v">${t.devam_akts}</div><div class="l">Devam eden AKTS</div></div></div></div>
  <div class="card" style="margin-bottom:20px"><h3>${ic('chart')} Not Ortalaması Gelişimim</h3>${trendSvg(t.donemler) || empty('chart', 'Grafik için en az iki dönem verisi gerekli.')}</div>
  ${[...t.donemler].reverse().map(d => `<div class="card"><div class="card-head"><h3>${esc(d.ad)}</h3>${d.aktif ? badge('Devam ediyor', 'info') : badge('DNO ' + sayi(d.dano), 'ok')}</div>${donemTablo(d)}</div>`).join('<div style="height:20px"></div>')}
  ${transkriptAltBilgi(t)}`;
};

pages['transkript-kontrol'] = async el => {
  const t = await api('/api/transkript');
  const yuzde = Math.min(100, Math.round(t.kazanilan_akts * 100 / t.program_akts));
  const planlanan = Math.min(100, Math.round((t.kazanilan_akts + t.devam_akts) * 100 / t.program_akts));
  el.innerHTML = `<div class="grid g2"><div class="card"><h3>${ic('shield')} Mezuniyet Kontrolü</h3>
    <div style="display:flex;gap:20px;align-items:center;margin-bottom:16px"><div class="ring" style="--p:${yuzde}"><span>%${yuzde}</span></div>
    <div><div class="big-num">${t.kazanilan_akts}<small style="font-size:18px;color:var(--ink-soft)"> / ${t.program_akts}</small></div><div class="muted small">Tamamlanan AKTS</div><div class="small">Bu dönem sonunda: <b>${t.kazanilan_akts + t.devam_akts}</b> AKTS (%${planlanan})</div></div></div>
    <ul class="steps">${t.mezuniyet_sartlari.map(s => `<li><div class="dot ${s.durum ? 'ok' : 'wait'}">${s.durum ? '✓' : '!'}</div><div><b>${esc(s.ad)}</b><div class="small muted">${esc(s.detay)}</div></div></li>`).join('')}</ul></div>
    <div class="card"><h3>${ic('file')} Doğrulama Bilgileri</h3><dl class="kv"><dt>Öğrenci</dt><dd>${esc(t.ogrenci.ad)} ${esc(t.ogrenci.soyad)}</dd><dt>Öğrenci No</dt><dd>${esc(t.ogrenci.ogrenci_no)}</dd>
      <dt>GNO</dt><dd>${sayi(t.gano)}</dd><dt>Toplam ağırlıklı puan</dt><dd>${sayi(t._toplam_puan)}</dd><dt>Not hesaplanan AKTS</dt><dd>${sayi(t._toplam_akts, 0)}</dd>
      <dt>Muaf AKTS</dt><dd>${t.muaf_akts}</dd><dt>Kontrol tarihi</dt><dd>${tarih(t.tarih)}</dd><dt>Doğrulama kodu</dt><dd><span class="badge b-rose" style="font-size:15px;letter-spacing:1.5px">${esc(t.dogrulama_kodu)}</span></dd></dl>
      <p class="small muted">GNO = Σ(katsayı × AKTS) / Σ AKTS formülüyle hesaplanır. Muaf dersler ortalamaya katılmaz, AKTS toplamına eklenir.</p></div></div>
    <div class="card" style="margin-top:20px"><h3>Dönemlere Göre Özet</h3><div class="table-wrap"><table><thead><tr><th>Dönem</th><th class="center">Ders</th><th class="center">AKTS</th><th class="center">Kazanılan</th><th class="center">DNO</th><th class="center">GNO</th></tr></thead><tbody>
    ${t.donemler.map(d => `<tr><td><b>${esc(d.ad)}</b></td><td class="center">${d.dersler.length}</td><td class="center">${d.akts}</td><td class="center">${d.aktif ? '—' : d.kazanilan_akts}</td><td class="center">${sayi(d.dano)}</td><td class="center">${sayi(d.gano)}</td></tr>`).join('')}</tbody></table></div></div>
    ${transkriptAltBilgi(t)}`;
};

pages.transkript = async el => {
  const t = await api('/api/transkript'), o = t.ogrenci;
  el.innerHTML = `<div class="card-head no-print"><span class="muted small">Bu belge bilgilendirme amaçlıdır; resmî onay için Öğrenci İşleri'ne başvurunuz.</span><button class="btn sm" onclick="window.print()">${ic('print')} Yazdır / PDF</button></div>
  <div class="doc"><div class="doc-head doc-head-row"><div style="width:76px;display:grid;place-items:center"><div class="brand-seal" style="width:52px;height:52px;border-radius:14px;background:var(--grad-mark);color:#fff;display:grid;place-items:center;font-family:var(--font-head);font-size:26px;font-weight:700">E</div></div><div class="doc-title"><h2>EYLÜL ÜNİVERSİTESİ</h2><div class="muted">ÖĞRENCİ İŞLERİ DAİRE BAŞKANLIĞI · TRANSKRİPT BELGESİ</div></div>${o.foto ? `<img class="doc-photo" src="${esc(o.foto)}" alt="${esc(o.ad + ' ' + o.soyad)}">` : '<div style="width:76px"></div>'}</div>
    <table style="margin-bottom:6px"><tr><td><b>Adı Soyadı:</b> ${esc(o.ad)} ${esc(o.soyad)}</td><td><b>Öğrenci No:</b> ${esc(o.ogrenci_no)}</td></tr>
    <tr><td><b>Fakülte / Bölüm:</b> ${esc(o.fakulte)} / ${esc(o.bolum)}</td><td><b>T.C. Kimlik No:</b> ${esc(o.tc_maskeli)}</td></tr>
    <tr><td><b>Doğum Yeri ve Tarihi:</b> ${esc(o.dogum_yeri)}, ${tarihKisa(o.dogum_tarihi)}</td><td><b>Kayıt Tarihi:</b> ${tarihKisa(o.kayit_tarihi)} (${esc(o.kayit_turu)})</td></tr></table>
    ${t.muaf.length ? `<div class="term-h"><span>Muaf Dersler</span><span>${t.muaf_akts} AKTS</span></div><table><tbody>${t.muaf.map(m => `<tr><td>*${esc(m.ders_kodu)}</td><td>${esc(m.ders_adi)}</td><td>${m.akts} AKTS</td><td>${esc(m.harf)}</td></tr>`).join('')}</tbody></table>` : ''}
    ${t.donemler.map(d => `<div class="term-h"><span>${esc(d.ad)}</span><span>DNO: ${sayi(d.dano)} · GNO: ${sayi(d.gano)}</span></div><table><tbody>
      ${d.dersler.map(x => `<tr><td style="width:86px">${x.ortalama_disi ? '*' : ''}${esc(x.kod)}</td><td>${esc(x.ad)}</td><td style="width:70px">${x.akts} AKTS</td><td style="width:50px"><b>${x.harf || '—'}</b></td><td style="width:50px">${x.katsayi !== null ? sayi(x.katsayi, 2) : ''}</td></tr>`).join('')}</tbody></table>`).join('')}
    <div class="term-h" style="margin-top:20px;background:var(--rose-soft)"><span>GENEL TOPLAM</span><span>Kazanılan AKTS: ${t.kazanilan_akts} · GNO: ${sayi(t.gano)} / 4.00</span></div>
    <div class="sign"><div class="small muted">Belge tarihi: ${tarih(t.tarih)}<br>Doğrulama kodu: <b>${esc(t.dogrulama_kodu)}</b></div><div class="stamp">EYLÜL<br>ÜNİVERSİTESİ<br>—<br>ÖĞRENCİ İŞLERİ</div></div></div>
  ${transkriptAltBilgi(t)}`;
};

pages['transkript-sanal'] = async el => {
  const t = await api('/api/transkript');
  const aktif = t.donemler.find(d => d.aktif);
  const gecmisler = t.donemler.filter(d => !d.aktif);
  const harfler = Object.keys(t.katsayilar);
  const alttanSet = new Set(['DC', 'DD', 'FD', 'FF']);
  if (!aktif && !gecmisler.length) { el.innerHTML = `<div class="card">${empty('calc', 'Dönem verisi bulunamadı.')}</div>`; return; }

  // Tüm dersler için ortak simülasyon durumu (eski dönem + aktif dönem)
  const dersMap = new Map();
  const tahmin = {};
  const orijinal = {};
  const alttanList = [];
  gecmisler.forEach((dn, idx) => {
    dn.dersler.forEach(x => {
      const k = String(x.ders_id);
      dersMap.set(k, { ...x, aktif: false, donemNo: idx + 1, donemAd: dn.ad });
      orijinal[k] = x.harf || 'CC';
      tahmin[k] = x.harf || 'CC';
      if (alttanSet.has(x.harf)) alttanList.push({ ...x, donemNo: idx + 1, donemAd: dn.ad });
    });
  });
  if (aktif) {
    aktif.dersler.forEach(x => {
      const k = String(x.ders_id);
      dersMap.set(k, { ...x, aktif: true, donemNo: gecmisler.length + 1, donemAd: aktif.ad });
      orijinal[k] = null;
      tahmin[k] = 'BB';
    });
  }

  const dersSatir = (x, { altEtiket = '' } = {}) => {
    const k = String(x.ders_id);
    const val = tahmin[k];
    const eski = orijinal[k];
    const degisti = eski !== null && val !== eski;
    return `<div class="sim-row ${degisti ? 'changed' : ''}" data-row="${k}">
      <div><b>${esc(x.kod)}</b> <span class="small muted">${esc(x.ad)}</span>
        ${altEtiket ? `<div class="small muted">${esc(altEtiket)}</div>` : ''}
        ${eski ? `<span class="sim-old-tag" data-old="${k}">${degisti ? `Eski: ${eski} → ${val}` : `Mevcut: ${eski}`}</span>` : ''}</div>
      <div class="small muted">${x.akts} AKTS</div>
      <select data-did="${k}">${harfler.map(h => `<option ${h === val ? 'selected' : ''}>${h}</option>`).join('')}</select>
      <div class="muted small right" data-mul="${k}">×${sayi(t.katsayilar[val], 1)}</div>
    </div>`;
  };

  el.innerHTML = `<div class="sim-layout">
    <div>
      ${aktif ? `<div class="card">
        <div class="card-head">
          <div><h3 style="margin:0">${ic('calc')} ${gecmisler.length + 1}. Dönem · ${esc(aktif.ad)} (Aktif Dönem)</h3>
            <div class="small muted">Bu dönemki derslerin tahmini notlarını değiştirerek sonucu anlık görebilirsiniz.</div></div>
          <button type="button" class="btn ghost sm" id="simReset">Sıfırla</button>
        </div>
        ${aktif.dersler.map(x => dersSatir(x)).join('')}
      </div>` : ''}

      <div class="card" style="margin-top:16px">
        <div class="card-head">
          <div><h3 style="margin:0">${ic('alert')} Alttan / Yükseltme Dersleri (DC, DD, FD, FF)</h3>
            <div class="small muted">Alttan veya not yükseltme için alabileceğiniz dersler. Burada yaptığınız değişiklik eski dönemle eşzamanlı güncellenir.</div></div>
          ${badge(alttanList.length + ' ders', alttanList.length ? 'warn' : 'ok')}
        </div>
        ${alttanList.length
          ? alttanList.map(x => dersSatir(x, { altEtiket: `${x.donemNo}. Dönem · ${x.donemAd}` })).join('')
          : `<div class="small muted" style="padding:8px 4px">DC, DD, FD veya FF notlu dersiniz bulunmuyor. İsterseniz aşağıdaki geçmiş dönemlerden herhangi bir dersi açıp yükseltme simülasyonu yapabilirsiniz.</div>`}
      </div>

      <div class="card-head" style="margin:20px 4px 4px">
        <h3 style="font-size:18px;display:flex;align-items:center;gap:8px">${ic('list')} Geçmiş Dönem Notları</h3>
        <div class="row-actions">
          <button type="button" class="btn soft sm" id="tumAc">Tümünü Aç</button>
          <button type="button" class="btn ghost sm" id="tumKapat">Tümünü Kapat</button>
        </div>
      </div>
      <div id="gecmisWrap">
        ${gecmisler.map((dn, idx) => {
          const dusukSayi = dn.dersler.filter(x => alttanSet.has(x.harf)).length;
          return `<details class="sim-acc" data-dn="${idx}">
            <summary>
              <span class="acc-l"><span class="acc-arrow">▸</span><span>${idx + 1}. Dönem · ${esc(dn.ad)}</span></span>
              <span class="row-actions">
                ${dusukSayi ? badge(dusukSayi + ' alttan aday', 'warn') : ''}
                <span class="badge b-rose" data-dn-dano="${idx}">DANO ${sayi(dn.dano)}</span>
              </span>
            </summary>
            <div class="acc-body">${dn.dersler.map(x => dersSatir(x)).join('')}</div>
          </details>`;
        }).join('')}
      </div>
    </div>

    <div class="card sim-sticky" style="text-align:center">
      <h3 style="justify-content:center">Tahmini Sonuç</h3>
      <div class="muted small">Güncel Simülasyon GANO</div>
      <div class="big-num" id="sg">—</div>
      <div id="fark" style="margin:6px 0 16px"></div>
      <div class="grid g2" style="gap:12px">
        <div class="card" style="box-shadow:none;background:var(--rose-softer);padding:14px"><div class="muted small">Bu Dönem DANO</div><b style="font-size:21px" id="sd">—</b></div>
        <div class="card" style="box-shadow:none;background:var(--lilac-soft);margin:0;padding:14px"><div class="muted small">Mevcut GANO</div><b style="font-size:21px">${sayi(t.gano)}</b></div>
      </div>
      <div id="degisenKutu" class="small muted" style="margin-top:12px;text-align:left"></div>
      <div class="field" style="margin-top:16px;text-align:left"><label>Hedef GANO</label><input type="number" id="hedef" min="1" max="4" step="0.01" value="3.00"></div>
      <div class="card" style="box-shadow:none;background:var(--peach);margin-top:10px;padding:14px;font-size:13.5px" id="hedefKutu"></div>
    </div>
  </div>
  ${transkriptAltBilgi(t)}`;

  const hesapla = () => {
    let gecmisPuan = 0, gecmisAkts = 0, aktifPuan = 0, aktifAkts = 0;
    const degisenler = [];

    gecmisler.forEach((dn, idx) => {
      let dp = 0, da = 0;
      dn.dersler.forEach(x => {
        const k = String(x.ders_id), h = tahmin[k], kat = t.katsayilar[h] ?? 0;
        dp += kat * x.akts; da += x.akts;
        if (h !== orijinal[k]) degisenler.push({ kod: x.kod, eski: orijinal[k], yeni: h });
      });
      gecmisPuan += dp; gecmisAkts += da;
      const dBadge = $(`[data-dn-dano="${idx}"]`);
      if (dBadge) dBadge.textContent = 'DANO ' + sayi(da ? dp / da : 0);
    });

    if (aktif) {
      aktif.dersler.forEach(x => {
        const k = String(x.ders_id), h = tahmin[k], kat = t.katsayilar[h] ?? 0;
        aktifPuan += kat * x.akts; aktifAkts += x.akts;
      });
    }

    const topAkts = gecmisAkts + aktifAkts;
    const sonG = topAkts ? (gecmisPuan + aktifPuan) / topAkts : 0;
    const dano = aktifAkts ? aktifPuan / aktifAkts : null;
    const fark = sonG - (t.gano || 0);

    $('#sg').textContent = sayi(sonG);
    $('#sd').textContent = dano !== null ? sayi(dano) : '—';
    $('#fark').innerHTML = badge((fark >= 0 ? '+' : '') + sayi(fark), fark >= 0 ? 'ok' : 'bad');

    $('#degisenKutu').innerHTML = degisenler.length
      ? `<div style="background:var(--rose-softer);border:1px solid var(--line);border-radius:14px;padding:10px 12px"><b>Değiştirilen geçmiş dersler (${degisenler.length}):</b><div style="margin-top:4px">${degisenler.map(d => `${esc(d.kod)}: ${esc(d.eski)} → <b>${esc(d.yeni)}</b>`).join(' · ')}</div></div>`
      : '';

    const hedef = parseFloat($('#hedef').value) || 0;
    if (!hedef || !aktifAkts) {
      $('#hedefKutu').innerHTML = '';
    } else {
      const gerekli = (hedef * topAkts - gecmisPuan) / aktifAkts;
      $('#hedefKutu').innerHTML = gerekli > 4
        ? `<b>${sayi(hedef)}</b> hedefine yalnızca bu dönem notlarıyla ulaşmak mümkün değil (gereken DANO ${sayi(gerekli)}). Eski dönemlerden ders yükselterek tekrar deneyebilirsiniz.`
        : `<b>${sayi(hedef)}</b> GANO için bu dönem en az <b>${sayi(Math.max(gerekli, 0))}</b> DANO yapmalısınız.`;
    }
  };

  const senkronla = (did, yeniHarf) => {
    tahmin[did] = yeniHarf;
    const eski = orijinal[did];
    const degisti = eski !== null && yeniHarf !== eski;
    $$(`select[data-did="${did}"]`).forEach(s => { if (s.value !== yeniHarf) s.value = yeniHarf; });
    $$(`[data-mul="${did}"]`).forEach(m => { m.textContent = '×' + sayi(t.katsayilar[yeniHarf], 1); });
    $$(`[data-row="${did}"]`).forEach(r => r.classList.toggle('changed', degisti));
    $$(`[data-old="${did}"]`).forEach(o => { o.textContent = degisti ? `Eski: ${eski} → ${yeniHarf}` : `Mevcut: ${eski}`; });
    hesapla();
  };

  $$('select[data-did]').forEach(s => s.onchange = () => senkronla(s.dataset.did, s.value));
  $('#hedef').oninput = hesapla;
  $('#tumAc').onclick = () => $$('#gecmisWrap details').forEach(d => { d.open = true; });
  $('#tumKapat').onclick = () => $$('#gecmisWrap details').forEach(d => { d.open = false; });
  $('#simReset')?.addEventListener('click', () => {
    Object.keys(tahmin).forEach(k => senkronla(k, orijinal[k] ?? 'BB'));
    toast('Sanal transkript sıfırlandı.');
  });
  hesapla();
};

// ---------------------------------------------------------------- MUAF / TALEPLER
pages.muaf = async el => {
  const d = await api('/api/muaf');
  el.innerHTML = `<div class="card"><div class="card-head"><h3>${ic('gift')} Muaf Olduğum Dersler</h3>${badge('Toplam ' + d.toplam_akts + ' AKTS', 'rose')}</div>
  ${d.dersler.length ? `<div class="table-wrap"><table><thead><tr><th>Kod</th><th>Ders</th><th class="center">AKTS</th><th>Muafiyet Kaynağı</th><th>Karar Tarihi</th><th class="center">Not</th></tr></thead><tbody>
  ${d.dersler.map(x => `<tr><td><b>${esc(x.ders_kodu)}</b></td><td>${esc(x.ders_adi)}</td><td class="center">${x.akts}</td><td>${esc(x.kaynak)}</td><td>${tarih(x.tarih)}</td><td class="center">${badge(x.harf, 'info')}</td></tr>`).join('')}</tbody></table></div>`
  : empty('gift', 'Muaf olduğunuz ders bulunmuyor.')}
  <p class="small muted">Muaf dersler genel not ortalamasına katılmaz, tamamlanan AKTS toplamına eklenir.</p></div>`;
};

pages['muafiyet-talepleri'] = async el => {
  const ciz = liste => {
    el.innerHTML = `<div class="grid g2" style="align-items:start"><div class="card"><h3>${ic('mail')} Yeni Muafiyet Talebi</h3><form id="f"><div class="err hidden" id="e"></div>
      <div class="field"><label>Muaf olmak istediğiniz ders</label><input type="text" name="ders_adi" required maxlength="120"></div>
      <div class="row2"><div class="field"><label>Önceki kurum / kaynak</label><input type="text" name="kaynak_kurum" required maxlength="120"></div><div class="field"><label>AKTS</label><input type="number" name="akts" min="1" max="30" required></div></div>
      <div class="field"><label>Açıklama</label><textarea name="aciklama" required maxlength="800" placeholder="Dersi nerede, ne zaman aldığınızı ve başarı durumunu yazın..."></textarea></div><button class="btn">Talebi Gönder</button></form></div>
    <div class="card"><h3>Taleplerim</h3>${liste.map(t => `<div class="list-item" style="align-items:flex-start"><div style="flex:1"><b>${esc(t.ders_adi)}</b><div class="small muted">${esc(t.kaynak_kurum)} · ${t.akts} AKTS · ${tarih(t.tarih)}</div>
      <div class="small" style="margin-top:4px">${esc(t.aciklama)}</div>${t.cevap ? `<div class="small" style="margin-top:6px;padding:8px 12px;background:var(--lilac-soft);border-radius:12px"><b>Komisyon yanıtı:</b> ${esc(t.cevap)}</div>` : ''}</div>
      <div style="text-align:right">${durumBadge(t.durum)}${t.durum === 'İnceleniyor' ? `<div><button class="btn danger sm" style="margin-top:8px" data-s="${t.id}">Geri çek</button></div>` : ''}</div></div>`).join('') || empty('mail', 'Henüz talebiniz yok.')}</div></div>`;
    $('#f').addEventListener('submit', async e => {
      e.preventDefault();
      try { ciz(await api('/api/muafiyet-talepleri', { method: 'POST', body: formVeri(e.target) })); toast('Talebiniz alındı.'); }
      catch (err) { const h = $('#e'); h.textContent = err.message; h.classList.remove('hidden'); }
    });
    $$('[data-s]').forEach(b => b.onclick = () => guvenli(async () => { if (confirm('Talebi geri çekmek istiyor musunuz?')) { ciz(await api('/api/muafiyet-talepleri/' + b.dataset.s, { method: 'DELETE' })); toast('Talep geri çekildi.'); } }));
  };
  ciz(await api('/api/muafiyet-talepleri'));
};

// ---------------------------------------------------------------- HAZIRLIK
pages['hazirlik-sinav'] = async el => {
  const d = await api('/api/hazirlik');
  el.innerHTML = `<div class="card" style="margin-bottom:20px"><p style="margin:0">Yabancı dil hazırlık sınıfı <b>yeterlilik sınavı</b>nda başarılı olmak için toplam puanın en az <b>${d.gecme_notu}</b> olması gerekir.</p></div>
  ${d.sinavlar.map(s => `<div class="card"><div class="card-head"><div><h3 style="margin:0">${esc(s.ad)}</h3><div class="small muted">${tarih(s.tarih)}</div></div>${durumBadge(s.sonuc)}</div>
    <div class="grid g4">${[['Okuma', s.okuma], ['Dinleme', s.dinleme], ['Yazma', s.yazma], ['Konuşma', s.konusma]].map(([a, v]) => `<div><div class="small muted">${a}</div><div class="progress ${v >= d.gecme_notu ? 'ok' : 'warn'}" style="margin:6px 0"><i style="width:${v}%"></i></div><b>${v}</b></div>`).join('')}</div>
    <div style="margin-top:16px;text-align:right">Toplam: <span class="big-num" style="font-size:30px">${s.toplam}</span> / 100</div></div>`).join('<div style="height:20px"></div>') || `<div class="card">${empty('globe', 'Yeterlilik sınavı kaydı bulunamadı.')}</div>`}`;
};

pages['hazirlik-notlar'] = async el => {
  const d = await api('/api/hazirlik');
  el.innerHTML = d.katildi ? d.notlar.map(n => `<div class="card"><div class="card-head"><h3>${ic('award')} ${esc(n.donem)}</h3>${badge('Dönem ortalaması: ' + sayi(n.ortalama, 1), n.ortalama >= 60 ? 'ok' : 'warn')}</div>
    <div class="table-wrap"><table><thead><tr><th>Değerlendirme</th><th class="center">Ağırlık</th><th class="center">Puan</th></tr></thead><tbody>${n.notlar.map(x => `<tr><td>${esc(x.ad)}</td><td class="center">%${x.agirlik}</td><td class="center"><b>${x.puan}</b></td></tr>`).join('')}</tbody></table></div></div>`).join('<div style="height:20px"></div>')
    : `<div class="card">${empty('checkCircle', 'Hazırlık programına devam etmediniz; yeterlilik sınavı ile doğrudan bölümünüze başladınız.')}</div>`;
};

pages['hazirlik-yoklama'] = async el => {
  const d = await api('/api/hazirlik');
  el.innerHTML = d.katildi ? d.yoklama.map(y => `<div class="card"><div class="card-head"><h3>${ic('list')} ${esc(y.donem)}</h3>${badge('Devamsızlık %' + sayi(y.oran, 1) + ' (sınır %' + y.limit_oran + ')', y.oran > y.limit_oran ? 'bad' : 'ok')}</div>
    <div class="progress ${y.oran > y.limit_oran ? 'bad' : 'ok'}"><i style="width:${Math.min(100, y.oran * 100 / y.limit_oran)}%"></i></div><div class="small muted" style="margin:6px 0 12px">${y.devamsiz_saat} / ${y.toplam_saat} saat devamsızlık</div>
    <details><summary>Haftalık dökümü göster</summary><div class="table-wrap"><table><thead><tr><th>Hafta</th><th>Başlangıç</th><th class="center">Toplam saat</th><th class="center">Devamsız saat</th><th class="center">Durum</th></tr></thead><tbody>
    ${y.haftalar.map(h => `<tr><td>${h.hafta}. hafta</td><td>${tarih(h.tarih)}</td><td class="center">${h.toplam_saat}</td><td class="center">${h.devamsiz_saat}</td><td class="center">${h.devamsiz_saat === 0 ? badge('Tam devam', 'ok') : badge(h.devamsiz_saat + ' saat yok', 'warn')}</td></tr>`).join('')}</tbody></table></div></details></div>`).join('<div style="height:20px"></div>')
    : `<div class="card">${empty('list', 'Hazırlık yoklama kaydınız bulunmuyor.')}</div>`;
};

// ---------------------------------------------------------------- ANKETLER
pages.anketler = async el => {
  const ciz = async () => {
    const l = await api('/api/anketler');
    el.innerHTML = `<div class="grid g2">${l.map(a => `<div class="card"><div class="card-head"><h3 style="margin:0;font-size:18px">${ic('clipboard')} ${esc(a.baslik)}</h3>${durumBadge(a.durum)}</div><p class="muted" style="margin-top:0">${esc(a.aciklama)}</p>
      <div class="small muted">Son tarih: <b>${tarih(a.son_tarih)}</b>${a.cevap_tarihi ? ' · Yanıtlandı: ' + tarih(a.cevap_tarihi) : ''}</div>
      <div style="margin-top:14px"><button class="btn ${a.durum === 'Bekliyor' ? '' : 'soft'} sm" data-a="${a.id}">${a.durum === 'Bekliyor' ? 'Ankete Katıl' : 'Görüntüle'}</button></div></div>`).join('')}</div>`;
    $$('[data-a]').forEach(b => b.onclick = () => guvenli(async () => ac(await api('/api/anketler/' + b.dataset.a))));
  };
  const ac = a => {
    const salt = !!a.cevaplar || a.suresi_doldu, c = a.cevaplar || {};
    const md = modal(`<h3>${ic('clipboard')} ${esc(a.baslik)}</h3><form id="f"><div class="err hidden" id="e"></div>${a.sorular.map((s, i) => `<div class="field"><label>${i + 1}. ${esc(s.soru)}</label>
      ${s.tip === 'puan' ? `<div class="star-row">${[1, 2, 3, 4, 5].map(n => `<label class="${c[s.id] >= n ? 'on' : ''}" data-n="${n}"><input type="radio" name="q${s.id}" value="${n}" ${c[s.id] == n ? 'checked' : ''} ${salt ? 'disabled' : ''}>${n}</label>`).join('')}</div>`
      : s.tip === 'secim' ? `<div class="radio-line">${s.secenekler.map(o => `<label><input type="radio" name="q${s.id}" value="${esc(o)}" ${c[s.id] === o ? 'checked' : ''} ${salt ? 'disabled' : ''}>${esc(o)}</label>`).join('')}</div>`
      : `<textarea name="q${s.id}" ${salt ? 'readonly' : ''} maxlength="1000">${esc(c[s.id])}</textarea>`}</div>`).join('')}
      <div class="actions"><button type="button" class="btn ghost" data-kapat>${salt ? 'Kapat' : 'Vazgeç'}</button>${salt ? '' : '<button class="btn">Anketi Gönder</button>'}</div></form>`, { wide: true });
    md.$$('.star-row').forEach(row => row.addEventListener('click', e => {
      const lb = e.target.closest('label'); if (!lb || salt) return;
      const n = +lb.dataset.n; $$('label', row).forEach(l => l.classList.toggle('on', +l.dataset.n <= n));
    }));
    md.$('#f').addEventListener('submit', async e => {
      e.preventDefault();
      if (salt) return;
      const cevaplar = {};
      a.sorular.forEach(s => { const r = e.target.elements['q' + s.id]; cevaplar[s.id] = s.tip === 'metin' ? r.value : (e.target.querySelector(`[name=q${s.id}]:checked`)?.value ?? null); });
      try { await api(`/api/anketler/${a.id}/cevapla`, { method: 'POST', body: { cevaplar } }); md.kapat(); toast('Anket yanıtlarınız kaydedildi.'); ciz(); }
      catch (err) { const h = md.$('#e'); h.textContent = err.message; h.classList.remove('hidden'); md.el.querySelector('.modal').scrollTo(0, 0); }
    });
  };
  await ciz();
};

// ---------------------------------------------------------------- BANKA HESAPLARI
pages.hesaplar = async el => {
  const ciz = l => {
    el.innerHTML = `<div class="card-head"><p class="muted" style="margin:0">İade ve burs ödemeleri için tanımlı IBAN'larınız (en fazla 5).</p><button class="btn sm" id="ekle" ${l.length >= 5 ? 'disabled' : ''}>${ic('plus')} Hesap Ekle</button></div>
    <div class="grid auto" style="grid-template-columns:repeat(auto-fill,minmax(320px,1fr))">${l.map(h => `<div class="bank"><div class="bn">${esc(h.banka)} ${h.varsayilan ? '<span class="badge" style="background:rgba(255,255,255,.28);color:#fff;margin-left:6px">Varsayılan</span>' : ''}</div>
      <div class="ib">${esc(h.iban)}</div><div class="ow">${esc(h.hesap_sahibi)}<br>${esc(h.sube || '')}</div><div class="acts">${h.varsayilan ? '' : `<button data-v="${h.id}">Varsayılan yap</button>`}<button data-k="${h.id}" data-i="${esc(h.iban)}">Kopyala</button><button data-s="${h.id}">Sil</button></div></div>`).join('') || `<div class="card" style="grid-column:1/-1">${empty('card', 'Kayıtlı banka hesabınız yok.')}</div>`}</div>`;
    $('#ekle').onclick = () => {
      const md = modal(`<h3>Yeni Banka Hesabı</h3><form id="f"><div class="err hidden" id="e"></div>
        <div class="field"><label>Banka</label><select name="banka">${['Ziraat Bankası', 'İş Bankası', 'Garanti BBVA', 'Akbank', 'Yapı Kredi', 'QNB', 'Halkbank', 'VakıfBank', 'DenizBank', 'Diğer'].map(b => `<option>${b}</option>`).join('')}</select></div>
        <div class="field"><label>IBAN</label><input type="text" name="iban" placeholder="TR00 0000 0000 0000 0000 0000 00" required maxlength="40"></div>
        <div class="row2"><div class="field"><label>Hesap sahibi</label><input type="text" name="hesap_sahibi" value="${esc(state.me.ad + ' ' + state.me.soyad)}" required></div><div class="field"><label>Şube</label><input type="text" name="sube"></div></div>
        <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn">Kaydet</button></div></form>`);
      md.$('#f').addEventListener('submit', async e => {
        e.preventDefault();
        try { ciz(await api('/api/hesaplar', { method: 'POST', body: formVeri(e.target) })); md.kapat(); toast('Hesap eklendi.'); }
        catch (err) { const h = md.$('#e'); h.textContent = err.message; h.classList.remove('hidden'); }
      });
    };
    $$('[data-v]').forEach(b => b.onclick = () => guvenli(async () => { ciz(await api(`/api/hesaplar/${b.dataset.v}/varsayilan`, { method: 'PUT' })); toast('Varsayılan hesap güncellendi.'); }));
    $$('[data-s]').forEach(b => b.onclick = () => guvenli(async () => { if (confirm('Hesabı silmek istiyor musunuz?')) { ciz(await api('/api/hesaplar/' + b.dataset.s, { method: 'DELETE' })); toast('Hesap silindi.'); } }));
    $$('[data-k]').forEach(b => b.onclick = () => navigator.clipboard?.writeText(b.dataset.i).then(() => toast('IBAN kopyalandı.')));
  };
  ciz(await api('/api/hesaplar'));
};

// ---------------------------------------------------------------- ÜCRETLER
pages.ucretler = async el => {
  const ciz = d => {
    const gruplar = {}; d.ucretler.forEach(u => (gruplar[u.donem] = gruplar[u.donem] || []).push(u));
    el.innerHTML = `<div class="grid g3" style="margin-bottom:20px">
      <div class="card stat"><div class="ico ico-mint">${ic('checkCircle', 'lg')}</div><div><div class="v">${money(d.toplam_odenen)}</div><div class="l">Toplam ödenen</div></div></div>
      <div class="card stat"><div class="ico ico-peach">${ic('clock', 'lg')}</div><div><div class="v">${money(d.toplam_kalan)}</div><div class="l">Kalan borç</div></div></div>
      <div class="card stat"><div class="ico ${d.gecikmis ? 'ico-rose' : 'ico-lilac'}">${ic(d.gecikmis ? 'alert' : 'award', 'lg')}</div><div><div class="v">${d.burs_orani ? '%' + d.burs_orani : money(d.gecikmis)}</div><div class="l">${d.burs_orani ? esc(d.burs_adi) : 'Geciken ödeme'}</div></div></div></div>
    ${Object.entries(gruplar).map(([dn, l]) => `<div class="card"><h3>${ic('wallet')} ${esc(dn)}</h3><div class="table-wrap"><table><thead><tr><th>Açıklama</th><th>Vade</th><th class="right">Tutar</th><th>Durum</th><th></th></tr></thead><tbody>
      ${l.map(u => `<tr><td>${esc(u.aciklama)}</td><td>${tarihKisa(u.vade)}</td><td class="right"><b>${money(u.tutar)}</b></td><td>${durumBadge(u.durum)}${u.odeme_tarihi ? `<div class="small muted">${tarihKisa(u.odeme_tarihi)} · ${esc(u.odeme_yontemi)}</div>` : ''}</td>
      <td class="right">${u.odeme_tarihi ? '' : `<button class="btn sm" data-o="${u.id}">Öde</button>`}</td></tr>`).join('')}</tbody></table></div></div>`).join('<div style="height:20px"></div>')}`;
    $$('[data-o]').forEach(b => b.onclick = () => ode(d.ucretler.find(u => u.id == b.dataset.o)));
  };
  const ode = u => {
    const md = modal(`<h3>${ic('card')} Ödeme Yap</h3><p style="margin-top:-8px">${esc(u.aciklama)}<br><b style="font-size:22px">${money(u.tutar)}</b></p>
      <form id="f"><div class="err hidden" id="e"></div><div class="field"><label>Ödeme yöntemi</label><select name="yontem" id="y"><option>Kredi Kartı</option><option>Havale / EFT</option></select></div>
      <div id="kart"><div class="field"><label>Kart numarası</label><input type="text" name="kart_no" inputmode="numeric" placeholder="4242 4242 4242 4242" maxlength="19" autocomplete="off"></div>
      <div class="row2"><div class="field"><label>Son kullanma (AA/YY)</label><input type="text" name="skt" placeholder="12/28" maxlength="5" autocomplete="off"></div><div class="field"><label>CVV</label><input type="text" name="cvv" inputmode="numeric" maxlength="3" placeholder="123" autocomplete="off"></div></div>
      <div class="small muted">Demo ödeme simülasyonudur; kart bilgileri sunucuda saklanmaz. Test kartı: 4242 4242 4242 4242</div></div>
      <div id="havale" class="hidden demo-box">Eylül Üniversitesi · Ziraat Bankası<br><b>TR33 0001 0012 3456 7890 1234 56</b><br>Açıklama kısmına öğrenci numaranızı (${esc(state.me.ogrenci_no)}) yazınız. (Demo — ödeme anında onaylanır.)</div>
      <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn">Ödemeyi Tamamla</button></div></form>`);
    md.$('#y').onchange = e => { md.$('#kart').classList.toggle('hidden', e.target.value !== 'Kredi Kartı'); md.$('#havale').classList.toggle('hidden', e.target.value === 'Kredi Kartı'); };
    md.$('[name=kart_no]').oninput = e => { e.target.value = e.target.value.replace(/\D/g, '').slice(0, 16).replace(/(.{4})/g, '$1 ').trim(); };
    md.$('[name=skt]').oninput = e => { let v = e.target.value.replace(/\D/g, '').slice(0, 4); if (v.length > 2) v = v.slice(0, 2) + '/' + v.slice(2); e.target.value = v; };
    md.$('#f').addEventListener('submit', async e => {
      e.preventDefault();
      try { ciz(await api(`/api/ucretler/${u.id}/ode`, { method: 'POST', body: formVeri(e.target) })); md.kapat(); toast('Ödemeniz alındı, faturanız oluşturuldu.'); }
      catch (err) { const h = md.$('#e'); h.textContent = err.message; h.classList.remove('hidden'); }
    });
  };
  ciz(await api('/api/ucretler'));
};

// ---------------------------------------------------------------- FATURALAR
pages.faturalar = async el => {
  const l = await api('/api/faturalar');
  el.innerHTML = `<div class="card"><div class="card-head"><h3>${ic('receipt')} Faturalarım</h3>${badge(l.length + ' fatura', 'rose')}</div>${l.length ? `<div class="table-wrap"><table><thead><tr><th>Fatura No</th><th>Tarih</th><th>Açıklama</th><th class="right">Toplam</th><th></th></tr></thead><tbody>
    ${l.map(f => `<tr><td><b>${esc(f.fatura_no)}</b></td><td>${tarihKisa(f.tarih)}</td><td>${esc(f.aciklama)}</td><td class="right"><b>${money(f.toplam)}</b></td><td class="right"><button class="btn soft sm" data-f="${f.id}">Görüntüle</button></td></tr>`).join('')}</tbody></table></div>` : empty('receipt', 'Henüz faturanız yok.')}</div>`;
  $$('[data-f]').forEach(b => b.onclick = () => guvenli(async () => {
    const f = await api('/api/faturalar/' + b.dataset.f), o = f.ogrenci;
    modal(`<div class="doc" style="box-shadow:none;padding:10px"><div class="doc-head"><h2>EYLÜL ÜNİVERSİTESİ</h2><div class="muted small">e-Arşiv Fatura (Örnek)</div></div>
      <table><tr><td><b>Fatura No:</b> ${esc(f.fatura_no)}</td><td class="right"><b>Tarih:</b> ${tarih(f.tarih)}</td></tr><tr><td colspan="2"><b>Sayın:</b> ${esc(o.ad)} ${esc(o.soyad)} (${esc(o.ogrenci_no)})<br><span class="muted">T.C. ${esc(o.tc_maskeli)}</span></td></tr></table>
      <table style="margin-top:14px"><thead><tr><th>Açıklama</th><th class="right">Tutar</th></tr></thead><tbody><tr><td>${esc(f.aciklama)}</td><td class="right">${money(f.matrah)}</td></tr></tbody>
      <tfoot><tr><td class="right">KDV (%${f.kdv_orani})</td><td class="right">${money(f.kdv)}</td></tr><tr><td class="right">GENEL TOPLAM</td><td class="right">${money(f.toplam)}</td></tr></tfoot></table></div>
      <div class="actions no-print"><button class="btn ghost" data-kapat>Kapat</button><button class="btn" onclick="window.print()">${ic('print')} Yazdır</button></div>`, { wide: true });
  }, b));
};

// ---------------------------------------------------------------- İLİŞİK KESME
pages['iliski-kesme'] = async el => {
  const ciz = d => {
    el.innerHTML = `${d.borc > 0 ? `<div class="err">${money(d.borc)} tutarında ödenmemiş borcunuz var. İlişik kesme işleminin tamamlanabilmesi için borcun kapanması gerekir.</div>` : ''}
    ${d.talepler.map(t => `<div class="card"><div class="card-head"><div><h3 style="margin:0">${esc(t.neden)}</h3><div class="small muted">Başvuru: ${tarih(t.tarih)}${t.aciklama ? ' · ' + esc(t.aciklama) : ''}</div></div>${durumBadge(t.durum)}</div>
      <ul class="steps">${t.adimlar.map(a => `<li><div class="dot ${a.durum === 'Onaylandı' ? 'ok' : a.durum === 'Engel' ? 'no' : 'wait'}">${a.durum === 'Onaylandı' ? '✓' : a.durum === 'Engel' ? '✗' : '…'}</div>
        <div style="flex:1"><b>${esc(a.birim)}</b><div class="small muted">${esc(a.aciklama || 'Birim onayı bekleniyor.')}</div></div>${durumBadge(a.durum)}</li>`).join('')}</ul>
      ${t.durum !== 'Tamamlandı' ? `<button class="btn danger sm" data-i="${t.id}">Talebi İptal Et</button>` : ''}</div>`).join('')}
    ${d.talepler.length ? '' : `<div class="card"><h3>${ic('logout')} İlişik Kesme Başvurusu</h3><p class="muted" style="margin-top:-6px">Mezuniyet veya üniversiteden ayrılma durumunda ilgili birimlerden onay alınması gerekir. Başvurunuzu oluşturduğunuzda birimlerin onay durumunu buradan izleyebilirsiniz.</p>
      <form id="f"><div class="err hidden" id="e"></div><div class="field"><label>Ayrılma nedeni</label><select name="neden"><option>Mezuniyet</option><option>Kendi isteğiyle ayrılma</option><option>Yatay geçiş</option><option>Kayıt silme</option></select></div>
      <div class="field"><label>Açıklama (isteğe bağlı)</label><textarea name="aciklama" maxlength="500"></textarea></div><button class="btn">Başvuru Oluştur</button></form></div>`}`;
    $('#f')?.addEventListener('submit', async e => {
      e.preventDefault();
      try { ciz(await api('/api/iliski-kesme', { method: 'POST', body: formVeri(e.target) })); toast('Başvurunuz oluşturuldu.'); }
      catch (err) { const h = $('#e'); h.textContent = err.message; h.classList.remove('hidden'); }
    });
    $$('[data-i]').forEach(b => b.onclick = () => guvenli(async () => { if (confirm('Başvuruyu iptal etmek istiyor musunuz?')) { ciz(await api('/api/iliski-kesme/' + b.dataset.i, { method: 'DELETE' })); toast('Başvuru iptal edildi.'); } }));
  };
  ciz(await api('/api/iliski-kesme'));
};

// ================================================================ PERSONEL PANELİ
const dersSecenek = x => `${esc(x.kod)} — ${esc(x.ad)}${state.me?.rol === 'yonetici' && x.hoca ? ' (' + esc(x.hoca) + ')' : ''}`;

pPages['p-ozet'] = async el => {
  const o = await api('/api/personel/ozet'), m = state.me, yon = !!o.yonetici;
  el.innerHTML = `
  <div class="hero"><h2>Hoş geldiniz, ${esc(m.ad_soyad)}</h2>
    <p>${esc(m.unvan)} · ${yon ? 'Rektörlük: tüm dersler ve idari işlemler' : 'Yalnızca kendi derslerinizde işlem yetkisi'}</p></div>
  <div class="grid g4" style="margin-bottom:20px">
    <div class="card stat"><div class="ico ico-rose">${ic('users', 'lg')}</div><div><div class="v">${o.ogrenci_sayisi}</div><div class="l">${yon ? 'Kayıtlı öğrenci' : 'Derslerimdeki öğrenci'}</div></div></div>
    <div class="card stat"><div class="ico ico-lilac">${ic('book', 'lg')}</div><div><div class="v">${o.ders_sayisi}</div><div class="l">${yon ? 'Aktif dönem dersi' : 'Sorumlu olduğum ders'}</div></div></div>
    <div class="card stat"><div class="ico ico-peach">${ic('edit', 'lg')}</div><div><div class="v">${o.bekleyen_teslim}</div><div class="l">Puanlanacak ödev</div></div></div>
    <div class="card stat"><div class="ico ico-mint">${ic(yon ? 'mail' : 'chat', 'lg')}</div><div><div class="v">${yon ? (o.bekleyen_muafiyet + o.aktif_iliski) : o.okunmamis_mesaj}</div><div class="l">${yon ? 'Bekleyen idari talep' : 'Okunmamış mesaj'}</div></div></div>
  </div>
  <div class="grid g2">
    <div class="card"><div class="card-head"><h3>${ic('edit')} Puanlama Bekleyen Ödevler</h3><a class="btn soft sm" href="#/p-odevler">Tümüne git</a></div>
      ${o.son_teslimler.length ? o.son_teslimler.map(t => `<div class="list-item"><div style="flex:1"><b>${esc(t.ad)} ${esc(t.soyad)}</b> <span class="small muted">(${esc(t.ogrenci_no)})</span>
        <div class="small muted">${esc(t.kod)} · ${esc(t.baslik)}${t.dosya_adi ? ' · ' + esc(t.dosya_adi) : ''}</div></div>${badge(tarihKisa(t.tarih), 'warn')}</div>`).join('') : empty('checkCircle', 'Puanlama bekleyen teslim yok.')}</div>
    ${yon
      ? `<div class="card"><div class="card-head"><h3>${ic('mail')} Bekleyen Muafiyet Talepleri</h3><a class="btn soft sm" href="#/p-muafiyet">İncele</a></div>
        ${o.son_muafiyet.length ? o.son_muafiyet.map(t => `<div class="list-item"><div style="flex:1"><b>${esc(t.ders_adi)}</b> <span class="small muted">(${t.akts} AKTS)</span>
          <div class="small muted">${esc(t.ad)} ${esc(t.soyad)} · ${esc(t.kaynak_kurum)}</div></div>${badge('İnceleniyor', 'warn')}</div>`).join('') : empty('checkCircle', 'Bekleyen muafiyet talebi yok.')}</div>`
      : `<div class="card"><div class="card-head"><h3>${ic('book')} Sorumlu Olduğum Dersler</h3><a class="btn soft sm" href="#/p-notlar">Notlara git</a></div>
        ${o.yetkili_dersler.length ? o.yetkili_dersler.map(d => `<div class="list-item"><div style="flex:1"><b>${esc(d.kod)} — ${esc(d.ad)}</b>
          <div class="small muted">${d.akts} AKTS · ${esc(d.tur)} · Not, yoklama, ödev ve materyal yetkisi açık</div></div>${badge('Yetkili', 'ok')}</div>`).join('') : empty('book', 'Bu dönem üzerinize tanımlı ders bulunmuyor.')}
        <p class="small muted" style="margin:12px 0 0">Diğer öğretim üyelerinin derslerine ve idari onay ekranlarına erişiminiz kapalıdır.</p></div>`}
  </div>`;
};

pPages['p-bilgilerim'] = async el => {
  const p = await api('/api/personel/ben');
  state.me = p;
  const yon = p.rol === 'yonetici';
  el.innerHTML = `
  <div class="card"><div class="profile">
    <div class="id-photo-box"><img class="id-photo" src="${esc(p.foto)}" alt="${esc(p.ad_soyad)}"><span class="id-tag">Kurum Kimlik Fotoğrafı</span></div>
    <div><h2>${esc(p.ad_soyad)}</h2>
      <div class="muted">${esc(p.unvan)}</div>
      <div style="margin-top:8px">${badge(yon ? 'Rektör' : (p.rol === 'guvenlik' ? 'Kampüs Güvenlik' : 'Akademisyen'), yon ? 'rose' : 'info')} ${badge('Kullanıcı: ' + p.kullanici_adi, 'grey')}</div>
    </div></div></div>
  <div class="grid g2" style="margin-top:20px">
    <div class="card"><h3>${ic('book')} Yetkili Dersler (${p.yetkili_dersler.length})</h3>
      ${p.yetkili_dersler.length ? p.yetkili_dersler.map(d => `<div class="list-item"><div style="flex:1"><b>${esc(d.kod)} — ${esc(d.ad)}</b><div class="small muted">${d.akts} AKTS · ${esc(d.hoca)}</div></div>${badge(d.tur, 'rose')}</div>`).join('') : empty('book', 'Tanımlı ders bulunmuyor.')}</div>
    <div class="card"><h3>${ic('mail')} İletişim Bilgilerim</h3>
      <form id="pBilgiForm"><div class="err hidden" id="pe"></div>
        <div class="field"><label>Kurumsal E-posta</label><input type="email" name="eposta" value="${esc(p.eposta)}" required></div>
        <div class="row-actions"><button class="btn sm">Güncelle</button><button type="button" class="btn soft sm" id="pSifreBtn">${ic('key')} Şifre Değiştir</button></div>
      </form></div>
  </div>`;
  $('#pSifreBtn').onclick = sifreModal;
  $('#pBilgiForm').onsubmit = async e => {
    e.preventDefault();
    try { await api('/api/personel/ben', { method: 'PUT', body: formVeri(e.target) }); toast('E-posta adresiniz güncellendi.'); }
    catch (err) { const h = $('#pe'); h.textContent = err.message; h.classList.remove('hidden'); }
  };
};

pPages['p-notlar'] = async el => {
  let dersId = null;
  const ozelSecenekler = [['', 'Otomatik'], ['DV', 'DV (Devam)'], ['DZ', 'DZ (Devamsız)'], ['KP', 'KP (Kopya)'], ['EK', 'EK (Eksik)'], ['YT', 'YT (Yeterli)'], ['YZ', 'YZ (Yetersiz)'], ['MU', 'MU (Muaf)'], ['TR', 'TR (Transfer)'], ['ÇK', 'ÇK (Çekilme)']];
  const ozelSet = new Set(ozelSecenekler.map(x => x[0]).filter(Boolean));
  const yukle = async () => {
    const d = await api('/api/personel/notlar' + (dersId ? '?ders_id=' + dersId : ''));
    dersId = d.ders_id;
    el.innerHTML = `<div class="card">
      <div class="card-head"><h3>${ic('award')} Sınav Notları & Harf Hesaplama</h3>
        <div class="row-actions">
          <select id="dersSec" style="width:auto;min-width:240px;max-width:100%">${d.dersler.map(x => `<option value="${x.id}" ${x.id === dersId ? 'selected' : ''}>${dersSecenek(x)}</option>`).join('')}</select>
          <button type="button" class="btn soft sm" id="notCsvBtn">${ic('download')} Excel / CSV</button>
          <button class="btn sm" id="kaydetBtn">Notları Kaydet</button>
        </div></div>
      <p class="muted small" style="margin-top:-6px">Vize (%${d.vize?.agirlik || 40}) ve Final (%${d.final?.agirlik || 60}) girildiğinde harf notu otomatik hesaplanır. İsterseniz özel durum harfi (<b>DV, DZ, KP / Kopya, EK, ÇK</b> vb.) seçebilirsiniz.</p>
      <div class="table-wrap"><table><thead><tr><th>Öğrenci</th><th class="center">Vize</th><th class="center">Final</th><th class="center">Özel Harf</th><th class="center">Ortalama</th><th class="center">Harf</th></tr></thead><tbody>
        ${d.ogrenciler.map(o => `<tr data-oid="${o.ogrenci_id}">
          <td><div class="stu-cell">${ogrFotoBtn(o.ogrenci_id, o.foto, o.ad + ' ' + o.soyad)}<div><b>${esc(o.ad)} ${esc(o.soyad)}</b> <span class="small muted">(${esc(o.ogrenci_no)})</span></div></div></td>
          <td class="center"><input class="score-in" type="number" min="0" max="100" step="0.5" data-t="vize" value="${o.vize ?? ''}"></td>
          <td class="center"><input class="score-in" type="number" min="0" max="100" step="0.5" data-t="final" value="${o.final ?? ''}"></td>
          <td class="center"><select data-t="ozel" style="width:auto;min-width:128px;padding:6px 10px;border-radius:12px">${ozelSecenekler.map(([k, lbl]) => `<option value="${k}" ${(ozelSet.has(o.harf) ? o.harf : '') === k ? 'selected' : ''}>${lbl}</option>`).join('')}</select></td>
          <td class="center"><b>${o.puan !== null ? sayi(o.puan, 1) : '—'}</b></td>
          <td class="center">${grade(o.harf)}</td></tr>`).join('')}
      </tbody></table></div></div>`;
    $('#dersSec').onchange = e => { dersId = +e.target.value; yukle(); };
    $('#notCsvBtn').onclick = e => guvenli(() => apiIndir('/api/personel/notlar/disa-aktar?ders_id=' + dersId, 'not_listesi.csv'), e.currentTarget);
    $('#kaydetBtn').onclick = () => guvenli(async () => {
      const notlar = $$('tr[data-oid]').map(tr => ({
        ogrenci_id: +tr.dataset.oid,
        vize: tr.querySelector('[data-t=vize]').value,
        final: tr.querySelector('[data-t=final]').value,
        ozel_harf: tr.querySelector('[data-t=ozel]').value,
      }));
      await api('/api/personel/notlar', { method: 'PUT', body: { ders_id: dersId, notlar } });
      toast('Notlar kaydedildi ve öğrencilere bildirim gönderildi.');
      await yukle();
    }, $('#kaydetBtn'));
  };
  await yukle();
};

pPages['p-yoklama'] = async el => {
  const yerelBugun = () => { const n = new Date(); return `${n.getFullYear()}-${String(n.getMonth() + 1).padStart(2, '0')}-${String(n.getDate()).padStart(2, '0')}`; };
  let dersId = null, secTarih = yerelBugun();
  const yukle = async () => {
    const q = new URLSearchParams({ ...(dersId ? { ders_id: dersId } : {}), tarih: secTarih });
    const d = await api('/api/personel/yoklama?' + q.toString());
    dersId = d.ders_id; secTarih = d.tarih;
    const durumlar = {};
    d.ogrenciler.forEach(o => durumlar[o.ogrenci_id] = o.durum || 'Katıldı');
    const cizTablo = () => {
      $('#yBody').innerHTML = d.ogrenciler.map(o => {
        const dr = durumlar[o.ogrenci_id];
        return `<tr><td><div class="stu-cell">${ogrFotoBtn(o.ogrenci_id, o.foto, o.ad + ' ' + o.soyad)}<div><b>${esc(o.ad)} ${esc(o.soyad)}</b> <span class="small muted">(${esc(o.ogrenci_no)})</span></div></div></td>
          <td class="right"><div class="seg-btns">${[['Katıldı', 'on-ok'], ['Devamsız', 'on-bad'], ['Raporlu', 'on-warn']].map(([ad, cls]) =>
            `<button type="button" class="seg-btn ${dr === ad ? cls : ''}" data-o="${o.ogrenci_id}" data-d="${ad}">${ad}</button>`).join('')}</div></td></tr>`;
      }).join('');
      $$('[data-o]', $('#yBody')).forEach(b => b.onclick = () => { durumlar[+b.dataset.o] = b.dataset.d; cizTablo(); });
    };
    el.innerHTML = `<div class="card">
      <div class="card-head"><h3>${ic('checkCircle')} Günlük Yoklama Girişi</h3>
        <div class="row-actions">
          <select id="yDers" style="width:auto;min-width:220px">${d.dersler.map(x => `<option value="${x.id}" ${x.id === dersId ? 'selected' : ''}>${dersSecenek(x)}</option>`).join('')}</select>
          <input type="date" id="yTarih" value="${esc(secTarih)}" style="width:auto">
          <input type="number" id="ySaat" value="${d.ogrenciler[0]?.saat || 2}" min="1" max="6" style="width:74px" title="Ders saati">
          <button class="btn soft sm" id="hepsiBtn">Hepsi Katıldı</button>
          <button type="button" class="btn soft sm" id="yokCsvBtn">${ic('download')} Excel / CSV</button>
          <button class="btn sm" id="yKaydet">Kaydet</button>
        </div></div>
      ${d.son_tarihler.length ? `<div class="chips" style="margin-bottom:12px"><span class="small muted" style="align-self:center;font-weight:700">Kayıtlı tarihler:</span>${d.son_tarihler.slice(0, 6).map(t => `<button type="button" class="chip ${t === secTarih ? 'active' : ''}" data-t="${t}">${tarihKisa(t)}</button>`).join('')}</div>` : ''}
      <div class="table-wrap"><table><thead><tr><th>Öğrenci</th><th class="right">Durum</th></tr></thead><tbody id="yBody"></tbody></table></div></div>`;
    cizTablo();
    $('#yDers').onchange = e => { dersId = +e.target.value; yukle(); };
    $('#yTarih').onchange = e => { secTarih = e.target.value; yukle(); };
    $$('[data-t]').forEach(b => b.onclick = () => { secTarih = b.dataset.t; yukle(); });
    $('#hepsiBtn').onclick = () => { d.ogrenciler.forEach(o => durumlar[o.ogrenci_id] = 'Katıldı'); cizTablo(); };
    $('#yokCsvBtn').onclick = e => guvenli(() => apiIndir('/api/personel/yoklama/disa-aktar?ders_id=' + dersId, 'yoklama_ozeti.csv'), e.currentTarget);
    $('#yKaydet').onclick = () => guvenli(async () => {
      const kayitlar = Object.entries(durumlar).map(([oid, durum]) => ({ ogrenci_id: +oid, durum }));
      await api('/api/personel/yoklama', { method: 'POST', body: { ders_id: dersId, tarih: secTarih, saat: +$('#ySaat').value || 2, kayitlar } });
      toast('Yoklama kaydedildi.');
      await yukle();
    }, $('#yKaydet'));
  };
  await yukle();
};

pPages['p-odevler'] = async el => {
  const yukle = async () => {
    const d = await api('/api/personel/odevler');
    el.innerHTML = `<div class="card" style="margin-bottom:20px"><div class="card-head"><h3>${ic('plus')} Yeni Ödev Oluştur</h3></div>
      <form id="yeniOdev"><div class="err hidden" id="oe"></div>
        <div class="row2">
          <div class="field"><label>Ders</label><select name="ders_id">${d.dersler.map(x => `<option value="${x.id}">${dersSecenek(x)}</option>`).join('')}</select></div>
          <div class="field"><label>Ödev Başlığı</label><input type="text" name="baslik" required maxlength="120" placeholder="Örn: BIL301 Uygulama Ödevi 3"></div>
        </div>
        <div class="row2">
          <div class="field"><label>Son Teslim Tarihi</label><input type="date" name="son_tarih" required value="2026-12-30"></div>
          <div class="field"><label>Ağırlık (%)</label><input type="number" name="agirlik" min="1" max="100" value="15" required></div>
        </div>
        <div class="field"><label>Açıklama</label><textarea name="aciklama" required maxlength="1000" placeholder="Ödev yönergeleri..."></textarea></div>
        <button class="btn sm">Ödevi Yayınla</button></form></div>
      ${d.odevler.map(o => `<div class="card"><div class="card-head"><div><h3 style="margin:0">${ic('edit')} ${esc(o.kod)} · ${esc(o.baslik)}</h3>
        <div class="small muted">Son teslim: ${tarih(o.son_tarih)} · Ağırlık %${o.agirlik}</div></div>
        ${badge(o.teslimler.length + ' teslim', 'rose')}</div>
        ${o.teslimler.length ? `<div class="table-wrap"><table><thead><tr><th>Öğrenci</th><th>Teslim</th><th class="center">Puan</th><th class="right">İşlem</th></tr></thead><tbody>
          ${o.teslimler.map(t => `<tr>
            <td><div class="stu-cell">${ogrFotoBtn(t.ogrenci_id, t.foto, t.ad + ' ' + t.soyad)}<div><b>${esc(t.ad)} ${esc(t.soyad)}</b><div class="small muted">${esc(t.ogrenci_no)} · ${tarihKisa(t.tarih)}</div></div></div></td>
            <td>${t.metin ? `<div class="small">${esc(t.metin)}</div>` : ''}${t.baglanti ? `<a class="small" href="${esc(t.baglanti)}" target="_blank" rel="noopener noreferrer">${esc(t.baglanti)}</a>` : ''}
              ${t.dosya_adi ? `<div><button type="button" class="btn soft sm" style="padding:3px 10px;font-size:12px;margin-top:4px" data-dl="${t.id}">${ic('download')} ${esc(t.dosya_adi)}</button></div>` : ''}
              ${t.geri_bildirim ? `<div class="small muted" style="margin-top:4px">${esc(t.geri_bildirim)}</div>` : ''}</td>
            <td class="center">${t.puan !== null ? badge(t.puan, 'ok') : badge('Bekliyor', 'warn')}</td>
            <td class="right"><button class="btn soft sm" data-puan="${t.id}" data-cur="${t.puan ?? ''}" data-fb="${esc(t.geri_bildirim || '')}" data-ad="${esc(t.ad + ' ' + t.soyad)}">Puanla</button></td></tr>`).join('')}
        </tbody></table></div>` : empty('edit', 'Henüz öğrenci teslimi yok.')}</div>`).join('<div style="height:16px"></div>')}`;
    $('#yeniOdev').onsubmit = async e => {
      e.preventDefault();
      try { await api('/api/personel/odevler', { method: 'POST', body: formVeri(e.target) }); toast('Yeni ödev yayınlandı.'); yukle(); }
      catch (err) { const h = $('#oe'); h.textContent = err.message; h.classList.remove('hidden'); }
    };
    $$('[data-dl]').forEach(b => b.onclick = () => guvenli(() => apiIndir(`/api/personel/teslimler/${b.dataset.dl}/dosya`, 'odev_dosyasi'), b));
    $$('[data-puan]').forEach(b => b.onclick = () => {
      const md = modal(`<h3>Ödev Puanla — ${esc(b.dataset.ad)}</h3><form id="pf"><div class="err hidden" id="pe"></div>
        <div class="field"><label>Puan (0 - 100)</label><input type="number" name="puan" min="0" max="100" step="0.5" value="${esc(b.dataset.cur)}" required></div>
        <div class="field"><label>Geri bildirim</label><textarea name="geri_bildirim" maxlength="600" placeholder="Öğrenciye notunuz...">${esc(b.dataset.fb)}</textarea></div>
        <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn">Kaydet</button></div></form>`);
      md.$('#pf').onsubmit = async e => {
        e.preventDefault();
        try { await api(`/api/personel/teslimler/${b.dataset.puan}/puanla`, { method: 'PUT', body: formVeri(e.target) }); md.kapat(); toast('Puan kaydedildi.'); yukle(); }
        catch (err) { const h = md.$('#pe'); h.textContent = err.message; h.classList.remove('hidden'); }
      };
    });
  };
  await yukle();
};

pPages['p-materyaller'] = async el => {
  const yukle = async () => {
    const d = await api('/api/personel/materyaller');
    el.innerHTML = `<div class="grid g2" style="align-items:start">
      <div class="card"><h3>${ic('upload')} Yeni Ders Materyali Yükle</h3><form id="mf"><div class="err hidden" id="me"></div>
        <div class="field"><label>Ders</label><select name="ders_id">${d.dersler.map(x => `<option value="${x.id}">${dersSecenek(x)}</option>`).join('')}</select></div>
        <div class="field"><label>Başlık</label><input type="text" name="baslik" required maxlength="140" placeholder="Örn: Hafta 14 — Proje Sunum Şablonu"></div>
        <div class="row2">
          <div class="field"><label>Tür</label><select name="tur"><option>Ders Notu</option><option>Slayt</option><option>Alıştırma</option><option>Okuma</option></select></div>
          <div class="field"><label>Hafta</label><input type="number" name="hafta" min="1" max="16" value="14" required></div>
        </div>
        <div class="field"><label>Dosya ekle (PDF, PPTX, DOCX, PNG, TXT — en fazla 10 MB)</label>
          <div class="file-box"><input type="file" name="dosya" accept=".pdf,.docx,.doc,.zip,.txt,.png,.jpg,.jpeg,.pptx,.xlsx,.csv,.md"></div></div>
        <div class="field"><label>veya Metin İçerik</label><textarea name="icerik" maxlength="8000" placeholder="Materyal açıklaması veya notlar..."></textarea></div>
        <button class="btn">Materyali Yayınla</button></form></div>
      <div class="card"><h3>${ic('book')} Son Yüklenen Materyaller</h3>
        ${d.materyaller.slice(0, 20).map(m => `<div class="list-item"><div style="flex:1;min-width:0"><b>${esc(m.kod)} · ${esc(m.baslik)}</b>
          <div class="small muted">${esc(m.tur)} · Hafta ${m.hafta} · ${tarihKisa(m.tarih)}${m.dosya_adi ? ' · ' + esc(m.dosya_adi) : ''}</div></div>
          <button class="btn danger sm" data-sil="${m.id}">Sil</button></div>`).join('') || empty('book', 'Materyal bulunamadı.')}</div></div>`;
    $('#mf').onsubmit = async e => {
      e.preventDefault();
      try { await api('/api/personel/materyaller', { method: 'POST', body: new FormData(e.target) }); toast('Materyal eklendi.'); yukle(); }
      catch (err) { const h = $('#me'); h.textContent = err.message; h.classList.remove('hidden'); }
    };
    $$('[data-sil]').forEach(b => b.onclick = () => guvenli(async () => {
      if (!confirm('Bu materyali silmek istediğinize emin misiniz?')) return;
      await api('/api/personel/materyaller/' + b.dataset.sil, { method: 'DELETE' }); toast('Materyal silindi.'); yukle();
    }));
  };
  await yukle();
};

pPages['p-muafiyet'] = async el => {
  const yukle = async () => {
    const l = await api('/api/personel/muafiyet');
    el.innerHTML = `<div class="card"><div class="card-head"><h3>${ic('mail')} Öğrenci Muafiyet Talepleri</h3>${badge(l.filter(x => x.durum === 'İnceleniyor').length + ' bekliyor', 'warn')}</div>
      ${l.length ? l.map(t => `<div class="list-item" style="align-items:flex-start">${ogrFotoBtn(t.ogrenci_id, t.foto, t.ad + ' ' + t.soyad, 'md')}<div style="flex:1">
        <b>${esc(t.ders_adi)}</b> <span class="small muted">(${t.akts} AKTS)</span> · ${durumBadge(t.durum)}
        <div class="small muted">${esc(t.ad)} ${esc(t.soyad)} (${esc(t.ogrenci_no)}) · ${esc(t.kaynak_kurum)} · ${tarih(t.tarih)}</div>
        <div class="small" style="margin-top:4px">${esc(t.aciklama)}</div>
        ${t.cevap ? `<div class="small" style="margin-top:6px;padding:8px 12px;background:var(--lilac-soft);border-radius:12px"><b>Yanıt:</b> ${esc(t.cevap)}</div>` : ''}</div>
        ${t.durum === 'İnceleniyor' ? `<div class="row-actions"><button class="btn sm" data-k="Onaylandı" data-id="${t.id}" data-ad="${esc(t.ders_adi)}">Onayla</button><button class="btn danger sm" data-k="Reddedildi" data-id="${t.id}" data-ad="${esc(t.ders_adi)}">Reddet</button></div>` : ''}</div>`).join('') : empty('mail', 'Muafiyet talebi yok.')}</div>`;
    $$('[data-k]').forEach(b => b.onclick = () => {
      const onay = b.dataset.k === 'Onaylandı';
      const md = modal(`<h3>${onay ? 'Talebi Onayla' : 'Talebi Reddet'}</h3><p class="muted small">${esc(b.dataset.ad)}</p>
        <form id="kf"><div class="err hidden" id="ke"></div>
          ${onay ? `<div class="field"><label>Muafiyet Ders Kodu (opsiyonel)</label><input type="text" name="ders_kodu" placeholder="Örn: SEC204" maxlength="20"></div>` : ''}
          <div class="field"><label>Komisyon Yanıtı</label><textarea name="cevap" maxlength="600" placeholder="${onay ? 'Talebiniz uygun bulunmuştur.' : 'Red gerekçesi...'}"></textarea></div>
          <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn ${onay ? '' : 'danger'}">${onay ? 'Onayla' : 'Reddet'}</button></div></form>`);
      md.$('#kf').onsubmit = async e => {
        e.preventDefault();
        const v = formVeri(e.target); v.durum = b.dataset.k;
        try { await api('/api/personel/muafiyet/' + b.dataset.id, { method: 'PUT', body: v }); md.kapat(); toast('Karar kaydedildi.'); yukle(); }
        catch (err) { const h = md.$('#ke'); h.textContent = err.message; h.classList.remove('hidden'); }
      };
    });
  };
  await yukle();
};

pPages['p-iliski'] = async el => {
  const yukle = async () => {
    const l = await api('/api/personel/iliski-kesme');
    el.innerHTML = l.length ? l.map(t => `<div class="card"><div class="card-head"><div class="stu-cell">${ogrFotoBtn(t.ogrenci_id, t.foto, t.ad + ' ' + t.soyad, 'md')}<div>
      <h3 style="margin:0">${esc(t.ad)} ${esc(t.soyad)} <span class="small muted">(${esc(t.ogrenci_no)})</span></h3>
      <div class="small muted">${esc(t.neden)} · Başvuru: ${tarih(t.tarih)}${t.aciklama ? ' · ' + esc(t.aciklama) : ''}${t.borc > 0 ? ' · Borç: ' + money(t.borc) : ''}</div></div></div>
      ${durumBadge(t.durum)}</div>
      <ul class="steps">${t.adimlar.map(a => `<li><div class="dot ${a.durum === 'Onaylandı' ? 'ok' : a.durum === 'Engel' ? 'no' : 'wait'}">${a.durum === 'Onaylandı' ? '✓' : a.durum === 'Engel' ? '✗' : '…'}</div>
        <div style="flex:1"><b>${esc(a.birim)}</b><div class="small muted">${esc(a.aciklama || 'Birim onayı bekleniyor.')}</div></div>
        <div class="row-actions">${durumBadge(a.durum)}
          ${a.birim === 'Mali İşler' && t.borc > 0 ? '<span class="small muted">Borç ödenmeli</span>'
            : (a.durum === 'Onaylandı'
              ? `<button class="btn ghost sm" data-adim="${a.id}" data-dr="Bekliyor">Geri Al</button>`
              : `<button class="btn soft sm" data-adim="${a.id}" data-dr="Onaylandı">Onayla</button>`)}</div></li>`).join('')}</ul></div>`).join('<div style="height:16px"></div>')
      : `<div class="card">${empty('logout', 'Aktif ilişik kesme başvurusu bulunmuyor.')}</div>`;
    $$('[data-adim]').forEach(b => b.onclick = () => guvenli(async () => {
      await api('/api/personel/iliski-kesme/adim/' + b.dataset.adim, { method: 'PUT', body: { durum: b.dataset.dr } });
      toast('Birim onayı güncellendi.'); yukle();
    }, b));
  };
  await yukle();
};

// ================================================================ MESAJLAŞMA (ÖĞRENCİ & PERSONEL)
async function mesajEkrani(el, { personel = false } = {}) {
  const baz = personel ? '/api/personel/mesajlar' : '/api/mesajlar';
  const benimRol = personel ? 'personel' : 'ogrenci';
  let liste = null, seciliId = null, sohbet = null;

  const kisiAd = k => personel ? `${k.ad} ${k.soyad}` : k.ad_soyad;
  const kisiAlt = k => personel ? k.ogrenci_no : k.unvan;

  const yukleListe = async (otoSec = true) => {
    liste = await api(baz + '?okundu=1');
    mesajRozetGuncelle(0);
    if (otoSec && !seciliId && liste.sohbetler.length) seciliId = liste.sohbetler[0].id;
    if (seciliId) {
      sohbet = await api(`${baz}/${seciliId}`);
      mesajRozetGuncelle(sohbet.okunmamis || 0);
      liste = await api(baz);
    } else {
      sohbet = null;
    }
    ciz();
  };

  const ciz = () => {
    const alicilar = personel ? liste.ogrenciler : liste.kisiler;
    el.innerHTML = `<div class="chat-shell">
      <div class="card">
        <div class="card-head"><h3>${ic('chat')} Sohbetler</h3><button class="btn sm" id="yeniMsgBtn">${ic('plus')} Yeni</button></div>
        <div class="chat-list">
          ${liste.sohbetler.length ? liste.sohbetler.map(s => `
            <button type="button" class="chat-thread ${s.id === seciliId ? 'active' : ''}" data-tid="${s.id}">
              ${fotoImg(s.foto, kisiAd(s), 'md')}
              <div class="t-info">
                <div class="t-top"><span class="t-nm">${esc(kisiAd(s))}</span><span class="small muted" style="font-size:11px;white-space:nowrap">${tarihSaat(s.son_mesaj.tarih).split(' · ')[0]}</span></div>
                <div class="t-prev">${s.son_mesaj.gonderen_rol === benimRol ? 'Sen: ' : ''}${esc(s.son_mesaj.icerik)}</div>
              </div>
              ${s.okunmamis > 0 ? `<span class="nav-badge">${s.okunmamis}</span>` : ''}
            </button>`).join('') : empty('chat', 'Henüz mesajlaşmanız yok. Yeni mesaj başlatabilirsiniz.')}
        </div>
      </div>
      <div class="card chat-panel">
        ${sohbet ? `
          <div class="chat-head">
            ${personel ? ogrFotoBtn(sohbet.karsi.id, sohbet.karsi.foto, kisiAd(sohbet.karsi), 'md') : fotoImg(sohbet.karsi.foto, kisiAd(sohbet.karsi), 'md')}
            <div style="flex:1;min-width:0"><h3 style="margin:0">${esc(kisiAd(sohbet.karsi))}</h3>
              <div class="small muted">${esc(kisiAlt(sohbet.karsi))} · ${esc(sohbet.karsi.eposta)}</div></div>
          </div>
          <div class="chat-body" id="chatBody">
            ${sohbet.mesajlar.length ? sohbet.mesajlar.map(m => `
              <div class="bubble ${m.gonderen_rol === benimRol ? 'me' : 'them'}">
                ${m.konu ? `<div class="b-konu">${esc(m.konu)}</div>` : ''}
                <div>${esc(m.icerik).replace(/\n/g, '<br>')}</div>
                <div class="b-tm">${tarihSaat(m.tarih)}</div>
              </div>`).join('') : empty('chat', 'Bu sohbete ilk mesajı gönderin.')}
          </div>
          <form class="chat-foot" id="yanitForm">
            <textarea name="icerik" rows="2" required maxlength="2000" placeholder="Mesajınızı yazın..."></textarea>
            <button class="btn sm" type="submit" style="white-space:nowrap">${ic('send')} Gönder</button>
          </form>`
        : empty('chat', 'Görüntülemek için soldan bir sohbet seçin veya yeni mesaj başlatın.')}
      </div>
    </div>`;

    const body = $('#chatBody');
    if (body) body.scrollTop = body.scrollHeight;

    $$('[data-tid]').forEach(b => b.onclick = () => guvenli(async () => {
      seciliId = +b.dataset.tid;
      sohbet = await api(`${baz}/${seciliId}`);
      mesajRozetGuncelle(sohbet.okunmamis || 0);
      liste = await api(baz);
      ciz();
    }));

    $('#yanitForm')?.addEventListener('submit', async e => {
      e.preventDefault();
      const ta = $('textarea', e.target), icerik = ta.value.trim();
      if (!icerik) return;
      const btn = $('button', e.target);
      await guvenli(async () => {
        const bodyData = personel ? { ogrenci_id: seciliId, icerik } : { personel_id: seciliId, icerik };
        sohbet = await api(baz, { method: 'POST', body: bodyData });
        mesajRozetGuncelle(sohbet.okunmamis || 0);
        liste = await api(baz);
        ciz();
        toast('Mesaj gönderildi.');
      }, btn);
    });

    $('#yeniMsgBtn').onclick = () => {
      const md = modal(`<h3>${ic('mail')} Yeni Mesaj</h3><form id="nmf"><div class="err hidden" id="nme"></div>
        <div class="field"><label>${personel ? 'Öğrenci' : 'Alıcı (Danışman / Akademisyen / Birim)'}</label>
          <select name="hedef">${alicilar.map(a => `<option value="${a.id}" ${a.id === seciliId ? 'selected' : ''}>${esc(kisiAd(a))} — ${esc(kisiAlt(a))}</option>`).join('')}</select></div>
        <div class="field"><label>Konu (isteğe bağlı)</label><input type="text" name="konu" maxlength="140" placeholder="Örn: Ders / Sınav / Danışmanlık"></div>
        <div class="field"><label>Mesajınız</label><textarea name="icerik" required maxlength="2000" placeholder="Mesajınızı buraya yazın..."></textarea></div>
        <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn">${ic('send')} Gönder</button></div></form>`);
      md.$('#nmf').onsubmit = async e => {
        e.preventDefault();
        const v = formVeri(e.target);
        const bodyData = personel
          ? { ogrenci_id: +v.hedef, konu: v.konu, icerik: v.icerik }
          : { personel_id: +v.hedef, konu: v.konu, icerik: v.icerik };
        try {
          seciliId = +v.hedef;
          sohbet = await api(baz, { method: 'POST', body: bodyData });
          mesajRozetGuncelle(sohbet.okunmamis || 0);
          liste = await api(baz);
          md.kapat(); ciz(); toast('Mesaj gönderildi.');
        } catch (err) { const h = md.$('#nme'); h.textContent = err.message; h.classList.remove('hidden'); }
      };
    };
  };

  await yukleListe(true);
}

pages.mesajlar = el => mesajEkrani(el, { personel: false });
pPages['p-mesajlar'] = el => mesajEkrani(el, { personel: true });

window.OBS = {
  $, $$, esc, ic, money, tarih, tarihKisa, tarihSaat, gunAdi, sayi, GUNLER,
  badge, durumBadge, grade, empty, fotoImg, ogrFotoBtn, dersSecenek,
  api, apiIndir, toast, modal, formVeri, guvenli, state,
  bildirimRozetGuncelle, bildirimDetayAc, pages, pPages, baslat,
};
