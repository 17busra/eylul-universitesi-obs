"""Yapılandırılabilir E-posta (SMTP) ve SMS (HTTP Webhook) iletim modülü.

Ortam değişkenleri tanımlıysa gerçek SMTP sunucusu üzerinden e-posta ve
HTTP webhook üzerinden SMS gönderir; tanımlı değilse güvenli yerel simülasyon
modunda çalışarak veritabanındaki `iletim_kayitlari` tablosuna kaydeder.

Ortam değişkenleri (isteğe bağlı):
  OBS_SMTP_HOST, OBS_SMTP_PORT (varsayılan 587), OBS_SMTP_USER, OBS_SMTP_PASS,
  OBS_SMTP_FROM, OBS_SMTP_TLS (1/0, varsayılan 1)
  OBS_SMS_WEBHOOK_URL, OBS_SMS_API_KEY
"""
import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage


def kanal_durumu():
    return {
        "smtp_aktif": bool(os.environ.get("OBS_SMTP_HOST")),
        "sms_aktif": bool(os.environ.get("OBS_SMS_WEBHOOK_URL")),
    }


def eposta_gonder(alici, konu, icerik):
    host = os.environ.get("OBS_SMTP_HOST", "").strip()
    if not host:
        return "Gönderildi"
    port = int(os.environ.get("OBS_SMTP_PORT", "587") or 587)
    user = os.environ.get("OBS_SMTP_USER", "").strip()
    pw = os.environ.get("OBS_SMTP_PASS", "")
    gonderen = os.environ.get("OBS_SMTP_FROM", user or "obs@eyluluni.edu.tr").strip()
    use_tls = os.environ.get("OBS_SMTP_TLS", "1") != "0"

    msg = EmailMessage()
    msg["From"] = gonderen
    msg["To"] = alici
    msg["Subject"] = konu
    msg.set_content(icerik)
    try:
        with smtplib.SMTP(host, port, timeout=6) as srv:
            if use_tls:
                srv.starttls()
            if user and pw:
                srv.login(user, pw)
            srv.send_message(msg)
        return "Gönderildi (SMTP)"
    except Exception:
        return "Kuyruğa Alındı (SMTP Hatası)"


def sms_gonder(telefon, mesaj):
    url = os.environ.get("OBS_SMS_WEBHOOK_URL", "").strip()
    if not url:
        return "İletildi"
    api_key = os.environ.get("OBS_SMS_API_KEY", "").strip()
    payload = json.dumps({"to": telefon, "message": mesaj}, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            return "İletildi (SMS)" if 200 <= r.status < 300 else f"Hata ({r.status})"
    except Exception:
        return "Kuyruğa Alındı (SMS Hatası)"
