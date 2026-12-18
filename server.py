#!/usr/bin/env python3
"""Eylül Üniversitesi — Öğrenci Bilgilendirme Sistemi (sunucu).

Yalnızca Python standart kütüphanesi kullanır. Veriler SQLite (ogrenci.db) dosyasında tutulur.
Çalıştırma:  python3 server.py   →  http://localhost:8000
"""
import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import sys
import time
from datetime import date, datetime, timedelta
from email.parser import BytesParser
from email.policy import default as email_default_policy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlparse

import bildirim_kanali
import seed as seed_mod
from schema import SCHEMA, migrasyon_uygula

BASE = os.path.dirname(os.path.abspath(__file__))
bildirim_kanali.dotenv_yukle(os.path.join(BASE, ".env"))
DB_PATH = os.environ.get("OGRENCI_DB", os.path.join(BASE, "ogrenci.db"))
STATIC = os.path.join(BASE, "static")
UPLOADS = os.path.join(BASE, "uploads")
IZINLI_UZANTILAR = {".pdf", ".docx", ".doc", ".zip", ".rar", ".txt", ".png", ".jpg", ".jpeg", ".pptx", ".xlsx", ".csv", ".md"}
MAKS_DOSYA_BYTE = 10_000_000
DONEM_HAFTA = 14
DEVAMSIZLIK_ORANI = 0.30
PROGRAM_AKTS = 240
OTURUM_GUN = 7
OTURUM_HAREKETSIZ_DK = 15
KATSAYI = {"AA": 4.0, "BA": 3.5, "BB": 3.0, "CB": 2.5, "CC": 2.0, "DC": 1.5, "DD": 1.0, "FD": 0.5, "FF": 0.0, "DZ": 0.0, "KP": 0.0}
ORTALAMA_DISI_HARFLER = {"TR", "YT", "YZ", "EK", "MU", "DV", "ÇK"}
BASARISIZ_HARFLER = {"FD", "FF", "DZ", "KP", "YZ"}
OZEL_HARFLER = {"DV", "DZ", "KP", "TR", "YT", "YZ", "EK", "MU", "ÇK"}
GUNLER = ["", "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def bugun():
    return date.today()


# ------------------------------------------------------------------ veritabanı
def baglan():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def veritabani_hazirla(yeniden=False):
    os.makedirs(UPLOADS, exist_ok=True)
    if yeniden and os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = baglan()
    conn.executescript(SCHEMA)
    migrasyon_uygula(conn)
    if conn.execute("SELECT COUNT(*) FROM ogrenciler").fetchone()[0] == 0:
        print("Örnek veriler oluşturuluyor...")
        seed_mod.seed(conn)
    else:
        seed_mod.personel_ekle(conn)
        seed_mod.mesajlar_ekle(conn)
        seed_mod.yeni_modulleri_doldur(conn)
        seed_mod.fotograflari_senkronla(conn, STATIC)
    conn.close()


def q(conn, sql, args=()):
    return [dict(r) for r in conn.execute(sql, args)]


def q1(conn, sql, args=()):
    r = conn.execute(sql, args).fetchone()
    return dict(r) if r else None


class ApiError(Exception):
    def __init__(self, status, mesaj):
        super().__init__(mesaj)
        self.status = status
        self.mesaj = mesaj


class Raw:
    def __init__(self, body, content_type, filename=None, inline=False):
        self.body, self.content_type, self.filename, self.inline = body, content_type, filename, inline


class Ctx:
    def __init__(self, conn, user, body, query, ip, files=None):
        self.conn, self.user, self.body, self.query, self.ip = conn, user, body, query, ip
        self.files = files or {}

    @property
    def sid(self):
        return self.user["id"]


def multipart_coz(content_type, ham):
    baslik = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("latin-1")
    msg = BytesParser(policy=email_default_policy).parsebytes(baslik + ham)
    body, files = {}, {}
    if not msg.is_multipart():
        return body, files
    for parca in msg.iter_parts():
        ad = parca.get_param("name", header="content-disposition")
        if not ad:
            continue
        dosya_adi = parca.get_filename()
        veri = parca.get_payload(decode=True) or b""
        if dosya_adi is not None:
            if dosya_adi and veri:
                files[ad] = {"ad": os.path.basename(dosya_adi), "tip": parca.get_content_type(), "veri": veri}
        else:
            body[ad] = veri.decode("utf-8", errors="replace")
    return body, files


def dosya_kaydet(fobj, onek):
    ad = os.path.basename(fobj["ad"]).strip()
    _, uz = os.path.splitext(ad.lower())
    if uz not in IZINLI_UZANTILAR:
        raise ApiError(400, f"Desteklenmeyen dosya türü ({uz or 'yok'}). İzin verilenler: PDF, DOCX, ZIP, TXT, PNG, JPG, PPTX, XLSX.")
    if len(fobj["veri"]) > MAKS_DOSYA_BYTE:
        raise ApiError(400, "Dosya boyutu en fazla 10 MB olabilir.")
    os.makedirs(UPLOADS, exist_ok=True)
    saklanan = f"{onek}_{secrets.token_hex(8)}{uz}"
    with open(os.path.join(UPLOADS, saklanan), "wb") as f:
        f.write(fobj["veri"])
    tip = fobj.get("tip") or mimetypes.guess_type(ad)[0] or "application/octet-stream"
    return ad[:140], saklanan, tip


def dosya_sil(saklanan):
    if not saklanan:
        return
    tam = os.path.normpath(os.path.join(UPLOADS, os.path.basename(saklanan)))
    if tam.startswith(UPLOADS + os.sep) and os.path.isfile(tam):
        try:
            os.remove(tam)
        except OSError:
            pass


def dosya_oku(saklanan):
    if not saklanan:
        return None
    tam = os.path.normpath(os.path.join(UPLOADS, os.path.basename(saklanan)))
    if not tam.startswith(UPLOADS + os.sep) or not os.path.isfile(tam):
        return None
    with open(tam, "rb") as f:
        return f.read()


ROUTES = []


def route(method, pattern, auth=True):
    def deco(f):
        ROUTES.append((method, re.compile("^" + pattern + "$"), f, auth))
        return f
    return deco


def gerekli(body, *alanlar):
    for a in alanlar:
        v = body.get(a)
        if v is None or (isinstance(v, str) and not v.strip()):
            raise ApiError(400, f"'{a}' alanı zorunludur.")


def temiz(v, maks=500):
    return (v or "").strip()[:maks] if isinstance(v, str) else v


def tel_gecerli(t):
    rakam = re.sub(r"\D", "", t or "")
    return 10 <= len(rakam) <= 13


def iban_gecerli(iban):
    iban = re.sub(r"\s", "", iban or "").upper()
    if not re.fullmatch(r"TR\d{24}", iban):
        return False
    return int(iban[4:] + "2927" + iban[2:4]) % 97 == 1


def iban_bicim(iban):
    iban = re.sub(r"\s", "", iban).upper()
    return " ".join(iban[i:i + 4] for i in range(0, len(iban), 4))


# ------------------------------------------------------------------ yardımcı hesaplar
def aktif_donem(conn):
    return q1(conn, "SELECT * FROM donemler WHERE aktif=1")


def guncel_dersler(conn, sid):
    d = aktif_donem(conn)
    return q(conn, """SELECT d.*, k.id AS kayit_id FROM kayitlar k JOIN dersler d ON d.id=k.ders_id
                      WHERE k.ogrenci_id=? AND k.donem_id=? ORDER BY d.kod""", (sid, d["id"]))


def bildirim_gonder(conn, ogrenci_ids, baslik, mesaj, tur="genel", duyuru_id=None, mail=False, sms=False):
    if not ogrenci_ids:
        return 0
    simdi = datetime.now().isoformat(timespec="seconds")
    kanal = " + ".join(k for k, f in (("Sistem", True), ("E-posta", mail), ("SMS", sms)) if f)
    ph = ",".join("?" for _ in ogrenci_ids)
    ogrler = q(conn, f"SELECT id, eposta, telefon FROM ogrenciler WHERE id IN ({ph})", tuple(ogrenci_ids))
    ay = bildirim_kanali.ayar_oku(conn)
    mail_gorevler, sms_gorevler = [], []
    m_ilk = "Gönderiliyor (SMTP)" if ay["smtp_host"] else "Gönderildi"
    s_ilk = "Gönderiliyor (SMS)" if ay["sms_url"] else "İletildi"
    for o in ogrler:
        conn.execute(
            "INSERT INTO bildirimler (ogrenci_id,baslik,mesaj,kanal,tur,tarih,okundu) VALUES (?,?,?,?,?,?,0)",
            (o["id"], baslik[:140], mesaj[:2000], kanal, tur, simdi),
        )
        if mail and o["eposta"]:
            cur = conn.execute(
                "INSERT INTO iletim_kayitlari (duyuru_id,ogrenci_id,kanal,alici,konu,icerik,durum,tarih) VALUES (?,?,?,?,?,?,?,?)",
                (duyuru_id, o["id"], "E-posta", o["eposta"], baslik[:140], mesaj[:2000], m_ilk, simdi),
            )
            if ay["smtp_host"]:
                mail_gorevler.append((cur.lastrowid, o["eposta"], baslik[:140], mesaj))
        if sms and o["telefon"]:
            sms_metin = f"{baslik[:80]}: {mesaj[:320]}"
            cur = conn.execute(
                "INSERT INTO iletim_kayitlari (duyuru_id,ogrenci_id,kanal,alici,konu,icerik,durum,tarih) VALUES (?,?,?,?,?,?,?,?)",
                (duyuru_id, o["id"], "SMS", o["telefon"], baslik[:140], sms_metin, s_ilk, simdi),
            )
            if ay["sms_url"]:
                sms_gorevler.append((cur.lastrowid, o["telefon"], sms_metin))
    if mail_gorevler or sms_gorevler:
        # Çağıranın işlemi (not kaydı vb.) yarım commit edilmesin; arka plan iş parçacığı sonuçları
        # kayıtlar commit olduktan sonra yazar (yeniden deneme ile).
        bildirim_kanali.toplu_gonder_arkaplan(baglan, mail_gorevler, sms_gorevler, ay)
    return len(ogrler)


def transkript_hesapla(conn, sid):
    donemler = q(conn, "SELECT * FROM donemler ORDER BY id")
    kayit = q(conn, """SELECT k.donem_id, k.puan, k.harf, d.id AS ders_id, d.kod, d.ad, d.akts, d.kredi, d.tur, d.hoca, COALESCE(d.dil, 'Türkçe') AS dil
                       FROM kayitlar k JOIN dersler d ON d.id=k.ders_id WHERE k.ogrenci_id=? ORDER BY k.donem_id, d.kod""", (sid,))
    muaf = q(conn, "SELECT * FROM muaf_dersler WHERE ogrenci_id=? ORDER BY ders_kodu", (sid,))
    toplam_puan = toplam_akts = 0.0
    kazanilan = 0
    ing_akts = tr_akts = 0
    sonuc = []
    basarisiz = []
    for dn in donemler:
        dersler = [k for k in kayit if k["donem_id"] == dn["id"]]
        if not dersler:
            continue
        t_puan = t_akts = 0.0
        t_kazan = 0
        for k in dersler:
            h = k["harf"]
            k["ortalama_disi"] = h in ORTALAMA_DISI_HARFLER
            k["katsayi"] = KATSAYI.get(h) if h in KATSAYI else (0.0 if h in ORTALAMA_DISI_HARFLER else None)
            if h in KATSAYI:
                t_puan += k["katsayi"] * k["akts"]
                t_akts += k["akts"]
                if h not in BASARISIZ_HARFLER:
                    t_kazan += k["akts"]
                    if k["dil"] == "İngilizce":
                        ing_akts += k["akts"]
                    else:
                        tr_akts += k["akts"]
                else:
                    basarisiz.append(k)
            elif h in ("TR", "YT", "MU"):
                t_kazan += k["akts"]
                if k["dil"] == "İngilizce":
                    ing_akts += k["akts"]
                else:
                    tr_akts += k["akts"]
            elif h in BASARISIZ_HARFLER:
                basarisiz.append(k)
        toplam_puan += t_puan
        toplam_akts += t_akts
        kazanilan += t_kazan
        sonuc.append({
            "id": dn["id"], "ad": dn["ad"], "aktif": bool(dn["aktif"]), "dersler": dersler,
            "dano": round(t_puan / t_akts, 2) if t_akts else None,
            "akts": sum(k["akts"] for k in dersler), "kazanilan_akts": t_kazan,
            "gano": round(toplam_puan / toplam_akts, 2) if toplam_akts else None,
        })
    muaf_akts = sum(m["akts"] for m in muaf)
    for m in muaf:
        d_row = q1(conn, "SELECT dil FROM dersler WHERE kod=?", (m["ders_kodu"],))
        if d_row and d_row["dil"] == "İngilizce":
            ing_akts += m["akts"]
        else:
            tr_akts += m["akts"]
    devam_akts = sum(k["akts"] for k in kayit if not k["harf"] or k["harf"] == "DV")
    top_dil = ing_akts + tr_akts
    haz_ok = bool(q1(conn, "SELECT 1 FROM hazirlik_sinavlari WHERE ogrenci_id=? AND sonuc='Başarılı'", (sid,)))
    return {
        "donemler": sonuc, "muaf": muaf,
        "gano": round(toplam_puan / toplam_akts, 2) if toplam_akts else None,
        "kazanilan_akts": kazanilan + muaf_akts, "muaf_akts": muaf_akts, "devam_akts": devam_akts,
        "ing_akts": ing_akts, "tr_akts": tr_akts,
        "ing_oran": round(ing_akts * 100 / top_dil) if top_dil else 0,
        "hazirlik_basarili": haz_ok,
        "program_akts": PROGRAM_AKTS, "basarisiz": basarisiz,
        "_toplam_puan": toplam_puan, "_toplam_akts": toplam_akts,
    }


def dogrulama_kodu(ogr, gano):
    ham = f"{ogr['ogrenci_no']}|{gano}|{bugun().isoformat()}"
    return hashlib.sha1(ham.encode()).hexdigest()[:12].upper()


def kalan_borc(conn, sid):
    r = q1(conn, "SELECT COALESCE(SUM(tutar),0) AS t FROM ucretler WHERE ogrenci_id=? AND odeme_tarihi IS NULL", (sid,))
    return r["t"]


def devamsizlik_hesapla(conn, sid):
    sonuc = []
    for d in guncel_dersler(conn, sid):
        prog = q(conn, "SELECT SUM(saat) AS s FROM ders_programi WHERE ders_id=?", (d["id"],))[0]["s"] or 0
        toplam = prog * DONEM_HAFTA
        limit = int(toplam * DEVAMSIZLIK_ORANI)
        kay = q(conn, "SELECT tarih, saat, durum FROM yoklama WHERE ogrenci_id=? AND ders_id=? ORDER BY tarih DESC", (sid, d["id"]))
        dev = sum(k["saat"] for k in kay if k["durum"] == "Devamsız")
        rap = sum(k["saat"] for k in kay if k["durum"] == "Raporlu")
        yapilan = sum(k["saat"] for k in kay)
        oran = dev / limit if limit else 0
        if dev > limit:
            durum = "Devamsızlıktan kaldı"
        elif oran >= 0.75:
            durum = "Kritik"
        elif oran >= 0.5:
            durum = "Dikkat"
        else:
            durum = "Güvenli"
        sonuc.append({"ders_id": d["id"], "kod": d["kod"], "ad": d["ad"], "hoca": d["hoca"], "haftalik_saat": prog,
                      "toplam_saat": toplam, "yapilan_saat": yapilan, "devamsiz_saat": dev, "raporlu_saat": rap,
                      "limit": limit, "kalan_hak": max(0, limit - dev), "durum": durum, "kayitlar": kay})
    return sonuc


def iliski_kesme_durumu(conn, talep):
    adimlar = q(conn, "SELECT * FROM iliski_kesme_adimlari WHERE talep_id=? ORDER BY id", (talep["id"],))
    borc = kalan_borc(conn, talep["ogrenci_id"])
    for a in adimlar:
        if a["birim"] == "Mali İşler":
            if borc > 0:
                a["durum"], a["aciklama"] = "Engel", f"{borc:,.2f} ₺ ödenmemiş borcunuz bulunmaktadır.".replace(",", "X").replace(".", ",").replace("X", ".")
            elif a["durum"] == "Engel":
                a["durum"], a["aciklama"] = "Bekliyor", None
    if any(a["durum"] == "Engel" for a in adimlar):
        d = "Engel var"
    elif all(a["durum"] == "Onaylandı" for a in adimlar):
        d = "Tamamlandı"
    else:
        d = "Süreç devam ediyor"
    talep["durum"], talep["adimlar"] = d, adimlar
    return talep


# ------------------------------------------------------------------ kimlik doğrulama
BASARISIZ = {}


@route("POST", "/api/giris", auth=False)
def giris(ctx):
    gerekli(ctx.body, "ogrenci_no", "sifre")
    simdi = time.time()
    denemeler = [t for t in BASARISIZ.get(ctx.ip, []) if simdi - t < 300]
    if len(denemeler) >= 8:
        raise ApiError(429, "Çok fazla hatalı deneme. Lütfen birkaç dakika sonra tekrar deneyin.")
    o = q1(ctx.conn, "SELECT * FROM ogrenciler WHERE ogrenci_no=?", (str(ctx.body["ogrenci_no"]).strip(),))
    ok = False
    if o:
        h = hashlib.pbkdf2_hmac("sha256", str(ctx.body["sifre"]).encode(), o["sifre_tuz"].encode(), 120_000).hex()
        ok = hmac.compare_digest(h, o["sifre_hash"])
    if not ok:
        denemeler.append(simdi)
        BASARISIZ[ctx.ip] = denemeler
        raise ApiError(401, "Öğrenci numarası veya şifre hatalı.")
    BASARISIZ.pop(ctx.ip, None)
    token = secrets.token_urlsafe(32)
    simdi_iso = datetime.now().isoformat(timespec="seconds")
    ctx.conn.execute("INSERT INTO oturumlar (token, ogrenci_id, olusturma, son_aktivite) VALUES (?,?,?,?)",
                     (token, o["id"], simdi_iso, simdi_iso))
    ctx.conn.commit()
    return {"token": token, "ad": o["ad"], "soyad": o["soyad"], "oturum_zaman_asimi_dk": OTURUM_HAREKETSIZ_DK}


@route("POST", "/api/oturum/uzat")
def oturum_uzat(ctx):
    return {"tamam": True, "oturum_zaman_asimi_dk": OTURUM_HAREKETSIZ_DK}


@route("POST", "/api/cikis")
def cikis(ctx):
    ctx.conn.execute("DELETE FROM oturumlar WHERE ogrenci_id=? AND token=?", (ctx.sid, ctx.user["_token"]))
    ctx.conn.commit()
    return {"tamam": True}


@route("POST", "/api/sifre-degistir")
def sifre_degistir(ctx):
    gerekli(ctx.body, "eski", "yeni")
    o = q1(ctx.conn, "SELECT * FROM ogrenciler WHERE id=?", (ctx.sid,))
    h = hashlib.pbkdf2_hmac("sha256", ctx.body["eski"].encode(), o["sifre_tuz"].encode(), 120_000).hex()
    if not hmac.compare_digest(h, o["sifre_hash"]):
        raise ApiError(400, "Mevcut şifreniz hatalı.")
    yeni = ctx.body["yeni"]
    if len(yeni) < 8 or not re.search(r"\d", yeni) or not re.search(r"[A-Za-zÇĞİÖŞÜçğıöşü]", yeni):
        raise ApiError(400, "Yeni şifre en az 8 karakter olmalı, harf ve rakam içermelidir.")
    hh, tuz = seed_mod.sifre_hashle(yeni)
    ctx.conn.execute("UPDATE ogrenciler SET sifre_hash=?, sifre_tuz=? WHERE id=?", (hh, tuz, ctx.sid))
    ctx.conn.commit()
    return {"tamam": True}


# ------------------------------------------------------------------ öğrenci bilgileri / özet
def ogrenci_bilgisi(conn, sid):
    o = q1(conn, """SELECT o.id, o.ogrenci_no, o.ad, o.soyad, o.tc_kimlik, o.dogum_tarihi, o.dogum_yeri, o.cinsiyet, o.kan_grubu,
                    o.eposta, o.telefon, o.adres, o.il, o.kayit_tarihi, o.kayit_turu, o.ogrenim_turu, o.burs_orani, o.burs_adi,
                    o.hazirlik, o.avatar, o.foto, s.bolum, s.fakulte, s.sinif, s.sube, s.danisman, s.danisman_eposta
                    FROM ogrenciler o JOIN siniflar s ON s.id=o.sinif_id WHERE o.id=?""", (sid,))
    tc = o["tc_kimlik"]
    o["tc_maskeli"] = tc[:3] + "******" + tc[-2:]
    del o["tc_kimlik"]
    return o


def siralama_hesapla(conn, sid):
    o = q1(conn, "SELECT o.sinif_id, s.bolum FROM ogrenciler o JOIN siniflar s ON s.id=o.sinif_id WHERE o.id=?", (sid,))
    if not o:
        return {"sinif_sira": None, "sinif_toplam": 0, "bolum_sira": None, "bolum_toplam": 0}
    sql_base = """
        SELECT o.id,
               COALESCE(ROUND(SUM(CASE k.harf
                 WHEN 'AA' THEN 4.0 WHEN 'BA' THEN 3.5 WHEN 'BB' THEN 3.0 WHEN 'CB' THEN 2.5
                 WHEN 'CC' THEN 2.0 WHEN 'DC' THEN 1.5 WHEN 'DD' THEN 1.0 WHEN 'FD' THEN 0.5 WHEN 'FF' THEN 0.0
               END * d.akts) * 1.0 / NULLIF(SUM(CASE WHEN k.harf IS NOT NULL THEN d.akts END), 0), 2), 0.0) AS gano
        FROM ogrenciler o
        JOIN siniflar s ON s.id = o.sinif_id
        LEFT JOIN kayitlar k ON k.ogrenci_id = o.id
        LEFT JOIN dersler d ON d.id = k.ders_id
        WHERE {kosul}
        GROUP BY o.id
    """
    def sira_bul(rows):
        benim = next((r["gano"] for r in rows if r["id"] == sid), 0.0)
        return 1 + sum(1 for r in rows if r["gano"] > benim), len(rows)

    sinif_rows = q(conn, sql_base.format(kosul="o.sinif_id = ?"), (o["sinif_id"],))
    bolum_rows = q(conn, sql_base.format(kosul="s.bolum = ?"), (o["bolum"],))
    s_sira, s_top = sira_bul(sinif_rows)
    b_sira, b_top = sira_bul(bolum_rows)
    return {"sinif_sira": s_sira, "sinif_toplam": s_top, "bolum_sira": b_sira, "bolum_toplam": b_top}


@route("GET", "/api/ben")
def ben(ctx):
    o = ogrenci_bilgisi(ctx.conn, ctx.sid)
    t = transkript_hesapla(ctx.conn, ctx.sid)
    o["gano"], o["kazanilan_akts"] = t["gano"], t["kazanilan_akts"]
    o.update(siralama_hesapla(ctx.conn, ctx.sid))
    o["donem"] = aktif_donem(ctx.conn)["ad"]
    o["okunmamis_mesaj"] = q1(ctx.conn, "SELECT COUNT(*) AS n FROM mesajlar WHERE ogrenci_id=? AND gonderen_rol='personel' AND okundu=0", (ctx.sid,))["n"]
    o["okunmamis_bildirim"] = q1(ctx.conn, "SELECT COUNT(*) AS n FROM bildirimler WHERE ogrenci_id=? AND okundu=0", (ctx.sid,))["n"]
    o["oturum_zaman_asimi_dk"] = OTURUM_HAREKETSIZ_DK
    return o


@route("PUT", "/api/ben")
def ben_guncelle(ctx):
    b = ctx.body
    gerekli(b, "eposta", "telefon", "adres")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", b["eposta"].strip()):
        raise ApiError(400, "Geçerli bir e-posta adresi giriniz.")
    if not tel_gecerli(b["telefon"]):
        raise ApiError(400, "Geçerli bir telefon numarası giriniz.")
    ctx.conn.execute("UPDATE ogrenciler SET eposta=?, telefon=?, adres=? WHERE id=?",
                     (temiz(b["eposta"], 120), temiz(b["telefon"], 20), temiz(b["adres"], 300), ctx.sid))
    ctx.conn.commit()
    return ogrenci_bilgisi(ctx.conn, ctx.sid)


@route("GET", "/api/ozet")
def ozet(ctx):
    c, sid = ctx.conn, ctx.sid
    t = transkript_hesapla(c, sid)
    b = bugun()
    gun = b.isoweekday()
    bugun_dersler = q(c, """SELECT p.baslangic, p.bitis, d.kod, d.ad, r.kod AS derslik FROM ders_programi p
                            JOIN dersler d ON d.id=p.ders_id JOIN derslikler r ON r.id=p.derslik_id
                            JOIN kayitlar k ON k.ders_id=d.id AND k.ogrenci_id=? AND k.donem_id=(SELECT id FROM donemler WHERE aktif=1)
                            WHERE p.gun=? ORDER BY p.baslangic""", (sid, gun))
    odevler = q(c, """SELECT o.id, o.baslik, o.son_tarih, d.kod FROM odevler o JOIN dersler d ON d.id=o.ders_id
                      JOIN kayitlar k ON k.ders_id=d.id AND k.ogrenci_id=? AND k.donem_id=(SELECT id FROM donemler WHERE aktif=1)
                      WHERE o.son_tarih>=? AND NOT EXISTS (SELECT 1 FROM teslimler t WHERE t.odev_id=o.id AND t.ogrenci_id=?)
                      ORDER BY o.son_tarih LIMIT 4""", (sid, b.isoformat(), sid))
    sinavlar = q(c, """SELECT s.tur, s.tarih, s.saat, d.kod, d.ad, r.kod AS derslik FROM sinavlar s JOIN dersler d ON d.id=s.ders_id
                       JOIN derslikler r ON r.id=s.derslik_id
                       JOIN kayitlar k ON k.ders_id=d.id AND k.ogrenci_id=? AND k.donem_id=s.donem_id
                       WHERE s.tarih>=? ORDER BY s.tarih, s.saat LIMIT 3""", (sid, b.isoformat()))
    uyarilar = [{"kod": d["kod"], "ad": d["ad"], "durum": d["durum"], "devamsiz": d["devamsiz_saat"], "limit": d["limit"]}
                for d in devamsizlik_hesapla(c, sid) if d["durum"] != "Güvenli"]
    sonraki = q1(c, "SELECT aciklama, tutar, vade FROM ucretler WHERE ogrenci_id=? AND odeme_tarihi IS NULL ORDER BY vade LIMIT 1", (sid,))
    return {"gano": t["gano"], "kazanilan_akts": t["kazanilan_akts"], "program_akts": PROGRAM_AKTS,
            "bugun": b.isoformat(), "bugun_dersler": bugun_dersler, "odevler": odevler, "sinavlar": sinavlar,
            "devamsizlik_uyarilari": uyarilar, "kalan_borc": kalan_borc(c, sid), "sonraki_odeme": sonraki,
            "ders_sayisi": len(guncel_dersler(c, sid))}


# ------------------------------------------------------------------ acil durum
@route("GET", "/api/acil")
def acil_liste(ctx):
    return {"kisiler": q(ctx.conn, "SELECT * FROM acil_kisiler WHERE ogrenci_id=? ORDER BY oncelik, id", (ctx.sid,)),
            "kurum": q(ctx.conn, "SELECT * FROM kurum_telefonlari ORDER BY id")}


def acil_dogrula(b):
    gerekli(b, "ad_soyad", "yakinlik", "telefon")
    if not tel_gecerli(b["telefon"]):
        raise ApiError(400, "Geçerli bir telefon numarası giriniz (örn. 0532 123 45 67).")


@route("POST", "/api/acil")
def acil_ekle(ctx):
    acil_dogrula(ctx.body)
    n = q1(ctx.conn, "SELECT COUNT(*) AS n FROM acil_kisiler WHERE ogrenci_id=?", (ctx.sid,))["n"]
    if n >= 5:
        raise ApiError(400, "En fazla 5 acil durum kişisi ekleyebilirsiniz.")
    b = ctx.body
    ctx.conn.execute("INSERT INTO acil_kisiler (ogrenci_id,ad_soyad,yakinlik,telefon,oncelik) VALUES (?,?,?,?,?)",
                     (ctx.sid, temiz(b["ad_soyad"], 80), temiz(b["yakinlik"], 40), temiz(b["telefon"], 20), n + 1))
    ctx.conn.commit()
    return acil_liste(ctx)


@route("PUT", r"/api/acil/(\d+)")
def acil_guncelle(ctx, kid):
    acil_dogrula(ctx.body)
    b = ctx.body
    cur = ctx.conn.execute("UPDATE acil_kisiler SET ad_soyad=?, yakinlik=?, telefon=? WHERE id=? AND ogrenci_id=?",
                           (temiz(b["ad_soyad"], 80), temiz(b["yakinlik"], 40), temiz(b["telefon"], 20), kid, ctx.sid))
    if cur.rowcount == 0:
        raise ApiError(404, "Kayıt bulunamadı.")
    ctx.conn.commit()
    return acil_liste(ctx)


@route("DELETE", r"/api/acil/(\d+)")
def acil_sil(ctx, kid):
    n = q1(ctx.conn, "SELECT COUNT(*) AS n FROM acil_kisiler WHERE ogrenci_id=?", (ctx.sid,))["n"]
    if n <= 1:
        raise ApiError(400, "En az bir acil durum kişisi kayıtlı olmalıdır.")
    cur = ctx.conn.execute("DELETE FROM acil_kisiler WHERE id=? AND ogrenci_id=?", (kid, ctx.sid))
    if cur.rowcount == 0:
        raise ApiError(404, "Kayıt bulunamadı.")
    ctx.conn.commit()
    return acil_liste(ctx)


# ------------------------------------------------------------------ program / sınıf / devamsızlık
@route("GET", "/api/program")
def program(ctx):
    s = q(ctx.conn, """SELECT p.gun, p.baslangic, p.bitis, p.saat, d.id AS ders_id, d.kod, d.ad, d.hoca, d.tur, r.kod AS derslik, r.bina
                       FROM ders_programi p JOIN dersler d ON d.id=p.ders_id JOIN derslikler r ON r.id=p.derslik_id
                       JOIN kayitlar k ON k.ders_id=d.id AND k.ogrenci_id=? AND k.donem_id=(SELECT id FROM donemler WHERE aktif=1)
                       ORDER BY p.gun, p.baslangic""", (ctx.sid,))
    return {"donem": aktif_donem(ctx.conn)["ad"], "dersler": s, "haftalik_saat": sum(x["saat"] for x in s)}


@route("GET", "/api/program/ics")
def program_ics(ctx):
    dn = aktif_donem(ctx.conn)
    s = program(ctx)["dersler"]
    bas_tarih = date.fromisoformat(dn["baslangic"])
    bit_tarih = date.fromisoformat(dn["bitis"]).strftime("%Y%m%dT235959")
    satirlar = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Eylul Universitesi//OBS//TR",
        "CALSCALE:GREGORIAN",
        f"X-WR-CALNAME:Eylul Universitesi - {dn['ad']}",
    ]
    simdi = datetime.now().strftime("%Y%m%dT%H%M%S")
    for i, x in enumerate(s, 1):
        gun_fark = (x["gun"] - bas_tarih.isoweekday()) % 7
        ilk_gun = (bas_tarih + timedelta(days=gun_fark)).strftime("%Y%m%d")
        t_bas = x["baslangic"].replace(":", "") + "00"
        t_bit = x["bitis"].replace(":", "") + "00"
        ozet = f"{x['kod']} - {x['ad']}".replace(",", "\\,")
        konum = f"{x['derslik']} ({x['bina']})".replace(",", "\\,")
        acik = f"Ogretim Elemani: {x['hoca']}".replace(",", "\\,")
        satirlar += [
            "BEGIN:VEVENT",
            f"UID:eylulobs-{dn['id']}-{x['ders_id']}-{i}@eyluluni.edu.tr",
            f"DTSTAMP:{simdi}",
            f"DTSTART:{ilk_gun}T{t_bas}",
            f"DTEND:{ilk_gun}T{t_bit}",
            f"RRULE:FREQ=WEEKLY;UNTIL={bit_tarih}",
            f"SUMMARY:{ozet}",
            f"LOCATION:{konum}",
            f"DESCRIPTION:{acik}",
            "END:VEVENT",
        ]
    satirlar.append("END:VCALENDAR")
    return Raw("\r\n".join(satirlar).encode("utf-8"), "text/calendar; charset=utf-8", "ders_programi.ics")


