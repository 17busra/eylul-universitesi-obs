"""Yapılandırılabilir gerçek E-posta (SMTP) ve SMS (HTTP Webhook) iletim motoru.

Ayar önceliği:
1. SQLite `sistem_ayarlari` tablosu (Rektörlük -> SMTP & SMS Ayarları panelinden kaydedilen)
2. Ortam değişkenleri (`OBS_SMTP_*`, `OBS_SMS_*`) veya proje kökündeki `.env` dosyası

Toplu gönderimler (tüm öğrencilere duyuru, toplu not girişi vb.) arka plan iş parçacığında
tek bir SMTP oturumu üzerinden her öğrencinin `ogrenciler.eposta` ve `ogrenciler.telefon`
bilgisine gerçek gönderim yapar ve her kaydın durumunu `iletim_kayitlari` tablosunda günceller.
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
import smtplib
import threading
import time
import urllib.request
from email.message import EmailMessage

SIFRE_ONEKI = "enc:v1:"
_ANAHTAR_DOSYASI = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".obs_secret")


def _ana_anahtar():
    """Ana anahtar: OBS_SECRET_KEY ortam değişkeni, yoksa .obs_secret dosyası (ilk kullanımda üretilir, 0600)."""
    env = (os.environ.get("OBS_SECRET_KEY") or "").strip()
    if env:
        return hashlib.sha256(env.encode("utf-8")).digest()
    if not os.path.isfile(_ANAHTAR_DOSYASI):
        with open(_ANAHTAR_DOSYASI, "wb") as f:
            f.write(secrets.token_bytes(32))
        try:
            os.chmod(_ANAHTAR_DOSYASI, 0o600)
        except OSError:
            pass
    with open(_ANAHTAR_DOSYASI, "rb") as f:
        return hashlib.sha256(f.read()).digest()


def _akis(anahtar, nonce, uzunluk):
    cikti = b""
    sayac = 0
    while len(cikti) < uzunluk:
        cikti += hmac.new(anahtar, nonce + sayac.to_bytes(4, "big"), hashlib.sha256).digest()
        sayac += 1
    return cikti[:uzunluk]


def sifrele(metin):
    """Gizli değeri (SMTP şifresi, SMS anahtarı) doğrulamalı olarak şifreler (HMAC-SHA256 akış + HMAC etiketi)."""
    if not metin:
        return ""
    ana = _ana_anahtar()
    k_enc = hmac.new(ana, b"obs-enc", hashlib.sha256).digest()
    k_mac = hmac.new(ana, b"obs-mac", hashlib.sha256).digest()
    ham = metin.encode("utf-8")
    nonce = secrets.token_bytes(16)
    sifreli = bytes(a ^ b for a, b in zip(ham, _akis(k_enc, nonce, len(ham))))
    etiket = hmac.new(k_mac, nonce + sifreli, hashlib.sha256).digest()
    return SIFRE_ONEKI + base64.urlsafe_b64encode(nonce + sifreli + etiket).decode("ascii")


def coz(deger):
    """Şifreli değeri çözer; önek yoksa (eski düz metin kayıt) olduğu gibi döner; bozuksa boş döner."""
    if not deger or not deger.startswith(SIFRE_ONEKI):
        return deger or ""
    try:
        veri = base64.urlsafe_b64decode(deger[len(SIFRE_ONEKI):].encode("ascii"))
        nonce, sifreli, etiket = veri[:16], veri[16:-32], veri[-32:]
        ana = _ana_anahtar()
        k_enc = hmac.new(ana, b"obs-enc", hashlib.sha256).digest()
        k_mac = hmac.new(ana, b"obs-mac", hashlib.sha256).digest()
        beklenen = hmac.new(k_mac, nonce + sifreli, hashlib.sha256).digest()
        if not hmac.compare_digest(etiket, beklenen):
            return ""
        return bytes(a ^ b for a, b in zip(sifreli, _akis(k_enc, nonce, len(sifreli)))).decode("utf-8")
    except Exception:
        return ""


def dotenv_yukle(yol):
    if not os.path.isfile(yol):
        return
    try:
        with open(yol, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip().strip('"').strip("'")
                if k and k not in os.environ:
                    os.environ[k] = v
    except OSError:
        pass


def ayar_oku(conn=None):
    db = {}
    if conn is not None:
        try:
            for r in conn.execute("SELECT anahtar, deger FROM sistem_ayarlari WHERE anahtar LIKE 'kanal_%'"):
                db[r[0]] = r[1]
        except Exception:
            pass

    def al(db_k, env_k, varsayilan=""):
        v = (db.get(db_k) or "").strip()
        if v:
            return v
        return (os.environ.get(env_k) or varsayilan).strip()

    return {
        "smtp_host": al("kanal_smtp_host", "OBS_SMTP_HOST"),
        "smtp_port": int(al("kanal_smtp_port", "OBS_SMTP_PORT", "587") or 587),
        "smtp_user": al("kanal_smtp_user", "OBS_SMTP_USER"),
        "smtp_pass": coz(al("kanal_smtp_pass", "OBS_SMTP_PASS")),
        "smtp_from": al("kanal_smtp_from", "OBS_SMTP_FROM"),
        "smtp_tls": al("kanal_smtp_tls", "OBS_SMTP_TLS", "1") != "0",
        "sms_url": al("kanal_sms_url", "OBS_SMS_WEBHOOK_URL"),
        "sms_key": coz(al("kanal_sms_key", "OBS_SMS_API_KEY")),
    }


def kanal_durumu(conn=None):
    ay = ayar_oku(conn)
    return {
        "smtp_aktif": bool(ay["smtp_host"]),
        "sms_aktif": bool(ay["sms_url"]),
        "smtp_host": ay["smtp_host"],
        "smtp_port": ay["smtp_port"],
        "smtp_user": ay["smtp_user"],
        "smtp_from": ay["smtp_from"] or ay["smtp_user"],
        "smtp_tls": ay["smtp_tls"],
        "smtp_pass_var": bool(ay["smtp_pass"]),
        "sms_url": ay["sms_url"],
        "sms_key_var": bool(ay["sms_key"]),
    }


def eposta_gonder(alici, konu, icerik, conn=None):
    ay = ayar_oku(conn)
    if not ay["smtp_host"]:
        return "Gönderildi (Simülasyon — SMTP ayarlanmadı)"
    gonderen = ay["smtp_from"] or ay["smtp_user"] or "obs@eyluluni.edu.tr"
    msg = EmailMessage()
    msg["From"] = gonderen
    msg["To"] = alici
    msg["Subject"] = konu
    msg.set_content(icerik)
    try:
        with smtplib.SMTP(ay["smtp_host"], ay["smtp_port"], timeout=8) as srv:
            if ay["smtp_tls"]:
                srv.starttls()
            if ay["smtp_user"] and ay["smtp_pass"]:
                srv.login(ay["smtp_user"], ay["smtp_pass"])
            srv.send_message(msg)
        return "Gönderildi (SMTP)"
    except Exception as ex:
        return f"SMTP Hatası: {str(ex)[:80]}"


def sms_gonder(telefon, mesaj, conn=None):
    ay = ayar_oku(conn)
    if not ay["sms_url"]:
        return "İletildi (Simülasyon — SMS API ayarlanmadı)"
    payload = json.dumps({"to": telefon, "message": mesaj}, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if ay["sms_key"]:
        headers["Authorization"] = f"Bearer {ay['sms_key']}"
    try:
        req = urllib.request.Request(ay["sms_url"], data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=6) as r:
            return "İletildi (SMS)" if 200 <= r.status < 300 else f"SMS Hatası ({r.status})"
    except Exception as ex:
        return f"SMS Hatası: {str(ex)[:80]}"


def toplu_gonder_arkaplan(baglan_fn, mail_gorevler, sms_gorevler, ay):
    """Gerçek SMTP/SMS ayarlıysa tüm öğrencilere arka planda hızlı ve kesintisiz gönderim yapar."""
    if not (mail_gorevler and ay["smtp_host"]) and not (sms_gorevler and ay["sms_url"]):
        return

    def _calistir():
        time.sleep(0.5)  # çağıranın commit işlemini tamamlamasına izin ver
        sonuclar = []
        if mail_gorevler and ay["smtp_host"]:
            gonderen = ay["smtp_from"] or ay["smtp_user"] or "obs@eyluluni.edu.tr"
            try:
                with smtplib.SMTP(ay["smtp_host"], ay["smtp_port"], timeout=10) as srv:
                    if ay["smtp_tls"]:
                        srv.starttls()
                    if ay["smtp_user"] and ay["smtp_pass"]:
                        srv.login(ay["smtp_user"], ay["smtp_pass"])
                    for kid, alici, konu, icerik in mail_gorevler:
                        try:
                            msg = EmailMessage()
                            msg["From"] = gonderen
                            msg["To"] = alici
                            msg["Subject"] = konu
                            msg.set_content(icerik)
                            srv.send_message(msg)
                            sonuclar.append(("Gönderildi (SMTP)", kid))
                        except Exception as ex:
                            sonuclar.append((f"SMTP Hatası: {str(ex)[:70]}", kid))
            except Exception as ex:
                hata = f"SMTP Bağlantı Hatası: {str(ex)[:65]}"
                for kid, *_ in mail_gorevler:
                    sonuclar.append((hata, kid))

        if sms_gorevler and ay["sms_url"]:
            headers = {"Content-Type": "application/json"}
            if ay["sms_key"]:
                headers["Authorization"] = f"Bearer {ay['sms_key']}"
            for kid, tel, metin in sms_gorevler:
                try:
                    payload = json.dumps({"to": tel, "message": metin}, ensure_ascii=False).encode("utf-8")
                    req = urllib.request.Request(ay["sms_url"], data=payload, headers=headers, method="POST")
                    with urllib.request.urlopen(req, timeout=6) as r:
                        dur = "İletildi (SMS)" if 200 <= r.status < 300 else f"SMS Hatası ({r.status})"
                except Exception as ex:
                    dur = f"SMS Hatası: {str(ex)[:70]}"
                sonuclar.append((dur, kid))

        if sonuclar:
            c = baglan_fn()
            try:
                for _ in range(6):
                    try:
                        c.executemany("UPDATE iletim_kayitlari SET durum=? WHERE id=?", sonuclar)
                        c.commit()
                        break
                    except Exception:
                        time.sleep(1)
            finally:
                c.close()

    threading.Thread(target=_calistir, daemon=True).start()
