"""Yapılandırılabilir E-posta (SMTP) ve SMS (HTTP Webhook) iletim modülü.

Ayarlar önce SQLite `sistem_ayarlari` tablosundan (Rektörlük panelinden girilen),
yoksa ortam değişkenlerinden (`OBS_SMTP_*`, `OBS_SMS_*`) okunur.
Ayarlar tanımlıysa gerçek SMTP sunucusu üzerinden e-posta ve HTTP webhook üzerinden
SMS gönderir; tanımlı değilse güvenli yerel simülasyon modunda çalışır.
"""
import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage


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
        "smtp_pass": al("kanal_smtp_pass", "OBS_SMTP_PASS"),
        "smtp_from": al("kanal_smtp_from", "OBS_SMTP_FROM"),
        "smtp_tls": al("kanal_smtp_tls", "OBS_SMTP_TLS", "1") != "0",
        "sms_url": al("kanal_sms_url", "OBS_SMS_WEBHOOK_URL"),
        "sms_key": al("kanal_sms_key", "OBS_SMS_API_KEY"),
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
        return "Gönderildi"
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
        return "İletildi"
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