@route("GET", "/api/sinif")
def sinif(ctx):
    c = ctx.conn
    o = q1(c, "SELECT sinif_id FROM ogrenciler WHERE id=?", (ctx.sid,))
    s = q1(c, """SELECT s.*, r.kod AS ana_derslik, r.bina AS ana_bina, r.kat AS ana_kat, r.kapasite AS ana_kapasite
                 FROM siniflar s JOIN derslikler r ON r.id=s.ana_derslik_id WHERE s.id=?""", (o["sinif_id"],))
    arkadaslar = q(c, "SELECT id, ogrenci_no, ad, soyad, avatar, foto FROM ogrenciler WHERE sinif_id=? ORDER BY ad, soyad", (s["id"],))
    for a in arkadaslar:
        a["baskan"] = a["id"] == s["baskan_ogrenci_id"]
        a["ben"] = a["id"] == ctx.sid
    derslikler = q(c, """SELECT DISTINCT r.kod, r.bina, r.kat, r.kapasite, r.tur FROM ders_programi p JOIN derslikler r ON r.id=p.derslik_id
                         JOIN kayitlar k ON k.ders_id=p.ders_id AND k.ogrenci_id=? AND k.donem_id=(SELECT id FROM donemler WHERE aktif=1)
                         ORDER BY r.kod""", (ctx.sid,))
    return {"sinif": s, "arkadaslar": arkadaslar, "derslikler": derslikler}


