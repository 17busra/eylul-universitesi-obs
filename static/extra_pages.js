/* Eylül Üniversitesi — Ek modül ekranları (Duyuru/Mail/SMS, Ders Seçimi, Dijital Kimlik/QR, Staj, Not İtirazı, Analitik) */
'use strict';

(() => {
  const {
    $, $$, esc, ic, money, tarih, tarihKisa, tarihSaat, sayi, GUNLER,
    badge, durumBadge, grade, empty, ogrFotoBtn, dersSecenek,
    api, apiIndir, toast, modal, formVeri, guvenli,
    bildirimRozetGuncelle, bildirimDetayAc, pages, pPages, baslat,
  } = window.OBS;

  // Deterministik 21x21 tek kullanımlık karekod SVG üreticisi (kod değiştikçe desen tamamen yenilenir)
  function qrSvg(kod) {
    const N = 21;
    const mat = Array.from({ length: N }, () => Array(N).fill(0));
    const korunan = Array.from({ length: N }, () => Array(N).fill(false));

    const finder = (r0, c0) => {
      for (let r = -1; r <= 7; r++) {
        for (let c = -1; c <= 7; c++) {
          const rr = r0 + r, cc = c0 + c;
          if (rr < 0 || rr >= N || cc < 0 || cc >= N) continue;
          korunan[rr][cc] = true;
          const border = r === 0 || r === 6 || c === 0 || c === 6;
          const core = r >= 2 && r <= 4 && c >= 2 && c <= 4;
          const sep = r < 0 || r > 6 || c < 0 || c > 6;
          mat[rr][cc] = (!sep && (border || core)) ? 1 : 0;
        }
      }
    };
    finder(0, 0);
    finder(0, N - 7);
    finder(N - 7, 0);

    // Timing çizgileri
    for (let i = 8; i < N - 8; i++) {
      korunan[6][i] = korunan[i][6] = true;
      mat[6][i] = mat[i][6] = i % 2 === 0 ? 1 : 0;
    }

    // FNV-1a + xorshift PRNG ile koda özgü veri modülleri
    let h = 2166136261 >>> 0;
    for (let i = 0; i < kod.length; i++) {
      h ^= kod.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    const nextBit = () => {
      h ^= (h << 13) >>> 0;
      h ^= h >>> 17;
      h ^= (h << 5) >>> 0;
      return (h >>> 0) & 1;
    };
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        if (!korunan[r][c]) mat[r][c] = nextBit();
      }
    }

    let rects = '';
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        if (mat[r][c]) rects += `<rect x="${c + 1}" y="${r + 1}" width="1" height="1"/>`;
      }
    }
    return `<svg viewBox="0 0 ${N + 2} ${N + 2}" shape-rendering="crispEdges" role="img" aria-label="Kampüs Karekod ${esc(kod)}">
      <rect width="${N + 2}" height="${N + 2}" fill="#ffffff"/>
      <g fill="#1d1828">${rects}</g>
    </svg>`;
  }

  function saatMetni(prog) {
    if (!prog || !prog.length) return 'Saat bilgisi henüz tanımlanmadı';
    return prog.map(p => `${GUNLER[p.gun] || ''} ${p.baslangic}-${p.bitis}${p.derslik ? ' (' + p.derslik + ')' : ''}`).join(' · ');
  }

  function cakismaKontrol(dersListesi) {
    const slotlar = [];
    dersListesi.forEach(d => {
      (d.program || []).forEach(p => {
        slotlar.push({ ders_id: d.id, kod: d.kod, gun: p.gun, bas: p.baslangic, bit: p.bitis });
      });
    });
    const cakisanIds = new Set();
    const mesajlar = [];
    for (let i = 0; i < slotlar.length; i++) {
      for (let j = i + 1; j < slotlar.length; j++) {
        const a = slotlar[i], b = slotlar[j];
        if (a.ders_id !== b.ders_id && a.gun === b.gun && a.bas < b.bit && b.bas < a.bit) {
          cakisanIds.add(a.ders_id);
          cakisanIds.add(b.ders_id);
          mesajlar.push(`${a.kod} ile ${b.kod} (${GUNLER[a.gun]} ${a.bas}-${a.bit}) çakışıyor.`);
        }
      }
    }
    return { cakisanIds, mesajlar };
  }

  // ================================================================ 1. ÖĞRENCİ — DUYURULAR & BİLDİRİMLER
  pages.duyurular = async el => {
    const d = await api('/api/duyurular?okundu=1');
    bildirimRozetGuncelle(0);
    let sekme = 'duyuru';

    const ciz = () => {
      el.innerHTML = `
      <div class="chips" style="margin-bottom:18px">
        <button type="button" class="chip ${sekme === 'duyuru' ? 'active' : ''}" data-s="duyuru">Duyurular (${d.duyurular.length})</button>
        <button type="button" class="chip ${sekme === 'bildirim' ? 'active' : ''}" data-s="bildirim">Bildirimlerim (${d.bildirimler.length})</button>
        <button type="button" class="chip ${sekme === 'iletim' ? 'active' : ''}" data-s="iletim">E-posta & SMS Kayıtları (${d.iletimler.length})</button>
      </div>
      ${sekme === 'duyuru' ? `
        <div class="card"><div class="card-head"><h3>${ic('bell')} Üniversite ve Ders Duyuruları</h3>${badge(d.duyurular.length + ' duyuru', 'rose')}</div>
        ${d.duyurular.length ? d.duyurular.map((x, idx) => `<div class="list-item clickable-item" data-duy-idx="${idx}" style="align-items:flex-start;flex-direction:column;gap:6px">
          <div style="display:flex;justify-content:space-between;gap:10px;width:100%;flex-wrap:wrap;align-items:center">
            <div><b>${esc(x.baslik)}</b> ${x.kapsam === 'genel' ? badge('Genel Duyuru', 'rose') : badge(x.ders_kod || 'Ders', 'info')}</div>
            <div class="row-actions">${x.mail_gonderildi ? badge('E-posta', 'ok') : ''}${x.sms_gonderildi ? badge('SMS', 'ok') : ''}<span class="small muted">${tarihSaat(x.tarih)}</span></div>
          </div>
          <div class="small clamp-2" style="line-height:1.55">${esc(x.icerik)}</div>
          <div class="small muted">${esc(x.gonderen_unvan || '')} ${esc(x.gonderen_ad || '')}${x.ders_adi ? ' · ' + esc(x.ders_adi) : ''}</div>
        </div>`).join('') : empty('bell', 'Henüz duyuru bulunmuyor.')}</div>
      ` : sekme === 'bildirim' ? `
        <div class="card"><div class="card-head"><h3>${ic('bell')} Sistem Bildirimleri</h3>${badge('Tümü okundu', 'ok')}</div>
        ${d.bildirimler.length ? d.bildirimler.map((b, idx) => `<div class="list-item clickable-item" data-bild-idx="${idx}" style="align-items:flex-start">
          <div style="flex:1;min-width:0"><b>${esc(b.baslik)}</b> <span style="margin-left:6px">${badge(b.tur.toUpperCase(), 'grey')}</span>
            <div class="small clamp-2" style="margin-top:4px">${esc(b.mesaj || b.icerik || '')}</div></div>
          <span class="small muted" style="white-space:nowrap">${tarihSaat(b.tarih)}</span>
        </div>`).join('') : empty('bell', 'Bildirim bulunmuyor.')}</div>
      ` : `
        <div class="card"><div class="card-head"><h3>${ic('mail')} E-posta ve SMS İletim Kayıtları</h3>${badge(d.iletimler.length + ' gönderim', 'info')}</div>
        <p class="small muted" style="margin-top:-6px">Duyurular ve önemli akademik değişiklikler kayıtlı kurumsal e-posta adresinize ve cep telefonunuza otomatik olarak iletilir.</p>
        ${d.iletimler.length ? `<div class="table-wrap"><table><thead><tr><th>Kanal</th><th>Alıcı</th><th>Konu</th><th>Tarih</th><th class="center">Durum</th></tr></thead><tbody>
          ${d.iletimler.map((i, idx) => `<tr class="clickable-item" data-il-idx="${idx}">
            <td>${badge(i.kanal, i.kanal === 'SMS' ? 'info' : 'rose')}</td>
            <td class="small">${esc(i.alici || i.hedef || '')}</td>
            <td><b>${esc(i.konu)}</b></td>
            <td class="small muted" style="white-space:nowrap">${tarihSaat(i.tarih)}</td>
            <td class="center">${badge(i.durum, 'ok')}</td>
          </tr>`).join('')}
        </tbody></table></div>` : empty('mail', 'Henüz E-posta veya SMS kaydı bulunmuyor.')}</div>
      `}`;
      $$('[data-s]', el).forEach(b => b.onclick = () => { sekme = b.dataset.s; ciz(); });
      $$('[data-duy-idx]', el).forEach(el_ => el_.onclick = () => {
        const x = d.duyurular[+el_.dataset.duyIdx];
        bildirimDetayAc({ baslik: x.baslik, metin: x.icerik, tarihStr: tarihSaat(x.tarih),
          rozetHtml: (x.kapsam === 'genel' ? badge('Genel Duyuru', 'rose') : badge(x.ders_kod || 'Ders', 'info')) + (x.mail_gonderildi ? badge('E-posta', 'ok') : '') + (x.sms_gonderildi ? badge('SMS', 'ok') : ''),
          altBilgi: `${x.gonderen_unvan || ''} ${x.gonderen_ad || ''}${x.ders_adi ? ' · ' + x.ders_adi : ''}`.trim() });
      });
      $$('[data-bild-idx]', el).forEach(el_ => el_.onclick = () => {
        const b = d.bildirimler[+el_.dataset.bildIdx];
        bildirimDetayAc({ baslik: b.baslik, metin: b.mesaj || b.icerik || '', tarihStr: tarihSaat(b.tarih),
          rozetHtml: badge(b.tur.toUpperCase(), 'info') + (b.kanal ? badge(b.kanal, 'grey') : '') });
      });
      $$('[data-il-idx]', el).forEach(el_ => el_.onclick = () => {
        const i = d.iletimler[+el_.dataset.ilIdx];
        const esles = d.bildirimler.find(b => b.baslik === i.konu) || d.duyurular.find(d_ => d_.baslik === i.konu);
        bildirimDetayAc({ baslik: i.konu, metin: (esles && (esles.mesaj || esles.icerik)) || `${i.kanal} iletimi gönderildi.`,
          tarihStr: tarihSaat(i.tarih), rozetHtml: badge(i.kanal, i.kanal === 'SMS' ? 'info' : 'rose') + badge(i.durum, 'ok'),
          altBilgi: `Alıcı: ${i.alici || i.hedef || ''}` });
      });
    };
    ciz();
  };

  // ================================================================ 2. ÖĞRENCİ — DERS SEÇİMİ (KAYIT YENİLEME)
  pages['ders-secimi'] = async el => {
    let d = await api('/api/ders-secimi');
    let secili = new Set(d.secili_ids || []);

    const tumMap = () => {
      const m = new Map();
      d.katalog.forEach(x => m.set(x.id, x));
      d.alttan.forEach(x => { if (!m.has(x.id)) m.set(x.id, x); });
      return m;
    };

    const ciz = () => {
      const m = tumMap();
      const secilenler = [...secili].map(id => m.get(id)).filter(Boolean);
      const toplamAkts = secilenler.reduce((a, x) => a + (x.akts || 0), 0);
      const aktsAsim = toplamAkts > d.max_akts;
      const { cakisanIds, mesajlar: cakismaMesajlari } = cakismaKontrol(secilenler);
      const kilitli = d.secim.durum === 'Onaylandı' || !d.kayit_acik;
      const pct = Math.min(100, Math.round((toplamAkts / d.max_akts) * 100));

      const kart = (x, alttanMi = false) => {
        const isPicked = secili.has(x.id);
        const isConf = isPicked && cakisanIds.has(x.id);
        return `<label class="pick-card ${isPicked ? 'picked' : ''} ${isConf ? 'conflict' : ''}" style="${kilitli ? 'opacity:.78;cursor:default' : ''}">
          <input type="checkbox" data-did="${x.id}" ${isPicked ? 'checked' : ''} ${kilitli ? 'disabled' : ''}>
          <div style="flex:1;min-width:0">
            <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;align-items:center">
              <b>${esc(x.kod)} — ${esc(x.ad)}</b>
              <div class="row-actions">
                ${alttanMi ? badge('Alttan (' + x.onceki_harf + ')', 'warn') : badge(x.tur, x.tur === 'Zorunlu' ? 'rose' : 'info')}
                ${badge(x.akts + ' AKTS', 'grey')}
                ${x.dil ? badge(x.dil, 'grey') : ''}
              </div>
            </div>
            <div class="small muted" style="margin-top:4px">${esc(x.hoca)} · ${esc(saatMetni(x.program))}</div>
            ${isConf ? `<div class="small" style="color:var(--red);font-weight:700;margin-top:4px">Ders saati çakışması var</div>` : ''}
          </div>
        </label>`;
      };

      el.innerHTML = `
      <div class="card" style="margin-bottom:20px">
        <div class="card-head">
          <div><h3 style="margin:0">${ic('plus')} ${esc(d.donem)} — Ders Seçimi ve Kayıt Yenileme</h3>
            <div class="small muted">Kayıt dönemi: <b>${tarih(d.kayit_baslangic)} – ${tarih(d.kayit_bitis)}</b> · En fazla ${d.max_akts} AKTS</div></div>
          <div class="row-actions">${badge(d.kayit_acik ? 'Kayıt Dönemi Açık' : 'Kayıt Dönemi Kapalı', d.kayit_acik ? 'ok' : 'bad')} ${durumBadge(d.secim.durum)}</div>
        </div>
        ${!d.kayit_acik ? `<div class="err" style="margin-bottom:14px">Ders seçimi (kayıt yenileme) yalnızca kayıt döneminde açılır ve <b>şu anda kapalıdır</b>. Planlanan kayıt takvimi: <b>${tarih(d.kayit_baslangic)} – ${tarih(d.kayit_bitis)}</b>. Aşağıda açılacak ders havuzunu önizleyebilirsiniz.</div>` : ''}
        <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:10px;margin-bottom:6px">
          <div class="small"><b>Seçilen Ders:</b> ${secilenler.length} · <b>Toplam AKTS:</b> <span style="color:${aktsAsim ? 'var(--red)' : 'var(--rose-dark)'};font-weight:800">${toplamAkts} / ${d.max_akts}</span></div>
          ${d.secim.tarih ? `<span class="small muted">Son kayıt: ${tarih(d.secim.tarih)}</span>` : ''}
        </div>
        <div class="progress"><i style="width:${pct}%;background:${aktsAsim ? 'var(--red)' : ''}"></i></div>
        ${aktsAsim ? `<div class="err" style="margin-top:12px;margin-bottom:0">AKTS üst sınırı (${d.max_akts} AKTS) aşıldı. Onaya göndermek için bazı dersleri çıkarınız.</div>` : ''}
        ${cakismaMesajlari.length ? `<div class="err" style="margin-top:12px;margin-bottom:0"><b>Saat Çakışması:</b> ${esc(cakismaMesajlari.join(' '))}</div>` : ''}
        ${d.secim.danisman_notu ? `<div style="margin-top:12px;padding:10px 14px;border-radius:14px;background:var(--lilac-soft)" class="small"><b>Danışman Notu:</b> ${esc(d.secim.danisman_notu)}</div>` : ''}
        ${!d.kayit_acik ? '' : (d.secim.durum === 'Onaylandı' ? `<div class="small muted" style="margin-top:12px">Ders seçiminiz danışmanınız tarafından onaylandığı için düzenlemeye kapatılmıştır.</div>` : `
          <div class="row-actions" style="margin-top:14px">
            <button type="button" class="btn soft sm" id="taslakBtn" ${aktsAsim || cakismaMesajlari.length ? 'disabled' : ''}>Taslak Kaydet</button>
            <button type="button" class="btn sm" id="onayBtn" ${!secilenler.length || aktsAsim || cakismaMesajlari.length ? 'disabled' : ''}>${ic('send')} Danışman Onayına Gönder</button>
          </div>`)}
      </div>

      <div class="grid g2" style="align-items:start">
        <div class="card">
          <h3>${ic('book')} ${esc(d.donem)} Ders Havuzu</h3>
          <div style="display:flex;flex-direction:column;gap:10px">${d.katalog.map(x => kart(x, false)).join('')}</div>
        </div>
        <div class="card">
          <h3>${ic('alert')} Alttan Alınabilecek Dersler (DC / DD / FD / FF)</h3>
          <p class="small muted" style="margin-top:-6px">Önceki dönemlerde başarısız olunan veya not yükseltmek istenen şartlı dersler burada listelenir.</p>
          <div style="display:flex;flex-direction:column;gap:10px">
            ${d.alttan.length ? d.alttan.map(x => kart(x, true)).join('') : empty('checkCircle', 'Alttan alınması gereken dersiniz bulunmuyor.')}
          </div>
        </div>
      </div>`;

      $$('[data-did]', el).forEach(cb => cb.onchange = () => {
        const id = +cb.dataset.did;
        if (cb.checked) secili.add(id);
        else secili.delete(id);
        ciz();
      });

      const kaydet = async (gonder, btn) => {
        await guvenli(async () => {
          d = await api('/api/ders-secimi', { method: 'POST', body: { ders_ids: [...secili], gonder } });
          secili = new Set(d.secili_ids || []);
          toast(gonder ? 'Ders seçiminiz danışman onayına gönderildi.' : 'Ders seçimi taslağı kaydedildi.');
          ciz();
        }, btn);
      };
      $('#taslakBtn')?.addEventListener('click', e => kaydet(false, e.currentTarget));
      $('#onayBtn')?.addEventListener('click', e => kaydet(true, e.currentTarget));
    };
    ciz();
  };

  // ================================================================ 3. ÖĞRENCİ — DİJİTAL KİMLİK, TEK KULLANIMLIK QR & ÖĞRENCİ BELGESİ
  pages['kimlik-belge'] = async el => {
    let d = await api('/api/kampus-kimlik');

    const ciz = () => {
      const o = d.ogrenci, dr = d.durum;
      el.innerHTML = `
      <div class="id-card" style="margin-bottom:20px">
        <div class="id-card-left">
          <div class="id-photo-box">
            <img class="id-photo" src="${esc(o.foto)}" alt="${esc(o.ad + ' ' + o.soyad)}">
            <span class="id-tag">Dijital Kimlik</span>
          </div>
          <div style="min-width:0;flex:1">
            <div class="small muted" style="font-weight:700;letter-spacing:.8px;text-transform:uppercase">Eylül Üniversitesi · Dijital Öğrenci Kartı</div>
            <h2 style="margin:4px 0 4px;font-size:24px">${esc(o.ad)} ${esc(o.soyad)}</h2>
            <div class="small muted">${esc(o.bolum)} · ${esc(o.fakulte)}</div>
            <div class="row-actions" style="margin-top:10px">
              ${badge('Öğrenci No: ' + o.ogrenci_no, 'rose')}
              ${badge(o.sinif + '. Sınıf', 'info')}
            </div>
            <div class="small muted" style="margin-top:10px">
              Turnikeden geçerken sağdaki karekodu okutunuz. Karekod her geçişte tek kullanımlık olarak otomatik yenilenir. Acil durumlarda kampüs güvenlik biriminden geçiş desteği alabilirsiniz.
            </div>
          </div>
        </div>
        <button type="button" class="qr-box" id="qrScanBox" title="Turnike okutma simülasyonu — her geçişte karekod yenilenir" style="cursor:pointer">
          <div style="font-size:11px;font-weight:800;color:#46324d;margin-bottom:6px;letter-spacing:.3px">TURNİKE GEÇİŞ KAREKODU</div>
          ${qrSvg(dr.aktif_kod)}
          <div class="qr-code-tag">${esc(dr.aktif_kod)}</div>
          <div style="font-size:10.5px;color:#666;margin-top:3px">Tek kullanımlık · Her geçişte yenilenir</div>
        </button>
      </div>

      <div class="grid g2" style="align-items:start">
        <div class="card">
          <div class="card-head"><h3>${ic('clock')} Turnike Geçiş Geçmişi</h3>${badge(d.hareketler.length + ' kayıt', 'grey')}</div>
          ${d.hareketler.length ? `<div class="table-wrap"><table><thead><tr><th>İşlem</th><th>Karekod</th><th>Tarih</th><th>Not</th></tr></thead><tbody>
            ${d.hareketler.map(h => `<tr>
              <td>${badge('Turnike Geçişi', 'info')} ${h.guvenlik_onayi ? badge('Güvenlik Onaylı', 'warn') : ''}</td>
              <td class="small" style="font-family:ui-monospace,monospace">${esc(h.kod)}</td>
              <td class="small muted" style="white-space:nowrap">${tarihSaat(h.tarih)}</td>
              <td class="small">${esc(h.guvenlik_notu || 'Standart turnike geçişi')}</td>
            </tr>`).join('')}
          </tbody></table></div>` : empty('qr', 'Henüz turnike geçiş kaydı yok.')}
        </div>

        <div class="card doc">
          <div class="card-head no-print" style="margin-bottom:14px">
            <h3 style="margin:0">${ic('file')} Resmî Öğrenci Belgesi</h3>
            <button type="button" class="btn soft sm" id="belgeYazdirBtn">${ic('print')} Yazdır / PDF</button>
          </div>
          <div class="doc-head">
            <div class="doc-head-row">
              <div class="doc-title" style="text-align:left">
                <div class="small muted" style="font-weight:700">T.C. EYLÜL ÜNİVERSİTESİ REKTÖRLÜĞÜ</div>
                <h2 style="font-size:20px;margin:2px 0">ÖĞRENCİ BELGESİ</h2>
                <div class="small muted">Doğrulama Kodu: <b>${esc(d.belge_kodu)}</b> · Tarih: ${tarih(d.tarih)}</div>
              </div>
              <img class="doc-photo" src="${esc(o.foto)}" alt="${esc(o.ad + ' ' + o.soyad)}">
            </div>
          </div>
          <dl class="kv" style="margin-bottom:14px">
            <dt>Adı Soyadı</dt><dd><b>${esc(o.ad)} ${esc(o.soyad)}</b></dd>
            <dt>T.C. Kimlik No</dt><dd>${esc(o.tc_maskeli)}</dd>
            <dt>Öğrenci No</dt><dd>${esc(o.ogrenci_no)}</dd>
            <dt>Fakülte / Bölüm</dt><dd>${esc(o.fakulte)} / ${esc(o.bolum)}</dd>
            <dt>Sınıf / Eğitim Türü</dt><dd>${o.sinif}. Sınıf · ${esc(o.egitim_turu)}</dd>
            <dt>Kayıt Tarihi / Dönem</dt><dd>${tarih(o.kayit_tarihi)} · ${esc(d.donem)}</dd>
            <dt>Öğrencilik Durumu</dt><dd>${badge(o.durum || 'Aktif Öğrenci', 'ok')}</dd>
            <dt>GANO / AKTS</dt><dd>${sayi(o.gano)} · ${o.kazanilan_akts} AKTS</dd>
          </dl>
          <p class="small muted" style="margin:0;line-height:1.55">
            Yukarıda kimlik bilgileri yer alan kişinin <b>Eylül Üniversitesi</b> kayıtlı aktif öğrencisi olduğu işbu belge ile tasdik olunur.
          </p>
        </div>
      </div>`;

      $('#qrScanBox').onclick = e => guvenli(async () => {
        d = await api('/api/kampus-kimlik/islem', { method: 'POST', body: { islem: 'Geçiş', kod: d.durum.aktif_kod } });
        toast('Turnike geçişi tamamlandı; karekodunuz yenilendi.');
        ciz();
      }, e.currentTarget);
      $('#belgeYazdirBtn').onclick = () => window.print();
    };
    ciz();
  };

  // ================================================================ 4. ÖĞRENCİ — STAJ TAKİP MODÜLÜ
  pages.staj = async el => {
    const yukle = async () => {
      const l = await api('/api/stajlar');
      el.innerHTML = `<div class="grid g2" style="align-items:start">
        <div class="card">
          <h3>${ic('plus')} Yeni Staj Başvurusu</h3>
          <form id="sf"><div class="err hidden" id="se"></div>
            <div class="row2">
              <div class="field"><label>Staj Türü</label><select name="staj_turu"><option>Zorunlu Staj I</option><option>Zorunlu Staj II</option><option>Gönüllü Staj</option></select></div>
              <div class="field"><label>İş Günü Sayısı</label><input type="number" name="gun_sayisi" min="10" max="60" value="20" required></div>
            </div>
            <div class="row2">
              <div class="field"><label>Kurum / Şirket Adı</label><input type="text" name="kurum" required maxlength="120" placeholder="Örn: Anadolu Yazılım A.Ş."></div>
              <div class="field"><label>Şehir</label><input type="text" name="sehir" maxlength="60" placeholder="Örn: İzmir"></div>
            </div>
            <div class="row2">
              <div class="field"><label>Başlangıç Tarihi</label><input type="date" name="baslangic" required value="2027-07-05"></div>
              <div class="field"><label>Bitiş Tarihi</label><input type="date" name="bitis" required value="2027-08-02"></div>
            </div>
            <div class="field"><label>Staj Konusu ve Kapsamı</label><textarea name="konu" required maxlength="600" placeholder="Çalışılacak alan ve görevler..."></textarea></div>
            <button class="btn sm">Başvuruyu Gönder</button>
          </form>
        </div>

        <div class="card">
          <div class="card-head"><h3>${ic('briefcase')} Staj Kayıtlarım</h3>${badge(l.length + ' kayıt', 'rose')}</div>
          ${l.length ? l.map(s => `<div class="list-item" style="align-items:flex-start;flex-direction:column;gap:8px">
            <div style="display:flex;justify-content:space-between;gap:10px;width:100%;flex-wrap:wrap;align-items:center">
              <div><b>${esc(s.staj_turu)} — ${esc(s.kurum)}</b> ${s.sehir ? `<span class="small muted">(${esc(s.sehir)})</span>` : ''}</div>
              ${durumBadge(s.durum)}
            </div>
            <div class="small muted">${tarihKisa(s.baslangic)} – ${tarihKisa(s.bitis)} · ${s.gun_sayisi} iş günü · Başvuru: ${tarihKisa(s.tarih)}</div>
            <div class="small">${esc(s.konu)}</div>
            ${s.komisyon_notu ? `<div class="small" style="padding:8px 12px;border-radius:12px;background:var(--lilac-soft);width:100%"><b>Komisyon / Danışman Notu:</b> ${esc(s.komisyon_notu)}</div>` : ''}
            <div class="row-actions" style="width:100%;justify-content:space-between;margin-top:2px">
              <div>${s.defter_adi ? `<button type="button" class="btn soft sm" data-dl="${s.id}">${ic('download')} ${esc(s.defter_adi)}</button>` : '<span class="small muted">Staj defteri henüz yüklenmedi</span>'}</div>
              <button type="button" class="btn sm" data-up="${s.id}" data-ad="${esc(s.kurum)}">${ic('upload')} ${s.defter_adi ? 'Defteri Güncelle' : 'Staj Defteri Yükle'}</button>
            </div>
          </div>`).join('') : empty('briefcase', 'Henüz staj başvurunuz bulunmuyor.')}
        </div>
      </div>`;

      $('#sf').onsubmit = async e => {
        e.preventDefault();
        try {
          await api('/api/stajlar', { method: 'POST', body: formVeri(e.target) });
          toast('Staj başvurunuz oluşturuldu.');
          await yukle();
        } catch (err) { const h = $('#se'); h.textContent = err.message; h.classList.remove('hidden'); }
      };
      $$('[data-dl]', el).forEach(b => b.onclick = () => guvenli(() => apiIndir(`/api/stajlar/${b.dataset.dl}/defter`, 'staj_defteri.pdf'), b));
      $$('[data-up]', el).forEach(b => b.onclick = () => {
        const md = modal(`<h3>${ic('upload')} Staj Defteri Yükle — ${esc(b.dataset.ad)}</h3>
          <form id="df"><div class="err hidden" id="de"></div>
            <div class="field"><label>Staj Defteri (PDF veya DOCX — en fazla 10 MB)</label>
              <div class="file-box"><input type="file" name="dosya" required accept=".pdf,.docx,.doc,.txt"></div></div>
            <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn">Yükle</button></div>
          </form>`);
        md.$('#df').onsubmit = async e => {
          e.preventDefault();
          try {
            await api(`/api/stajlar/${b.dataset.up}/defter`, { method: 'POST', body: new FormData(e.target) });
            md.kapat();
            toast('Staj defteriniz yüklendi.');
            await yukle();
          } catch (err) { const h = md.$('#de'); h.textContent = err.message; h.classList.remove('hidden'); }
        };
      });
    };
    await yukle();
  };

  // ================================================================ 5. PERSONEL — DUYURU (MAIL & SMS)
  pPages['p-duyurular'] = async el => {
    const yukle = async () => {
      const d = await api('/api/personel/duyurular');
      el.innerHTML = `<div class="grid g2" style="align-items:start">
        <div class="card">
          <div class="card-head">
            <h3>${ic('bell')} Yeni Duyuru Yayınla (E-posta & SMS)</h3>
            <div class="row-actions">
              ${badge(d.kanal_durumu?.smtp_aktif ? 'SMTP Aktif' : 'E-posta: Simülasyon', d.kanal_durumu?.smtp_aktif ? 'ok' : 'grey')}
              ${badge(d.kanal_durumu?.sms_aktif ? 'SMS Aktif' : 'SMS: Simülasyon', d.kanal_durumu?.sms_aktif ? 'ok' : 'grey')}
              ${d.yonetici ? `<button type="button" class="btn soft sm" id="ogrIletisimBtn">${ic('users')} Öğrenci E-posta / Tel</button><button type="button" class="btn soft sm" id="kanalAyarBtn">${ic('key')} SMTP & SMS Ayarları</button>` : ''}
            </div>
          </div>
          <form id="duyForm"><div class="err hidden" id="duyErr"></div>
            <div class="field"><label>Hedef Kitle</label>
              <select name="kapsam" id="kapsamSec">
                ${d.yonetici ? '<option value="genel">Tüm Üniversite Öğrencileri (Genel Duyuru)</option>' : ''}
                <option value="ders">Seçili Ders Öğrencileri</option>
              </select>
            </div>
            <div class="field ${d.yonetici ? 'hidden' : ''}" id="dersAlan"><label>Ders</label>
              <select name="ders_id">${d.dersler.map(x => `<option value="${x.id}">${dersSecenek(x)}</option>`).join('')}</select>
            </div>
            <div class="field"><label>Duyuru Başlığı</label><input type="text" name="baslik" required maxlength="140" placeholder="Örn: Final Sınavı Oturma Düzeni"></div>
            <div class="field"><label>Duyuru Metni</label><textarea name="icerik" required maxlength="2000" placeholder="Öğrencilere iletilecek duyuru içeriği..."></textarea></div>
            <div class="field"><label>İletim Kanalları</label>
              <div class="radio-line">
                <label><input type="checkbox" name="mail_gonder" checked> E-posta Gönder</label>
                <label><input type="checkbox" name="sms_gonder" checked> SMS Gönder</label>
              </div>
            </div>
            <button class="btn sm">${ic('send')} Duyuruyu Yayınla ve Gönder</button>
          </form>
        </div>

        <div class="card">
          <div class="card-head"><h3>${ic('list')} Yayınlanan Duyurular</h3>${badge(d.duyurular.length + ' kayıt', 'rose')}</div>
          ${d.duyurular.length ? d.duyurular.slice(0, 15).map(x => `<div class="list-item" style="align-items:flex-start;flex-direction:column;gap:5px">
            <div style="display:flex;justify-content:space-between;gap:8px;width:100%;flex-wrap:wrap">
              <b>${esc(x.baslik)}</b>
              <div class="row-actions">${x.kapsam === 'genel' ? badge('Genel', 'rose') : badge(x.ders_kod || 'Ders', 'info')}
                ${x.mail_gonderildi ? badge('Mail', 'ok') : ''}${x.sms_gonderildi ? badge('SMS', 'ok') : ''}</div>
            </div>
            <div class="small">${esc(x.icerik)}</div>
            <div class="small muted">${x.hedef_sayisi} öğrenciye iletildi · ${tarihSaat(x.tarih)} · ${esc(x.gonderen_ad || '')}</div>
          </div>`).join('') : empty('bell', 'Henüz duyuru yayınlanmadı.')}
        </div>
      </div>

      <div class="card" style="margin-top:20px">
        <div class="card-head"><h3>${ic('mail')} Son E-posta ve SMS Gönderim Kayıtları</h3>${badge(d.iletimler.length + ' kayıt', 'info')}</div>
        ${d.iletimler.length ? `<div class="table-wrap"><table><thead><tr><th>Kanal</th><th>Öğrenci</th><th>Alıcı</th><th>Konu</th><th>Tarih</th><th class="center">Durum</th></tr></thead><tbody>
          ${d.iletimler.slice(0, 25).map(i => `<tr>
            <td>${badge(i.kanal, i.kanal === 'SMS' ? 'info' : 'rose')}</td>
            <td><b>${esc(i.ad)} ${esc(i.soyad)}</b> <span class="small muted">(${esc(i.ogrenci_no)})</span></td>
            <td class="small">${esc(i.alici || i.hedef || '')}</td>
            <td class="small">${esc(i.konu)}</td>
            <td class="small muted" style="white-space:nowrap">${tarihSaat(i.tarih)}</td>
            <td class="center">${badge(i.durum, 'ok')}</td>
          </tr>`).join('')}
        </tbody></table></div>` : empty('mail', 'Henüz iletim kaydı yok.')}
      </div>`;

      const ks = $('#kapsamSec'), da = $('#dersAlan');
      ks.onchange = () => da.classList.toggle('hidden', ks.value !== 'ders');
      $('#ogrIletisimBtn', el)?.addEventListener('click', () => guvenli(async () => {
        const ogrler = await api('/api/personel/ogrenci-iletisim');
        const md = modal(`<h3>${ic('users')} Öğrenci E-posta & Telefon Kayıtları (${ogrler.length})</h3>
          <p class="small muted">Duyuru, sınav notu ve belge onaylarında her öğrencinin burada kayıtlı e-posta adresine ve cep telefonuna otomatik gönderim yapılır. Gerçek adresleri buradan güncelleyebilirsiniz.</p>
          <div class="table-wrap" style="max-height:55vh;overflow-y:auto"><table><thead><tr><th>Öğrenci</th><th>E-posta</th><th>Telefon</th><th class="right">Kaydet</th></tr></thead><tbody>
            ${ogrler.map(o => `<tr data-ioid="${o.id}">
              <td><b>${esc(o.ad)} ${esc(o.soyad)}</b><div class="small muted">${esc(o.ogrenci_no)}</div></td>
              <td><input type="email" data-f="eposta" value="${esc(o.eposta)}" style="min-width:210px;padding:6px 10px"></td>
              <td><input type="tel" data-f="telefon" value="${esc(o.telefon)}" style="min-width:135px;padding:6px 10px"></td>
              <td class="right"><button type="button" class="btn soft sm" data-ikaydet="${o.id}">Kaydet</button></td>
            </tr>`).join('')}
          </tbody></table></div>
          <div class="actions"><button type="button" class="btn sm" data-kapat>Kapat</button></div>`, { wide: true });
        md.$$('[data-ikaydet]').forEach(b => b.onclick = () => guvenli(async () => {
          const tr = b.closest('tr');
          await api('/api/personel/ogrenci-iletisim/' + b.dataset.ikaydet, {
            method: 'PUT',
            body: { eposta: tr.querySelector('[data-f=eposta]').value, telefon: tr.querySelector('[data-f=telefon]').value },
          });
          toast('Öğrenci e-posta ve telefon bilgisi güncellendi.');
        }, b));
      }));
      $('#kanalAyarBtn', el)?.addEventListener('click', () => {
        const k = d.kanal_durumu || {};
        const md = modal(`<h3>${ic('key')} Gerçek E-posta (SMTP) & SMS Ayarları</h3>
          <p class="small muted">Gerçek e-posta göndermek için SMTP bilgilerinizi (ör. Gmail için <b>smtp.gmail.com</b>, port <b>587</b> ve Uygulama Şifresi) ve SMS için sağlayıcı Webhook URL'nizi giriniz. Boş bırakıldığında sistem yerel simülasyon modunda çalışır.</p>
          <form id="kaForm"><div class="err hidden" id="kae"></div>
            <div class="row2">
              <div class="field"><label>SMTP Sunucu (Host)</label><input type="text" name="smtp_host" value="${esc(k.smtp_host || '')}" placeholder="smtp.gmail.com"></div>
              <div class="field"><label>SMTP Port</label><input type="number" name="smtp_port" value="${k.smtp_port || 587}"></div>
            </div>
            <div class="row2">
              <div class="field"><label>SMTP Kullanıcı (E-posta)</label><input type="text" name="smtp_user" value="${esc(k.smtp_user || '')}" placeholder="obs@eyluluni.edu.tr"></div>
              <div class="field"><label>SMTP Uygulama Şifresi ${k.smtp_pass_var ? '(kayıtlı)' : ''}</label><input type="password" name="smtp_pass" placeholder="${k.smtp_pass_var ? 'Değiştirmek için yazın' : 'Uygulama şifresi'}"></div>
            </div>
            <div class="row2">
              <div class="field"><label>Gönderen Adres (From)</label><input type="text" name="smtp_from" value="${esc(k.smtp_from || '')}" placeholder="obs@eyluluni.edu.tr"></div>
              <div class="field"><label>SMS Webhook URL (Netgsm / Twilio / API)</label><input type="url" name="sms_url" value="${esc(k.sms_url || '')}" placeholder="https://sms-api.example.com/send"></div>
            </div>
            <div class="field"><label>SMS API Anahtarı ${k.sms_key_var ? '(kayıtlı)' : ''}</label><input type="password" name="sms_key" placeholder="${k.sms_key_var ? 'Değiştirmek için yazın' : 'Opsiyonel Bearer Token'}"></div>
            <div class="actions"><button type="button" class="btn ghost" data-kapat>Kapat</button><button class="btn">Ayarları Kaydet</button></div>
          </form>
          <hr style="border:0;border-top:1px dashed var(--line);margin:16px 0">
          <form id="ktForm"><div class="small" style="font-weight:700;margin-bottom:8px">Canlı Test Gönderimi</div>
            <div class="row2">
              <div class="field"><label>Test E-posta Adresi</label><input type="email" name="eposta" placeholder="ornek@gmail.com"></div>
              <div class="field"><label>Test Cep Telefonu</label><input type="tel" name="telefon" placeholder="05xx xxx xx xx"></div>
            </div>
            <button class="btn soft sm">${ic('send')} Test E-posta / SMS Gönder</button>
            <div id="ktSonuc" class="small" style="margin-top:8px"></div>
          </form>`, { wide: true });
        md.$('#kaForm').onsubmit = async e => {
          e.preventDefault();
          const v = formVeri(e.target); v.smtp_tls = true;
          try {
            await api('/api/personel/kanal-ayarlari', { method: 'PUT', body: v });
            toast('E-posta / SMS ayarları kaydedildi.');
            md.kapat();
            await yukle();
          } catch (err) { const h = md.$('#kae'); h.textContent = err.message; h.classList.remove('hidden'); }
        };
        md.$('#ktForm').onsubmit = async e => {
          e.preventDefault();
          const v = formVeri(e.target);
          try {
            const r = await api('/api/personel/kanal-test', { method: 'POST', body: v });
            md.$('#ktSonuc').innerHTML = Object.entries(r.sonuc).map(([k_, val]) => `<div><b>${k_.toUpperCase()}:</b> ${esc(val)}</div>`).join('');
          } catch (err) { md.$('#ktSonuc').innerHTML = `<span style="color:var(--red)">${esc(err.message)}</span>`; }
        };
      });
      $('#duyForm').onsubmit = async e => {
        e.preventDefault();
        const fd = new FormData(e.target);
        const body = {
          kapsam: fd.get('kapsam'),
          ders_id: fd.get('ders_id') ? +fd.get('ders_id') : null,
          baslik: String(fd.get('baslik') || '').trim(),
          icerik: String(fd.get('icerik') || '').trim(),
          mail_gonder: fd.get('mail_gonder') !== null,
          sms_gonder: fd.get('sms_gonder') !== null,
        };
        try {
          await api('/api/personel/duyurular', { method: 'POST', body });
          toast('Duyuru yayınlandı; seçili kanallardan (Mail/SMS) öğrencilere iletildi.');
          await yukle();
        } catch (err) { const h = $('#duyErr'); h.textContent = err.message; h.classList.remove('hidden'); }
      };
    };
    await yukle();
  };

  // ================================================================ 6. PERSONEL — AKADEMİSYEN DERS ANALİTİĞİ
  pPages['p-analitik'] = async el => {
    let dersId = null;
    const yukle = async () => {
      const d = await api('/api/personel/analitik' + (dersId ? '?ders_id=' + dersId : ''));
      if (!d.dersler.length) {
        el.innerHTML = `<div class="card">${empty('chart', 'Analitik görüntülenecek yetkili ders bulunamadı.')}</div>`;
        return;
      }
      dersId = d.ders_id;
      const maxS = Math.max(1, ...d.dagilim.map(x => x.sayi));
      const barCls = h => ({ AA: 'hi', BA: 'hi', BB: 'hi', DC: 'lo', DD: 'lo', FD: 'bad', FF: 'bad', DZ: 'bad', KP: 'bad' }[h] || '');

      el.innerHTML = `
      <div class="card" style="margin-bottom:20px">
        <div class="card-head" style="margin-bottom:0">
          <div><h3 style="margin:0">${ic('chart')} Akademisyen Ders Analitiği</h3>
            <div class="small muted">${esc(d.ders.kod)} — ${esc(d.ders.ad)} · ${esc(d.ders.hoca)}</div></div>
          <select id="anaDers" style="width:auto;min-width:250px;max-width:100%">${d.dersler.map(x => `<option value="${x.id}" ${x.id === dersId ? 'selected' : ''}>${dersSecenek(x)}</option>`).join('')}</select>
        </div>
      </div>

      <div class="grid g4" style="margin-bottom:20px">
        <div class="card stat"><div class="ic-wrap" style="background:var(--rose-soft)">${ic('users')}</div><div><div class="val">${d.ogrenci_sayisi}</div><div class="lbl">Kayıtlı Öğrenci</div></div></div>
        <div class="card stat"><div class="ic-wrap" style="background:var(--lilac-soft)">${ic('award')}</div><div><div class="val">${d.vize_ort !== null ? sayi(d.vize_ort, 1) : '—'}</div><div class="lbl">Vize Ortalaması</div></div></div>
        <div class="card stat"><div class="ic-wrap" style="background:var(--amber)">${ic('award')}</div><div><div class="val">${d.final_ort !== null ? sayi(d.final_ort, 1) : '—'}</div><div class="lbl">Final Ortalaması</div></div></div>
        <div class="card stat"><div class="ic-wrap" style="background:var(--mint)">${ic('checkCircle')}</div><div><div class="val">%${d.basari_orani}</div><div class="lbl">Başarı Oranı</div></div></div>
      </div>

      <div class="grid g2" style="align-items:start">
        <div class="card">
          <div class="card-head"><h3>${ic('chart')} Harf Notu Dağılım Grafiği</h3>${d.tahmini_not ? badge('Vize Bazlı Tahmini', 'info') : badge('Kesinleşmiş', 'ok')}</div>
          <div class="bar-chart">
            ${d.dagilim.map(x => {
              const h = x.sayi ? Math.max(12, Math.round((x.sayi / maxS) * 100)) : 4;
              return `<div class="bar-col">
                <div class="bar-val">${x.sayi}</div>
                <div class="bar-track"><div class="bar-fill ${barCls(x.harf)}" style="height:${h}%"></div></div>
                <div class="bar-lbl">${esc(x.harf)}</div>
              </div>`;
            }).join('')}
          </div>
        </div>

        <div class="card">
          <div class="card-head"><h3>${ic('alert')} Devamsızlıktan Kalma Riskindeki Öğrenciler</h3>${badge(d.devamsizlik_risk.length + ' öğrenci', d.devamsizlik_risk.length ? 'bad' : 'ok')}</div>
          <p class="small muted" style="margin-top:-6px">Devamsızlık sınırının %50 ve üzerine ulaşan öğrenciler otomatik olarak izlenir.</p>
          ${d.devamsizlik_risk.length ? `<div class="table-wrap"><table><thead><tr><th>Öğrenci</th><th class="center">Devamsızlık</th><th>Oran</th><th class="right">Durum</th></tr></thead><tbody>
            ${d.devamsizlik_risk.map(r => `<tr>
              <td><div class="stu-cell">${ogrFotoBtn(r.ogrenci_id, r.foto, r.ad + ' ' + r.soyad)}<div><b>${esc(r.ad)} ${esc(r.soyad)}</b><div class="small muted">${esc(r.ogrenci_no)}</div></div></div></td>
              <td class="center"><b>${r.devamsiz_saat}</b> / ${r.limit} saat</td>
              <td style="min-width:100px"><div class="progress"><i style="width:${Math.min(100, r.oran)}%;background:${r.oran >= 75 ? 'var(--red)' : ''}"></i></div><div class="small muted">%${r.oran}</div></td>
              <td class="right">${durumBadge(r.durum)}</td>
            </tr>`).join('')}
          </tbody></table></div>` : empty('checkCircle', 'Bu derste devamsızlık riskinde öğrenci bulunmuyor.')}
        </div>
      </div>`;

      $('#anaDers').onchange = e => { dersId = +e.target.value; yukle(); };
    };
    await yukle();
  };

  // ================================================================ 7. PERSONEL — NOT İTİRAZLARI / BÜTÜNLEME
  pPages['p-itirazlar'] = async el => {
    const yukle = async () => {
      const l = await api('/api/personel/itirazlar');
      const bek = l.filter(x => x.durum === 'İnceleniyor').length;
      el.innerHTML = `<div class="card">
        <div class="card-head"><h3>${ic('alert')} Not İtiraz ve Bütünleme Talepleri</h3>${badge(bek + ' inceleniyor', bek ? 'warn' : 'ok')}</div>
        ${l.length ? l.map(i => `<div class="list-item" style="align-items:flex-start">
          ${ogrFotoBtn(i.ogrenci_id, i.foto, i.ad + ' ' + i.soyad, 'md')}
          <div style="flex:1;min-width:0">
            <div><b>${esc(i.kod)} · ${esc(i.sinav_turu)}</b> ${badge(i.talep_turu, 'info')} ${durumBadge(i.durum)}</div>
            <div class="small muted">${esc(i.ad)} ${esc(i.soyad)} (${esc(i.ogrenci_no)}) · Mevcut Puan: <b>${i.mevcut_puan ?? '—'}</b> · ${tarih(i.tarih)}</div>
            <div class="small" style="margin-top:4px">${esc(i.aciklama)}</div>
            ${i.yanit ? `<div class="small" style="margin-top:6px;padding:8px 12px;border-radius:12px;background:var(--lilac-soft)"><b>Yanıt:</b> ${esc(i.yanit)}${i.yeni_puan !== null ? ` · <b>Yeni Puan: ${i.yeni_puan}</b>` : ''}</div>` : ''}
          </div>
          ${i.durum === 'İnceleniyor' ? `<div class="row-actions">
            <button type="button" class="btn sm" data-it="${i.id}" data-dr="Kabul Edildi" data-p="${i.mevcut_puan ?? ''}" data-ad="${esc(i.ad + ' ' + i.soyad + ' — ' + i.kod)}">Kabul Et</button>
            <button type="button" class="btn danger sm" data-it="${i.id}" data-dr="Reddedildi" data-p="" data-ad="${esc(i.ad + ' ' + i.soyad + ' — ' + i.kod)}">Reddet</button>
          </div>` : ''}
        </div>`).join('') : empty('alert', 'Yetkili derslerinizde not itiraz talebi bulunmuyor.')}
      </div>`;

      $$('[data-it]', el).forEach(b => b.onclick = () => {
        const kabul = b.dataset.dr === 'Kabul Edildi';
        const md = modal(`<h3>${kabul ? 'İtirazı Kabul Et' : 'İtirazı Reddet'}</h3><p class="small muted">${esc(b.dataset.ad)}</p>
          <form id="itf"><div class="err hidden" id="ite"></div>
            ${kabul ? `<div class="field"><label>Güncellenen Yeni Sınav Puanı (0-100, opsiyonel)</label><input type="number" name="yeni_puan" min="0" max="100" step="0.5" value="${esc(b.dataset.p)}" placeholder="Değişiklik varsa yeni puan"></div>` : ''}
            <div class="field"><label>Değerlendirme Yanıtı</label><textarea name="yanit" maxlength="600" placeholder="${kabul ? 'Kağıt tekrar incelenmiş ve puan güncellenmiştir.' : 'İnceleme sonucunda puan değişikliğine gerek görülmemiştir.'}"></textarea></div>
            <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn ${kabul ? '' : 'danger'}">${kabul ? 'Kabul Et ve Kaydet' : 'Reddet'}</button></div>
          </form>`);
        md.$('#itf').onsubmit = async e => {
          e.preventDefault();
          const v = formVeri(e.target); v.durum = b.dataset.dr;
          try {
            await api('/api/personel/itirazlar/' + b.dataset.it, { method: 'PUT', body: v });
            md.kapat();
            toast('İtiraz kararı kaydedildi ve öğrenciye bildirim gönderildi.');
            await yukle();
          } catch (err) { const h = md.$('#ite'); h.textContent = err.message; h.classList.remove('hidden'); }
        };
      });
    };
    await yukle();
  };

  // ================================================================ 8. PERSONEL — DERS SEÇİMİ ONAYLARI
  pPages['p-ders-secimi'] = async el => {
    const yukle = async () => {
      const resp = await api('/api/personel/ders-secimi');
      const l = resp.secimler || [];
      const ay = resp.donem_ayar || { kayit_acik: false, kayit_baslangic: '2027-02-08', kayit_bitis: '2027-02-14' };
      const bek = l.filter(x => x.durum === 'Onay Bekliyor').length;
      el.innerHTML = `${resp.yonetici ? `<div class="card" style="margin-bottom:20px">
        <div class="card-head">
          <div><h3 style="margin:0">${ic('calendar')} Ders Seçimi (Kayıt Dönemi) Kontrolü</h3>
            <div class="small muted">Ders seçimi öğrencilere yalnızca kayıt dönemi açıkken açılır.</div></div>
          ${badge(ay.kayit_acik ? 'Açık' : 'Kapalı', ay.kayit_acik ? 'ok' : 'bad')}
        </div>
        <form id="donemForm" class="row-actions" style="gap:12px">
          <label class="small" style="margin:0">Başlangıç <input type="date" name="kayit_baslangic" value="${esc(ay.kayit_baslangic)}" style="width:auto;margin-left:6px"></label>
          <label class="small" style="margin:0">Bitiş <input type="date" name="kayit_bitis" value="${esc(ay.kayit_bitis)}" style="width:auto;margin-left:6px"></label>
          <button type="button" class="btn ${ay.kayit_acik ? 'danger' : ''} sm" id="donemToggleBtn">${ay.kayit_acik ? 'Kayıt Dönemini Kapat' : 'Kayıt Dönemini Aç'}</button>
        </form>
      </div>` : ''}
      <div class="card">
        <div class="card-head"><h3>${ic('plus')} Öğrenci Ders Seçimi Onayları</h3>${badge(bek + ' onay bekliyor', bek ? 'warn' : 'ok')}</div>
        ${l.length ? l.map(s => `<div class="list-item" style="align-items:flex-start">
          ${ogrFotoBtn(s.ogrenci_id, s.foto, s.ad + ' ' + s.soyad, 'md')}
          <div style="flex:1;min-width:0">
            <div><b>${esc(s.ad)} ${esc(s.soyad)}</b> <span class="small muted">(${esc(s.ogrenci_no)})</span> · ${durumBadge(s.durum)} ${badge(s.toplam_akts + ' AKTS', 'rose')}</div>
            <div class="small muted">${esc(s.donem_adi)} · Gönderim: ${tarih(s.tarih)}</div>
            <div class="chips" style="margin-top:8px">${s.dersler.map(x => `<span class="badge ${x.alttan ? 'b-warn' : 'b-grey'}">${esc(x.kod)} · ${esc(x.ad)} (${x.akts} AKTS)${x.alttan ? ' [Alttan]' : ''}</span>`).join('')}</div>
            ${s.danisman_notu ? `<div class="small" style="margin-top:6px;padding:8px 12px;border-radius:12px;background:var(--lilac-soft)"><b>Danışman Notu:</b> ${esc(s.danisman_notu)}</div>` : ''}
          </div>
          ${s.durum === 'Onay Bekliyor' ? `<div class="row-actions">
            <button type="button" class="btn sm" data-ds="${s.id}" data-dr="Onaylandı" data-ad="${esc(s.ad + ' ' + s.soyad)}">Onayla</button>
            <button type="button" class="btn danger sm" data-ds="${s.id}" data-dr="Reddedildi" data-ad="${esc(s.ad + ' ' + s.soyad)}">Reddet</button>
          </div>` : ''}
        </div>`).join('') : empty('plus', 'Onay bekleyen ders seçimi bulunmuyor.')}
      </div>`;

      $('#donemToggleBtn', el)?.addEventListener('click', () => guvenli(async () => {
        const f = formVeri($('#donemForm', el));
        await api('/api/personel/ders-secimi/donem', {
          method: 'PUT',
          body: { kayit_acik: !ay.kayit_acik, kayit_baslangic: f.kayit_baslangic, kayit_bitis: f.kayit_bitis },
        });
        toast(!ay.kayit_acik ? 'Ders seçimi kayıt dönemi açıldı.' : 'Ders seçimi kayıt dönemi kapatıldı.');
        await yukle();
      }, $('#donemToggleBtn', el)));

      $$('[data-ds]', el).forEach(b => b.onclick = () => {
        const onay = b.dataset.dr === 'Onaylandı';
        const md = modal(`<h3>${onay ? 'Ders Seçimini Onayla' : 'Ders Seçimini Reddet'}</h3><p class="small muted">${esc(b.dataset.ad)}</p>
          <form id="dsf"><div class="err hidden" id="dse"></div>
            <div class="field"><label>Danışman Notu</label><textarea name="danisman_notu" maxlength="500" placeholder="${onay ? 'Ders programınız uygundur, başarılar dilerim.' : 'Düzenleme gerektiren hususlar...'}"></textarea></div>
            <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn ${onay ? '' : 'danger'}">${onay ? 'Onayla' : 'Reddet'}</button></div>
          </form>`);
        md.$('#dsf').onsubmit = async e => {
          e.preventDefault();
          const v = formVeri(e.target); v.durum = b.dataset.dr;
          try {
            await api('/api/personel/ders-secimi/' + b.dataset.ds, { method: 'PUT', body: v });
            md.kapat();
            toast('Ders seçimi kararı kaydedildi.');
            await yukle();
          } catch (err) { const h = md.$('#dse'); h.textContent = err.message; h.classList.remove('hidden'); }
        };
      });
    };
    await yukle();
  };

  // ================================================================ 9. PERSONEL — STAJ ONAYLARI
  pPages['p-staj'] = async el => {
    const yukle = async () => {
      const l = await api('/api/personel/stajlar');
      el.innerHTML = `<div class="card">
        <div class="card-head"><h3>${ic('briefcase')} Öğrenci Staj Başvuruları ve Defter İnceleme</h3>${badge(l.length + ' kayıt', 'rose')}</div>
        ${l.length ? l.map(s => `<div class="list-item" style="align-items:flex-start">
          ${ogrFotoBtn(s.ogrenci_id, s.foto, s.ad + ' ' + s.soyad, 'md')}
          <div style="flex:1;min-width:0">
            <div><b>${esc(s.ad)} ${esc(s.soyad)}</b> <span class="small muted">(${esc(s.ogrenci_no)})</span> · ${badge(s.staj_turu, 'info')} ${durumBadge(s.durum)}</div>
            <div class="small muted">${esc(s.kurum)}${s.sehir ? ' (' + esc(s.sehir) + ')' : ''} · ${tarihKisa(s.baslangic)} – ${tarihKisa(s.bitis)} (${s.gun_sayisi} gün)</div>
            <div class="small" style="margin-top:4px">${esc(s.konu)}</div>
            ${s.defter_adi ? `<div style="margin-top:6px"><button type="button" class="btn soft sm" data-dl="${s.id}">${ic('download')} ${esc(s.defter_adi)}</button></div>` : ''}
            ${s.komisyon_notu ? `<div class="small" style="margin-top:6px;padding:8px 12px;border-radius:12px;background:var(--lilac-soft)"><b>Not:</b> ${esc(s.komisyon_notu)}</div>` : ''}
          </div>
          <div class="row-actions">
            ${s.durum !== 'Onaylandı' && s.durum !== 'Tamamlandı' ? `<button type="button" class="btn sm" data-st="${s.id}" data-dr="Onaylandı" data-ad="${esc(s.ad + ' ' + s.soyad)}">Onayla</button>` : ''}
            ${s.durum !== 'Tamamlandı' ? `<button type="button" class="btn soft sm" data-st="${s.id}" data-dr="Tamamlandı" data-ad="${esc(s.ad + ' ' + s.soyad)}">Tamamlandı</button>` : ''}
            ${s.durum !== 'Reddedildi' ? `<button type="button" class="btn danger sm" data-st="${s.id}" data-dr="Reddedildi" data-ad="${esc(s.ad + ' ' + s.soyad)}">Reddet</button>` : ''}
          </div>
        </div>`).join('') : empty('briefcase', 'Staj kaydı bulunmuyor.')}
      </div>`;

      $$('[data-dl]', el).forEach(b => b.onclick = () => guvenli(() => apiIndir(`/api/personel/stajlar/${b.dataset.dl}/defter`, 'staj_defteri.pdf'), b));
      $$('[data-st]', el).forEach(b => b.onclick = () => {
        const dr = b.dataset.dr;
        const md = modal(`<h3>Staj Durumu: ${esc(dr)}</h3><p class="small muted">${esc(b.dataset.ad)}</p>
          <form id="stf"><div class="err hidden" id="ste"></div>
            <div class="field"><label>Komisyon / Danışman Notu</label><textarea name="komisyon_notu" maxlength="500" placeholder="Değerlendirme notunuz..."></textarea></div>
            <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn ${dr === 'Reddedildi' ? 'danger' : ''}">Kaydet</button></div>
          </form>`);
        md.$('#stf').onsubmit = async e => {
          e.preventDefault();
          const v = formVeri(e.target); v.durum = dr;
          try {
            await api('/api/personel/stajlar/' + b.dataset.st, { method: 'PUT', body: v });
            md.kapat();
            toast('Staj durumu güncellendi.');
            await yukle();
          } catch (err) { const h = md.$('#ste'); h.textContent = err.message; h.classList.remove('hidden'); }
        };
      });
    };
    await yukle();
  };

  // ================================================================ 10. PERSONEL — KAMPÜS GÜVENLİK (GÜVENLİK DİREKT GEÇİŞ / REKTÖRE GÜN SONU RAPORU)
  pPages['p-guvenlik'] = async el => {
    let secTarih = '';
    const yukle = async () => {
      const d = await api('/api/personel/guvenlik' + (secTarih ? '?tarih=' + encodeURIComponent(secTarih) : ''));
      secTarih = d.rapor_tarihi;

      if (d.mod === 'rapor') {
        el.innerHTML = `
        <div class="card" style="margin-bottom:20px">
          <div class="card-head" style="margin-bottom:0">
            <div><h3 style="margin:0">${ic('shield')} Kampüs Güvenlik — Gün Sonu Raporu</h3>
              <div class="small muted">Acil geçişler doğrudan güvenlik birimi tarafından yapılır; bu ekranda rektörlük ve yönetim için gün sonu özet raporu sunulur.</div></div>
            <div class="row-actions">
              <input type="date" id="raporTarih" value="${esc(secTarih)}" style="width:auto">
              <button type="button" class="btn soft sm no-print" id="raporCsvBtn">${ic('download')} Excel / CSV</button>
              <button type="button" class="btn soft sm no-print" id="raporPrintBtn">${ic('print')} Yazdır</button>
            </div>
          </div>
        </div>
        <div class="grid g4" style="margin-bottom:20px">
          <div class="card stat"><div class="ic-wrap" style="background:var(--rose-soft)">${ic('qr')}</div><div><div class="val">${d.gunluk_toplam}</div><div class="lbl">Günlük Toplam Geçiş</div></div></div>
          <div class="card stat"><div class="ic-wrap" style="background:var(--mint)">${ic('checkCircle')}</div><div><div class="val">${d.gunluk_standart}</div><div class="lbl">Standart Turnike Geçişi</div></div></div>
          <div class="card stat"><div class="ic-wrap" style="background:var(--amber)">${ic('shield')}</div><div><div class="val">${d.gunluk_acil}</div><div class="lbl">Güvenlik Onaylı Acil Geçiş</div></div></div>
          <div class="card stat"><div class="ic-wrap" style="background:var(--red-soft)">${ic('alert')}</div><div><div class="val">${(d.gunluk_sos || []).length}</div><div class="lbl">Günlük SOS Çağrısı</div></div></div>
        </div>
        ${(d.gunluk_sos || []).length ? `<div class="card" style="margin-bottom:20px">
          <div class="card-head"><h3>${ic('alert')} ${tarih(secTarih)} — Acil Yardım (SOS) Raporu</h3>${badge(d.gunluk_sos.length + ' çağrı', 'bad')}</div>
          <div class="table-wrap"><table><thead><tr><th>Öğrenci</th><th>Konum</th><th>Açıklama</th><th>Müdahale</th><th>Durum</th></tr></thead><tbody>
            ${d.gunluk_sos.map(s => `<tr>
              <td><div class="stu-cell">${ogrFotoBtn(s.ogrenci_id, s.foto, s.ad + ' ' + s.soyad)}<div><b>${esc(s.ad)} ${esc(s.soyad)}</b><div class="small muted">${esc(s.ogrenci_no)} · ${tarihSaat(s.tarih)}</div></div></div></td>
              <td><b>${esc(s.konum)}</b></td>
              <td class="small">${esc(s.aciklama)}</td>
              <td class="small">${esc(s.mudahale_eden || 'Bekleniyor')}${s.mudahale_notu ? '<div class="muted">' + esc(s.mudahale_notu) + '</div>' : ''}</td>
              <td>${durumBadge(s.durum)}</td>
            </tr>`).join('')}
          </tbody></table></div>
        </div>` : ''}
        <div class="card">
          <div class="card-head"><h3>${ic('clock')} ${tarih(secTarih)} — Gün Sonu Turnike ve Acil Geçiş Kayıtları</h3>${badge(d.gunluk_hareketler.length + ' kayıt', 'info')}</div>
          ${d.gunluk_hareketler.length ? `<div class="table-wrap"><table><thead><tr><th>Öğrenci</th><th>Geçiş Türü</th><th>İşlemi Yapan</th><th>Saat</th><th>Açıklama</th></tr></thead><tbody>
            ${d.gunluk_hareketler.map(h => `<tr>
              <td><div class="stu-cell">${ogrFotoBtn(h.ogrenci_id, h.foto, h.ad + ' ' + h.soyad)}<div><b>${esc(h.ad)} ${esc(h.soyad)}</b><div class="small muted">${esc(h.ogrenci_no)}</div></div></div></td>
              <td>${h.guvenlik_onayi ? badge('Güvenlik Acil Geçiş', 'warn') : badge('Turnike Geçişi', 'info')}</td>
              <td class="small">${esc(h.islem_yapan || (h.guvenlik_onayi ? 'Güvenlik Birimi' : 'Otomatik Turnike'))}</td>
              <td class="small muted" style="white-space:nowrap">${tarihSaat(h.tarih)}</td>
              <td class="small">${esc(h.guvenlik_notu || 'Standart turnike geçişi')}</td>
            </tr>`).join('')}
          </tbody></table></div>` : empty('clock', 'Seçilen tarih için turnike hareketi bulunmuyor.')}
        </div>`;
        $('#raporTarih', el).onchange = e => { secTarih = e.target.value; yukle(); };
        $('#raporCsvBtn', el).onclick = e => guvenli(() => apiIndir('/api/personel/guvenlik/disa-aktar?tarih=' + encodeURIComponent(secTarih), `guvenlik_gun_sonu_${secTarih}.csv`), e.currentTarget);
        $('#raporPrintBtn', el).onclick = () => window.print();
        return;
      }

      // Güvenlik görevlisi ekranı: sade ve yalnızca Ad Soyad + Öğrenci No ile geçiş izni + SOS müdahale
      const aktifSos = (d.sos_cagrilari || []).filter(s => s.durum === 'Aktif');
      el.innerHTML = `
      ${(d.sos_cagrilari || []).length ? `<div class="card" style="margin-bottom:20px;border-color:${aktifSos.length ? 'var(--red)' : 'var(--card-border)'}">
        <div class="card-head"><h3>${ic('alert')} Kampüs Acil Yardım (SOS) Çağrıları</h3>${badge(aktifSos.length + ' aktif', aktifSos.length ? 'bad' : 'ok')}</div>
        <div class="table-wrap"><table><thead><tr><th>Öğrenci</th><th>Konum</th><th>Açıklama</th><th>Durum</th><th class="right">İşlem</th></tr></thead><tbody>
          ${d.sos_cagrilari.map(s => `<tr>
            <td><b>${esc(s.ad)} ${esc(s.soyad)}</b><div class="small muted">${esc(s.ogrenci_no)} · ${tarihSaat(s.tarih)}</div></td>
            <td><b>${esc(s.konum)}</b></td>
            <td class="small">${esc(s.aciklama)}${s.mudahale_notu ? '<div class="muted">' + esc(s.mudahale_notu) + '</div>' : ''}</td>
            <td>${durumBadge(s.durum)}</td>
            <td class="right">${s.durum === 'Aktif' ? `<button type="button" class="btn sm" data-sos="${s.id}" data-konum="${esc(s.konum)}">Müdahale Edildi</button>` : '<span class="small muted">Tamamlandı</span>'}</td>
          </tr>`).join('')}
        </tbody></table></div>
      </div>` : ''}
      <div class="grid g2" style="align-items:start">
        <div class="card">
          <div class="card-head"><h3>${ic('shield')} Turnike Geçiş İşlemi</h3></div>
          <p class="small muted" style="margin-top:-6px">Acil durum veya turnike okuma sorunlarında öğrencinin adını soyadını veya numarasını seçerek kampüs geçiş izni verebilirsiniz. İşlemler gün sonu raporu olarak rektörlüğe iletilir.</p>
          <form id="guvGecisForm"><div class="err hidden" id="gve"></div>
            <div class="field"><label>Öğrenci (Ad Soyad / Öğrenci Numarası)</label>
              <select name="ogrenci_id" required>
                <option value="">Öğrenci seçiniz...</option>
                ${(d.ogrenciler || []).map(o => `<option value="${o.ogrenci_id}">${esc(o.ad)} ${esc(o.soyad)} — ${esc(o.ogrenci_no)}</option>`).join('')}
              </select>
            </div>
            <div class="field"><label>Geçiş Gerekçesi</label>
              <select name="gerekce_secim" id="gerekceSecim" required>
                <option value="Turnike karekod okuma arızası">Turnike karekod okuma arızası</option>
                <option value="Telefon şarjı bitik / cihaz erişimi yok">Telefon şarjı bitik / cihaz erişimi yok</option>
                <option value="Acil sağlık / revir geçişi">Acil sağlık / revir geçişi</option>
                <option value="Kimlik / kart unutulması">Kimlik / kart unutulması</option>
                <option value="Diğer">Diğer</option>
              </select>
            </div>
            <div class="field hidden" id="digerAlan"><label>Diğer Açıklama</label>
              <input type="text" name="diger_aciklama" id="digerInput" maxlength="300" placeholder="Geçiş gerekçesini yazınız...">
            </div>
            <button class="btn sm">${ic('checkCircle')} Geçiş İzni Ver</button>
          </form>
        </div>

        <div class="card">
          <div class="card-head"><h3>${ic('clock')} Bugünkü Turnike Geçişleri</h3>${badge((d.hareketler || []).length + ' kayıt', 'grey')}</div>
          ${(d.hareketler || []).length ? `<div class="table-wrap"><table><thead><tr><th>Öğrenci</th><th>Saat</th><th>Açıklama</th></tr></thead><tbody>
            ${d.hareketler.map(h => `<tr>
              <td><b>${esc(h.ad)} ${esc(h.soyad)}</b><div class="small muted">${esc(h.ogrenci_no)}</div></td>
              <td class="small muted" style="white-space:nowrap">${tarihSaat(h.tarih)}</td>
              <td class="small">${h.guvenlik_onayi ? badge('Güvenlik İzni', 'warn') + ' ' : ''}${esc(h.guvenlik_notu || 'Standart turnike geçişi')}</td>
            </tr>`).join('')}
          </tbody></table></div>` : empty('qr', 'Bugün henüz turnike geçişi bulunmuyor.')}
        </div>
      </div>`;

      $$('[data-sos]', el).forEach(b => b.onclick = () => guvenli(async () => {
        await api('/api/personel/guvenlik/sos/' + b.dataset.sos, {
          method: 'PUT',
          body: { durum: 'Müdahale Edildi', mudahale_notu: `${b.dataset.konum} konumuna güvenlik ekibi yönlendirildi ve destek sağlandı.` },
        });
        toast('SOS çağrısına müdahale kaydedildi.');
        await yukle();
      }, b));

      const gSec = $('#gerekceSecim', el), dAlan = $('#digerAlan', el), dIn = $('#digerInput', el);
      gSec.onchange = () => {
        const diger = gSec.value === 'Diğer';
        dAlan.classList.toggle('hidden', !diger);
        dIn.required = diger;
        if (diger) dIn.focus();
      };
      $('#guvGecisForm', el).onsubmit = async e => {
        e.preventDefault();
        const v = formVeri(e.target);
        const notMetin = v.gerekce_secim === 'Diğer' ? (v.diger_aciklama || '').trim() : v.gerekce_secim;
        if (!notMetin) {
          const h = $('#gve', el); h.textContent = 'Lütfen geçiş gerekçesini yazınız.'; h.classList.remove('hidden'); return;
        }
        try {
          await api('/api/personel/guvenlik/gecis', { method: 'POST', body: { ogrenci_id: +v.ogrenci_id, guvenlik_notu: notMetin } });
          toast('Geçiş izni kaydedildi ve öğrencinin karekodu yenilendi.');
          await yukle();
        } catch (err) { const h = $('#gve', el); h.textContent = err.message; h.classList.remove('hidden'); }
      };
    };
    await yukle();
  };

  // ================================================================ 11. ÖĞRENCİ — E-İMZALI BELGELER
  pages['e-imzali-belgeler'] = async el => {
    const belgeGoster = async bid => {
      const det = await api('/api/e-imzali-belgeler/' + bid);
      const b = det.belge, o = det.ogrenci;
      const md = modal(`<div class="doc" style="padding:10px 4px;box-shadow:none;border:0">
        <div class="doc-head">
          <div class="doc-head-row">
            <div class="doc-title" style="text-align:left">
              <div class="small muted" style="font-weight:700">T.C. EYLÜL ÜNİVERSİTESİ REKTÖRLÜĞÜ</div>
              <h2 style="font-size:20px;margin:2px 0">${esc(b.belge_turu.toUpperCase())}</h2>
              <div class="small muted">Doğrulama Kodu: <b>${esc(b.dogrulama_kodu)}</b> · Düzenleme: ${tarihSaat(b.tarih)}</div>
            </div>
            <img class="doc-photo" src="${esc(o.foto)}" alt="${esc(o.ad + ' ' + o.soyad)}">
          </div>
        </div>
        <dl class="kv" style="margin-bottom:14px">
          <dt>Adı Soyadı</dt><dd><b>${esc(o.ad)} ${esc(o.soyad)}</b></dd>
          <dt>T.C. Kimlik No</dt><dd>${esc(o.tc_maskeli)}</dd>
          <dt>Öğrenci No</dt><dd>${esc(o.ogrenci_no)}</dd>
          <dt>Fakülte / Bölüm</dt><dd>${esc(o.fakulte)} / ${esc(o.bolum)}</dd>
          <dt>Sınıf / Dönem</dt><dd>${o.sinif}. Sınıf · ${esc(det.donem)}</dd>
          <dt>GANO / AKTS</dt><dd>${sayi(o.gano)} · ${o.kazanilan_akts} AKTS</dd>
          <dt>Geçerlilik Tarihi</dt><dd>${tarih(b.gecerlilik_tarihi)}</dd>
        </dl>
        <p style="font-size:14px;line-height:1.65;margin:10px 0">${esc(det.metin)}</p>
        <div class="eimza-seal">
          <div style="width:86px;flex:none">${qrSvg(b.dogrulama_kodu)}</div>
          <div style="flex:1;min-width:200px">
            <div style="font-weight:800;color:var(--rose-dark);font-size:13.5px">5070 SAYILI KANUN GEREĞİNCE ELEKTRONİK OLARAK İMZALANMIŞTIR</div>
            <div class="small" style="margin-top:4px"><b>İmzalayan:</b> ${esc(b.imzalayan)}</div>
            <div class="small muted" style="font-family:ui-monospace,monospace;margin-top:2px;word-break:break-all">${esc(b.imza_ozeti)}</div>
            <div class="small muted" style="margin-top:2px">Doğrulama Kodu: <b>${esc(b.dogrulama_kodu)}</b></div>
          </div>
        </div>
      </div>
      <div class="actions no-print">
        <button type="button" class="btn soft sm" id="eimzaPrintBtn">${ic('print')} Yazdır / PDF Kaydet</button>
        <button type="button" class="btn sm" data-kapat>Kapat</button>
      </div>`, { wide: true });
      md.$('#eimzaPrintBtn').onclick = () => window.print();
    };

    const yukle = async () => {
      const d = await api('/api/e-imzali-belgeler');
      el.innerHTML = `<div class="grid g2" style="align-items:start;margin-bottom:20px">
        <div class="card">
          <h3>${ic('plus')} E-İmzalı Belge Talep Et</h3>
          <p class="small muted" style="margin-top:-6px">Talep ettiğiniz belge önce Rektörlük onayından geçer; onaylandıktan sonra 5070 sayılı kanun kapsamında elektronik olarak imzalanıp indirmeye açılır.</p>
          <form id="ebForm"><div class="err hidden" id="ebe"></div>
            <div class="field"><label>Belge Türü</label>
              <select name="belge_turu">${d.turler.map(t => `<option value="${esc(t)}">${esc(t)}</option>`).join('')}</select>
            </div>
            <div class="field"><label>Kullanım Amacı (isteğe bağlı)</label>
              <input type="text" name="aciklama" maxlength="300" placeholder="Örn: Burs başvurusu / Staj kurumu teslimi">
            </div>
            <button class="btn sm">${ic('send')} Onaya Gönder</button>
          </form>
        </div>

        <div class="card">
          <h3>${ic('shield')} E-İmza Doğrulama</h3>
          <p class="small muted" style="margin-top:-6px">Onaylanıp imzalanmış belge üzerindeki doğrulama kodunu girerek geçerliliğini sorgulayınız.</p>
          <form id="dogForm" style="display:flex;gap:8px;flex-wrap:wrap">
            <input type="text" name="kod" required placeholder="Örn: EIMZA-2026-8F4A21C9" style="flex:1;min-width:190px">
            <button class="btn soft sm">Doğrula</button>
          </form>
          <div id="dogSonuc" style="margin-top:12px"></div>
        </div>
      </div>

      <div class="card">
        <div class="card-head"><h3>${ic('file')} E-İmzalı Belge Taleplerim ve Belgelerim</h3>${badge(d.belgeler.length + ' kayıt', 'rose')}</div>
        ${d.belgeler.length ? `<div class="table-wrap"><table><thead><tr><th>Belge Türü</th><th>Doğrulama / Talep Kodu</th><th>Tarih</th><th class="center">Durum</th><th class="right">İşlem</th></tr></thead><tbody>
          ${d.belgeler.map(b => {
            const imzali = b.durum === 'Geçerli (E-İmzalı)';
            return `<tr>
              <td><b>${esc(b.belge_turu)}</b><div class="small muted">${esc(b.imzalayan)}${b.aciklama ? ' · ' + esc(b.aciklama) : ''}</div></td>
              <td class="small" style="font-family:ui-monospace,monospace;white-space:nowrap">${esc(b.dogrulama_kodu)}</td>
              <td class="small muted" style="white-space:nowrap">${tarihSaat(b.tarih)}${b.gecerlilik_tarihi ? '<br>Geçerlilik: ' + tarihKisa(b.gecerlilik_tarihi) : ''}</td>
              <td class="center">${imzali ? badge(b.durum, 'ok') : durumBadge(b.durum)}</td>
              <td class="right">${imzali ? `<button type="button" class="btn soft sm" style="white-space:nowrap" data-eb="${b.id}">${ic('eye')} Görüntüle / PDF</button>` : `<span class="small muted">${b.durum === 'Onay Bekliyor' ? 'Onay bekleniyor' : 'İmzalanmadı'}</span>`}</td>
            </tr>`;
          }).join('')}
        </tbody></table></div>` : empty('file', 'Henüz e-imzalı belge talebiniz bulunmuyor.')}
      </div>`;

      $('#ebForm', el).onsubmit = async e => {
        e.preventDefault();
        try {
          await api('/api/e-imzali-belgeler', { method: 'POST', body: formVeri(e.target) });
          toast('E-imzalı belge talebiniz Rektörlük onayına gönderildi.');
          await yukle();
        } catch (err) { const h = $('#ebe', el); h.textContent = err.message; h.classList.remove('hidden'); }
      };
      $('#dogForm', el).onsubmit = async e => {
        e.preventDefault();
        const kod = formVeri(e.target).kod;
        try {
          const r = await api('/api/e-imzali-belgeler/dogrula?kod=' + encodeURIComponent(kod));
          $('#dogSonuc', el).innerHTML = r.gecerli
            ? `<div style="padding:10px 14px;border-radius:14px;background:var(--mint);color:var(--mint-dark)" class="small"><b>Doğrulandı:</b> ${esc(r.belge_turu)} · Sahip: ${esc(r.sahip)} · Geçerlilik: ${tarih(r.gecerlilik_tarihi)}</div>`
            : `<div class="err" style="margin:0">${esc(r.mesaj)}</div>`;
        } catch (err) { $('#dogSonuc', el).innerHTML = `<div class="err" style="margin:0">${esc(err.message)}</div>`; }
      };
      $$('[data-eb]', el).forEach(b => b.onclick = () => guvenli(() => belgeGoster(b.dataset.eb), b));
    };
    await yukle();
  };

  // ================================================================ 12. PERSONEL (REKTÖR) — E-İMZALI BELGE ONAY & İMZALAMA
  pPages['p-belgeler'] = async el => {
    const yukle = async () => {
      const l = await api('/api/personel/belgeler');
      const bek = l.filter(x => x.durum === 'Onay Bekliyor').length;
      el.innerHTML = `<div class="card">
        <div class="card-head"><h3>${ic('file')} E-İmzalı Belge Talepleri ve Onay</h3>${badge(bek + ' onay bekliyor', bek ? 'warn' : 'ok')}</div>
        <p class="small muted" style="margin-top:-6px">Öğrenci belge talepleri onaylandığında 5070 sayılı kanun kapsamında otomatik elektronik imza, SHA-256 özet ve doğrulama kodu üretilir; öğrenciye SMS ve E-posta ile bildirilir.</p>
        ${l.length ? `<div class="table-wrap"><table><thead><tr><th>Öğrenci</th><th>Belge Türü</th><th>Kod</th><th>Tarih</th><th class="center">Durum</th><th class="right">İşlem</th></tr></thead><tbody>
          ${l.map(b => {
            const imzali = b.durum === 'Geçerli (E-İmzalı)';
            return `<tr>
              <td><div class="stu-cell">${ogrFotoBtn(b.ogrenci_id, b.foto, b.ad + ' ' + b.soyad)}<div><b>${esc(b.ad)} ${esc(b.soyad)}</b><div class="small muted">${esc(b.ogrenci_no)}</div></div></div></td>
              <td><b>${esc(b.belge_turu)}</b>${b.aciklama ? `<div class="small muted">${esc(b.aciklama)}</div>` : ''}${b.imza_ozeti ? `<div class="small muted" style="font-family:ui-monospace,monospace;word-break:break-all;font-size:11px">${esc(b.imza_ozeti)}</div>` : ''}</td>
              <td class="small" style="font-family:ui-monospace,monospace;white-space:nowrap">${esc(b.dogrulama_kodu)}</td>
              <td class="small muted" style="white-space:nowrap">${tarihSaat(b.tarih)}${b.gecerlilik_tarihi ? '<br>' + tarihKisa(b.gecerlilik_tarihi) : ''}</td>
              <td class="center">${imzali ? badge(b.durum, 'ok') : durumBadge(b.durum)}</td>
              <td class="right">${b.durum === 'Onay Bekliyor' ? `<div class="row-actions" style="justify-content:flex-end">
                <button type="button" class="btn sm" style="white-space:nowrap" data-ebk="${b.id}" data-kr="Onayla">Onayla ve E-İmzala</button>
                <button type="button" class="btn danger sm" data-ebk="${b.id}" data-kr="Reddet" data-ad="${esc(b.ad + ' ' + b.soyad + ' — ' + b.belge_turu)}">Reddet</button>
              </div>` : '<span class="small muted">Sonuçlandı</span>'}</td>
            </tr>`;
          }).join('')}
        </tbody></table></div>` : empty('file', 'Henüz e-imzalı belge talebi bulunmuyor.')}
      </div>`;

      $$('[data-ebk]', el).forEach(b => b.onclick = () => {
        if (b.dataset.kr === 'Onayla') {
          guvenli(async () => {
            await api('/api/personel/belgeler/' + b.dataset.ebk, { method: 'PUT', body: { durum: 'Onayla' } });
            toast('Belge onaylandı ve elektronik olarak imzalandı; öğrenciye SMS ve E-posta gönderildi.');
            await yukle();
          }, b);
        } else {
          const md = modal(`<h3>Belge Talebini Reddet</h3><p class="small muted">${esc(b.dataset.ad)}</p>
            <form id="rf"><div class="err hidden" id="re"></div>
              <div class="field"><label>Red Gerekçesi</label><textarea name="aciklama" required maxlength="300" placeholder="Örn: İlgili dönem kaydı tamamlanmamıştır."></textarea></div>
              <div class="actions"><button type="button" class="btn ghost" data-kapat>Vazgeç</button><button class="btn danger">Reddet</button></div>
            </form>`);
          md.$('#rf').onsubmit = async e => {
            e.preventDefault();
            try {
              await api('/api/personel/belgeler/' + b.dataset.ebk, { method: 'PUT', body: { durum: 'Reddet', aciklama: formVeri(e.target).aciklama } });
              md.kapat();
              toast('Belge talebi reddedildi.');
              await yukle();
            } catch (err) { const h = md.$('#re'); h.textContent = err.message; h.classList.remove('hidden'); }
          };
        }
      });
    };
    await yukle();
  };

  // ================================================================ 13. ÖĞRENCİ — AKADEMİK TAKVİM, YEMEKHANE (BAKİYE + TURNİKE) & RİNG SAATLERİ
  pages['kampus-yasam'] = async el => {
    let [d, yb] = await Promise.all([api('/api/kampus-yasam'), api('/api/yemekhane')]);
    let sekme = 'takvim';
    const katRenk = { 'Sınav': 'bad', 'Kayıt': 'warn', 'Ders': 'info', 'Etkinlik': 'ok' };

    const ciz = () => {
      el.innerHTML = `
      <div class="chips" style="margin-bottom:18px">
        <button type="button" class="chip ${sekme === 'takvim' ? 'active' : ''}" data-ks="takvim">Akademik Takvim (${d.takvim.length})</button>
        <button type="button" class="chip ${sekme === 'yemek' ? 'active' : ''}" data-ks="yemek">Yemekhane & Bakiye (${money(yb.bakiye)})</button>
        <button type="button" class="chip ${sekme === 'ring' ? 'active' : ''}" data-ks="ring">Kampüs Ring Saatleri (${d.ringler.length})</button>
      </div>
      ${sekme === 'takvim' ? `
        <div class="card"><div class="card-head"><h3>${ic('calendar')} 2026–2027 Akademik Takvim</h3>${badge(d.takvim.length + ' tarih', 'rose')}</div>
          <div class="timeline">${d.takvim.map(t => `<div class="tl-item">
            <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center">
              <span class="date">${tarih(t.baslangic)}${t.bitis ? ' – ' + tarih(t.bitis) : ''}</span>
              <div class="row-actions">${badge(t.donem, 'grey')} ${badge(t.kategori, katRenk[t.kategori] || 'info')}</div>
            </div>
            <div style="margin-top:4px"><b>${esc(t.baslik)}</b></div>
            ${t.aciklama ? `<div class="small muted" style="margin-top:3px">${esc(t.aciklama)}</div>` : ''}
          </div>`).join('')}</div>
        </div>
      ` : sekme === 'yemek' ? `
        <div class="grid g2" style="align-items:start;margin-bottom:20px">
          <div class="card">
            <div class="card-head"><h3>${ic('wallet')} Yemekhane Kart Bakiyesi</h3>${badge('Öğün: ' + money(yb.ogun_ucreti), 'info')}</div>
            <div style="font-size:32px;font-family:var(--font-head);font-weight:700;color:var(--rose-dark);margin-bottom:12px">${money(yb.bakiye)}</div>
            <div class="chips" style="margin-bottom:12px">
              ${[50, 100, 250, 500].map(t => `<button type="button" class="chip" data-hizli="${t}">+${t} ₺</button>`).join('')}
            </div>
            <form id="ybForm" style="display:flex;gap:8px;flex-wrap:wrap">
              <input type="number" name="tutar" id="ybTutar" min="10" max="5000" step="5" value="100" required style="flex:1;min-width:130px" placeholder="Tutar (₺)">
              <button class="btn sm">${ic('plus')} Bakiye Yükle</button>
            </form>
            <div class="small muted" style="margin-top:8px">Yüklenen tutar anında yemekhane turnike bakiyenize yansır.</div>
          </div>

          <div class="card" style="display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap">
            <div style="flex:1;min-width:180px">
              <h3 style="margin:0 0 6px">${ic('qr')} Yemekhane Turnike Geçişi</h3>
              <p class="small muted" style="margin:0 0 12px">Yemekhane turnikesinde karekodunuzu okuttuğunuzda <b>${money(yb.ogun_ucreti)}</b> bakiyenizden düşer ve karekodunuz tek kullanımlık olarak otomatik yenilenir.</p>
              <button type="button" class="btn sm" id="yemTurnikeBtn">${ic('qr')} Turnikede Okut (${money(yb.ogun_ucreti)})</button>
            </div>
            <div class="qr-box" style="width:146px;padding:10px">
              <div style="font-size:10px;font-weight:800;color:#46324d;margin-bottom:4px">YEMEKHANE QR</div>
              ${qrSvg(yb.aktif_kod)}
              <div class="qr-code-tag" style="font-size:10px">${esc(yb.aktif_kod)}</div>
            </div>
          </div>
        </div>

        <div class="card" style="margin-bottom:20px">
          <div class="card-head"><h3>${ic('list')} Son Yemekhane Bakiye ve Turnike İşlemleri</h3>${badge(yb.islemler.length + ' işlem', 'grey')}</div>
          ${yb.islemler.length ? `<div class="table-wrap"><table><thead><tr><th>İşlem</th><th>Açıklama</th><th>Tarih</th><th class="right">Tutar</th><th class="right">Kalan Bakiye</th></tr></thead><tbody>
            ${yb.islemler.map(i => `<tr>
              <td>${badge(i.tur, i.tutar >= 0 ? 'ok' : 'info')}</td>
              <td class="small">${esc(i.aciklama)}</td>
              <td class="small muted" style="white-space:nowrap">${tarihSaat(i.tarih)}</td>
              <td class="right" style="font-weight:700;color:${i.tutar >= 0 ? 'var(--mint-dark)' : 'var(--rose-dark)'}">${i.tutar >= 0 ? '+' : ''}${money(i.tutar)}</td>
              <td class="right"><b>${money(i.kalan_bakiye)}</b></td>
            </tr>`).join('')}
          </tbody></table></div>` : empty('wallet', 'Henüz yemekhane işlemi yok.')}
        </div>

        <h3 style="margin:0 0 12px">${ic('calendar')} Haftalık Yemekhane Menüsü</h3>
        <div class="grid g2">${d.yemekhane.map(y => `<div class="card">
          <div class="card-head"><h3 style="margin:0">${esc(y.gun_adi)}</h3>${badge(tarihKisa(y.tarih) + ' · ' + y.kalori + ' kcal', 'rose')}</div>
          <dl class="kv" style="margin:0">
            <dt>Çorba</dt><dd>${esc(y.corba)}</dd>
            <dt>Ana Yemek</dt><dd><b>${esc(y.ana_yemek)}</b></dd>
            <dt>Yardımcı</dt><dd>${esc(y.yardimci)}</dd>
            <dt>Tatlı / İçecek</dt><dd>${esc(y.ek)}</dd>
          </dl>
        </div>`).join('')}</div>
      ` : `
        <div class="grid g2">${d.ringler.map(r => `<div class="card">
          <div class="card-head"><h3 style="margin:0">${ic('clock')} ${esc(r.hat_adi)}</h3>${badge(r.aralik, 'ok')}</div>
          <div class="small" style="margin-bottom:8px"><b>Güzergâh:</b> ${esc(r.guzergah)}</div>
          <div class="small"><b>Çalışma Saatleri:</b> ${esc(r.kalkis_saatleri)}</div>
          ${r.not_ ? `<div class="small muted" style="margin-top:6px">${esc(r.not_)}</div>` : ''}
        </div>`).join('')}</div>
      `}`;
      $$('[data-ks]', el).forEach(b => b.onclick = () => { sekme = b.dataset.ks; ciz(); });
      $$('[data-hizli]', el).forEach(b => b.onclick = () => { $('#ybTutar', el).value = b.dataset.hizli; });
      $('#ybForm', el)?.addEventListener('submit', e => {
        e.preventDefault();
        guvenli(async () => {
          yb = await api('/api/yemekhane/yukle', { method: 'POST', body: { tutar: +$('#ybTutar', el).value } });
          toast('Yemekhane bakiyeniz güncellendi.');
          ciz();
        });
      });
      $('#yemTurnikeBtn', el)?.addEventListener('click', e => guvenli(async () => {
        yb = await api('/api/yemekhane/turnike', { method: 'POST', body: { kod: yb.aktif_kod } });
        toast('Yemekhane turnike geçişi tamamlandı; bakiyenizden düşüldü ve karekod yenilendi.');
        ciz();
      }, e.currentTarget));
    };
    ciz();
  };

  // ================================================================ 14. ÖĞRENCİ — KAMPÜS SAĞLIK / REVİR & PDR
  pages.saglik = async el => {
    const yukle = async () => {
      const d = await api('/api/saglik');
      el.innerHTML = `<div class="grid g2" style="align-items:start;margin-bottom:20px">
        <div class="card">
          <h3>${ic('heart')} Revir & Psikolojik Danışmanlık (PDR) Randevusu</h3>
          <form id="randForm"><div class="err hidden" id="re"></div>
            <div class="field"><label>Sağlık Birimi</label>
              <select name="birim">${d.birimler.map(b => `<option value="${esc(b)}">${esc(b)}</option>`).join('')}</select>
            </div>
            <div class="row2">
              <div class="field"><label>Tarih</label><input type="date" name="tarih" required value="2026-12-23"></div>
              <div class="field"><label>Saat</label>
                <select name="saat"><option>09:30</option><option>10:30</option><option>11:30</option><option>13:30</option><option>14:30</option><option>15:30</option></select>
              </div>
            </div>
            <div class="field"><label>Kısa Not (isteğe bağlı)</label><input type="text" name="not_" maxlength="400" placeholder="Şikayet veya görüşme konusu..."></div>
            <button class="btn sm">${ic('plus')} Randevu Al</button>
          </form>
        </div>

        <div class="card">
          <h3>${ic('upload')} Sağlık Raporu Yükle (Devamsızlığa Otomatik Aktarım)</h3>
          <p class="small muted" style="margin-top:-6px">Yüklediğiniz sağlık raporu onaylandığında rapor tarih aralığındaki tüm ders yoklamalarınız otomatik olarak <b>Raporlu</b> işlenir.</p>
          <form id="rapForm"><div class="err hidden" id="rpe"></div>
            <div class="field"><label>Sağlık Kurumu / Hastane</label><input type="text" name="kurum" required maxlength="140" placeholder="Örn: Eylül Üniversitesi Kampüs Reviri"></div>
            <div class="row2">
              <div class="field"><label>Rapor Başlangıç</label><input type="date" name="baslangic" required value="2026-12-16"></div>
              <div class="field"><label>Rapor Bitiş</label><input type="date" name="bitis" required value="2026-12-17"></div>
            </div>
            <div class="field"><label>Rapor Belgesi (PDF, PNG, JPG — opsiyonel)</label>
              <div class="file-box"><input type="file" name="dosya" accept=".pdf,.png,.jpg,.jpeg,.docx"></div>
            </div>
            <div class="field"><label>Açıklama</label><input type="text" name="aciklama" maxlength="500" placeholder="Rapor özeti..."></div>
            <button class="btn sm">${ic('send')} Raporu Onaya Gönder</button>
          </form>
        </div>
      </div>

      <div class="grid g2" style="align-items:start">
        <div class="card">
          <div class="card-head"><h3>${ic('calendar')} Randevularım</h3>${badge(d.randevular.length + ' kayıt', 'rose')}</div>
          ${d.randevular.length ? d.randevular.map(r => `<div class="list-item" style="align-items:flex-start">
            <div style="flex:1"><b>${esc(r.birim)}</b> ${durumBadge(r.durum)}
              <div class="small muted">${tarih(r.tarih)} · ${esc(r.saat)}</div>
              ${r.not_ ? `<div class="small" style="margin-top:3px">${esc(r.not_)}</div>` : ''}
            </div>
            ${r.durum === 'Onaylandı' ? `<button type="button" class="btn ghost sm" data-riptal="${r.id}">İptal</button>` : ''}
          </div>`).join('') : empty('heart', 'Henüz sağlık randevunuz yok.')}
        </div>

        <div class="card">
          <div class="card-head"><h3>${ic('file')} Sağlık Raporlarım</h3>${badge(d.raporlar.length + ' rapor', 'info')}</div>
          ${d.raporlar.length ? d.raporlar.map(r => `<div class="list-item" style="align-items:flex-start;flex-direction:column;gap:6px">
            <div style="display:flex;justify-content:space-between;width:100%;gap:8px;flex-wrap:wrap">
              <b>${esc(r.kurum)}</b> ${durumBadge(r.durum)}
            </div>
            <div class="small muted">${tarihKisa(r.baslangic)} – ${tarihKisa(r.bitis)}${r.aktarilan_ders ? ' · ' + r.aktarilan_ders + ' ders yoklaması Raporlu işlendi' : ''}</div>
            ${r.aciklama ? `<div class="small">${esc(r.aciklama)}</div>` : ''}
            ${r.yanit ? `<div class="small" style="padding:7px 11px;border-radius:10px;background:var(--lilac-soft);width:100%"><b>Sonuç:</b> ${esc(r.yanit)}</div>` : ''}
            ${r.dosya_adi ? `<button type="button" class="btn soft sm" data-rdl="${r.id}">${ic('download')} ${esc(r.dosya_adi)}</button>` : ''}
          </div>`).join('') : empty('file', 'Henüz yüklenmiş sağlık raporunuz yok.')}
        </div>
      </div>`;

      $('#randForm', el).onsubmit = async e => {
        e.preventDefault();
        try { await api('/api/saglik/randevu', { method: 'POST', body: formVeri(e.target) }); toast('Sağlık randevunuz oluşturuldu.'); await yukle(); }
        catch (err) { const h = $('#re', el); h.textContent = err.message; h.classList.remove('hidden'); }
      };
      $('#rapForm', el).onsubmit = async e => {
        e.preventDefault();
        try { await api('/api/saglik/rapor', { method: 'POST', body: new FormData(e.target) }); toast('Sağlık raporunuz incelemeye gönderildi.'); await yukle(); }
        catch (err) { const h = $('#rpe', el); h.textContent = err.message; h.classList.remove('hidden'); }
      };
      $$('[data-riptal]', el).forEach(b => b.onclick = () => guvenli(async () => {
        await api('/api/saglik/randevu/' + b.dataset.riptal, { method: 'DELETE' });
        toast('Randevu iptal edildi.');
        await yukle();
      }, b));
      $$('[data-rdl]', el).forEach(b => b.onclick = () => guvenli(() => apiIndir(`/api/saglik/rapor/${b.dataset.rdl}/dosya`, 'saglik_raporu.pdf'), b));
    };
    await yukle();
  };

  // ================================================================ 15. PERSONEL (REKTÖR) — SAĞLIK RAPORU ONAY & DEVAMSIZLIK AKTARIMI
  pPages['p-saglik'] = async el => {
    const yukle = async () => {
      const d = await api('/api/personel/saglik');
      const bek = d.raporlar.filter(x => x.durum === 'İnceleniyor').length;
      el.innerHTML = `<div class="card" style="margin-bottom:20px">
        <div class="card-head"><h3>${ic('heart')} Sağlık Raporları & Devamsızlığa Otomatik Aktarım</h3>${badge(bek + ' bekliyor', bek ? 'warn' : 'ok')}</div>
        <p class="small muted" style="margin-top:-6px">Onaylanan sağlık raporları ilgili tarih aralığındaki öğrenci yoklamalarını otomatik olarak <b>Raporlu</b> durumuna günceller.</p>
        ${d.raporlar.length ? d.raporlar.map(r => `<div class="list-item" style="align-items:flex-start">
          ${ogrFotoBtn(r.ogrenci_id, r.foto, r.ad + ' ' + r.soyad, 'md')}
          <div style="flex:1;min-width:0">
            <div><b>${esc(r.ad)} ${esc(r.soyad)}</b> <span class="small muted">(${esc(r.ogrenci_no)})</span> · ${durumBadge(r.durum)}</div>
            <div class="small muted">${esc(r.kurum)} · ${tarihKisa(r.baslangic)} – ${tarihKisa(r.bitis)}${r.aktarilan_ders ? ' · ' + r.aktarilan_ders + ' ders Raporlu aktarıldı' : ''}</div>
            ${r.aciklama ? `<div class="small" style="margin-top:3px">${esc(r.aciklama)}</div>` : ''}
            ${r.dosya_adi ? `<div style="margin-top:6px"><button type="button" class="btn soft sm" data-prdl="${r.id}">${ic('download')} ${esc(r.dosya_adi)}</button></div>` : ''}
          </div>
          ${r.durum === 'İnceleniyor' ? `<div class="row-actions">
            <button type="button" class="btn sm" data-srk="${r.id}" data-dr="Onaylandı">Onayla (Yoklamaya Aktar)</button>
            <button type="button" class="btn danger sm" data-srk="${r.id}" data-dr="Reddedildi">Reddet</button>
          </div>` : ''}
        </div>`).join('') : empty('heart', 'Sağlık raporu kaydı bulunmuyor.')}
      </div>

      <div class="card">
        <div class="card-head"><h3>${ic('calendar')} Revir & PDR Randevuları</h3>${badge(d.randevular.length + ' kayıt', 'info')}</div>
        ${d.randevular.length ? `<div class="table-wrap"><table><thead><tr><th>Öğrenci</th><th>Birim</th><th>Tarih / Saat</th><th>Durum</th></tr></thead><tbody>
          ${d.randevular.map(r => `<tr>
            <td><div class="stu-cell">${ogrFotoBtn(r.ogrenci_id, r.foto, r.ad + ' ' + r.soyad)}<div><b>${esc(r.ad)} ${esc(r.soyad)}</b><div class="small muted">${esc(r.ogrenci_no)}</div></div></div></td>
            <td class="small"><b>${esc(r.birim)}</b>${r.not_ ? '<div class="muted">' + esc(r.not_) + '</div>' : ''}</td>
            <td class="small muted" style="white-space:nowrap">${tarihKisa(r.tarih)} · ${esc(r.saat)}</td>
            <td>${durumBadge(r.durum)}</td>
          </tr>`).join('')}
        </tbody></table></div>` : empty('calendar', 'Randevu kaydı yok.')}
      </div>`;

      $$('[data-prdl]', el).forEach(b => b.onclick = () => guvenli(() => apiIndir(`/api/personel/saglik/rapor/${b.dataset.prdl}/dosya`, 'saglik_raporu.pdf'), b));
      $$('[data-srk]', el).forEach(b => b.onclick = () => guvenli(async () => {
        await api('/api/personel/saglik/rapor/' + b.dataset.srk, { method: 'PUT', body: { durum: b.dataset.dr } });
        toast(b.dataset.dr === 'Onaylandı' ? 'Rapor onaylandı ve yoklamalar otomatik Raporlu işlendi.' : 'Rapor reddedildi.');
        await yukle();
      }, b));
    };
    await yukle();
  };

  // ================================================================ 16. ÖĞRENCİ — ENGELSİZ KAMPÜS & ACİL YARDIM (SOS)
  pages['engelsiz-sos'] = async el => {
    const yukle = async () => {
      const d = await api('/api/engelsiz-sos');
      el.innerHTML = `<div class="grid g2" style="align-items:start;margin-bottom:20px">
        <div class="card" style="border-color:var(--red)">
          <div class="card-head"><h3 style="color:var(--red)">${ic('alert')} Tek Tuşla Acil Yardım (SOS)</h3>${badge('7/24 Güvenlik Hattı', 'bad')}</div>
          <p class="small muted" style="margin-top:-6px">Kampüs içinde acil güvenlik veya sağlık desteğine ihtiyaç duyduğunuzda konumunuzu seçip tek tuşla kampüs güvenlik birimine çağrı gönderebilirsiniz.</p>
          <form id="sosForm">
            <div class="field"><label>Bulunduğunuz Konum</label>
              <select name="konum">${d.konumlar.map(k => `<option value="${esc(k)}">${esc(k)}</option>`).join('')}</select>
            </div>
            <div class="field"><label>Kısa Açıklama (isteğe bağlı)</label>
              <input type="text" name="aciklama" maxlength="300" placeholder="Örn: Acil sağlık desteği / tekerlekli sandalye yardımı">
            </div>
            <button class="btn danger block" style="padding:13px 18px;font-size:15px">${ic('alert')} ACİL YARDIM (SOS) GÖNDER</button>
          </form>
        </div>

        <div class="card">
          <div class="card-head"><h3>${ic('clock')} SOS Çağrı Geçmişim</h3>${badge(d.cagrilar.length + ' çağrı', 'grey')}</div>
          ${d.cagrilar.length ? d.cagrilar.map(c => `<div class="list-item" style="align-items:flex-start;flex-direction:column;gap:4px">
            <div style="display:flex;justify-content:space-between;width:100%;gap:8px;flex-wrap:wrap">
              <b>${esc(c.konum)}</b> ${durumBadge(c.durum)}
            </div>
            <div class="small">${esc(c.aciklama)}</div>
            <div class="small muted">${tarihSaat(c.tarih)}${c.mudahale_notu ? ' · ' + esc(c.mudahale_notu) : ''}</div>
          </div>`).join('') : empty('shield', 'Aktif acil çağrınız bulunmuyor.')}
        </div>
      </div>

      <div class="card">
        <div class="card-head"><h3>${ic('globe')} Engelsiz Kampüs — Erişilebilir Rota Haritası</h3>${badge('Rampa · Asansör · Kılavuz Yol', 'ok')}</div>
        <div style="background:var(--rose-softer);border:1.5px solid var(--line);border-radius:18px;padding:14px;margin-bottom:16px">
          <svg viewBox="0 0 760 220" style="width:100%;height:auto;display:block" role="img" aria-label="Engelsiz Kampüs Rota Haritası">
            <path d="M80 110 L230 60 L410 60 L580 110 L680 110" fill="none" stroke="var(--rose)" stroke-width="5" stroke-dasharray="10 6" stroke-linecap="round"/>
            <path d="M80 110 L230 165 L410 165 L580 110" fill="none" stroke="var(--mint-dark)" stroke-width="5" stroke-linecap="round"/>
            ${[
              [80, 110, 'Ana Kapı', 'Rampa + Ring'],
              [230, 60, 'Rektörlük', 'Asansör'],
              [410, 60, 'Mühendislik', 'Asansör + WC'],
              [230, 165, 'Kampüs Reviri', '7/24 Acil'],
              [410, 165, 'Kütüphane', 'Sesli Pano'],
              [580, 110, 'Yemekhane', 'Düz Zemin'],
              [680, 110, 'Yurtlar', 'Engelsiz Ring'],
            ].map(([x, y, ad, alt]) => `<g>
              <circle cx="${x}" cy="${y}" r="14" fill="var(--surface)" stroke="var(--rose)" stroke-width="4"/>
              <text x="${x}" y="${y - 22}" text-anchor="middle" font-size="12" font-weight="700" fill="var(--ink)">${ad}</text>
              <text x="${x}" y="${y + 28}" text-anchor="middle" font-size="10.5" fill="var(--ink-soft)">${alt}</text>
            </g>`).join('')}
          </svg>
        </div>
        <div class="grid g2">
          ${d.rotalar.map(r => `<div class="list-item" style="align-items:flex-start;flex-direction:column;gap:4px">
            <div style="display:flex;justify-content:space-between;width:100%;gap:8px;flex-wrap:wrap">
              <b>${esc(r.ad)}</b> ${badge(r.mesafe, 'info')}
            </div>
            <div class="small muted">${esc(r.ozellik)}</div>
          </div>`).join('')}
        </div>
      </div>`;

      $('#sosForm', el).onsubmit = e => {
        e.preventDefault();
        guvenli(async () => {
          await api('/api/sos', { method: 'POST', body: formVeri(e.target) });
          toast('Acil yardım (SOS) çağrınız kampüs güvenlik birimine iletildi!');
          await yukle();
        });
      };
    };
    await yukle();
  };

  // Uygulamayı tüm sayfalar kaydedildikten sonra başlat
  baslat();
})();
