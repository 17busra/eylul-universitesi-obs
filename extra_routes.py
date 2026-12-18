"""Ek modül API uç noktaları:
1) Duyurular & Bildirim Merkezi (Sistem + E-posta + SMS iletim kaydı)
2) Ders Seçimi (Kayıt Yenileme & Ekle-Sil, 45 AKTS sınırı, saat çakışma kontrolü, danışman onayı)
3) Öğrenci Belgesi, Dijital Kimlik & Tek Kullanımlık Giriş/Çıkış Karekod + Güvenlik Onayı
4) Staj Takip Modülü (başvuru + PDF/DOCX staj defteri yükleme + komisyon onayı)
5) Bütünleme / Not İtiraz Talebi (öğrenci talebi + hoca değerlendirme + otomatik not güncelleme)
6) Akademisyen Ders Analitiği (not dağılımı, ortalamalar, devamsızlık risk listesi)
"""
import csv
import hashlib
import io
import re
import secrets
from datetime import datetime, timedelta

import bildirim_kanali
import seed as seed_mod

MAX_SECIM_AKTS = 45
ALTTAN_HARFLER = ("DC", "DD", "FD", "FF", "DZ", "KP")
GUNLER = ["", "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def bagla(ns):
    route = ns["route"]
    q = ns["q"]
    q1 = ns["q1"]
    ApiError = ns["ApiError"]
    Raw = ns["Raw"]
    gerekli = ns["gerekli"]
    temiz = ns["temiz"]
    bugun = ns["bugun"]
    aktif_donem = ns["aktif_donem"]
    ogrenci_bilgisi = ns["ogrenci_bilgisi"]
    transkript_hesapla = ns["transkript_hesapla"]
    dogrulama_kodu = ns["dogrulama_kodu"]
    bildirim_gonder = ns["bildirim_gonder"]
    yonetici_mi = ns["yonetici_mi"]
    yonetici_gerekli = ns["yonetici_gerekli"]
    personel_ad_soyad = ns["personel_ad_soyad"]
    yetkili_dersler = ns["yetkili_dersler"]
    ders_yetki_kontrol = ns["ders_yetki_kontrol"]
    dosya_kaydet = ns["dosya_kaydet"]
    dosya_oku = ns["dosya_oku"]
    dosya_sil = ns["dosya_sil"]
    DONEM_HAFTA = ns["DONEM_HAFTA"]
    DEVAMSIZLIK_ORANI = ns["DEVAMSIZLIK_ORANI"]

    def danisman_veya_yonetici_kontrol(ctx):
        if yonetici_mi(ctx):
            return
        p = q1(ctx.conn, "SELECT ad_soyad FROM personel WHERE id=?", (ctx.sid,))
        if not p or not q1(ctx.conn, "SELECT 1 FROM siniflar WHERE danisman=?", (p["ad_soyad"],)):
            raise ApiError(403, "Bu işlem yalnızca danışman veya yöneticiler tarafından yapılabilir.")

    # ============================================================== 1. DUYURULAR & BİLDİRİMLER
    @route("GET", "/api/duyurular")
    def ogr_duyurular(ctx):
        c, sid = ctx.conn, ctx.sid
        dn = aktif_donem(c)
        ders_ids = [r["ders_id"] for r in q(c, "SELECT ders_id FROM kayitlar WHERE ogrenci_id=? AND donem_id=?", (sid, dn["id"]))]
        if ders_ids:
            ph = ",".join("?" for _ in ders_ids)
            duy = q(c, f"""SELECT du.*, d.kod AS ders_kod, d.ad AS ders_adi, p.ad_soyad AS gonderen_ad, p.unvan AS gonderen_unvan
                           FROM duyurular du LEFT JOIN dersler d ON d.id=du.ders_id LEFT JOIN personel p ON p.id=du.gonderen_id
                           WHERE du.kapsam='genel' OR du.ders_id IN ({ph}) ORDER BY du.id DESC LIMIT 40""", tuple(ders_ids))
        else:
            duy = q(c, """SELECT du.*, d.kod AS ders_kod, d.ad AS ders_adi, p.ad_soyad AS gonderen_ad, p.unvan AS gonderen_unvan
                          FROM duyurular du LEFT JOIN dersler d ON d.id=du.ders_id LEFT JOIN personel p ON p.id=du.gonderen_id
                          WHERE du.kapsam='genel' ORDER BY du.id DESC LIMIT 40""")
        if ctx.query.get("okundu", ["0"])[0] == "1":
            c.execute("UPDATE bildirimler SET okundu=1 WHERE ogrenci_id=? AND okundu=0", (sid,))
            c.commit()
        bild = q(c, "SELECT * FROM bildirimler WHERE ogrenci_id=? ORDER BY id DESC LIMIT 40", (sid,))
        iletim = q(c, "SELECT * FROM iletim_kayitlari WHERE ogrenci_id=? ORDER BY id DESC LIMIT 30", (sid,))
        okunmamis = q1(c, "SELECT COUNT(*) AS n FROM bildirimler WHERE ogrenci_id=? AND okundu=0", (sid,))["n"]
        return {"duyurular": duy, "bildirimler": bild, "iletimler": iletim, "okunmamis": okunmamis}

    @route("POST", "/api/bildirimler/okundu")
    def ogr_bildirim_okundu(ctx):
        ctx.conn.execute("UPDATE bildirimler SET okundu=1 WHERE ogrenci_id=? AND okundu=0", (ctx.sid,))
        ctx.conn.commit()
        return {"tamam": True, "okunmamis": 0}

    @route("POST", r"/api/bildirimler/(\d+)/okundu")
    def ogr_bildirim_tek_okundu(ctx, bid):
        ctx.conn.execute("UPDATE bildirimler SET okundu=1 WHERE id=? AND ogrenci_id=?", (bid, ctx.sid))
        ctx.conn.commit()
        kalan = q1(ctx.conn, "SELECT COUNT(*) AS n FROM bildirimler WHERE ogrenci_id=? AND okundu=0", (ctx.sid,))["n"]
        return {"tamam": True, "okunmamis": kalan}

    @route("GET", "/api/personel/duyurular", auth="personel")
    def pers_duyurular(ctx):
        c = ctx.conn
        yd = yetkili_dersler(ctx)
        yon = yonetici_mi(ctx)
        if yon:
            duy = q(c, """SELECT du.*, d.kod AS ders_kod, d.ad AS ders_adi, p.ad_soyad AS gonderen_ad
                          FROM duyurular du LEFT JOIN dersler d ON d.id=du.ders_id LEFT JOIN personel p ON p.id=du.gonderen_id
                          ORDER BY du.id DESC LIMIT 40""")
            iletim = q(c, """SELECT i.*, o.ogrenci_no, o.ad, o.soyad FROM iletim_kayitlari i
                             JOIN ogrenciler o ON o.id=i.ogrenci_id ORDER BY i.id DESC LIMIT 40""")
        else:
            didler = [d["id"] for d in yd]
            ph = ",".join("?" for _ in didler) if didler else "-1"
            duy = q(c, f"""SELECT du.*, d.kod AS ders_kod, d.ad AS ders_adi, p.ad_soyad AS gonderen_ad
                           FROM duyurular du LEFT JOIN dersler d ON d.id=du.ders_id LEFT JOIN personel p ON p.id=du.gonderen_id
                           WHERE du.gonderen_id=? OR du.ders_id IN ({ph}) ORDER BY du.id DESC LIMIT 40""", (ctx.sid, *didler))
            iletim = q(c, """SELECT i.*, o.ogrenci_no, o.ad, o.soyad FROM iletim_kayitlari i
                             JOIN duyurular du ON du.id=i.duyuru_id JOIN ogrenciler o ON o.id=i.ogrenci_id
                             WHERE du.gonderen_id=? ORDER BY i.id DESC LIMIT 30""", (ctx.sid,))
        return {"yonetici": yon, "dersler": yd, "duyurular": duy, "iletimler": iletim, "kanal_durumu": bildirim_kanali.kanal_durumu(c)}

    @route("PUT", "/api/personel/kanal-ayarlari", auth="personel")
    def pers_kanal_ayarlari(ctx):
        yonetici_gerekli(ctx)
        b = ctx.body
        c = ctx.conn
        harita = [
            ("kanal_smtp_host", temiz(b.get("smtp_host"), 160) or ""),
            ("kanal_smtp_port", str(int(b.get("smtp_port") or 587))),
            ("kanal_smtp_user", temiz(b.get("smtp_user"), 160) or ""),
            ("kanal_smtp_from", temiz(b.get("smtp_from"), 160) or ""),
            ("kanal_smtp_tls", "1" if b.get("smtp_tls", True) else "0"),
            ("kanal_sms_url", temiz(b.get("sms_url"), 300) or ""),
        ]
        if b.get("smtp_pass") not in (None, ""):
            harita.append(("kanal_smtp_pass", bildirim_kanali.sifrele(str(b.get("smtp_pass"))[:200])))
        if b.get("sms_key") not in (None, ""):
            harita.append(("kanal_sms_key", bildirim_kanali.sifrele(str(b.get("sms_key"))[:200])))
        for k, v in harita:
            c.execute("INSERT INTO sistem_ayarlari (anahtar, deger) VALUES (?,?) ON CONFLICT(anahtar) DO UPDATE SET deger=excluded.deger", (k, v))
        c.commit()
        return {"tamam": True, "kanal_durumu": bildirim_kanali.kanal_durumu(c)}

    @route("POST", "/api/personel/kanal-test", auth="personel")
    def pers_kanal_test(ctx):
        yonetici_gerekli(ctx)
        b = ctx.body
        sonuc = {}
        if b.get("eposta"):
            sonuc["eposta"] = bildirim_kanali.eposta_gonder(
                temiz(b["eposta"], 160), "Eylül Üniversitesi OBS — Test E-postası",
                "Bu mesaj Eylül Üniversitesi Öğrenci Bilgilendirme Sistemi SMTP bağlantısını doğrulamak için gönderilmiştir.",
                conn=ctx.conn,
            )
        if b.get("telefon"):
            sonuc["sms"] = bildirim_kanali.sms_gonder(
                temiz(b["telefon"], 30), "Eylül Üniversitesi OBS: SMS kanal testi başarılı.",
                conn=ctx.conn,
            )
        if not sonuc:
            raise ApiError(400, "Test için en az bir e-posta adresi veya telefon numarası giriniz.")
        return {"tamam": True, "sonuc": sonuc, "kanal_durumu": bildirim_kanali.kanal_durumu(ctx.conn)}

    @route("GET", "/api/personel/ogrenci-iletisim", auth="personel")
    def pers_ogr_iletisim(ctx):
        yonetici_gerekli(ctx)
        return q(ctx.conn, "SELECT id, ogrenci_no, ad, soyad, eposta, telefon FROM ogrenciler ORDER BY ogrenci_no")

    @route("PUT", r"/api/personel/ogrenci-iletisim/(\d+)", auth="personel")
    def pers_ogr_iletisim_guncelle(ctx, oid):
        yonetici_gerekli(ctx)
        b = ctx.body
        gerekli(b, "eposta", "telefon")
        ep = temiz(b["eposta"], 160)
        tel = temiz(b["telefon"], 30)
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", ep):
            raise ApiError(400, "Geçerli bir e-posta adresi giriniz.")
        if len(re.sub(r"\D", "", tel)) < 10:
            raise ApiError(400, "Geçerli bir telefon numarası giriniz.")
        cur = ctx.conn.execute("UPDATE ogrenciler SET eposta=?, telefon=? WHERE id=?", (ep, tel, oid))
        if cur.rowcount == 0:
            raise ApiError(404, "Öğrenci bulunamadı.")
        ctx.conn.commit()
        return {"tamam": True}

    @route("POST", "/api/personel/duyurular", auth="personel")
    def pers_duyuru_ekle(ctx):
        c, b = ctx.conn, ctx.body
        gerekli(b, "baslik", "icerik", "kapsam")
        kapsam = b["kapsam"]
        if kapsam not in ("genel", "ders"):
            raise ApiError(400, "Geçersiz duyuru kapsamı.")
        mail = bool(b.get("mail_gonder"))
        sms = bool(b.get("sms_gonder"))
        did = None
        if kapsam == "genel":
            yonetici_gerekli(ctx)
            hedef_ids = [r["id"] for r in q(c, "SELECT id FROM ogrenciler")]
        else:
            try:
                did = int(b.get("ders_id") or 0)
            except (TypeError, ValueError):
                raise ApiError(400, "Geçerli bir ders seçiniz.")
            ders_yetki_kontrol(ctx, did)
            dn = aktif_donem(c)
            hedef_ids = [r["ogrenci_id"] for r in q(c, "SELECT ogrenci_id FROM kayitlar WHERE ders_id=? AND donem_id=?", (did, dn["id"]))]
        simdi = datetime.now().isoformat(timespec="seconds")
        baslik, icerik = temiz(b["baslik"], 140), temiz(b["icerik"], 2000)
        cur = c.execute(
            """INSERT INTO duyurular (baslik,icerik,kapsam,ders_id,gonderen_id,tarih,mail_gonderildi,sms_gonderildi,hedef_sayisi)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (baslik, icerik, kapsam, did, ctx.sid, simdi, 1 if mail else 0, 1 if sms else 0, len(hedef_ids)),
        )
        bildirim_gonder(c, hedef_ids, baslik, icerik, tur="duyuru", duyuru_id=cur.lastrowid, mail=mail, sms=sms)
        c.commit()
        return pers_duyurular(ctx)

    # ============================================================== 2. DERS SEÇİMİ (KAYIT YENİLEME)
    def ders_saatleri(conn, ders_ids):
        if not ders_ids:
            return []
        ph = ",".join("?" for _ in ders_ids)
        return q(conn, f"""SELECT p.ders_id, p.gun, p.baslangic, p.bitis, d.kod, d.ad, r.kod AS derslik
                           FROM ders_programi p JOIN dersler d ON d.id=p.ders_id LEFT JOIN derslikler r ON r.id=p.derslik_id
                           WHERE p.ders_id IN ({ph}) ORDER BY p.gun, p.baslangic""", tuple(ders_ids))

    def cakisma_bul(saatler):
        hatalar = []
        for i in range(len(saatler)):
            for j in range(i + 1, len(saatler)):
                a, b = saatler[i], saatler[j]
                if a["ders_id"] != b["ders_id"] and a["gun"] == b["gun"]:
                    if a["baslangic"] < b["bitis"] and b["baslangic"] < a["bitis"]:
                        hatalar.append(f"{a['kod']} ile {b['kod']} ({GUNLER[a['gun']]} {a['baslangic']}-{a['bitis']}) çakışıyor.")
        return hatalar

    def kayit_donemi_durumu(conn):
        ay = {r["anahtar"]: r["deger"] for r in q(conn, "SELECT anahtar, deger FROM sistem_ayarlari WHERE anahtar LIKE 'ders_secim_%'")}
        return {
            "kayit_acik": ay.get("ders_secim_acik", "0") == "1",
            "kayit_baslangic": ay.get("ders_secim_baslangic", "2027-02-08"),
            "kayit_bitis": ay.get("ders_secim_bitis", "2027-02-14"),
        }

    @route("GET", "/api/ders-secimi")
    def ogr_ders_secimi(ctx):
        c, sid = ctx.conn, ctx.sid
        dn = q1(c, "SELECT * FROM donemler WHERE id=6") or aktif_donem(c)
        kd = kayit_donemi_durumu(c)
        katalog = q(c, "SELECT id, kod, ad, akts, kredi, tur, hoca, dil, aciklama FROM dersler WHERE donem_no=6 ORDER BY tur DESC, kod")
        for d in katalog:
            d["program"] = q(c, """SELECT p.gun, p.baslangic, p.bitis, r.kod AS derslik FROM ders_programi p
                                   LEFT JOIN derslikler r ON r.id=p.derslik_id WHERE p.ders_id=?""", (d["id"],))
        ph = ",".join("?" for _ in ALTTAN_HARFLER)
        alttan = q(c, f"""SELECT DISTINCT d.id, d.kod, d.ad, d.akts, d.kredi, d.tur, d.hoca, d.dil, k.harf AS onceki_harf
                          FROM kayitlar k JOIN dersler d ON d.id=k.ders_id
                          WHERE k.ogrenci_id=? AND k.harf IN ({ph}) ORDER BY d.kod""", (sid, *ALTTAN_HARFLER))
        for a in alttan:
            a["program"] = q(c, """SELECT p.gun, p.baslangic, p.bitis, r.kod AS derslik FROM ders_programi p
                                   LEFT JOIN derslikler r ON r.id=p.derslik_id WHERE p.ders_id=?""", (a["id"],))
        secim = q1(c, "SELECT * FROM ders_secimleri WHERE ogrenci_id=? AND donem_id=?", (sid, dn["id"]))
        secili_ids = []
        if secim:
            secili_ids = [r["ders_id"] for r in q(c, "SELECT ders_id FROM ders_secim_kalemleri WHERE secim_id=?", (secim["id"],))]
        else:
            secim = {"durum": "Taslak", "toplam_akts": 0, "danisman_notu": None, "tarih": None}
        return {
            "donem": dn["ad"], "max_akts": MAX_SECIM_AKTS, **kd,
            "katalog": katalog, "alttan": alttan,
            "secim": secim, "secili_ids": secili_ids,
        }

    @route("POST", "/api/ders-secimi")
    def ogr_ders_secimi_kaydet(ctx):
        c, sid, b = ctx.conn, ctx.sid, ctx.body
        kd = kayit_donemi_durumu(c)
        if not kd["kayit_acik"]:
            raise ApiError(403, f"Ders seçimi (kayıt yenileme) şu anda kapalıdır. Kayıt dönemi: {kd['kayit_baslangic']} – {kd['kayit_bitis']}.")
        ids = b.get("ders_ids")
        gonder = bool(b.get("gonder"))
        if not isinstance(ids, list):
            raise ApiError(400, "Geçersiz ders listesi.")
        try:
            secili = list(dict.fromkeys(int(x) for x in ids))
        except (TypeError, ValueError):
            raise ApiError(400, "Ders kimlikleri sayısal olmalıdır.")
        if gonder and not secili:
            raise ApiError(400, "Onaya göndermek için en az bir ders seçmelisiniz.")

        mevcut = q1(c, "SELECT * FROM ders_secimleri WHERE ogrenci_id=? AND donem_id=6", (sid,))
        if mevcut and mevcut["durum"] == "Onaylandı":
            raise ApiError(400, "Danışman tarafından onaylanmış ders seçimi değiştirilemez.")

        izinli_kat = {r["id"] for r in q(c, "SELECT id FROM dersler WHERE donem_no=6")}
        ph_h = ",".join("?" for _ in ALTTAN_HARFLER)
        izinli_alt = {r["ders_id"] for r in q(c, f"SELECT ders_id FROM kayitlar WHERE ogrenci_id=? AND harf IN ({ph_h})", (sid, *ALTTAN_HARFLER))}
        izinli = izinli_kat | izinli_alt
        for did in secili:
            if did not in izinli:
                raise ApiError(400, "Seçilen derslerden biri bu dönem kayıt havuzunda bulunmuyor.")

        toplam_akts = 0
        if secili:
            ph = ",".join("?" for _ in secili)
            toplam_akts = q1(c, f"SELECT COALESCE(SUM(akts),0) AS s FROM dersler WHERE id IN ({ph})", tuple(secili))["s"]
        if toplam_akts > MAX_SECIM_AKTS:
            raise ApiError(400, f"AKTS üst sınırı aşıldı ({toplam_akts} / {MAX_SECIM_AKTS} AKTS). Lütfen bazı dersleri çıkarınız.")

        cakismalar = cakisma_bul(ders_saatleri(c, secili))
        if cakismalar:
            raise ApiError(400, "Ders saati çakışması tespit edildi: " + " ".join(cakismalar))

        durum = "Onay Bekliyor" if gonder else "Taslak"
        if mevcut:
            c.execute("UPDATE ders_secimleri SET durum=?, toplam_akts=?, tarih=?, danisman_notu=NULL WHERE id=?",
                      (durum, toplam_akts, bugun().isoformat(), mevcut["id"]))
            sec_id = mevcut["id"]
            c.execute("DELETE FROM ders_secim_kalemleri WHERE secim_id=?", (sec_id,))
        else:
            cur = c.execute("INSERT INTO ders_secimleri (ogrenci_id,donem_id,durum,toplam_akts,tarih) VALUES (?,6,?,?,?)",
                            (sid, durum, toplam_akts, bugun().isoformat()))
            sec_id = cur.lastrowid
        for did in secili:
            c.execute("INSERT INTO ders_secim_kalemleri (secim_id,ders_id,alttan) VALUES (?,?,?)",
                      (sec_id, did, 1 if did in izinli_alt and did not in izinli_kat else 0))
        c.commit()
        return ogr_ders_secimi(ctx)

    @route("GET", "/api/personel/ders-secimi", auth="personel")
    def pers_ders_secimi(ctx):
        danisman_veya_yonetici_kontrol(ctx)
        c = ctx.conn
        rows = q(c, """SELECT ds.*, o.ogrenci_no, o.ad, o.soyad, o.foto, dn.ad AS donem_adi
                       FROM ders_secimleri ds JOIN ogrenciler o ON o.id=ds.ogrenci_id JOIN donemler dn ON dn.id=ds.donem_id
                       ORDER BY (ds.durum != 'Onay Bekliyor'), ds.id DESC""")
        for r in rows:
            r["dersler"] = q(c, """SELECT d.id, d.kod, d.ad, d.akts, d.tur, k.alttan
                                   FROM ders_secim_kalemleri k JOIN dersler d ON d.id=k.ders_id
                                   WHERE k.secim_id=? ORDER BY k.alttan DESC, d.kod""", (r["id"],))
        return {"donem_ayar": kayit_donemi_durumu(c), "yonetici": yonetici_mi(ctx), "secimler": rows}

    @route("PUT", "/api/personel/ders-secimi/donem", auth="personel")
    def pers_ders_secimi_donem(ctx):
        yonetici_gerekli(ctx)
        b = ctx.body
        acik = "1" if b.get("kayit_acik") else "0"
        bas = temiz(b.get("kayit_baslangic"), 20) or "2027-02-08"
        bit = temiz(b.get("kayit_bitis"), 20) or "2027-02-14"
        for k, v in (("ders_secim_acik", acik), ("ders_secim_baslangic", bas), ("ders_secim_bitis", bit)):
            ctx.conn.execute("INSERT INTO sistem_ayarlari (anahtar, deger) VALUES (?,?) ON CONFLICT(anahtar) DO UPDATE SET deger=excluded.deger", (k, v))
        ctx.conn.commit()
        return pers_ders_secimi(ctx)

    @route("PUT", r"/api/personel/ders-secimi/(\d+)", auth="personel")
    def pers_ders_secimi_karar(ctx, sec_id):
        danisman_veya_yonetici_kontrol(ctx)
        gerekli(ctx.body, "durum")
        durum = ctx.body["durum"]
        if durum not in ("Onaylandı", "Reddedildi"):
            raise ApiError(400, "Durum Onaylandı veya Reddedildi olmalıdır.")
        row = q1(ctx.conn, "SELECT * FROM ders_secimleri WHERE id=?", (sec_id,))
        if not row:
            raise ApiError(404, "Ders seçimi bulunamadı.")
        not_ = temiz(ctx.body.get("danisman_notu"), 500) or (
            "Ders seçiminiz danışmanınız tarafından onaylanmıştır." if durum == "Onaylandı"
            else "Ders seçiminizde düzenleme yapmanız gerekmektedir."
        )
        ctx.conn.execute("UPDATE ders_secimleri SET durum=?, danisman_notu=? WHERE id=?", (durum, not_, sec_id))
        bildirim_gonder(ctx.conn, [row["ogrenci_id"]], f"Ders Seçiminiz: {durum}",
                        f"2026-2027 Bahar dönemi ders seçiminiz ({row['toplam_akts']} AKTS) '{durum}'. {not_}",
                        tur="ders_secimi", mail=True, sms=True)
        ctx.conn.commit()
        return pers_ders_secimi(ctx)

    # ============================================================== 3. KİMLİK, BELGE & TEK KULLANIMLIK KAREKOD
    def yeni_qr_kod(ogr_no):
        return f"EU-{ogr_no}-{secrets.token_hex(4).upper()}"

    def kampus_durum_al(conn, sid):
        d = q1(conn, "SELECT * FROM kampus_durum WHERE ogrenci_id=?", (sid,))
        if not d:
            o = q1(conn, "SELECT ogrenci_no FROM ogrenciler WHERE id=?", (sid,))
            simdi = datetime.now().isoformat(timespec="seconds")
            kod = yeni_qr_kod(o["ogrenci_no"])
            conn.execute("INSERT INTO kampus_durum (ogrenci_id,iceride,son_islem_tarihi,aktif_kod,kod_olusturma) VALUES (?,0,NULL,?,?)",
                         (sid, kod, simdi))
            conn.commit()
            d = q1(conn, "SELECT * FROM kampus_durum WHERE ogrenci_id=?", (sid,))
        return d

    @route("GET", "/api/kampus-kimlik")
    def ogr_kampus_kimlik(ctx):
        c, sid = ctx.conn, ctx.sid
        o = ogrenci_bilgisi(c, sid)
        t = transkript_hesapla(c, sid)
        o["gano"], o["kazanilan_akts"] = t["gano"], t["kazanilan_akts"]
        durum = kampus_durum_al(c, sid)
        hareketler = q(c, "SELECT * FROM kampus_hareketleri WHERE ogrenci_id=? ORDER BY id DESC LIMIT 20", (sid,))
        return {
            "ogrenci": o, "donem": aktif_donem(c)["ad"], "tarih": bugun().isoformat(),
            "belge_kodu": "BLG-" + dogrulama_kodu(o, t["gano"]),
            "durum": durum, "hareketler": hareketler,
        }

    @route("POST", "/api/kampus-kimlik/islem")
    def ogr_kampus_islem(ctx):
        c, sid, b = ctx.conn, ctx.sid, ctx.body
        gerekli(b, "kod")
        islem_raw = (b.get("islem") or "Geçiş").strip()
        if islem_raw not in ("Geçiş", "Giriş", "Çıkış"):
            raise ApiError(400, "Geçersiz turnike işlem türü.")
        durum = kampus_durum_al(c, sid)
        if b["kod"].strip() != durum["aktif_kod"]:
            raise ApiError(409, "Bu karekod daha önce kullanılmış veya süresi dolmuş. Lütfen güncel karekodu okutun.")

        if islem_raw == "Geçiş":
            islem = "Çıkış" if durum["iceride"] == 1 else "Giriş"
        else:
            islem = islem_raw
            if islem == "Giriş" and durum["iceride"] == 1:
                raise ApiError(409, "Kampüs içinde görünüyorsunuz; çıkış yapmadan tekrar giriş yapamazsınız. Acil durumda kampüs güvenlik biriminden yardım alabilirsiniz.")
            if islem == "Çıkış" and durum["iceride"] == 0:
                raise ApiError(409, "Kampüs dışında görünüyorsunuz; giriş yapmadan çıkış yapamazsınız. Acil durumda kampüs güvenlik biriminden yardım alabilirsiniz.")

        o = q1(c, "SELECT ogrenci_no FROM ogrenciler WHERE id=?", (sid,))
        simdi = datetime.now().isoformat(timespec="seconds")
        yeni_kod = yeni_qr_kod(o["ogrenci_no"])
        yeni_iceride = 1 if islem == "Giriş" else 0
        c.execute(
            "INSERT INTO kampus_hareketleri (ogrenci_id,islem,kod,guvenlik_onayi,guvenlik_notu,tarih) VALUES (?,?,?,0,NULL,?)",
            (sid, islem, durum["aktif_kod"], simdi),
        )
        c.execute(
            "UPDATE kampus_durum SET iceride=?, son_islem_tarihi=?, aktif_kod=?, kod_olusturma=? WHERE ogrenci_id=?",
            (yeni_iceride, simdi, yeni_kod, simdi, sid),
        )
        c.commit()
        return ogr_kampus_kimlik(ctx)

    @route("GET", "/api/personel/guvenlik", auth="personel")
    def pers_guvenlik(ctx):
        rol = ctx.user.get("rol")
        if rol not in ("guvenlik", "yonetici"):
            raise ApiError(403, "Bu ekran yalnızca güvenlik birimi ve rektörlüğe açıktır.")
        c = ctx.conn
        rapor_tarihi = (ctx.query.get("tarih") or [bugun().isoformat()])[0]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", rapor_tarihi):
            rapor_tarihi = bugun().isoformat()
        if rol == "guvenlik":
            # Güvenlik yalnızca öğrenci adı, soyadı ve numarasını görür (detaylı özlük verisi yok)
            ogrenciler = q(c, "SELECT id AS ogrenci_id, ogrenci_no, ad, soyad FROM ogrenciler ORDER BY ad, soyad")
            hareketler = q(c, """SELECT h.id, o.ogrenci_no, o.ad, o.soyad, h.guvenlik_onayi, h.guvenlik_notu, h.tarih
                                 FROM kampus_hareketleri h JOIN ogrenciler o ON o.id=h.ogrenci_id
                                 WHERE substr(h.tarih, 1, 10) = ? ORDER BY h.id DESC LIMIT 30""", (rapor_tarihi,))
            sos = q(c, """SELECT s.id, o.ogrenci_no, o.ad, o.soyad, s.konum, s.aciklama, s.durum, s.mudahale_notu, s.tarih
                          FROM sos_cagrilari s JOIN ogrenciler o ON o.id=s.ogrenci_id
                          WHERE s.durum='Aktif' OR substr(s.tarih, 1, 10) = ?
                          ORDER BY (s.durum != 'Aktif'), s.id DESC LIMIT 30""", (rapor_tarihi,))
            return {
                "mod": "guvenlik",
                "rapor_tarihi": rapor_tarihi,
                "ogrenciler": ogrenciler,
                "hareketler": hareketler,
                "sos_cagrilari": sos,
            }
        gunluk = q(c, """SELECT h.*, o.ogrenci_no, o.ad, o.soyad, o.foto
                         FROM kampus_hareketleri h JOIN ogrenciler o ON o.id=h.ogrenci_id
                         WHERE substr(h.tarih, 1, 10) = ? ORDER BY h.id DESC""", (rapor_tarihi,))
        gunluk_sos = q(c, """SELECT s.*, o.ogrenci_no, o.ad, o.soyad, o.foto
                             FROM sos_cagrilari s JOIN ogrenciler o ON o.id=s.ogrenci_id
                             WHERE substr(s.tarih, 1, 10) = ? ORDER BY s.id DESC""", (rapor_tarihi,))
        return {
            "mod": "rapor",
            "rapor_tarihi": rapor_tarihi,
            "gunluk_toplam": len(gunluk),
            "gunluk_acil": sum(1 for h in gunluk if h["guvenlik_onayi"]),
            "gunluk_standart": sum(1 for h in gunluk if not h["guvenlik_onayi"]),
            "gunluk_hareketler": gunluk,
            "gunluk_sos": gunluk_sos,
        }

    @route("POST", "/api/personel/guvenlik/gecis", auth="personel")
    def pers_guvenlik_gecis(ctx):
        if ctx.user.get("rol") != "guvenlik":
            raise ApiError(403, "Turnike geçiş işlemi doğrudan güvenlik birimi tarafından yapılır; rektörlük yalnızca gün sonu raporunu görüntüler.")
        c, b = ctx.conn, ctx.body
        gerekli(b, "guvenlik_notu")
        o = None
        if b.get("ogrenci_id"):
            o = q1(c, "SELECT id, ogrenci_no FROM ogrenciler WHERE id=?", (int(b["ogrenci_id"]),))
        elif b.get("ogrenci_no"):
            o = q1(c, "SELECT id, ogrenci_no FROM ogrenciler WHERE ogrenci_no=?", (str(b["ogrenci_no"]).strip(),))
        if not o:
            raise ApiError(404, "Öğrenci bulunamadı. Lütfen geçerli bir öğrenci numarası veya öğrenci seçiniz.")
        oid = o["id"]
        durum = kampus_durum_al(c, oid)
        islem = "Çıkış" if durum["iceride"] == 1 else "Giriş"
        simdi = datetime.now().isoformat(timespec="seconds")
        yeni_kod = yeni_qr_kod(o["ogrenci_no"])
        guv_not = temiz(b["guvenlik_notu"], 300)
        gorevli = personel_ad_soyad(ctx) + " (Güvenlik)"
        c.execute(
            "INSERT INTO kampus_hareketleri (ogrenci_id,islem,kod,guvenlik_onayi,guvenlik_notu,islem_yapan,tarih) VALUES (?,?,?,?,?,?,?)",
            (oid, islem, durum["aktif_kod"], 1, guv_not, gorevli, simdi),
        )
        c.execute(
            "UPDATE kampus_durum SET iceride=?, son_islem_tarihi=?, aktif_kod=?, kod_olusturma=? WHERE ogrenci_id=?",
            (1 if islem == "Giriş" else 0, simdi, yeni_kod, simdi, oid),
        )
        bildirim_gonder(c, [oid], "Güvenlik Onaylı Turnike Geçişi",
                        f"Turnike geçişiniz kampüs güvenlik birimi tarafından gerçekleştirildi ({guv_not}). Yeni karekodunuz oluşturuldu.",
                        tur="guvenlik", mail=False, sms=True)
        c.commit()
        return pers_guvenlik(ctx)

    # ============================================================== 4. STAJ TAKİP MODÜLÜ
    @route("GET", "/api/stajlar")
    def ogr_stajlar(ctx):
        return q(ctx.conn, "SELECT * FROM stajlar WHERE ogrenci_id=? ORDER BY id DESC", (ctx.sid,))

    @route("POST", "/api/stajlar")
    def ogr_staj_ekle(ctx):
        b = ctx.body
        gerekli(b, "staj_turu", "kurum", "baslangic", "bitis", "gun_sayisi", "konu")
        if b["staj_turu"] not in ("Zorunlu Staj I", "Zorunlu Staj II", "Gönüllü Staj"):
            raise ApiError(400, "Geçersiz staj türü.")
        try:
            gun = int(b["gun_sayisi"])
        except (TypeError, ValueError):
            raise ApiError(400, "İş günü sayısı sayısal olmalıdır.")
        if not 10 <= gun <= 60:
            raise ApiError(400, "Staj süresi 10 ile 60 iş günü arasında olmalıdır.")
        if b["bitis"] <= b["baslangic"]:
            raise ApiError(400, "Bitiş tarihi başlangıç tarihinden sonra olmalıdır.")
        ctx.conn.execute(
            """INSERT INTO stajlar (ogrenci_id,staj_turu,kurum,sehir,baslangic,bitis,gun_sayisi,konu,durum,tarih)
               VALUES (?,?,?,?,?,?,?,?,'Başvuru İnceleniyor',?)""",
            (ctx.sid, b["staj_turu"], temiz(b["kurum"], 120), temiz(b.get("sehir"), 60),
             b["baslangic"], b["bitis"], gun, temiz(b["konu"], 600), bugun().isoformat()),
        )
        ctx.conn.commit()
        return ogr_stajlar(ctx)

    @route("POST", r"/api/stajlar/(\d+)/defter")
    def ogr_staj_defter(ctx, staj_id):
        s = q1(ctx.conn, "SELECT * FROM stajlar WHERE id=? AND ogrenci_id=?", (staj_id, ctx.sid))
        if not s:
            raise ApiError(404, "Staj kaydı bulunamadı.")
        if "dosya" not in ctx.files:
            raise ApiError(400, "Lütfen staj defteri dosyası (PDF/DOCX) seçiniz.")
        ad, yol, tip = dosya_kaydet(ctx.files["dosya"], f"staj{staj_id}_ogr{ctx.sid}")
        eski = s["defter_yolu"]
        yeni_durum = "Defter İnceleniyor" if s["durum"] in ("Onaylandı", "Defter İnceleniyor") else s["durum"]
        ctx.conn.execute("UPDATE stajlar SET defter_adi=?, defter_yolu=?, defter_tipi=?, durum=? WHERE id=?",
                         (ad, yol, tip, yeni_durum, staj_id))
        ctx.conn.commit()
        if eski and eski != yol:
            dosya_sil(eski)
        return ogr_stajlar(ctx)

    @route("GET", r"/api/stajlar/(\d+)/defter")
    def ogr_staj_defter_indir(ctx, staj_id):
        s = q1(ctx.conn, "SELECT defter_adi, defter_yolu, defter_tipi FROM stajlar WHERE id=? AND ogrenci_id=?", (staj_id, ctx.sid))
        if not s or not s["defter_yolu"]:
            raise ApiError(404, "Yüklenmiş staj defteri bulunamadı.")
        veri = dosya_oku(s["defter_yolu"])
        if veri is None:
            raise ApiError(404, "Dosya sunucuda bulunamadı.")
        return Raw(veri, s["defter_tipi"] or "application/octet-stream", s["defter_adi"] or "staj_defteri.pdf")

    @route("GET", "/api/personel/stajlar", auth="personel")
    def pers_stajlar(ctx):
        danisman_veya_yonetici_kontrol(ctx)
        return q(ctx.conn, """SELECT s.*, o.ogrenci_no, o.ad, o.soyad, o.foto
                              FROM stajlar s JOIN ogrenciler o ON o.id=s.ogrenci_id
                              ORDER BY (s.durum IN ('Tamamlandı','Reddedildi')), s.id DESC""")

    @route("PUT", r"/api/personel/stajlar/(\d+)", auth="personel")
    def pers_staj_karar(ctx, staj_id):
        danisman_veya_yonetici_kontrol(ctx)
        gerekli(ctx.body, "durum")
        durum = ctx.body["durum"]
        if durum not in ("Onaylandı", "Tamamlandı", "Reddedildi"):
            raise ApiError(400, "Geçersiz staj durumu.")
        s = q1(ctx.conn, "SELECT * FROM stajlar WHERE id=?", (staj_id,))
        if not s:
            raise ApiError(404, "Staj kaydı bulunamadı.")
        not_ = temiz(ctx.body.get("komisyon_notu"), 500) or f"Staj başvurunuz '{durum}' olarak güncellenmiştir."
        ctx.conn.execute("UPDATE stajlar SET durum=?, komisyon_notu=? WHERE id=?", (durum, not_, staj_id))
        bildirim_gonder(ctx.conn, [s["ogrenci_id"]], f"Staj Durumu Güncellendi: {durum}",
                        f"{s['staj_turu']} ({s['kurum']}) kaydınız '{durum}'. {not_}", tur="staj", mail=True, sms=True)
        ctx.conn.commit()
        return pers_stajlar(ctx)

    @route("GET", r"/api/personel/stajlar/(\d+)/defter", auth="personel")
    def pers_staj_defter_indir(ctx, staj_id):
        danisman_veya_yonetici_kontrol(ctx)
        s = q1(ctx.conn, "SELECT defter_adi, defter_yolu, defter_tipi FROM stajlar WHERE id=?", (staj_id,))
        if not s or not s["defter_yolu"]:
            raise ApiError(404, "Staj defteri bulunamadı.")
        veri = dosya_oku(s["defter_yolu"])
        if veri is None:
            raise ApiError(404, "Dosya sunucuda bulunamadı.")
        return Raw(veri, s["defter_tipi"] or "application/octet-stream", s["defter_adi"] or "staj_defteri.pdf")

    # ============================================================== 5. BÜTÜNLEME / NOT İTİRAZ TALEBİ
    @route("GET", "/api/not-itirazlari")
    def ogr_itirazlar(ctx):
        return q(ctx.conn, """SELECT i.*, d.kod, d.ad AS ders_adi, s.tur AS sinav_turu, r.puan AS mevcut_puan
                              FROM not_itirazlari i JOIN dersler d ON d.id=i.ders_id JOIN sinavlar s ON s.id=i.sinav_id
                              LEFT JOIN sinav_sonuclari r ON r.sinav_id=s.id AND r.ogrenci_id=i.ogrenci_id
                              WHERE i.ogrenci_id=? ORDER BY i.id DESC""", (ctx.sid,))

    @route("POST", "/api/not-itirazlari")
    def ogr_itiraz_ekle(ctx):
        c, sid, b = ctx.conn, ctx.sid, ctx.body
        gerekli(b, "sinav_id", "talep_turu", "aciklama")
        if b["talep_turu"] not in ("Maddi Hata İtirazı", "Bütünleme Talebi"):
            raise ApiError(400, "Geçersiz talep türü.")
        sv = q1(c, """SELECT s.id, s.ders_id, s.donem_id, s.tarih, dn.aktif, r.puan, r.giris_tarihi
                      FROM sinavlar s
                      JOIN donemler dn ON dn.id=s.donem_id
                      JOIN kayitlar k ON k.ders_id=s.ders_id AND k.donem_id=s.donem_id AND k.ogrenci_id=?
                      LEFT JOIN sinav_sonuclari r ON r.sinav_id=s.id AND r.ogrenci_id=?
                      WHERE s.id=?""", (sid, sid, int(b["sinav_id"])))
        if not sv:
            raise ApiError(404, "Sınav kaydı bulunamadı.")
        if sv["puan"] is None:
            raise ApiError(400, "Henüz notu girilmemiş bir sınava itiraz edilemez.")
        ref_str = sv["giris_tarihi"] or (bugun().isoformat() if sv["aktif"] else sv["tarih"])
        try:
            gecen = (bugun() - datetime.fromisoformat(ref_str[:10]).date()).days
        except ValueError:
            gecen = 999
        if gecen > 5 or gecen < 0:
            raise ApiError(400, "Not itirazı yalnızca sınav notunun sisteme girildiği ilk 5 gün içinde yapılabilir (itiraz süresi dolmuştur).")
        if q1(c, "SELECT 1 FROM not_itirazlari WHERE ogrenci_id=? AND sinav_id=? AND durum='İnceleniyor'", (sid, sv["id"])):
            raise ApiError(400, "Bu sınav için incelemede olan bir talebiniz zaten var.")
        c.execute(
            "INSERT INTO not_itirazlari (ogrenci_id,sinav_id,ders_id,talep_turu,aciklama,tarih,durum) VALUES (?,?,?,?,?,?,'İnceleniyor')",
            (sid, sv["id"], sv["ders_id"], b["talep_turu"], temiz(b["aciklama"], 800), bugun().isoformat()),
        )
        c.commit()
        return ogr_itirazlar(ctx)

    @route("GET", "/api/personel/itirazlar", auth="personel")
    def pers_itirazlar(ctx):
        c = ctx.conn
        yd = yetkili_dersler(ctx)
        didler = [d["id"] for d in yd]
        if not didler:
            return []
        ph = ",".join("?" for _ in didler)
        return q(c, f"""SELECT i.*, d.kod, d.ad AS ders_adi, s.tur AS sinav_turu, r.puan AS mevcut_puan,
                               o.ogrenci_no, o.ad, o.soyad, o.foto
                        FROM not_itirazlari i JOIN dersler d ON d.id=i.ders_id JOIN sinavlar s ON s.id=i.sinav_id
                        JOIN ogrenciler o ON o.id=i.ogrenci_id
                        LEFT JOIN sinav_sonuclari r ON r.sinav_id=s.id AND r.ogrenci_id=i.ogrenci_id
                        WHERE i.ders_id IN ({ph})
                        ORDER BY (i.durum != 'İnceleniyor'), i.id DESC""", tuple(didler))

    @route("PUT", r"/api/personel/itirazlar/(\d+)", auth="personel")
    def pers_itiraz_karar(ctx, iid):
        c, b = ctx.conn, ctx.body
        gerekli(b, "durum")
        durum = b["durum"]
        if durum not in ("Kabul Edildi", "Reddedildi"):
            raise ApiError(400, "Durum Kabul Edildi veya Reddedildi olmalıdır.")
        it = q1(c, "SELECT i.*, s.donem_id, d.kod FROM not_itirazlari i JOIN sinavlar s ON s.id=i.sinav_id JOIN dersler d ON d.id=i.ders_id WHERE i.id=?", (iid,))
        if not it:
            raise ApiError(404, "İtiraz kaydı bulunamadı.")
        ders_yetki_kontrol(ctx, it["ders_id"])
        yeni_puan = None
        if durum == "Kabul Edildi" and b.get("yeni_puan") not in (None, ""):
            try:
                yeni_puan = round(float(b["yeni_puan"]), 1)
            except (TypeError, ValueError):
                raise ApiError(400, "Yeni puan sayısal olmalıdır.")
            if not 0 <= yeni_puan <= 100:
                raise ApiError(400, "Yeni puan 0 ile 100 arasında olmalıdır.")
            c.execute("""INSERT INTO sinav_sonuclari (sinav_id,ogrenci_id,puan) VALUES (?,?,?)
                         ON CONFLICT(sinav_id,ogrenci_id) DO UPDATE SET puan=excluded.puan""",
                      (it["sinav_id"], it["ogrenci_id"], yeni_puan))
            c.execute("UPDATE sinavlar SET ortalama=(SELECT ROUND(AVG(puan),1) FROM sinav_sonuclari WHERE sinav_id=?) WHERE id=?",
                      (it["sinav_id"], it["sinav_id"]))
            # Vize + Final ikisi de varsa dönem sonu harf notunu da güncelle
            v = q1(c, """SELECT s.agirlik, r.puan FROM sinavlar s LEFT JOIN sinav_sonuclari r ON r.sinav_id=s.id AND r.ogrenci_id=?
                         WHERE s.ders_id=? AND s.donem_id=? AND s.tur='Vize'""", (it["ogrenci_id"], it["ders_id"], it["donem_id"]))
            f = q1(c, """SELECT s.agirlik, r.puan FROM sinavlar s LEFT JOIN sinav_sonuclari r ON r.sinav_id=s.id AND r.ogrenci_id=?
                         WHERE s.ders_id=? AND s.donem_id=? AND s.tur='Final'""", (it["ogrenci_id"], it["ders_id"], it["donem_id"]))
            if v and f and v["puan"] is not None and f["puan"] is not None:
                ort = round(v["puan"] * (v["agirlik"] / 100.0) + f["puan"] * (f["agirlik"] / 100.0), 1)
                c.execute("UPDATE kayitlar SET puan=?, harf=? WHERE ogrenci_id=? AND ders_id=? AND donem_id=?",
                          (ort, seed_mod.harf_notu(ort), it["ogrenci_id"], it["ders_id"], it["donem_id"]))

        yanit = temiz(b.get("yanit"), 600) or ("İtirazınız incelenmiş ve kabul edilmiştir." if durum == "Kabul Edildi" else "Sınav kağıdınız tekrar incelenmiş, maddi hata tespit edilmemiştir.")
        c.execute("UPDATE not_itirazlari SET durum=?, yeni_puan=?, yanit=?, yanit_tarihi=? WHERE id=?",
                  (durum, yeni_puan, yanit, bugun().isoformat(), iid))
        ek = f" Yeni puan: {yeni_puan}." if yeni_puan is not None else ""
        bildirim_gonder(c, [it["ogrenci_id"]], f"{it['kod']} {it['talep_turu']}: {durum}",
                        f"{yanit}{ek}", tur="itiraz", mail=True, sms=True)
        c.commit()
        return pers_itirazlar(ctx)

    # ============================================================== 6. AKADEMİSYEN DERS ANALİTİĞİ
    @route("GET", "/api/personel/analitik", auth="personel")
    def pers_analitik(ctx):
        c = ctx.conn
        dn = aktif_donem(c)
        dersler = yetkili_dersler(ctx, dn["id"])
        if not dersler:
            return {"dersler": [], "secili": None}
        if "ders_id" in ctx.query:
            did = int(ctx.query["ders_id"][0])
            ders_yetki_kontrol(ctx, did)
        else:
            did = dersler[0]["id"]
        ders = next((d for d in dersler if d["id"] == did), dersler[0])

        vize = q1(c, "SELECT id, ortalama FROM sinavlar WHERE ders_id=? AND donem_id=? AND tur='Vize'", (did, dn["id"]))
        final = q1(c, "SELECT id, ortalama FROM sinavlar WHERE ders_id=? AND donem_id=? AND tur='Final'", (did, dn["id"]))
        kayitlar = q(c, """SELECT k.ogrenci_id, k.puan, k.harf, sv.puan AS vize, sf.puan AS final,
                                  o.ogrenci_no, o.ad, o.soyad, o.foto
                           FROM kayitlar k JOIN ogrenciler o ON o.id=k.ogrenci_id
                           LEFT JOIN sinav_sonuclari sv ON sv.sinav_id=? AND sv.ogrenci_id=o.id
                           LEFT JOIN sinav_sonuclari sf ON sf.sinav_id=? AND sf.ogrenci_id=o.id
                           WHERE k.ders_id=? AND k.donem_id=?""",
                     (vize["id"] if vize else -1, final["id"] if final else -1, did, dn["id"]))

        # Harf dağılımı (final notu henüz girilmemişse vize puanına göre tahmini dağılım + girilmiş harfler)
        harf_sirasi = ["AA", "BA", "BB", "CB", "CC", "DC", "DD", "FD", "FF", "DZ", "KP", "DV"]
        dagilim = {h: 0 for h in harf_sirasi}
        notlu = 0
        gecen = 0
        for k in kayitlar:
            h = k["harf"]
            if not h and k["vize"] is not None:
                h = seed_mod.harf_notu(k["vize"])
            if h in dagilim:
                dagilim[h] += 1
                notlu += 1
                if h not in ("FD", "FF", "DZ", "KP", "DV"):
                    gecen += 1

        # Devamsızlık risk listesi
        prog_saat = (q1(c, "SELECT SUM(saat) AS s FROM ders_programi WHERE ders_id=?", (did,)) or {}).get("s") or 2
        limit = int(prog_saat * DONEM_HAFTA * DEVAMSIZLIK_ORANI)
        risk = []
        for k in kayitlar:
            dev = q1(c, "SELECT COALESCE(SUM(saat),0) AS s FROM yoklama WHERE ogrenci_id=? AND ders_id=? AND durum='Devamsız'",
                     (k["ogrenci_id"], did))["s"]
            oran = dev / limit if limit else 0
            if oran >= 0.5:
                durum = "Devamsızlıktan kaldı" if dev > limit else ("Kritik" if oran >= 0.75 else "Dikkat")
                risk.append({
                    "ogrenci_id": k["ogrenci_id"], "ogrenci_no": k["ogrenci_no"],
                    "ad": k["ad"], "soyad": k["soyad"], "foto": k["foto"],
                    "devamsiz_saat": dev, "limit": limit, "oran": round(oran * 100), "durum": durum,
                })
        risk.sort(key=lambda x: (-x["devamsiz_saat"], x["ogrenci_no"]))

        return {
            "dersler": dersler, "ders_id": did, "ders": ders,
            "ogrenci_sayisi": len(kayitlar),
            "vize_ort": vize["ortalama"] if vize else None,
            "final_ort": final["ortalama"] if final else None,
            "basari_orani": round(gecen * 100 / notlu) if notlu else 0,
            "dagilim": [{"harf": h, "sayi": dagilim[h]} for h in harf_sirasi],
            "tahmini_not": all(k["harf"] is None for k in kayitlar),
            "devamsizlik_risk": risk,
        }

    # ============================================================== 7. E-İMZALI BELGELER
    EIMZA_TURLERI = [
        "Öğrenci Belgesi (E-İmzalı)",
        "Resmî Transkript Özeti (E-İmzalı)",
        "Disiplin Cezası Yoktur Belgesi (E-İmzalı)",
        "Staj Zorunluluk Belgesi (E-İmzalı)",
        "Öğrenim Ücreti / Harç Durum Belgesi (E-İmzalı)",
    ]

    def eimza_metin(tur, o, t, borc):
        if "Disiplin" in tur:
            return (f"Yukarıda kimlik bilgileri yer alan {o['ad']} {o['soyad']} adlı öğrencinin üniversitemizde öğrenim gördüğü "
                    f"süre boyunca herhangi bir disiplin cezası almadığı resmî kayıtlarımızla tasdik olunur.")
        if "Staj" in tur:
            return (f"Üniversitemiz {o['bolum']} programı müfredatı gereğince {o['ad']} {o['soyad']} adlı öğrencinin "
                    f"zorunlu yaz stajı yapması gerekmektedir. 5510 sayılı kanun kapsamında iş kazası ve meslek hastalığı sigortası üniversitemizce karşılanır.")
        if "Harç" in tur:
            dur = f"Toplam {borc:,.2f} TL bekleyen öğrenim ücreti bulunmaktadır." if borc > 0 else "Aktif dönem itibarıyla vadesi geçmiş veya bekleyen öğrenim ücreti borcu bulunmamaktadır."
            return f"Kayıtlı öğrencimiz {o['ad']} {o['soyad']} için mali durum kaydı: {dur}"
        if "Transkript" in tur:
            return (f"Kayıtlı öğrencimiz {o['ad']} {o['soyad']} ({o['ogrenci_no']}), {t['gano']:.2f} Genel Not Ortalaması (GANO) "
                    f"ve {t['kazanilan_akts']} başarılan AKTS (İngilizce: {t['ing_akts']} AKTS / %{t['ing_oran']}, Türkçe: {t['tr_akts']} AKTS) ile aktif öğrenimine devam etmektedir.")
        return (f"Yukarıda kimlik bilgileri yer alan {o['ad']} {o['soyad']} adlı kişinin T.C. Eylül Üniversitesi "
                f"{o['fakulte']} {o['bolum']} {o['sinif']}. sınıf kayıtlı aktif öğrencisi olduğu 5070 sayılı Elektronik İmza Kanunu kapsamında tasdik olunur.")

    @route("GET", "/api/e-imzali-belgeler")
    def ogr_eimza_liste(ctx):
        belgeler = q(ctx.conn, "SELECT * FROM e_imzali_belgeler WHERE ogrenci_id=? ORDER BY id DESC", (ctx.sid,))
        return {"turler": EIMZA_TURLERI, "belgeler": belgeler}

    @route("POST", "/api/e-imzali-belgeler")
    def ogr_eimza_olustur(ctx):
        gerekli(ctx.body, "belge_turu")
        tur = ctx.body["belge_turu"]
        if tur not in EIMZA_TURLERI:
            raise ApiError(400, "Geçersiz e-imzalı belge türü.")
        if q1(ctx.conn, "SELECT 1 FROM e_imzali_belgeler WHERE ogrenci_id=? AND belge_turu=? AND durum='Onay Bekliyor'", (ctx.sid, tur)):
            raise ApiError(400, "Bu belge türü için onay bekleyen bir talebiniz zaten bulunmaktadır.")
        simdi = datetime.now()
        talep_kod = f"TALEP-{simdi.year}-{secrets.token_hex(4).upper()}"
        acik = temiz(ctx.body.get("aciklama"), 300) or None
        cur = ctx.conn.execute(
            """INSERT INTO e_imzali_belgeler (ogrenci_id,belge_turu,dogrulama_kodu,imza_ozeti,imzalayan,tarih,gecerlilik_tarihi,durum,aciklama)
               VALUES (?,?,?,'','Rektörlük Onayı Bekleniyor',?,'','Onay Bekliyor',?)""",
            (ctx.sid, tur, talep_kod, simdi.isoformat(timespec="seconds"), acik),
        )
        ctx.conn.commit()
        return {"yeni_id": cur.lastrowid, "turler": EIMZA_TURLERI,
                "belgeler": q(ctx.conn, "SELECT * FROM e_imzali_belgeler WHERE ogrenci_id=? ORDER BY id DESC", (ctx.sid,))}

    @route("GET", r"/api/e-imzali-belgeler/(\d+)")
    def ogr_eimza_detay(ctx, bid):
        b = q1(ctx.conn, "SELECT * FROM e_imzali_belgeler WHERE id=? AND ogrenci_id=?", (bid, ctx.sid))
        if not b:
            raise ApiError(404, "E-imzalı belge bulunamadı.")
        if b["durum"] != "Geçerli (E-İmzalı)":
            raise ApiError(400, "Bu belge henüz onaylanıp e-imzalanmamıştır.")
        o = ogrenci_bilgisi(ctx.conn, ctx.sid)
        t = transkript_hesapla(ctx.conn, ctx.sid)
        borc = q1(ctx.conn, "SELECT COALESCE(SUM(tutar),0) AS s FROM ucretler WHERE ogrenci_id=? AND odeme_tarihi IS NULL", (ctx.sid,))["s"]
        o["gano"], o["kazanilan_akts"] = t["gano"], t["kazanilan_akts"]
        return {"belge": b, "ogrenci": o, "donem": aktif_donem(ctx.conn)["ad"], "metin": eimza_metin(b["belge_turu"], o, t, borc)}

    @route("GET", "/api/e-imzali-belgeler/dogrula", auth=False)
    def eimza_dogrula(ctx):
        kod = (ctx.query.get("kod") or [""])[0].strip().upper()
        if not kod:
            raise ApiError(400, "Doğrulama kodu giriniz.")
        b = q1(ctx.conn, """SELECT b.*, o.ogrenci_no, o.ad, o.soyad FROM e_imzali_belgeler b
                            JOIN ogrenciler o ON o.id=b.ogrenci_id
                            WHERE b.dogrulama_kodu=? AND b.durum='Geçerli (E-İmzalı)'""", (kod,))
        if not b:
            return {"gecerli": False, "mesaj": "Bu doğrulama koduna ait onaylı ve e-imzalı belge bulunamadı."}
        ad_m = b["ad"][0] + "*** " + b["soyad"][0] + "***"
        return {
            "gecerli": True, "belge_turu": b["belge_turu"], "dogrulama_kodu": b["dogrulama_kodu"],
            "imza_ozeti": b["imza_ozeti"], "imzalayan": b["imzalayan"], "tarih": b["tarih"],
            "gecerlilik_tarihi": b["gecerlilik_tarihi"], "durum": b["durum"], "sahip": ad_m,
        }

    @route("GET", "/api/personel/belgeler", auth="personel")
    def pers_eimza_liste(ctx):
        yonetici_gerekli(ctx)
        return q(ctx.conn, """SELECT b.*, o.ogrenci_no, o.ad, o.soyad, o.foto
                              FROM e_imzali_belgeler b JOIN ogrenciler o ON o.id=b.ogrenci_id
                              ORDER BY (b.durum != 'Onay Bekliyor'), b.id DESC LIMIT 60""")

    @route("PUT", r"/api/personel/belgeler/(\d+)", auth="personel")
    def pers_eimza_karar(ctx, bid):
        yonetici_gerekli(ctx)
        gerekli(ctx.body, "durum")
        karar = ctx.body["durum"]
        if karar not in ("Onayla", "Reddet"):
            raise ApiError(400, "Karar 'Onayla' veya 'Reddet' olmalıdır.")
        b = q1(ctx.conn, "SELECT * FROM e_imzali_belgeler WHERE id=?", (bid,))
        if not b:
            raise ApiError(404, "Belge talebi bulunamadı.")
        if b["durum"] != "Onay Bekliyor":
            raise ApiError(400, "Bu talep zaten sonuçlandırılmış.")
        simdi = datetime.now()
        acik = temiz(ctx.body.get("aciklama"), 300) or None
        if karar == "Onayla":
            kod = f"EIMZA-{simdi.year}-{secrets.token_hex(4).upper()}"
            ozet = "SHA256:" + hashlib.sha256(f"{b['ogrenci_id']}:{b['belge_turu']}:{kod}:{simdi.isoformat()}".encode()).hexdigest()[:32].upper()
            gec = (bugun() + timedelta(days=90)).isoformat()
            imzalayan = personel_ad_soyad(ctx) + " · Rektörlük"
            ctx.conn.execute(
                """UPDATE e_imzali_belgeler SET dogrulama_kodu=?, imza_ozeti=?, imzalayan=?, tarih=?, gecerlilik_tarihi=?,
                   durum='Geçerli (E-İmzalı)', aciklama=? WHERE id=?""",
                (kod, ozet, imzalayan, simdi.isoformat(timespec="seconds"), gec, acik, bid),
            )
            bildirim_gonder(ctx.conn, [b["ogrenci_id"]], f"E-İmzalı Belgeniz Onaylandı",
                            f"{b['belge_turu']} talebiniz Rektörlük tarafından onaylanarak elektronik olarak imzalandı. Doğrulama Kodu: {kod}.",
                            tur="belge", mail=True, sms=True)
        else:
            not_ = acik or "Belge talebiniz uygun bulunmamıştır."
            ctx.conn.execute(
                "UPDATE e_imzali_belgeler SET durum='Reddedildi', imzalayan=?, aciklama=? WHERE id=?",
                (personel_ad_soyad(ctx) + " · Rektörlük", not_, bid),
            )
            bildirim_gonder(ctx.conn, [b["ogrenci_id"]], f"Belge Talebiniz Reddedildi",
                            f"{b['belge_turu']} talebiniz reddedildi. Gerekçe: {not_}",
                            tur="belge", mail=True, sms=True)
        ctx.conn.commit()
        return pers_eimza_liste(ctx)

    # ============================================================== 8. EXCEL / CSV DIŞA AKTARIM (UTF-8 BOM)
    def csv_raw(basliklar, satirlar, dosya_adi):
        buf = io.StringIO()
        w = csv.writer(buf, delimiter=";")
        # Excel formül enjeksiyonuna karşı: =, +, -, @ ile başlayan hücreleri metne çevir
        def guvenli_hucre(v):
            if isinstance(v, str) and v[:1] in ("=", "+", "-", "@"):
                return "'" + v
            return v
        w.writerow(basliklar)
        for s in satirlar:
            w.writerow([guvenli_hucre(v) for v in s])
        return Raw(("\ufeff" + buf.getvalue()).encode("utf-8"), "text/csv; charset=utf-8", dosya_adi)

    @route("GET", "/api/personel/notlar/disa-aktar", auth="personel")
    def pers_notlar_csv(ctx):
        c = ctx.conn
        dn = aktif_donem(c)
        dersler = yetkili_dersler(ctx, dn["id"])
        if not dersler:
            raise ApiError(404, "Yetkili ders bulunamadı.")
        did = int(ctx.query["ders_id"][0]) if "ders_id" in ctx.query else dersler[0]["id"]
        ders = ders_yetki_kontrol(ctx, did)
        vize = q1(c, "SELECT id FROM sinavlar WHERE ders_id=? AND donem_id=? AND tur='Vize'", (did, dn["id"]))
        final = q1(c, "SELECT id FROM sinavlar WHERE ders_id=? AND donem_id=? AND tur='Final'", (did, dn["id"]))
        rows = q(c, """SELECT o.ogrenci_no, o.ad, o.soyad, sv.puan AS vize, sf.puan AS final, k.puan AS ort, k.harf
                       FROM kayitlar k JOIN ogrenciler o ON o.id=k.ogrenci_id
                       LEFT JOIN sinav_sonuclari sv ON sv.sinav_id=? AND sv.ogrenci_id=o.id
                       LEFT JOIN sinav_sonuclari sf ON sf.sinav_id=? AND sf.ogrenci_id=o.id
                       WHERE k.ders_id=? AND k.donem_id=? ORDER BY o.ogrenci_no""",
                 (vize["id"] if vize else -1, final["id"] if final else -1, did, dn["id"]))
        satirlar = [[r["ogrenci_no"], r["ad"], r["soyad"], r["vize"] if r["vize"] is not None else "",
                     r["final"] if r["final"] is not None else "", r["ort"] if r["ort"] is not None else "", r["harf"] or ""] for r in rows]
        return csv_raw(["Öğrenci No", "Ad", "Soyad", "Vize", "Final", "Ortalama", "Harf Notu"], satirlar, f"{ders['kod']}_not_listesi.csv")

    @route("GET", "/api/personel/yoklama/disa-aktar", auth="personel")
    def pers_yoklama_csv(ctx):
        c = ctx.conn
        dn = aktif_donem(c)
        dersler = yetkili_dersler(ctx, dn["id"])
        if not dersler:
            raise ApiError(404, "Yetkili ders bulunamadı.")
        did = int(ctx.query["ders_id"][0]) if "ders_id" in ctx.query else dersler[0]["id"]
        ders = ders_yetki_kontrol(ctx, did)
        prog_saat = (q1(c, "SELECT SUM(saat) AS s FROM ders_programi WHERE ders_id=?", (did,)) or {}).get("s") or 2
        limit = int(prog_saat * DONEM_HAFTA * DEVAMSIZLIK_ORANI)
        ogrler = q(c, """SELECT o.id, o.ogrenci_no, o.ad, o.soyad FROM kayitlar k JOIN ogrenciler o ON o.id=k.ogrenci_id
                         WHERE k.ders_id=? AND k.donem_id=? ORDER BY o.ogrenci_no""", (did, dn["id"]))
        satirlar = []
        for o in ogrler:
            kat = q1(c, "SELECT COALESCE(SUM(saat),0) AS s FROM yoklama WHERE ogrenci_id=? AND ders_id=? AND durum='Katıldı'", (o["id"], did))["s"]
            dev = q1(c, "SELECT COALESCE(SUM(saat),0) AS s FROM yoklama WHERE ogrenci_id=? AND ders_id=? AND durum='Devamsız'", (o["id"], did))["s"]
            rap = q1(c, "SELECT COALESCE(SUM(saat),0) AS s FROM yoklama WHERE ogrenci_id=? AND ders_id=? AND durum='Raporlu'", (o["id"], did))["s"]
            dur = "Devamsızlıktan Kaldı" if dev > limit else ("Kritik" if limit and dev / limit >= 0.75 else "Güvenli")
            satirlar.append([o["ogrenci_no"], o["ad"], o["soyad"], kat, dev, rap, limit, dur])
        return csv_raw(["Öğrenci No", "Ad", "Soyad", "Katıldı (Saat)", "Devamsız (Saat)", "Raporlu (Saat)", "Devamsızlık Sınırı", "Durum"],
                       satirlar, f"{ders['kod']}_yoklama_ozeti.csv")

    @route("GET", "/api/personel/guvenlik/disa-aktar", auth="personel")
    def pers_guvenlik_csv(ctx):
        yonetici_gerekli(ctx)
        rapor_tarihi = (ctx.query.get("tarih") or [bugun().isoformat()])[0]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", rapor_tarihi):
            rapor_tarihi = bugun().isoformat()
        gunluk = q(ctx.conn, """SELECT h.tarih, o.ogrenci_no, o.ad, o.soyad, h.guvenlik_onayi, h.islem_yapan, h.guvenlik_notu
                                FROM kampus_hareketleri h JOIN ogrenciler o ON o.id=h.ogrenci_id
                                WHERE substr(h.tarih, 1, 10) = ? ORDER BY h.id DESC""", (rapor_tarihi,))
        satirlar = [[h["tarih"], h["ogrenci_no"], f"{h['ad']} {h['soyad']}",
                     "Güvenlik Acil Geçiş" if h["guvenlik_onayi"] else "Turnike Geçişi",
                     h["islem_yapan"] or ("Güvenlik Birimi" if h["guvenlik_onayi"] else "Otomatik Turnike"),
                     h["guvenlik_notu"] or "Standart turnike geçişi"] for h in gunluk]
        return csv_raw(["Tarih / Saat", "Öğrenci No", "Ad Soyad", "Geçiş Türü", "İşlemi Yapan", "Açıklama"],
                       satirlar, f"guvenlik_gun_sonu_{rapor_tarihi}.csv")

    # ============================================================== 9. AKADEMİK TAKVİM, YEMEKHANE & RİNG SAATLERİ
    @route("GET", "/api/kampus-yasam")
    def ogr_kampus_yasam(ctx):
        c = ctx.conn
        return {
            "takvim": q(c, "SELECT * FROM akademik_takvim ORDER BY baslangic"),
            "yemekhane": q(c, "SELECT * FROM yemekhane_menu ORDER BY tarih"),
            "ringler": q(c, "SELECT * FROM ring_saatleri ORDER BY id"),
        }

    # ============================================================== 10. YEMEKHANE BAKİYE YÜKLEME & TURNİKE ENTEGRASYONU
    OGUN_UCRETI = 35.0

    def yemekhane_durum_al(conn, sid):
        row = q1(conn, "SELECT * FROM yemekhane_bakiye WHERE ogrenci_id=?", (sid,))
        if not row:
            simdi = datetime.now().isoformat(timespec="seconds")
            conn.execute("INSERT INTO yemekhane_bakiye (ogrenci_id,bakiye,son_guncelleme) VALUES (?,0,?)", (sid, simdi))
            conn.commit()
            row = q1(conn, "SELECT * FROM yemekhane_bakiye WHERE ogrenci_id=?", (sid,))
        return row

    @route("GET", "/api/yemekhane")
    def ogr_yemekhane(ctx):
        c, sid = ctx.conn, ctx.sid
        yb = yemekhane_durum_al(c, sid)
        kd = kampus_durum_al(c, sid)
        isl = q(c, "SELECT * FROM yemekhane_islemler WHERE ogrenci_id=? ORDER BY id DESC LIMIT 20", (sid,))
        return {
            "bakiye": round(yb["bakiye"], 2),
            "ogun_ucreti": OGUN_UCRETI,
            "aktif_kod": kd["aktif_kod"],
            "islemler": isl,
        }

    @route("POST", "/api/yemekhane/yukle")
    def ogr_yemekhane_yukle(ctx):
        c, sid, b = ctx.conn, ctx.sid, ctx.body
        gerekli(b, "tutar")
        try:
            tutar = round(float(b["tutar"]), 2)
        except (TypeError, ValueError):
            raise ApiError(400, "Geçerli bir tutar giriniz.")
        if not 10 <= tutar <= 5000:
            raise ApiError(400, "Yükleme tutarı 10 ₺ ile 5.000 ₺ arasında olmalıdır.")
        yb = yemekhane_durum_al(c, sid)
        yeni_bak = round(yb["bakiye"] + tutar, 2)
        simdi = datetime.now().isoformat(timespec="seconds")
        c.execute("UPDATE yemekhane_bakiye SET bakiye=?, son_guncelleme=? WHERE ogrenci_id=?", (yeni_bak, simdi, sid))
        c.execute(
            "INSERT INTO yemekhane_islemler (ogrenci_id,tur,tutar,kalan_bakiye,aciklama,tarih) VALUES (?,?,?,?,?,?)",
            (sid, "Yükleme", tutar, yeni_bak, "Online bakiye yükleme", simdi),
        )
        c.commit()
        return ogr_yemekhane(ctx)

    @route("POST", "/api/yemekhane/turnike")
    def ogr_yemekhane_turnike(ctx):
        c, sid, b = ctx.conn, ctx.sid, ctx.body
        gerekli(b, "kod")
        durum = kampus_durum_al(c, sid)
        if b["kod"].strip() != durum["aktif_kod"]:
            raise ApiError(409, "Bu karekod daha önce kullanılmış veya süresi dolmuş. Lütfen güncel karekodu okutun.")
        yb = yemekhane_durum_al(c, sid)
        if yb["bakiye"] < OGUN_UCRETI:
            raise ApiError(400, f"Yemekhane bakiyeniz yetersiz ({yb['bakiye']:.2f} ₺). Öğün ücreti {OGUN_UCRETI:.2f} ₺; lütfen bakiye yükleyiniz.")
        o = q1(c, "SELECT ogrenci_no FROM ogrenciler WHERE id=?", (sid,))
        simdi = datetime.now().isoformat(timespec="seconds")
        yeni_bak = round(yb["bakiye"] - OGUN_UCRETI, 2)
        yeni_kod = yeni_qr_kod(o["ogrenci_no"])
        c.execute("UPDATE yemekhane_bakiye SET bakiye=?, son_guncelleme=? WHERE ogrenci_id=?", (yeni_bak, simdi, sid))
        c.execute(
            "INSERT INTO yemekhane_islemler (ogrenci_id,tur,tutar,kalan_bakiye,aciklama,tarih) VALUES (?,?,?,?,?,?)",
            (sid, "Turnike Geçişi", -OGUN_UCRETI, yeni_bak, f"Yemekhane turnike geçişi ({durum['aktif_kod']})", simdi),
        )
        c.execute("UPDATE kampus_durum SET aktif_kod=?, kod_olusturma=? WHERE ogrenci_id=?", (yeni_kod, simdi, sid))
        c.commit()
        return ogr_yemekhane(ctx)

    # ============================================================== 11. KAMPÜS SAĞLIK / REVİR & PDR (+ RAPOR → DEVAMSIZLIK)
    SAGLIK_BIRIMLERI = ("Revir (Genel Muayene)", "Psikolojik Danışmanlık (PDR)", "Diş Sağlığı")

    @route("GET", "/api/saglik")
    def ogr_saglik(ctx):
        c, sid = ctx.conn, ctx.sid
        return {
            "birimler": list(SAGLIK_BIRIMLERI),
            "randevular": q(c, "SELECT * FROM saglik_randevular WHERE ogrenci_id=? ORDER BY tarih DESC, saat DESC", (sid,)),
            "raporlar": q(c, "SELECT * FROM saglik_raporlari WHERE ogrenci_id=? ORDER BY id DESC", (sid,)),
        }

    @route("POST", "/api/saglik/randevu")
    def ogr_saglik_randevu(ctx):
        b = ctx.body
        gerekli(b, "birim", "tarih", "saat")
        if b["birim"] not in SAGLIK_BIRIMLERI:
            raise ApiError(400, "Geçersiz sağlık birimi.")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", b["tarih"]):
            raise ApiError(400, "Geçerli bir tarih seçiniz.")
        ctx.conn.execute(
            "INSERT INTO saglik_randevular (ogrenci_id,birim,tarih,saat,not_,durum,olusturma) VALUES (?,?,?,?,?,'Onaylandı',?)",
            (ctx.sid, b["birim"], b["tarih"], temiz(b["saat"], 10), temiz(b.get("not_"), 400), datetime.now().isoformat(timespec="seconds")),
        )
        ctx.conn.commit()
        return ogr_saglik(ctx)

    @route("DELETE", r"/api/saglik/randevu/(\d+)")
    def ogr_saglik_randevu_iptal(ctx, rid):
        cur = ctx.conn.execute("UPDATE saglik_randevular SET durum='İptal Edildi' WHERE id=? AND ogrenci_id=?", (rid, ctx.sid))
        if cur.rowcount == 0:
            raise ApiError(404, "Randevu bulunamadı.")
        ctx.conn.commit()
        return ogr_saglik(ctx)

    @route("POST", "/api/saglik/rapor")
    def ogr_saglik_rapor(ctx):
        b = ctx.body
        gerekli(b, "kurum", "baslangic", "bitis")
        if b["bitis"] < b["baslangic"]:
            raise ApiError(400, "Bitiş tarihi başlangıç tarihinden önce olamaz.")
        dosya_adi = dosya_yolu = dosya_tipi = None
        if "dosya" in ctx.files:
            dosya_adi, dosya_yolu, dosya_tipi = dosya_kaydet(ctx.files["dosya"], f"rapor_ogr{ctx.sid}")
        ctx.conn.execute(
            """INSERT INTO saglik_raporlari (ogrenci_id,kurum,baslangic,bitis,aciklama,dosya_adi,dosya_yolu,dosya_tipi,durum,tarih)
               VALUES (?,?,?,?,?,?,?,?,'İnceleniyor',?)""",
            (ctx.sid, temiz(b["kurum"], 140), b["baslangic"], b["bitis"], temiz(b.get("aciklama"), 500),
             dosya_adi, dosya_yolu, dosya_tipi, bugun().isoformat()),
        )
        ctx.conn.commit()
        return ogr_saglik(ctx)

    @route("GET", r"/api/saglik/rapor/(\d+)/dosya")
    def ogr_saglik_rapor_indir(ctx, rid):
        r = q1(ctx.conn, "SELECT dosya_adi, dosya_yolu, dosya_tipi FROM saglik_raporlari WHERE id=? AND ogrenci_id=?", (rid, ctx.sid))
        if not r or not r["dosya_yolu"]:
            raise ApiError(404, "Rapor dosyası bulunamadı.")
        veri = dosya_oku(r["dosya_yolu"])
        if veri is None:
            raise ApiError(404, "Dosya sunucuda bulunamadı.")
        return Raw(veri, r["dosya_tipi"] or "application/octet-stream", r["dosya_adi"] or "saglik_raporu.pdf")

    @route("GET", "/api/personel/saglik", auth="personel")
    def pers_saglik(ctx):
        yonetici_gerekli(ctx)
        c = ctx.conn
        return {
            "raporlar": q(c, """SELECT r.*, o.ogrenci_no, o.ad, o.soyad, o.foto
                                FROM saglik_raporlari r JOIN ogrenciler o ON o.id=r.ogrenci_id
                                ORDER BY (r.durum != 'İnceleniyor'), r.id DESC"""),
            "randevular": q(c, """SELECT r.*, o.ogrenci_no, o.ad, o.soyad, o.foto
                                  FROM saglik_randevular r JOIN ogrenciler o ON o.id=r.ogrenci_id
                                  ORDER BY r.tarih DESC, r.saat DESC LIMIT 40"""),
        }

    @route("GET", r"/api/personel/saglik/rapor/(\d+)/dosya", auth="personel")
    def pers_saglik_rapor_indir(ctx, rid):
        yonetici_gerekli(ctx)
        r = q1(ctx.conn, "SELECT dosya_adi, dosya_yolu, dosya_tipi FROM saglik_raporlari WHERE id=?", (rid,))
        if not r or not r["dosya_yolu"]:
            raise ApiError(404, "Rapor dosyası bulunamadı.")
        veri = dosya_oku(r["dosya_yolu"])
        if veri is None:
            raise ApiError(404, "Dosya sunucuda bulunamadı.")
        return Raw(veri, r["dosya_tipi"] or "application/octet-stream", r["dosya_adi"] or "saglik_raporu.pdf")

    @route("PUT", r"/api/personel/saglik/rapor/(\d+)", auth="personel")
    def pers_saglik_rapor_karar(ctx, rid):
        yonetici_gerekli(ctx)
        c, b = ctx.conn, ctx.body
        gerekli(b, "durum")
        durum = b["durum"]
        if durum not in ("Onaylandı", "Reddedildi"):
            raise ApiError(400, "Durum Onaylandı veya Reddedildi olmalıdır.")
        r = q1(c, "SELECT * FROM saglik_raporlari WHERE id=?", (rid,))
        if not r:
            raise ApiError(404, "Sağlık raporu bulunamadı.")
        yanit = temiz(b.get("yanit"), 400) or (
            "Sağlık raporunuz onaylandı ve ilgili tarihlerdeki ders yoklamalarınız otomatik 'Raporlu' olarak güncellendi."
            if durum == "Onaylandı" else "Sağlık raporu uygun bulunmamıştır."
        )
        aktarilan = 0
        if durum == "Onaylandı":
            # 1) Mevcut Devamsız kayıtlarını Raporlu'ya çevir
            cur = c.execute(
                """UPDATE yoklama SET durum='Raporlu'
                   WHERE ogrenci_id=? AND tarih>=? AND tarih<=? AND durum='Devamsız'""",
                (r["ogrenci_id"], r["baslangic"], r["bitis"]),
            )
            aktarilan += cur.rowcount
            # 2) İlgili tarih aralığında programı olan ama henüz yoklaması girilmemiş derslere Raporlu ekle
            dn = aktif_donem(c)
            prog = q(c, """SELECT p.ders_id, p.gun, p.saat FROM ders_programi p
                           JOIN kayitlar k ON k.ders_id=p.ders_id AND k.donem_id=? AND k.ogrenci_id=?""",
                     (dn["id"], r["ogrenci_id"]))
            try:
                t0 = datetime.fromisoformat(r["baslangic"][:10]).date()
                t1 = datetime.fromisoformat(r["bitis"][:10]).date()
                gun_say = min(30, max(0, (t1 - t0).days))
                for off in range(gun_say + 1):
                    g = t0 + timedelta(days=off)
                    g_iso = g.isoformat()
                    for p in prog:
                        if p["gun"] == g.isoweekday():
                            ex = q1(c, "SELECT id, durum FROM yoklama WHERE ogrenci_id=? AND ders_id=? AND tarih=?",
                                    (r["ogrenci_id"], p["ders_id"], g_iso))
                            if not ex:
                                c.execute("INSERT INTO yoklama (ogrenci_id,ders_id,tarih,saat,durum) VALUES (?,?,?,?,'Raporlu')",
                                          (r["ogrenci_id"], p["ders_id"], g_iso, p["saat"] or 2))
                                aktarilan += 1
            except ValueError:
                pass
        c.execute("UPDATE saglik_raporlari SET durum=?, yanit=?, aktarilan_ders=? WHERE id=?",
                  (durum, yanit, aktarilan, rid))
        bildirim_gonder(c, [r["ogrenci_id"]], f"Sağlık Raporunuz: {durum}",
                        f"{r['baslangic']} – {r['bitis']} tarihli sağlık raporunuz '{durum}'. {yanit}"
                        + (f" ({aktarilan} ders yoklaması Raporlu işlendi.)" if aktarilan else ""),
                        tur="saglik", mail=True, sms=True)
        c.commit()
        return pers_saglik(ctx)

    # ============================================================== 12. ENGELSİZ KAMPÜS & ACİL YARDIM (SOS)
    ERISILEBILIR_ROTALAR = [
        {"ad": "Ana Kapı → Rektörlük → Mühendislik Fakültesi", "mesafe": "320 m", "ozellik": "Kesintisiz %4 eğimli rampa, hissedilebilir sarı kılavuz yüzeyi, tüm katlarda geniş asansör"},
        {"ad": "Mühendislik Fakültesi → Merkez Kütüphane → Yemekhane", "mesafe": "240 m", "ozellik": "Düz ayak zemin, otomatik fotoselli kapılar, sesli yönlendirme panosu, erişilebilir WC"},
        {"ad": "Ana Kapı → Kampüs Reviri & Sağlık Merkezi", "mesafe": "180 m", "ozellik": "Ambulans ve tekerlekli sandalye öncelikli geçiş yolu, 7/24 acil çağrı noktası"},
        {"ad": "Yurtlar → Ring Durağı → Eğitim Blokları", "mesafe": "410 m", "ozellik": "Alçak tabanlı engelsiz ring araçları (R1 & R3), rampalı durak platformu"},
    ]
    SOS_KONUMLAR = ["Ana Kapı", "Mühendislik Fakültesi", "Merkez Kütüphane", "Yemekhane", "Kampüs Reviri", "Öğrenci Yurtları", "Spor Alanı"]

    @route("GET", "/api/engelsiz-sos")
    def ogr_engelsiz_sos(ctx):
        return {
            "rotalar": ERISILEBILIR_ROTALAR,
            "konumlar": SOS_KONUMLAR,
            "cagrilar": q(ctx.conn, "SELECT * FROM sos_cagrilari WHERE ogrenci_id=? ORDER BY id DESC LIMIT 15", (ctx.sid,)),
        }

    @route("POST", "/api/sos")
    def ogr_sos_gonder(ctx):
        b = ctx.body
        gerekli(b, "konum")
        konum = temiz(b["konum"], 100)
        acik = temiz(b.get("aciklama"), 300) or "Acil yardım talebi"
        simdi = datetime.now().isoformat(timespec="seconds")
        ctx.conn.execute(
            "INSERT INTO sos_cagrilari (ogrenci_id,konum,aciklama,durum,tarih) VALUES (?,?,?,'Aktif',?)",
            (ctx.sid, konum, acik, simdi),
        )
        ctx.conn.commit()
        return ogr_engelsiz_sos(ctx)

    @route("PUT", r"/api/personel/guvenlik/sos/(\d+)", auth="personel")
    def pers_sos_mudahale(ctx, sid_):
        if ctx.user.get("rol") != "guvenlik":
            raise ApiError(403, "SOS çağrılarına doğrudan kampüs güvenlik birimi müdahale eder.")
        c, b = ctx.conn, ctx.body
        s = q1(c, "SELECT * FROM sos_cagrilari WHERE id=?", (sid_,))
        if not s:
            raise ApiError(404, "SOS çağrısı bulunamadı.")
        durum = b.get("durum") if b.get("durum") in ("Müdahale Edildi", "Çözüldü") else "Müdahale Edildi"
        not_ = temiz(b.get("mudahale_notu"), 300) or "Güvenlik ekibi olay yerine yönlendirildi ve destek sağlandı."
        gorevli = personel_ad_soyad(ctx) + " (Güvenlik)"
        simdi = datetime.now().isoformat(timespec="seconds")
        c.execute("UPDATE sos_cagrilari SET durum=?, mudahale_eden=?, mudahale_notu=?, cozum_tarihi=? WHERE id=?",
                  (durum, gorevli, not_, simdi, sid_))
        bildirim_gonder(c, [s["ogrenci_id"]], f"Acil Yardım (SOS) Yanıtı: {durum}",
                        f"{s['konum']} konumundaki SOS çağrınız için güvenlik birimi işlem yaptı: {not_}",
                        tur="guvenlik", mail=False, sms=True)
        c.commit()
        return pers_guvenlik(ctx)