@route("GET", "/api/devamsizlik")
def devamsizlik(ctx):
    return {"donem": aktif_donem(ctx.conn)["ad"], "oran": int(DEVAMSIZLIK_ORANI * 100), "dersler": devamsizlik_hesapla(ctx.conn, ctx.sid)}


# ------------------------------------------------------------------ materyal / ödev / içerik
@route("GET", "/api/materyaller")
def materyaller(ctx):
    dersler = guncel_dersler(ctx.conn, ctx.sid)
    for d in dersler:
        d["materyaller"] = q(ctx.conn, """SELECT id, baslik, tur, hafta, tarih, dosya_adi, dosya_tipi
                                          FROM materyaller WHERE ders_id=? ORDER BY hafta DESC, id DESC""", (d["id"],))
    return {"dersler": [{"id": d["id"], "kod": d["kod"], "ad": d["ad"], "hoca": d["hoca"], "materyaller": d["materyaller"]} for d in dersler]}


@route("GET", r"/api/materyaller/(\d+)/onizle")
def materyal_onizle(ctx, mid):
    m = q1(ctx.conn, """SELECT m.*, d.kod, d.ad AS ders_adi, d.hoca FROM materyaller m JOIN dersler d ON d.id=m.ders_id
                        JOIN kayitlar k ON k.ders_id=d.id AND k.ogrenci_id=? WHERE m.id=? LIMIT 1""", (ctx.sid, mid))
    if not m:
        raise ApiError(404, "Materyal bulunamadı.")
    return {
        "id": m["id"], "kod": m["kod"], "ders_adi": m["ders_adi"], "hoca": m["hoca"],
        "baslik": m["baslik"], "tur": m["tur"], "hafta": m["hafta"], "tarih": m["tarih"],
        "icerik": m["icerik"], "dosya_adi": m["dosya_adi"], "dosya_tipi": m["dosya_tipi"],
        "dosya_var": bool(m["dosya_yolu"] and dosya_oku(m["dosya_yolu"]) is not None),
    }


@route("GET", r"/api/materyaller/(\d+)/indir")
def materyal_indir(ctx, mid):
    m = q1(ctx.conn, """SELECT m.*, d.kod FROM materyaller m JOIN dersler d ON d.id=m.ders_id
                        JOIN kayitlar k ON k.ders_id=d.id AND k.ogrenci_id=? WHERE m.id=? LIMIT 1""", (ctx.sid, mid))
    if not m:
        raise ApiError(404, "Materyal bulunamadı.")
    inline = ctx.query.get("inline", ["0"])[0] == "1"
    if m["dosya_yolu"]:
        veri = dosya_oku(m["dosya_yolu"])
        if veri is not None:
            tip = m["dosya_tipi"] or mimetypes.guess_type(m["dosya_adi"] or "")[0] or "application/octet-stream"
            return Raw(veri, tip, m["dosya_adi"] or "materyal", inline=inline)
    ad = re.sub(r"[^\w\-]+", "_", f"{m['kod']}_{m['baslik']}", flags=re.UNICODE)[:80] + ".txt"
    return Raw((m["icerik"] or "").encode("utf-8"), "text/plain; charset=utf-8", ad, inline=inline)


@route("GET", "/api/odevler")
def odevler(ctx):
    rows = q(ctx.conn, """SELECT o.*, d.kod, d.ad AS ders_adi, t.metin, t.baglanti, t.dosya_adi, t.dosya_tipi,
                                 t.tarih AS teslim_tarihi, t.puan, t.geri_bildirim
                          FROM odevler o JOIN dersler d ON d.id=o.ders_id
                          JOIN kayitlar k ON k.ders_id=d.id AND k.ogrenci_id=? AND k.donem_id=(SELECT id FROM donemler WHERE aktif=1)
                          LEFT JOIN teslimler t ON t.odev_id=o.id AND t.ogrenci_id=?
                          ORDER BY o.son_tarih, d.kod""", (ctx.sid, ctx.sid))
    b = bugun().isoformat()
    for r in rows:
        r["suresi_gecti"] = r["son_tarih"] < b
        if r["puan"] is not None:
            r["durum"] = "Notlandırıldı"
        elif r["teslim_tarihi"]:
            r["durum"] = "Teslim edildi"
        elif r["suresi_gecti"]:
            r["durum"] = "Teslim edilmedi"
        else:
            r["durum"] = "Bekliyor"
    return rows


def odev_kontrol(ctx, oid):
    o = q1(ctx.conn, """SELECT o.* FROM odevler o JOIN kayitlar k ON k.ders_id=o.ders_id AND k.ogrenci_id=?
                        AND k.donem_id=(SELECT id FROM donemler WHERE aktif=1) WHERE o.id=?""", (ctx.sid, oid))
    if not o:
        raise ApiError(404, "Ödev bulunamadı.")
    if o["son_tarih"] < bugun().isoformat():
        raise ApiError(400, "Bu ödevin teslim süresi dolmuştur.")
    t = q1(ctx.conn, "SELECT * FROM teslimler WHERE odev_id=? AND ogrenci_id=?", (oid, ctx.sid))
    if t and t["puan"] is not None:
        raise ApiError(400, "Notlandırılmış ödev değiştirilemez.")
    return o


@route("POST", r"/api/odevler/(\d+)/teslim")
def odev_teslim(ctx, oid):
    odev_kontrol(ctx, oid)
    mevcut = q1(ctx.conn, "SELECT * FROM teslimler WHERE odev_id=? AND ogrenci_id=?", (oid, ctx.sid))
    metin, link = temiz(ctx.body.get("metin"), 4000), temiz(ctx.body.get("baglanti"), 300)
    dosya_kaldir = str(ctx.body.get("dosya_kaldir") or "") == "1"
    dosya_adi = None if dosya_kaldir else (mevcut["dosya_adi"] if mevcut else None)
    dosya_yolu = None if dosya_kaldir else (mevcut["dosya_yolu"] if mevcut else None)
    dosya_tipi = None if dosya_kaldir else (mevcut["dosya_tipi"] if mevcut else None)
    eski_silinecek = mevcut["dosya_yolu"] if (mevcut and mevcut["dosya_yolu"] and (dosya_kaldir or "dosya" in ctx.files)) else None

    if "dosya" in ctx.files:
        dosya_adi, dosya_yolu, dosya_tipi = dosya_kaydet(ctx.files["dosya"], f"odev{oid}_ogr{ctx.sid}")
    if not metin and not link and not dosya_yolu:
        raise ApiError(400, "Lütfen açıklama yazın, bir bağlantı ekleyin veya dosya yükleyin.")
    if link and not re.match(r"^https?://", link):
        raise ApiError(400, "Bağlantı http:// veya https:// ile başlamalıdır.")
    ctx.conn.execute("""INSERT INTO teslimler (odev_id,ogrenci_id,metin,baglanti,dosya_adi,dosya_yolu,dosya_tipi,tarih) VALUES (?,?,?,?,?,?,?,?)
                        ON CONFLICT(odev_id,ogrenci_id) DO UPDATE SET
                        metin=excluded.metin, baglanti=excluded.baglanti,
                        dosya_adi=excluded.dosya_adi, dosya_yolu=excluded.dosya_yolu, dosya_tipi=excluded.dosya_tipi,
                        tarih=excluded.tarih""",
                     (oid, ctx.sid, metin, link, dosya_adi, dosya_yolu, dosya_tipi, bugun().isoformat()))
    ctx.conn.commit()
    if eski_silinecek and eski_silinecek != dosya_yolu:
        dosya_sil(eski_silinecek)
    return {"tamam": True, "dosya_adi": dosya_adi}


@route("GET", r"/api/odevler/(\d+)/dosya")
def odev_dosya(ctx, oid):
    t = q1(ctx.conn, "SELECT dosya_adi, dosya_yolu, dosya_tipi FROM teslimler WHERE odev_id=? AND ogrenci_id=?", (oid, ctx.sid))
    if not t or not t["dosya_yolu"]:
        raise ApiError(404, "Yüklenmiş dosya bulunamadı.")
    veri = dosya_oku(t["dosya_yolu"])
    if veri is None:
        raise ApiError(404, "Dosya sunucuda bulunamadı.")
    return Raw(veri, t["dosya_tipi"] or "application/octet-stream", t["dosya_adi"] or "odev_dosyasi")


@route("DELETE", r"/api/odevler/(\d+)/teslim")
def odev_geri_cek(ctx, oid):
    odev_kontrol(ctx, oid)
    mevcut = q1(ctx.conn, "SELECT dosya_yolu FROM teslimler WHERE odev_id=? AND ogrenci_id=?", (oid, ctx.sid))
    ctx.conn.execute("DELETE FROM teslimler WHERE odev_id=? AND ogrenci_id=?", (oid, ctx.sid))
    ctx.conn.commit()
    if mevcut and mevcut["dosya_yolu"]:
        dosya_sil(mevcut["dosya_yolu"])
    return {"tamam": True}


@route("GET", "/api/icerikler")
def icerikler(ctx):
    rows = q(ctx.conn, """SELECT d.*, dn.ad AS donem, dn.id AS donem_id FROM kayitlar k JOIN dersler d ON d.id=k.ders_id
                          JOIN donemler dn ON dn.id=k.donem_id WHERE k.ogrenci_id=? ORDER BY dn.id DESC, d.kod""", (ctx.sid,))
    for r in rows:
        r["konular"] = [x["konu"] for x in q(ctx.conn, "SELECT konu FROM ders_konulari WHERE ders_id=? ORDER BY sira", (r["id"],))]
    return rows


# ------------------------------------------------------------------ sınavlar
@route("GET", "/api/sinav-sonuclari")
def sinav_sonuclari(ctx):
    c = ctx.conn
    donemler = q(c, "SELECT * FROM donemler ORDER BY id DESC")
    cikti = []
    for dn in donemler:
        dersler = q(c, """SELECT d.id, d.kod, d.ad, d.akts, k.puan, k.harf FROM kayitlar k JOIN dersler d ON d.id=k.ders_id
                          WHERE k.ogrenci_id=? AND k.donem_id=? ORDER BY d.kod""", (ctx.sid, dn["id"]))
        if not dersler:
            continue
        b_bugun = bugun()
        for d in dersler:
            sinavlar = q(c, """SELECT s.id, s.tur, s.tarih, s.agirlik, s.ortalama, r.puan, r.giris_tarihi FROM sinavlar s
                               LEFT JOIN sinav_sonuclari r ON r.sinav_id=s.id AND r.ogrenci_id=?
                               WHERE s.ders_id=? AND s.donem_id=? ORDER BY s.agirlik""", (ctx.sid, d["id"], dn["id"]))
            for sv in sinavlar:
                if sv["puan"] is not None:
                    ref_str = sv["giris_tarihi"] or sv["tarih"]
                    try:
                        gecen = (b_bugun - date.fromisoformat(ref_str[:10])).days
                    except ValueError:
                        gecen = 999
                    sv["itiraz_acik"] = 0 <= gecen <= 5
                    sv["itiraz_kalan_gun"] = max(0, 5 - gecen) if sv["itiraz_acik"] else 0
                else:
                    sv["itiraz_acik"] = False
                    sv["itiraz_kalan_gun"] = 0
            d["sinavlar"] = sinavlar
        cikti.append({"donem": dn["ad"], "aktif": bool(dn["aktif"]), "dersler": dersler})
    return cikti


@route("GET", "/api/sinav-takvimi")
def sinav_takvimi(ctx):
    rows = q(ctx.conn, """SELECT s.id, s.tur, s.tarih, s.saat, s.sure, s.gozetmen, d.kod, d.ad, d.hoca, r.kod AS derslik, r.bina, r.kat
                          FROM sinavlar s JOIN dersler d ON d.id=s.ders_id JOIN derslikler r ON r.id=s.derslik_id
                          JOIN kayitlar k ON k.ders_id=d.id AND k.ogrenci_id=? AND k.donem_id=s.donem_id
                          WHERE s.donem_id=(SELECT id FROM donemler WHERE aktif=1) ORDER BY s.tarih, s.saat""", (ctx.sid,))
    b = bugun().isoformat()
    for r in rows:
        r["gecti"] = r["tarih"] < b
        r["kalan_gun"] = (date.fromisoformat(r["tarih"]) - bugun()).days
    return {"donem": aktif_donem(ctx.conn)["ad"], "sinavlar": rows}


# ------------------------------------------------------------------ transkript
@route("GET", "/api/transkript")
def transkript(ctx):
    t = transkript_hesapla(ctx.conn, ctx.sid)
    ogr = ogrenci_bilgisi(ctx.conn, ctx.sid)
    t["ogrenci"] = ogr
    t["dogrulama_kodu"] = dogrulama_kodu(ogr, t["gano"])
    t["tarih"] = bugun().isoformat()
    t["_toplam_puan"] = round(t["_toplam_puan"], 2)
    t["katsayilar"] = KATSAYI
    gk = t["gano"] or 0
    t["mezuniyet_sartlari"] = [
        {"ad": f"Toplam {PROGRAM_AKTS} AKTS tamamlanmalı", "durum": t["kazanilan_akts"] >= PROGRAM_AKTS,
         "detay": f"{t['kazanilan_akts']} / {PROGRAM_AKTS} AKTS (devam eden {t['devam_akts']} AKTS dahil değil)"},
        {"ad": "Genel not ortalaması en az 2.00 olmalı", "durum": gk >= 2.0, "detay": f"GANO: {gk:.2f}"},
        {"ad": "Başarısız (FF) ders bulunmamalı", "durum": not t["basarisiz"],
         "detay": "Tüm dersler başarıyla tamamlandı" if not t["basarisiz"] else ", ".join(k["kod"] for k in t["basarisiz"])},
        {"ad": "Öğrenim ücreti borcu bulunmamalı", "durum": kalan_borc(ctx.conn, ctx.sid) == 0,
         "detay": f"Kalan borç: {kalan_borc(ctx.conn, ctx.sid):,.2f} ₺"},
    ]
    return t


# ------------------------------------------------------------------ muaf / muafiyet talepleri
@route("GET", "/api/muaf")
def muaf(ctx):
    rows = q(ctx.conn, "SELECT * FROM muaf_dersler WHERE ogrenci_id=? ORDER BY ders_kodu", (ctx.sid,))
    return {"dersler": rows, "toplam_akts": sum(r["akts"] for r in rows)}


@route("GET", "/api/muafiyet-talepleri")
def talepler(ctx):
    return q(ctx.conn, "SELECT * FROM muafiyet_talepleri WHERE ogrenci_id=? ORDER BY id DESC", (ctx.sid,))


@route("POST", "/api/muafiyet-talepleri")
def talep_ekle(ctx):
    b = ctx.body
    gerekli(b, "ders_adi", "kaynak_kurum", "akts", "aciklama")
    try:
        akts = int(b["akts"])
    except (TypeError, ValueError):
        raise ApiError(400, "AKTS sayısal olmalıdır.")
    if not 1 <= akts <= 30:
        raise ApiError(400, "AKTS 1 ile 30 arasında olmalıdır.")
    ctx.conn.execute("INSERT INTO muafiyet_talepleri (ogrenci_id,ders_adi,kaynak_kurum,akts,aciklama,tarih,durum) VALUES (?,?,?,?,?,?,?)",
                     (ctx.sid, temiz(b["ders_adi"], 120), temiz(b["kaynak_kurum"], 120), akts, temiz(b["aciklama"], 800),
                      bugun().isoformat(), "İnceleniyor"))
    ctx.conn.commit()
    return talepler(ctx)


@route("DELETE", r"/api/muafiyet-talepleri/(\d+)")
def talep_sil(ctx, tid):
    cur = ctx.conn.execute("DELETE FROM muafiyet_talepleri WHERE id=? AND ogrenci_id=? AND durum='İnceleniyor'", (tid, ctx.sid))
    if cur.rowcount == 0:
        raise ApiError(400, "Yalnızca 'İnceleniyor' durumundaki talepler geri çekilebilir.")
    ctx.conn.commit()
    return talepler(ctx)


# ------------------------------------------------------------------ hazırlık
@route("GET", "/api/hazirlik")
def hazirlik(ctx):
    c = ctx.conn
    sinavlar = q(c, "SELECT * FROM hazirlik_sinavlari WHERE ogrenci_id=? ORDER BY tarih", (ctx.sid,))
    notlar = {}
    for n in q(c, "SELECT * FROM hazirlik_notlari WHERE ogrenci_id=? ORDER BY id", (ctx.sid,)):
        notlar.setdefault(n["donem"], []).append(n)
    notlar_c = [{"donem": d, "notlar": v, "ortalama": round(sum(x["puan"] * x["agirlik"] for x in v) / sum(x["agirlik"] for x in v), 1)}
                for d, v in notlar.items()]
    yok = {}
    for y in q(c, "SELECT * FROM hazirlik_yoklama WHERE ogrenci_id=? ORDER BY tarih", (ctx.sid,)):
        yok.setdefault(y["donem"], []).append(y)
    yok_c = []
    for d, v in yok.items():
        toplam, dev = sum(x["toplam_saat"] for x in v), sum(x["devamsiz_saat"] for x in v)
        yok_c.append({"donem": d, "haftalar": v, "toplam_saat": toplam, "devamsiz_saat": dev,
                      "oran": round(dev * 100 / toplam, 1), "limit_oran": 20})
    return {"katildi": bool(notlar_c), "sinavlar": sinavlar, "notlar": notlar_c, "yoklama": yok_c, "gecme_notu": 60}


# ------------------------------------------------------------------ anketler
@route("GET", "/api/anketler")
def anketler(ctx):
    rows = q(ctx.conn, """SELECT a.id, a.baslik, a.aciklama, a.son_tarih, c.tarih AS cevap_tarihi FROM anketler a
                          LEFT JOIN anket_cevaplari c ON c.anket_id=a.id AND c.ogrenci_id=? ORDER BY a.son_tarih""", (ctx.sid,))
    b = bugun().isoformat()
    for r in rows:
        r["durum"] = "Tamamlandı" if r["cevap_tarihi"] else ("Süresi doldu" if r["son_tarih"] < b else "Bekliyor")
    return rows


@route("GET", r"/api/anketler/(\d+)")
def anket_detay(ctx, aid):
    a = q1(ctx.conn, "SELECT * FROM anketler WHERE id=?", (aid,))
    if not a:
        raise ApiError(404, "Anket bulunamadı.")
    a["sorular"] = json.loads(a["sorular"])
    c = q1(ctx.conn, "SELECT * FROM anket_cevaplari WHERE anket_id=? AND ogrenci_id=?", (aid, ctx.sid))
    a["cevaplar"] = json.loads(c["cevaplar"]) if c else None
    a["cevap_tarihi"] = c["tarih"] if c else None
    a["suresi_doldu"] = a["son_tarih"] < bugun().isoformat()
    return a


@route("POST", r"/api/anketler/(\d+)/cevapla")
def anket_cevapla(ctx, aid):
    a = anket_detay(ctx, aid)
    if a["cevaplar"] is not None:
        raise ApiError(400, "Bu anketi daha önce yanıtladınız.")
    if a["suresi_doldu"]:
        raise ApiError(400, "Anket süresi dolmuştur.")
    cev = ctx.body.get("cevaplar") or {}
    temiz_c = {}
    for s in a["sorular"]:
        v = cev.get(str(s["id"]))
        if s["tip"] == "puan":
            try:
                v = int(v)
            except (TypeError, ValueError):
                raise ApiError(400, f"Lütfen puan veriniz: {s['soru']}")
            if not 1 <= v <= 5:
                raise ApiError(400, "Puan 1 ile 5 arasında olmalıdır.")
        elif s["tip"] == "secim":
            if v not in s["secenekler"]:
                raise ApiError(400, f"Lütfen bir seçenek işaretleyin: {s['soru']}")
        else:
            v = temiz(v, 1000) or ""
        temiz_c[str(s["id"])] = v
    ctx.conn.execute("INSERT INTO anket_cevaplari (anket_id,ogrenci_id,cevaplar,tarih) VALUES (?,?,?,?)",
                     (aid, ctx.sid, json.dumps(temiz_c, ensure_ascii=False), bugun().isoformat()))
    ctx.conn.commit()
    return {"tamam": True}


# ------------------------------------------------------------------ banka hesapları
@route("GET", "/api/hesaplar")
def hesaplar(ctx):
    return q(ctx.conn, "SELECT * FROM banka_hesaplari WHERE ogrenci_id=? ORDER BY varsayilan DESC, id", (ctx.sid,))


@route("POST", "/api/hesaplar")
def hesap_ekle(ctx):
    b = ctx.body
    gerekli(b, "banka", "iban", "hesap_sahibi")
    if not iban_gecerli(b["iban"]):
        raise ApiError(400, "Geçersiz IBAN. TR ile başlayan 26 haneli geçerli bir IBAN giriniz.")
    iban = iban_bicim(b["iban"])
    if q1(ctx.conn, "SELECT 1 FROM banka_hesaplari WHERE ogrenci_id=? AND iban=?", (ctx.sid, iban)):
        raise ApiError(400, "Bu IBAN zaten kayıtlı.")
    n = q1(ctx.conn, "SELECT COUNT(*) AS n FROM banka_hesaplari WHERE ogrenci_id=?", (ctx.sid,))["n"]
    if n >= 5:
        raise ApiError(400, "En fazla 5 banka hesabı kaydedebilirsiniz.")
    ctx.conn.execute("INSERT INTO banka_hesaplari (ogrenci_id,banka,iban,hesap_sahibi,sube,varsayilan) VALUES (?,?,?,?,?,?)",
                     (ctx.sid, temiz(b["banka"], 60), iban, temiz(b["hesap_sahibi"], 80).upper(), temiz(b.get("sube"), 60), 1 if n == 0 else 0))
    ctx.conn.commit()
    return hesaplar(ctx)


@route("PUT", r"/api/hesaplar/(\d+)/varsayilan")
def hesap_varsayilan(ctx, hid):
    if not q1(ctx.conn, "SELECT 1 FROM banka_hesaplari WHERE id=? AND ogrenci_id=?", (hid, ctx.sid)):
        raise ApiError(404, "Hesap bulunamadı.")
    ctx.conn.execute("UPDATE banka_hesaplari SET varsayilan=(id=?) WHERE ogrenci_id=?", (hid, ctx.sid))
    ctx.conn.commit()
    return hesaplar(ctx)


@route("DELETE", r"/api/hesaplar/(\d+)")
def hesap_sil(ctx, hid):
    cur = ctx.conn.execute("DELETE FROM banka_hesaplari WHERE id=? AND ogrenci_id=?", (hid, ctx.sid))
    if cur.rowcount == 0:
        raise ApiError(404, "Hesap bulunamadı.")
    kalan = q(ctx.conn, "SELECT id FROM banka_hesaplari WHERE ogrenci_id=? ORDER BY id", (ctx.sid,))
    if kalan and not q1(ctx.conn, "SELECT 1 FROM banka_hesaplari WHERE ogrenci_id=? AND varsayilan=1", (ctx.sid,)):
        ctx.conn.execute("UPDATE banka_hesaplari SET varsayilan=1 WHERE id=?", (kalan[0]["id"],))
    ctx.conn.commit()
    return hesaplar(ctx)


# ------------------------------------------------------------------ ücret / fatura
@route("GET", "/api/ucretler")
def ucretler(ctx):
    rows = q(ctx.conn, """SELECT u.*, d.ad AS donem, f.id AS fatura_id, f.fatura_no FROM ucretler u JOIN donemler d ON d.id=u.donem_id
                          LEFT JOIN faturalar f ON f.ucret_id=u.id WHERE u.ogrenci_id=? ORDER BY u.vade DESC""", (ctx.sid,))
    b = bugun().isoformat()
    for r in rows:
        r["durum"] = "Ödendi" if r["odeme_tarihi"] else ("Gecikmiş" if r["vade"] < b else "Bekliyor")
    odenen = sum(r["tutar"] for r in rows if r["odeme_tarihi"])
    kalan = sum(r["tutar"] for r in rows if not r["odeme_tarihi"])
    gecikmis = sum(r["tutar"] for r in rows if r["durum"] == "Gecikmiş")
    o = q1(ctx.conn, "SELECT burs_orani, burs_adi FROM ogrenciler WHERE id=?", (ctx.sid,))
    return {"ucretler": rows, "toplam_odenen": odenen, "toplam_kalan": kalan, "gecikmis": gecikmis,
            "burs_orani": o["burs_orani"], "burs_adi": o["burs_adi"]}


def luhn(no):
    toplam, alt = 0, False
    for ch in reversed(no):
        d = int(ch)
        if alt:
            d = d * 2 - 9 if d * 2 > 9 else d * 2
        toplam += d
        alt = not alt
    return toplam % 10 == 0


@route("POST", r"/api/ucretler/(\d+)/ode")
def ucret_ode(ctx, uid):
    u = q1(ctx.conn, "SELECT * FROM ucretler WHERE id=? AND ogrenci_id=?", (uid, ctx.sid))
    if not u:
        raise ApiError(404, "Ödeme kaydı bulunamadı.")
    if u["odeme_tarihi"]:
        raise ApiError(400, "Bu taksit zaten ödenmiş.")
    yontem = ctx.body.get("yontem")
    if yontem not in ("Kredi Kartı", "Havale / EFT"):
        raise ApiError(400, "Geçersiz ödeme yöntemi.")
    if yontem == "Kredi Kartı":
        no = re.sub(r"\s", "", str(ctx.body.get("kart_no", "")))
        if not re.fullmatch(r"\d{16}", no) or not luhn(no):
            raise ApiError(400, "Geçerli bir 16 haneli kart numarası giriniz.")
        if not re.fullmatch(r"(0[1-9]|1[0-2])/\d{2}", str(ctx.body.get("skt", ""))):
            raise ApiError(400, "Son kullanma tarihini AA/YY biçiminde giriniz.")
        if not re.fullmatch(r"\d{3}", str(ctx.body.get("cvv", ""))):
            raise ApiError(400, "CVV 3 haneli olmalıdır.")
        # Kart bilgileri kesinlikle saklanmaz (demo ödeme simülasyonu).
    b = bugun().isoformat()
    ctx.conn.execute("UPDATE ucretler SET odeme_tarihi=?, odeme_yontemi=? WHERE id=?", (b, yontem, uid))
    n = q1(ctx.conn, "SELECT COUNT(*) AS n FROM faturalar")["n"] + 1
    kdv = round(u["tutar"] - u["tutar"] / 1.10, 2)
    ctx.conn.execute("INSERT INTO faturalar (ogrenci_id,ucret_id,fatura_no,tarih,aciklama,matrah,kdv_orani,kdv,toplam) VALUES (?,?,?,?,?,?,?,?,?)",
                     (ctx.sid, uid, f"EU{b[:4]}{n + 1000:07d}", b, u["aciklama"], round(u["tutar"] - kdv, 2), 10, kdv, u["tutar"]))
    ctx.conn.commit()
    return ucretler(ctx)


@route("GET", "/api/faturalar")
def faturalar(ctx):
    return q(ctx.conn, "SELECT * FROM faturalar WHERE ogrenci_id=? ORDER BY tarih DESC, id DESC", (ctx.sid,))


@route("GET", r"/api/faturalar/(\d+)")
def fatura(ctx, fid):
    f = q1(ctx.conn, "SELECT * FROM faturalar WHERE id=? AND ogrenci_id=?", (fid, ctx.sid))
    if not f:
        raise ApiError(404, "Fatura bulunamadı.")
    f["ogrenci"] = ogrenci_bilgisi(ctx.conn, ctx.sid)
    return f


# ------------------------------------------------------------------ ilişik kesme
@route("GET", "/api/iliski-kesme")
def iliski_liste(ctx):
    talepler = [iliski_kesme_durumu(ctx.conn, t) for t in q(ctx.conn, "SELECT * FROM iliski_kesme_talepleri WHERE ogrenci_id=? ORDER BY id DESC", (ctx.sid,))]
    return {"talepler": talepler, "borc": kalan_borc(ctx.conn, ctx.sid)}


@route("POST", "/api/iliski-kesme")
def iliski_olustur(ctx):
    gerekli(ctx.body, "neden")
    neden = ctx.body["neden"]
    if neden not in ("Mezuniyet", "Kendi isteğiyle ayrılma", "Yatay geçiş", "Kayıt silme"):
        raise ApiError(400, "Geçersiz neden.")
    if q1(ctx.conn, "SELECT 1 FROM iliski_kesme_talepleri WHERE ogrenci_id=?", (ctx.sid,)):
        raise ApiError(400, "Zaten aktif bir ilişik kesme talebiniz bulunmaktadır.")
    cur = ctx.conn.execute("INSERT INTO iliski_kesme_talepleri (ogrenci_id,neden,aciklama,tarih,durum) VALUES (?,?,?,?,?)",
                           (ctx.sid, neden, temiz(ctx.body.get("aciklama"), 500), bugun().isoformat(), "Aktif"))
    tid = cur.lastrowid
    for birim in ("Kütüphane", "Mali İşler", "Yurt Müdürlüğü", "Öğrenci İşleri", "Bölüm Başkanlığı"):
        durum = "Onaylandı" if birim in ("Kütüphane", "Yurt Müdürlüğü") else "Bekliyor"
        ac = {"Kütüphane": "Ödünç kitap bulunmamaktadır.", "Yurt Müdürlüğü": "Yurt kaydı bulunmamaktadır."}.get(birim)
        ctx.conn.execute("INSERT INTO iliski_kesme_adimlari (talep_id,birim,durum,aciklama,tarih) VALUES (?,?,?,?,?)",
                         (tid, birim, durum, ac, bugun().isoformat() if durum == "Onaylandı" else None))
    ctx.conn.commit()
    return iliski_liste(ctx)


@route("DELETE", r"/api/iliski-kesme/(\d+)")
def iliski_iptal(ctx, tid):
    t = q1(ctx.conn, "SELECT * FROM iliski_kesme_talepleri WHERE id=? AND ogrenci_id=?", (tid, ctx.sid))
    if not t:
        raise ApiError(404, "Talep bulunamadı.")
    if iliski_kesme_durumu(ctx.conn, t)["durum"] == "Tamamlandı":
        raise ApiError(400, "Tamamlanmış talep iptal edilemez.")
    ctx.conn.execute("DELETE FROM iliski_kesme_talepleri WHERE id=?", (tid,))
    ctx.conn.commit()
    return iliski_liste(ctx)


# ------------------------------------------------------------------ personel (akademisyen / yönetici) paneli
@route("POST", "/api/personel/giris", auth=False)
def personel_giris(ctx):
    gerekli(ctx.body, "kullanici_adi", "sifre")
    simdi = time.time()
    denemeler = [t for t in BASARISIZ.get("p:" + ctx.ip, []) if simdi - t < 300]
    if len(denemeler) >= 8:
        raise ApiError(429, "Çok fazla hatalı deneme. Lütfen birkaç dakika sonra tekrar deneyin.")
    p = q1(ctx.conn, "SELECT * FROM personel WHERE kullanici_adi=?", (str(ctx.body["kullanici_adi"]).strip(),))
    ok = False
    if p:
        h = hashlib.pbkdf2_hmac("sha256", str(ctx.body["sifre"]).encode(), p["sifre_tuz"].encode(), 120_000).hex()
        ok = hmac.compare_digest(h, p["sifre_hash"])
    if not ok:
        denemeler.append(simdi)
        BASARISIZ["p:" + ctx.ip] = denemeler
        raise ApiError(401, "Kullanıcı adı veya şifre hatalı.")
    BASARISIZ.pop("p:" + ctx.ip, None)
    token = secrets.token_urlsafe(32)
    simdi_iso = datetime.now().isoformat(timespec="seconds")
    ctx.conn.execute("INSERT INTO personel_oturumlar (token, personel_id, olusturma, son_aktivite) VALUES (?,?,?,?)",
                     (token, p["id"], simdi_iso, simdi_iso))
    ctx.conn.commit()
    return {"token": token, "ad_soyad": p["ad_soyad"], "unvan": p["unvan"], "rol": p["rol"], "avatar": p["avatar"], "foto": p["foto"],
            "oturum_zaman_asimi_dk": OTURUM_HAREKETSIZ_DK}


@route("POST", "/api/personel/oturum/uzat", auth="personel")
def personel_oturum_uzat(ctx):
    return {"tamam": True, "oturum_zaman_asimi_dk": OTURUM_HAREKETSIZ_DK}


@route("POST", "/api/personel/cikis", auth="personel")
def personel_cikis(ctx):
    ctx.conn.execute("DELETE FROM personel_oturumlar WHERE personel_id=? AND token=?", (ctx.sid, ctx.user["_token"]))
    ctx.conn.commit()
    return {"tamam": True}


def yonetici_mi(ctx):
    return ctx.user.get("rol") == "yonetici"


def yonetici_gerekli(ctx):
    if not yonetici_mi(ctx):
        raise ApiError(403, "Bu işlem yalnızca yöneticiler tarafından yapılabilir.")


def personel_ad_soyad(ctx):
    r = q1(ctx.conn, "SELECT ad_soyad FROM personel WHERE id=?", (ctx.sid,))
    return r["ad_soyad"] if r else ""


def yetkili_dersler(ctx, donem_id=None):
    dn_id = donem_id or aktif_donem(ctx.conn)["id"]
    if yonetici_mi(ctx):
        return q(ctx.conn, "SELECT id, kod, ad, akts, hoca, tur FROM dersler WHERE donem_no=? ORDER BY kod", (dn_id,))
    return q(ctx.conn, "SELECT id, kod, ad, akts, hoca, tur FROM dersler WHERE donem_no=? AND hoca=? ORDER BY kod",
             (dn_id, personel_ad_soyad(ctx)))


def ders_yetki_kontrol(ctx, ders_id):
    d = q1(ctx.conn, "SELECT id, kod, ad, hoca, donem_no FROM dersler WHERE id=?", (ders_id,))
    if not d:
        raise ApiError(404, "Ders bulunamadı.")
    if not yonetici_mi(ctx) and d["hoca"] != personel_ad_soyad(ctx):
        raise ApiError(403, "Bu derste yetkiniz bulunmamaktadır. Yalnızca kendi derslerinizde işlem yapabilirsiniz.")
    return d


@route("GET", "/api/personel/ben", auth="personel")
def personel_ben(ctx):
    p = q1(ctx.conn, "SELECT id, kullanici_adi, ad_soyad, unvan, rol, eposta, avatar, foto FROM personel WHERE id=?", (ctx.sid,))
    p["donem"] = aktif_donem(ctx.conn)["ad"]
    p["okunmamis_mesaj"] = q1(ctx.conn, "SELECT COUNT(*) AS n FROM mesajlar WHERE personel_id=? AND gonderen_rol='ogrenci' AND okundu=0", (ctx.sid,))["n"]
    p["yetkili_dersler"] = yetkili_dersler(ctx)
    p["oturum_zaman_asimi_dk"] = OTURUM_HAREKETSIZ_DK
    return p


@route("PUT", "/api/personel/ben", auth="personel")
def personel_ben_guncelle(ctx):
    gerekli(ctx.body, "eposta")
    ep = ctx.body["eposta"].strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", ep):
        raise ApiError(400, "Geçerli bir e-posta adresi giriniz.")
    ctx.conn.execute("UPDATE personel SET eposta=? WHERE id=?", (temiz(ep, 120), ctx.sid))
    ctx.conn.commit()
    return personel_ben(ctx)


@route("POST", "/api/personel/sifre-degistir", auth="personel")
def personel_sifre_degistir(ctx):
    gerekli(ctx.body, "eski", "yeni")
    p = q1(ctx.conn, "SELECT * FROM personel WHERE id=?", (ctx.sid,))
    h = hashlib.pbkdf2_hmac("sha256", ctx.body["eski"].encode(), p["sifre_tuz"].encode(), 120_000).hex()
    if not hmac.compare_digest(h, p["sifre_hash"]):
        raise ApiError(400, "Mevcut şifreniz hatalı.")
    yeni = ctx.body["yeni"]
    if len(yeni) < 8 or not re.search(r"\d", yeni) or not re.search(r"[A-Za-zÇĞİÖŞÜçğıöşü]", yeni):
        raise ApiError(400, "Yeni şifre en az 8 karakter olmalı, harf ve rakam içermelidir.")
    hh, tuz = seed_mod.sifre_hashle(yeni)
    ctx.conn.execute("UPDATE personel SET sifre_hash=?, sifre_tuz=? WHERE id=?", (hh, tuz, ctx.sid))
    ctx.conn.commit()
    return {"tamam": True}


@route("GET", r"/api/personel/ogrenci/(\d+)", auth="personel")
def personel_ogrenci_detay(ctx, oid):
    if ctx.user.get("rol") == "guvenlik":
        raise ApiError(403, "Güvenlik birimi öğrencilerin detaylı özlük bilgilerine erişemez.")
    o = q1(ctx.conn, "SELECT id FROM ogrenciler WHERE id=?", (oid,))
    if not o:
        raise ApiError(404, "Öğrenci bulunamadı.")
    info = ogrenci_bilgisi(ctx.conn, oid)
    t = transkript_hesapla(ctx.conn, oid)
    info["gano"], info["kazanilan_akts"] = t["gano"], t["kazanilan_akts"]
    info.update(siralama_hesapla(ctx.conn, oid))
    info["acil_kisiler"] = q(ctx.conn, "SELECT ad_soyad, yakinlik, telefon FROM acil_kisiler WHERE ogrenci_id=? ORDER BY oncelik", (oid,))
    return info


@route("GET", "/api/personel/ozet", auth="personel")
def personel_ozet(ctx):
    c = ctx.conn
    dn = aktif_donem(c)
    yd = yetkili_dersler(ctx, dn["id"])
    didler = [d["id"] for d in yd]
    yon = yonetici_mi(ctx)
    if didler:
        ph = ",".join("?" for _ in didler)
        ogrenci_sayisi = q1(c, f"SELECT COUNT(DISTINCT ogrenci_id) AS n FROM kayitlar WHERE donem_id=? AND ders_id IN ({ph})",
                            (dn["id"], *didler))["n"]
        bekleyen_teslim = q1(c, f"""SELECT COUNT(*) AS n FROM teslimler t JOIN odevler o ON o.id=t.odev_id
                                    WHERE o.ders_id IN ({ph}) AND t.puan IS NULL""", tuple(didler))["n"]
        son_teslimler = q(c, f"""SELECT t.id, t.tarih, t.dosya_adi, o.baslik, d.kod, og.ad, og.soyad, og.ogrenci_no
                                 FROM teslimler t JOIN odevler o ON o.id=t.odev_id JOIN dersler d ON d.id=o.ders_id
                                 JOIN ogrenciler og ON og.id=t.ogrenci_id
                                 WHERE o.ders_id IN ({ph}) AND t.puan IS NULL ORDER BY t.id DESC LIMIT 6""", tuple(didler))
    else:
        ogrenci_sayisi, bekleyen_teslim, son_teslimler = 0, 0, []
    return {
        "donem": dn["ad"],
        "yonetici": yon,
        "yetkili_dersler": yd,
        "ogrenci_sayisi": q1(c, "SELECT COUNT(*) AS n FROM ogrenciler")["n"] if yon else ogrenci_sayisi,
        "ders_sayisi": len(yd),
        "bekleyen_teslim": bekleyen_teslim,
        "bekleyen_muafiyet": q1(c, "SELECT COUNT(*) AS n FROM muafiyet_talepleri WHERE durum='İnceleniyor'")["n"] if yon else 0,
        "aktif_iliski": q1(c, "SELECT COUNT(*) AS n FROM iliski_kesme_talepleri")["n"] if yon else 0,
        "okunmamis_mesaj": q1(c, "SELECT COUNT(*) AS n FROM mesajlar WHERE personel_id=? AND gonderen_rol='ogrenci' AND okundu=0", (ctx.sid,))["n"],
        "son_teslimler": son_teslimler,
        "son_muafiyet": q(c, """SELECT m.id, m.ders_adi, m.kaynak_kurum, m.akts, m.tarih, og.ad, og.soyad, og.ogrenci_no
                                FROM muafiyet_talepleri m JOIN ogrenciler og ON og.id=m.ogrenci_id
                                WHERE m.durum='İnceleniyor' ORDER BY m.id DESC LIMIT 6""") if yon else [],
    }


@route("GET", "/api/personel/dersler", auth="personel")
def personel_dersler(ctx):
    c = ctx.conn
    dn = aktif_donem(c)
    yd = yetkili_dersler(ctx, dn["id"])
    for d in yd:
        d["ogrenci_sayisi"] = q1(c, "SELECT COUNT(*) AS n FROM kayitlar WHERE ders_id=? AND donem_id=?", (d["id"], dn["id"]))["n"]
        d["materyal_sayisi"] = q1(c, "SELECT COUNT(*) AS n FROM materyaller WHERE ders_id=?", (d["id"],))["n"]
        d["odev_sayisi"] = q1(c, "SELECT COUNT(*) AS n FROM odevler WHERE ders_id=?", (d["id"],))["n"]
    return yd


@route("GET", "/api/personel/notlar", auth="personel")
def personel_notlar(ctx):
    c = ctx.conn
    dn = aktif_donem(c)
    dersler = yetkili_dersler(ctx, dn["id"])
    if not dersler:
        return {"dersler": [], "ogrenciler": []}
    if "ders_id" in ctx.query:
        did = int(ctx.query["ders_id"][0])
        ders_yetki_kontrol(ctx, did)
    else:
        did = dersler[0]["id"]
    vize = q1(c, "SELECT id, agirlik, ortalama FROM sinavlar WHERE ders_id=? AND donem_id=? AND tur='Vize'", (did, dn["id"]))
    final = q1(c, "SELECT id, agirlik, ortalama FROM sinavlar WHERE ders_id=? AND donem_id=? AND tur='Final'", (did, dn["id"]))
    ogrenciler = q(c, """SELECT o.id AS ogrenci_id, o.ogrenci_no, o.ad, o.soyad, o.avatar, o.foto, k.puan, k.harf,
                                sv.puan AS vize, sf.puan AS final
                         FROM kayitlar k JOIN ogrenciler o ON o.id=k.ogrenci_id
                         LEFT JOIN sinav_sonuclari sv ON sv.sinav_id=? AND sv.ogrenci_id=o.id
                         LEFT JOIN sinav_sonuclari sf ON sf.sinav_id=? AND sf.ogrenci_id=o.id
                         WHERE k.ders_id=? AND k.donem_id=? ORDER BY o.ogrenci_no""",
                   (vize["id"] if vize else -1, final["id"] if final else -1, did, dn["id"]))
    return {"ders_id": did, "dersler": dersler, "vize": vize, "final": final, "ogrenciler": ogrenciler}


@route("PUT", "/api/personel/notlar", auth="personel")
def personel_not_kaydet(ctx):
    c = ctx.conn
    dn = aktif_donem(c)
    did = int(ctx.body.get("ders_id") or 0)
    satirlar = ctx.body.get("notlar")
    if not did or not isinstance(satirlar, list):
        raise ApiError(400, "Geçersiz not verisi.")
    ders_yetki_kontrol(ctx, did)
    vize = q1(c, "SELECT id, agirlik FROM sinavlar WHERE ders_id=? AND donem_id=? AND tur='Vize'", (did, dn["id"]))
    final = q1(c, "SELECT id, agirlik FROM sinavlar WHERE ders_id=? AND donem_id=? AND tur='Final'", (did, dn["id"]))
    if not vize or not final:
        raise ApiError(404, "Bu derse ait sınav kaydı bulunamadı.")
    v_ag = (vize["agirlik"] or 40) / 100.0
    f_ag = (final["agirlik"] or 60) / 100.0

    def puan_coz(val):
        if val is None or val == "":
            return None
        try:
            p = round(float(val), 1)
        except (TypeError, ValueError):
            raise ApiError(400, "Notlar 0 ile 100 arasında sayısal olmalıdır.")
        if not 0 <= p <= 100:
            raise ApiError(400, "Notlar 0 ile 100 arasında olmalıdır.")
        return p

    degisen_ogr = []
    ders_bilgi = q1(c, "SELECT kod, ad FROM dersler WHERE id=?", (did,))
    for s in satirlar:
        oid = int(s["ogrenci_id"])
        eski_v = q1(c, "SELECT puan FROM sinav_sonuclari WHERE sinav_id=? AND ogrenci_id=?", (vize["id"], oid))
        eski_f = q1(c, "SELECT puan FROM sinav_sonuclari WHERE sinav_id=? AND ogrenci_id=?", (final["id"], oid))
        eski_vp = eski_v["puan"] if eski_v else None
        eski_fp = eski_f["puan"] if eski_f else None
        vp, fp = puan_coz(s.get("vize")), puan_coz(s.get("final"))
        ozel = str(s.get("ozel_harf") or "").strip().upper()
        if ozel and ozel not in OZEL_HARFLER:
            raise ApiError(400, f"Geçersiz özel harf notu: {ozel}")
        bugun_str = bugun().isoformat()
        for sid_, val in ((vize["id"], vp), (final["id"], fp)):
            if val is None:
                c.execute("DELETE FROM sinav_sonuclari WHERE sinav_id=? AND ogrenci_id=?", (sid_, oid))
            else:
                c.execute("""INSERT INTO sinav_sonuclari (sinav_id,ogrenci_id,puan,giris_tarihi) VALUES (?,?,?,?)
                             ON CONFLICT(sinav_id,ogrenci_id) DO UPDATE SET puan=excluded.puan,
                             giris_tarihi=CASE WHEN sinav_sonuclari.puan IS NOT excluded.puan OR sinav_sonuclari.giris_tarihi IS NULL THEN excluded.giris_tarihi ELSE sinav_sonuclari.giris_tarihi END""",
                          (sid_, oid, val, bugun_str))
        eski_k = q1(c, "SELECT puan, harf FROM kayitlar WHERE ogrenci_id=? AND ders_id=? AND donem_id=?", (oid, did, dn["id"]))
        if ozel:
            yeni_puan = 0.0 if ozel in ("DZ", "KP") else None
            yeni_harf = ozel
            c.execute("UPDATE kayitlar SET puan=?, harf=? WHERE ogrenci_id=? AND ders_id=? AND donem_id=?",
                      (yeni_puan, yeni_harf, oid, did, dn["id"]))
        elif vp is not None and fp is not None:
            yeni_puan = round(vp * v_ag + fp * f_ag, 1)
            yeni_harf = seed_mod.harf_notu(yeni_puan)
            c.execute("UPDATE kayitlar SET puan=?, harf=? WHERE ogrenci_id=? AND ders_id=? AND donem_id=?",
                      (yeni_puan, yeni_harf, oid, did, dn["id"]))
        else:
            yeni_puan, yeni_harf = None, None
            c.execute("UPDATE kayitlar SET puan=NULL, harf=NULL WHERE ogrenci_id=? AND ders_id=? AND donem_id=?",
                      (oid, did, dn["id"]))
        v_deg = vp != eski_vp and vp is not None
        f_deg = fp != eski_fp and fp is not None
        h_deg = eski_k and eski_k["harf"] != yeni_harf and yeni_harf is not None
        if v_deg or f_deg or h_deg:
            degisen_ogr.append((oid, vp, fp, yeni_puan, yeni_harf))
    for sid_ in (vize["id"], final["id"]):
        c.execute("UPDATE sinavlar SET ortalama=(SELECT ROUND(AVG(puan),1) FROM sinav_sonuclari WHERE sinav_id=?) WHERE id=?", (sid_, sid_))
    v_ort_row = q1(c, "SELECT ortalama FROM sinavlar WHERE id=?", (vize["id"],))
    f_ort_row = q1(c, "SELECT ortalama FROM sinavlar WHERE id=?", (final["id"],))
    v_ort = v_ort_row["ortalama"] if v_ort_row else None
    f_ort = f_ort_row["ortalama"] if f_ort_row else None
    for oid, vp, fp, yp, yh in degisen_ogr:
        parcalar = []
        if vp is not None:
            parcalar.append(f"Vize: {vp}" + (f" (Sınıf Ort: {v_ort})" if v_ort is not None else ""))
        if fp is not None:
            parcalar.append(f"Final: {fp}" + (f" (Sınıf Ort: {f_ort})" if f_ort is not None else ""))
        if yh:
            harf_ek = f"Dönem Ort: {yp} · Harf Notu: {yh}" if yp is not None else f"Harf Notu: {yh}"
            parcalar.append(harf_ek)
        else:
            parcalar.append("Harf notu: Final girildiğinde hesaplanacak")
        mesaj = f"{ders_bilgi['kod']} - {ders_bilgi['ad']} dersinde notunuz açıklandı. " + " | ".join(parcalar) + "."
        bildirim_gonder(c, [oid], f"{ders_bilgi['kod']} Not Bildirimi", mesaj, tur="not", mail=True, sms=True)
    c.commit()
    ctx.query = {"ders_id": [str(did)]}
    return personel_notlar(ctx)


@route("GET", "/api/personel/yoklama", auth="personel")
def personel_yoklama(ctx):
    c = ctx.conn
    dn = aktif_donem(c)
    dersler = yetkili_dersler(ctx, dn["id"])
    if not dersler:
        return {"ders_id": None, "tarih": bugun().isoformat(), "dersler": [], "ogrenciler": [], "son_tarihler": []}
    if "ders_id" in ctx.query:
        did = int(ctx.query["ders_id"][0])
        ders_yetki_kontrol(ctx, did)
    else:
        did = dersler[0]["id"]
    t = ctx.query.get("tarih", [bugun().isoformat()])[0]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", t):
        t = bugun().isoformat()
    ogrenciler = q(c, """SELECT o.id AS ogrenci_id, o.ogrenci_no, o.ad, o.soyad, o.avatar, o.foto,
                                y.durum, COALESCE(y.saat, 2) AS saat
                         FROM kayitlar k JOIN ogrenciler o ON o.id=k.ogrenci_id
                         LEFT JOIN yoklama y ON y.ogrenci_id=o.id AND y.ders_id=k.ders_id AND y.tarih=?
                         WHERE k.ders_id=? AND k.donem_id=? ORDER BY o.ogrenci_no""", (t, did, dn["id"]))
    tarihler = [r["tarih"] for r in q(c, "SELECT DISTINCT tarih FROM yoklama WHERE ders_id=? ORDER BY tarih DESC LIMIT 10", (did,))]
    return {"ders_id": did, "tarih": t, "dersler": dersler, "ogrenciler": ogrenciler, "son_tarihler": tarihler}


@route("POST", "/api/personel/yoklama", auth="personel")
def personel_yoklama_kaydet(ctx):
    c = ctx.conn
    did = int(ctx.body.get("ders_id") or 0)
    t = str(ctx.body.get("tarih") or "").strip()
    saat = int(ctx.body.get("saat") or 2)
    kayitlar_ = ctx.body.get("kayitlar")
    if not did or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", t) or not 1 <= saat <= 6 or not isinstance(kayitlar_, list):
        raise ApiError(400, "Geçersiz yoklama bilgisi.")
    ders_yetki_kontrol(ctx, did)
    for k in kayitlar_:
        durum = k.get("durum")
        if durum not in ("Katıldı", "Devamsız", "Raporlu"):
            raise ApiError(400, "Durum Katıldı, Devamsız veya Raporlu olmalıdır.")
        oid = int(k["ogrenci_id"])
        mevcut = q1(c, "SELECT id FROM yoklama WHERE ogrenci_id=? AND ders_id=? AND tarih=?", (oid, did, t))
        if mevcut:
            c.execute("UPDATE yoklama SET saat=?, durum=? WHERE id=?", (saat, durum, mevcut["id"]))
        else:
            c.execute("INSERT INTO yoklama (ogrenci_id,ders_id,tarih,saat,durum) VALUES (?,?,?,?,?)", (oid, did, t, saat, durum))
    c.commit()
    return {"tamam": True, "kayit_sayisi": len(kayitlar_)}


@route("GET", "/api/personel/odevler", auth="personel")
def personel_odevler(ctx):
    c = ctx.conn
    dn = aktif_donem(c)
    dersler = yetkili_dersler(ctx, dn["id"])
    didler = [d["id"] for d in dersler]
    if not didler:
        return {"dersler": [], "odevler": []}
    ph = ",".join("?" for _ in didler)
    odevler_ = q(c, f"""SELECT o.*, d.kod, d.ad AS ders_adi, d.hoca FROM odevler o JOIN dersler d ON d.id=o.ders_id
                        WHERE o.ders_id IN ({ph}) ORDER BY o.son_tarih DESC, o.id DESC""", tuple(didler))
    for o in odevler_:
        o["teslimler"] = q(c, """SELECT t.id, t.ogrenci_id, t.metin, t.baglanti, t.dosya_adi, t.tarih, t.puan, t.geri_bildirim,
                                        og.ogrenci_no, og.ad, og.soyad, og.avatar, og.foto
                                 FROM teslimler t JOIN ogrenciler og ON og.id=t.ogrenci_id
                                 WHERE t.odev_id=? ORDER BY (t.puan IS NOT NULL), t.tarih DESC, og.ogrenci_no""", (o["id"],))
    return {"dersler": dersler, "odevler": odevler_}


@route("POST", "/api/personel/odevler", auth="personel")
def personel_odev_ekle(ctx):
    b = ctx.body
    gerekli(b, "ders_id", "baslik", "aciklama", "son_tarih", "agirlik")
    try:
        did, agr = int(b["ders_id"]), int(b["agirlik"])
    except (TypeError, ValueError):
        raise ApiError(400, "Ders ve ağırlık sayısal olmalıdır.")
    ders_yetki_kontrol(ctx, did)
    if not 1 <= agr <= 100:
        raise ApiError(400, "Ağırlık 1 ile 100 arasında olmalıdır.")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(b["son_tarih"])):
        raise ApiError(400, "Geçerli bir son tarih giriniz (YYYY-AA-GG).")
    ctx.conn.execute("INSERT INTO odevler (ders_id,baslik,aciklama,verilis,son_tarih,agirlik) VALUES (?,?,?,?,?,?)",
                     (did, temiz(b["baslik"], 120), temiz(b["aciklama"], 1000), bugun().isoformat(), b["son_tarih"], agr))
    ctx.conn.commit()
    return personel_odevler(ctx)


@route("PUT", r"/api/personel/teslimler/(\d+)/puanla", auth="personel")
def personel_teslim_puanla(ctx, tid):
    gerekli(ctx.body, "puan")
    t = q1(ctx.conn, "SELECT t.id, o.ders_id FROM teslimler t JOIN odevler o ON o.id=t.odev_id WHERE t.id=?", (tid,))
    if not t:
        raise ApiError(404, "Teslim bulunamadı.")
    ders_yetki_kontrol(ctx, t["ders_id"])
    try:
        puan = round(float(ctx.body["puan"]), 1)
    except (TypeError, ValueError):
        raise ApiError(400, "Puan sayısal olmalıdır.")
    if not 0 <= puan <= 100:
        raise ApiError(400, "Puan 0 ile 100 arasında olmalıdır.")
    ctx.conn.execute("UPDATE teslimler SET puan=?, geri_bildirim=? WHERE id=?",
                     (puan, temiz(ctx.body.get("geri_bildirim"), 600), tid))
    t_det = q1(ctx.conn, "SELECT t.ogrenci_id, o.baslik, d.kod FROM teslimler t JOIN odevler o ON o.id=t.odev_id JOIN dersler d ON d.id=o.ders_id WHERE t.id=?", (tid,))
    if t_det:
        bildirim_gonder(ctx.conn, [t_det["ogrenci_id"]], f"{t_det['kod']} Ödeviniz Puanlandı",
                        f"{t_det['baslik']} ödeviniz {puan} puan ile değerlendirildi.", tur="odev", mail=True, sms=False)
    ctx.conn.commit()
    return {"tamam": True}


@route("GET", r"/api/personel/teslimler/(\d+)/dosya", auth="personel")
def personel_teslim_dosya(ctx, tid):
    t = q1(ctx.conn, """SELECT t.dosya_adi, t.dosya_yolu, t.dosya_tipi, o.ders_id
                        FROM teslimler t JOIN odevler o ON o.id=t.odev_id WHERE t.id=?""", (tid,))
    if not t or not t["dosya_yolu"]:
        raise ApiError(404, "Dosya bulunamadı.")
    ders_yetki_kontrol(ctx, t["ders_id"])
    veri = dosya_oku(t["dosya_yolu"])
    if veri is None:
        raise ApiError(404, "Dosya sunucuda bulunamadı.")
    return Raw(veri, t["dosya_tipi"] or "application/octet-stream", t["dosya_adi"] or "odev_dosyasi")


@route("GET", "/api/personel/materyaller", auth="personel")
def personel_materyaller(ctx):
    c = ctx.conn
    dn = aktif_donem(c)
    dersler = yetkili_dersler(ctx, dn["id"])
    didler = [d["id"] for d in dersler]
    if not didler:
        return {"dersler": [], "materyaller": []}
    ph = ",".join("?" for _ in didler)
    liste = q(c, f"""SELECT m.id, m.ders_id, m.baslik, m.tur, m.hafta, m.tarih, m.dosya_adi, d.kod, d.ad AS ders_adi, d.hoca
                     FROM materyaller m JOIN dersler d ON d.id=m.ders_id
                     WHERE m.ders_id IN ({ph}) ORDER BY m.id DESC LIMIT 60""", tuple(didler))
    return {"dersler": dersler, "materyaller": liste}


@route("POST", "/api/personel/materyaller", auth="personel")
def personel_materyal_ekle(ctx):
    b = ctx.body
    gerekli(b, "ders_id", "baslik", "tur", "hafta")
    try:
        did, hafta = int(b["ders_id"]), int(b["hafta"])
    except (TypeError, ValueError):
        raise ApiError(400, "Ders ve hafta sayısal olmalıdır.")
    ders_yetki_kontrol(ctx, did)
    if not 1 <= hafta <= 16:
        raise ApiError(400, "Hafta 1 ile 16 arasında olmalıdır.")
    icerik = temiz(b.get("icerik"), 8000) or ""
    dosya_adi = dosya_yolu = dosya_tipi = None
    if "dosya" in ctx.files:
        dosya_adi, dosya_yolu, dosya_tipi = dosya_kaydet(ctx.files["dosya"], f"mat_d{did}")
    if not icerik and not dosya_yolu:
        raise ApiError(400, "Lütfen materyal içeriği yazın veya bir dosya (PDF, slayt, not vb.) yükleyin.")
    ctx.conn.execute("""INSERT INTO materyaller (ders_id,baslik,tur,hafta,tarih,icerik,dosya_adi,dosya_yolu,dosya_tipi)
                        VALUES (?,?,?,?,?,?,?,?,?)""",
                     (did, temiz(b["baslik"], 140), temiz(b["tur"], 40), hafta, bugun().isoformat(),
                      icerik or f"Ekli dosya: {dosya_adi}", dosya_adi, dosya_yolu, dosya_tipi))
    ctx.conn.commit()
    return personel_materyaller(ctx)


@route("DELETE", r"/api/personel/materyaller/(\d+)", auth="personel")
def personel_materyal_sil(ctx, mid):
    m = q1(ctx.conn, "SELECT ders_id, dosya_yolu FROM materyaller WHERE id=?", (mid,))
    if not m:
        raise ApiError(404, "Materyal bulunamadı.")
    ders_yetki_kontrol(ctx, m["ders_id"])
    ctx.conn.execute("DELETE FROM materyaller WHERE id=?", (mid,))
    ctx.conn.commit()
    if m["dosya_yolu"]:
        dosya_sil(m["dosya_yolu"])
    return personel_materyaller(ctx)


@route("GET", "/api/personel/muafiyet", auth="personel")
def personel_muafiyet(ctx):
    yonetici_gerekli(ctx)
    return q(ctx.conn, """SELECT m.*, o.ogrenci_no, o.ad, o.soyad, o.avatar, o.foto
                          FROM muafiyet_talepleri m JOIN ogrenciler o ON o.id=m.ogrenci_id
                          ORDER BY (m.durum != 'İnceleniyor'), m.id DESC""")


@route("PUT", r"/api/personel/muafiyet/(\d+)", auth="personel")
def personel_muafiyet_karar(ctx, tid):
    yonetici_gerekli(ctx)
    gerekli(ctx.body, "durum")
    durum = ctx.body["durum"]
    if durum not in ("Onaylandı", "Reddedildi"):
        raise ApiError(400, "Durum Onaylandı veya Reddedildi olmalıdır.")
    t = q1(ctx.conn, "SELECT * FROM muafiyet_talepleri WHERE id=?", (tid,))
    if not t:
        raise ApiError(404, "Talep bulunamadı.")
    cevap = temiz(ctx.body.get("cevap"), 600) or (
        "Talebiniz Bölüm Muafiyet Komisyonu tarafından onaylanmıştır." if durum == "Onaylandı"
        else "Talebiniz ders içeriği uyuşmazlığı nedeniyle reddedilmiştir."
    )
    ctx.conn.execute("UPDATE muafiyet_talepleri SET durum=?, cevap=? WHERE id=?", (durum, cevap, tid))
    if durum == "Onaylandı" and t["durum"] != "Onaylandı":
        kod = temiz(ctx.body.get("ders_kodu"), 20) or f"MUF{tid:03d}"
        ctx.conn.execute("INSERT INTO muaf_dersler (ogrenci_id,ders_kodu,ders_adi,akts,kaynak,tarih,harf) VALUES (?,?,?,?,?,?,?)",
                         (t["ogrenci_id"], kod.upper(), t["ders_adi"], t["akts"], t["kaynak_kurum"], bugun().isoformat(), "MU"))
    bildirim_gonder(ctx.conn, [t["ogrenci_id"]], f"Muafiyet Talebiniz: {durum}",
                    f"{t['ders_adi']} muafiyet talebiniz '{durum}' olarak sonuçlandı. {cevap}", tur="muafiyet", mail=True, sms=True)
    ctx.conn.commit()
    return personel_muafiyet(ctx)


@route("GET", "/api/personel/iliski-kesme", auth="personel")
def personel_iliski(ctx):
    yonetici_gerekli(ctx)
    rows = q(ctx.conn, """SELECT t.*, o.ogrenci_no, o.ad, o.soyad, o.avatar, o.foto
                          FROM iliski_kesme_talepleri t JOIN ogrenciler o ON o.id=t.ogrenci_id ORDER BY t.id DESC""")
    for r in rows:
        iliski_kesme_durumu(ctx.conn, r)
        r["borc"] = kalan_borc(ctx.conn, r["ogrenci_id"])
    return rows


@route("PUT", r"/api/personel/iliski-kesme/adim/(\d+)", auth="personel")
def personel_iliski_adim(ctx, aid):
    yonetici_gerekli(ctx)
    gerekli(ctx.body, "durum")
    durum = ctx.body["durum"]
    if durum not in ("Onaylandı", "Bekliyor", "Engel"):
        raise ApiError(400, "Geçersiz adım durumu.")
    ac = temiz(ctx.body.get("aciklama"), 300) or ("Birim tarafından onaylandı." if durum == "Onaylandı" else None)
    cur = ctx.conn.execute("UPDATE iliski_kesme_adimlari SET durum=?, aciklama=?, tarih=? WHERE id=?",
                           (durum, ac, bugun().isoformat() if durum == "Onaylandı" else None, aid))
    if cur.rowcount == 0:
        raise ApiError(404, "Adım bulunamadı.")
    ctx.conn.commit()
    return personel_iliski(ctx)


# ------------------------------------------------------------------ mesajlaşma (öğrenci ↔ personel)
@route("GET", "/api/mesajlar")
def ogr_mesaj_liste(ctx):
    c, sid = ctx.conn, ctx.sid
    if ctx.query.get("okundu", ["0"])[0] == "1":
        c.execute("UPDATE mesajlar SET okundu=1 WHERE ogrenci_id=? AND gonderen_rol='personel' AND okundu=0", (sid,))
        c.commit()
    kisiler = q(c, "SELECT id, ad_soyad, unvan, rol, eposta, avatar, foto FROM personel ORDER BY id")
    sohbetler = []
    for p in kisiler:
        son = q1(c, """SELECT id, konu, icerik, tarih, gonderen_rol FROM mesajlar
                       WHERE ogrenci_id=? AND personel_id=? ORDER BY id DESC LIMIT 1""", (sid, p["id"]))
        if not son:
            continue
        okunmamis = q1(c, """SELECT COUNT(*) AS n FROM mesajlar
                             WHERE ogrenci_id=? AND personel_id=? AND gonderen_rol='personel' AND okundu=0""", (sid, p["id"]))["n"]
        sohbetler.append({**p, "son_mesaj": son, "okunmamis": okunmamis})
    sohbetler.sort(key=lambda x: x["son_mesaj"]["tarih"], reverse=True)
    return {"kisiler": kisiler, "sohbetler": sohbetler, "okunmamis": sum(s["okunmamis"] for s in sohbetler)}


@route("GET", r"/api/mesajlar/(\d+)")
def ogr_mesaj_sohbet(ctx, pid):
    c, sid = ctx.conn, ctx.sid
    p = q1(c, "SELECT id, ad_soyad, unvan, rol, eposta, avatar, foto FROM personel WHERE id=?", (pid,))
    if not p:
        raise ApiError(404, "Alıcı bulunamadı.")
    c.execute("UPDATE mesajlar SET okundu=1 WHERE ogrenci_id=? AND personel_id=? AND gonderen_rol='personel' AND okundu=0", (sid, pid))
    c.commit()
    mesajlar = q(c, "SELECT * FROM mesajlar WHERE ogrenci_id=? AND personel_id=? ORDER BY id ASC", (sid, pid))
    kalan = q1(c, "SELECT COUNT(*) AS n FROM mesajlar WHERE ogrenci_id=? AND gonderen_rol='personel' AND okundu=0", (sid,))["n"]
    return {"karsi": p, "mesajlar": mesajlar, "okunmamis": kalan}


@route("POST", "/api/mesajlar")
def ogr_mesaj_gonder(ctx):
    b = ctx.body
    gerekli(b, "personel_id", "icerik")
    try:
        pid = int(b["personel_id"])
    except (TypeError, ValueError):
        raise ApiError(400, "Geçersiz alıcı.")
    if not q1(ctx.conn, "SELECT 1 FROM personel WHERE id=?", (pid,)):
        raise ApiError(404, "Alıcı bulunamadı.")
    icerik = temiz(b["icerik"], 2000)
    konu = temiz(b.get("konu"), 140) or None
    ctx.conn.execute("""INSERT INTO mesajlar (ogrenci_id,personel_id,gonderen_rol,konu,icerik,tarih,okundu)
                        VALUES (?,?,?,?,?,?,0)""", (ctx.sid, pid, "ogrenci", konu, icerik, datetime.now().isoformat(timespec="seconds")))
    ctx.conn.commit()
    return ogr_mesaj_sohbet(ctx, pid)


@route("GET", "/api/personel/mesajlar", auth="personel")
def pers_mesaj_liste(ctx):
    c, pid = ctx.conn, ctx.sid
    if ctx.query.get("okundu", ["0"])[0] == "1":
        c.execute("UPDATE mesajlar SET okundu=1 WHERE personel_id=? AND gonderen_rol='ogrenci' AND okundu=0", (pid,))
        c.commit()
    ogrenciler = q(c, "SELECT id, ogrenci_no, ad, soyad, eposta, avatar, foto FROM ogrenciler ORDER BY ad, soyad")
    sohbetler = []
    for o in ogrenciler:
        son = q1(c, """SELECT id, konu, icerik, tarih, gonderen_rol FROM mesajlar
                       WHERE ogrenci_id=? AND personel_id=? ORDER BY id DESC LIMIT 1""", (o["id"], pid))
        if not son:
            continue
        okunmamis = q1(c, """SELECT COUNT(*) AS n FROM mesajlar
                             WHERE ogrenci_id=? AND personel_id=? AND gonderen_rol='ogrenci' AND okundu=0""", (o["id"], pid))["n"]
        sohbetler.append({**o, "son_mesaj": son, "okunmamis": okunmamis})
    sohbetler.sort(key=lambda x: x["son_mesaj"]["tarih"], reverse=True)
    return {"ogrenciler": ogrenciler, "sohbetler": sohbetler, "okunmamis": sum(s["okunmamis"] for s in sohbetler)}


@route("GET", r"/api/personel/mesajlar/(\d+)", auth="personel")
def pers_mesaj_sohbet(ctx, oid):
    c, pid = ctx.conn, ctx.sid
    o = q1(c, "SELECT id, ogrenci_no, ad, soyad, eposta, avatar, foto FROM ogrenciler WHERE id=?", (oid,))
    if not o:
        raise ApiError(404, "Öğrenci bulunamadı.")
    c.execute("UPDATE mesajlar SET okundu=1 WHERE ogrenci_id=? AND personel_id=? AND gonderen_rol='ogrenci' AND okundu=0", (oid, pid))
    c.commit()
    mesajlar = q(c, "SELECT * FROM mesajlar WHERE ogrenci_id=? AND personel_id=? ORDER BY id ASC", (oid, pid))
    kalan = q1(c, "SELECT COUNT(*) AS n FROM mesajlar WHERE personel_id=? AND gonderen_rol='ogrenci' AND okundu=0", (pid,))["n"]
    return {"karsi": o, "mesajlar": mesajlar, "okunmamis": kalan}


@route("POST", "/api/personel/mesajlar", auth="personel")
def pers_mesaj_gonder(ctx):
    b = ctx.body
    gerekli(b, "ogrenci_id", "icerik")
    try:
        oid = int(b["ogrenci_id"])
    except (TypeError, ValueError):
        raise ApiError(400, "Geçersiz öğrenci.")
    if not q1(ctx.conn, "SELECT 1 FROM ogrenciler WHERE id=?", (oid,)):
        raise ApiError(404, "Öğrenci bulunamadı.")
    icerik = temiz(b["icerik"], 2000)
    konu = temiz(b.get("konu"), 140) or None
    ctx.conn.execute("""INSERT INTO mesajlar (ogrenci_id,personel_id,gonderen_rol,konu,icerik,tarih,okundu)
                        VALUES (?,?,?,?,?,?,0)""", (oid, ctx.sid, "personel", konu, icerik, datetime.now().isoformat(timespec="seconds")))
    ctx.conn.commit()
    return pers_mesaj_sohbet(ctx, oid)


# ------------------------------------------------------------------ HTTP katmanı
class Handler(BaseHTTPRequestHandler):
    server_version = "EylulOBS/1.0"

    def log_message(self, fmt, *args):
        if os.environ.get("OBS_LOG"):
            sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self._guvenlik_basliklari()
        self.end_headers()
        self.wfile.write(body)

    def _guvenlik_basliklari(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Referrer-Policy", "same-origin")

    def _statik(self, path):
        if path in ("", "/"):
            path = "/index.html"
        tam = os.path.normpath(os.path.join(STATIC, unquote(path).lstrip("/")))
        if not tam.startswith(STATIC + os.sep) or not os.path.isfile(tam):
            self.send_error(404, "Sayfa bulunamadı")
            return
        with open(tam, "rb") as f:
            veri = f.read()
        tip = mimetypes.guess_type(tam)[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", tip + ("; charset=utf-8" if tip.startswith("text/") or tip.endswith("javascript") else ""))
        self.send_header("Content-Length", str(len(veri)))
        self.send_header("Cache-Control", "no-cache")
        self._guvenlik_basliklari()
        self.end_headers()
        self.wfile.write(veri)

    def _istek(self, method):
        url = urlparse(self.path)
        if not url.path.startswith("/api/"):
            if method == "GET":
                return self._statik(url.path)
            return self._json(405, {"hata": "Yöntem desteklenmiyor."})
        body, files = {}, {}
        uzunluk = int(self.headers.get("Content-Length") or 0)
        ct = self.headers.get("Content-Type", "")
        is_mp = ct.lower().startswith("multipart/form-data")
        if uzunluk > (12_000_000 if is_mp else 1_000_000):
            return self._json(413, {"hata": "İstek çok büyük (dosya sınırı 10 MB)."})
        if uzunluk:
            ham = self.rfile.read(uzunluk)
            if is_mp:
                try:
                    body, files = multipart_coz(ct, ham)
                except Exception:
                    return self._json(400, {"hata": "Dosya yükleme verisi okunamadı."})
            else:
                try:
                    body = json.loads(ham.decode("utf-8"))
                    if not isinstance(body, dict):
                        raise ValueError
                except ValueError:
                    return self._json(400, {"hata": "Geçersiz JSON."})
        conn = baglan()
        try:
            for m, rx, fn, auth in ROUTES:
                eslesme = rx.match(url.path)
                if m != method or not eslesme:
                    continue
                user = None
                if auth:
                    h = self.headers.get("Authorization", "")
                    token = h[7:] if h.startswith("Bearer ") else ""
                    if auth == "personel":
                        o = q1(conn, """SELECT p.id, p.rol, t.token, t.olusturma, t.son_aktivite FROM personel_oturumlar t
                                        JOIN personel p ON p.id=t.personel_id WHERE t.token=?""", (token,)) if token else None
                        ot_tablo = "personel_oturumlar"
                    else:
                        o = q1(conn, """SELECT o.id, t.token, t.olusturma, t.son_aktivite FROM oturumlar t JOIN ogrenciler o ON o.id=t.ogrenci_id
                                        WHERE t.token=?""", (token,)) if token else None
                        ot_tablo = "oturumlar"
                    if not o:
                        return self._json(401, {"hata": "Oturum açmanız gerekiyor."})
                    simdi_dt = datetime.now()
                    son_akt = datetime.fromisoformat(o["son_aktivite"] or o["olusturma"])
                    if datetime.fromisoformat(o["olusturma"]) < simdi_dt - timedelta(days=OTURUM_GUN):
                        conn.execute(f"DELETE FROM {ot_tablo} WHERE token=?", (token,))
                        conn.commit()
                        return self._json(401, {"hata": "Oturum süresi doldu."})
                    if son_akt < simdi_dt - timedelta(minutes=OTURUM_HAREKETSIZ_DK):
                        conn.execute(f"DELETE FROM {ot_tablo} WHERE token=?", (token,))
                        conn.commit()
                        return self._json(401, {"hata": f"{OTURUM_HAREKETSIZ_DK} dakika boyunca işlem yapılmadığı için oturumunuz güvenlik nedeniyle sonlandırıldı."})
                    conn.execute(f"UPDATE {ot_tablo} SET son_aktivite=? WHERE token=?", (simdi_dt.isoformat(timespec="seconds"), token))
                    conn.commit()
                    user = {"id": o["id"], "_token": o["token"], "rol": o.get("rol", "ogrenci")}
                ctx = Ctx(conn, user, body, parse_qs(url.query), self.client_address[0], files)
                sonuc = fn(ctx, *[int(g) if g.isdigit() else g for g in eslesme.groups()])
                if isinstance(sonuc, Raw):
                    self.send_response(200)
                    self.send_header("Content-Type", sonuc.content_type)
                    self.send_header("Content-Length", str(len(sonuc.body)))
                    if sonuc.filename:
                        disp = "inline" if sonuc.inline else "attachment"
                        self.send_header("Content-Disposition", f"{disp}; filename*=UTF-8''{quote(sonuc.filename)}")
                    self._guvenlik_basliklari()
                    self.end_headers()
                    self.wfile.write(sonuc.body)
                    return
                return self._json(200, sonuc)
            return self._json(404, {"hata": "Kaynak bulunamadı."})
        except ApiError as e:
            conn.rollback()
            return self._json(e.status, {"hata": e.mesaj})
        except Exception as e:  # beklenmeyen hata
            conn.rollback()
            import traceback
            traceback.print_exc()
            return self._json(500, {"hata": "Sunucu hatası oluştu."})
        finally:
            conn.close()

    def do_GET(self): self._istek("GET")
    def do_POST(self): self._istek("POST")
    def do_PUT(self): self._istek("PUT")
    def do_DELETE(self): self._istek("DELETE")


def main():
    if "--sifirla" in sys.argv:
        veritabani_hazirla(yeniden=True)
    else:
        veritabani_hazirla()
    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "0.0.0.0" if "PORT" in os.environ else "127.0.0.1")
    ThreadingHTTPServer.allow_reuse_address = True
    srv = ThreadingHTTPServer((host, port), Handler)
    print(f"Öğrenci Bilgilendirme Sistemi çalışıyor → http://{host}:{port}")
    print("Demo giriş: öğrenci no 20230001  /  şifre ogrenci123")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nKapatıldı.")


import extra_routes
extra_routes.bagla(globals())


if __name__ == "__main__":
    main()
