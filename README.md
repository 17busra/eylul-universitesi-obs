# Eylül Üniversitesi — Öğrenci Bilgilendirme Sistemi (OBS)

3 aydınlık (`Gül`, `Adaçayı`, `Okyanus`) ve 3 karanlık (`Gece Moru`, `Orman Gecesi`, `Bordo Gece`) temalı, emojisiz modern arayüzlü; tüm verilerin **SQLite veritabanında** tutulduğu öğrenci, akademisyen, güvenlik ve rektörlük portalı.
Sadece Python 3 standart kütüphanesi kullanır — ek kurulum gerektirmez.

## Çalıştırma

```bash
cd proje1
python3 server.py            # → http://localhost:8000
python3 server.py --sifirla  # veritabanını silip örnek verilerle yeniden oluşturur
```

### İsteğe Bağlı Gerçek SMTP E-posta / SMS Yapılandırması
Ortam değişkenleri tanımlanmazsa sistem güvenli yerel simülasyon modunda çalışır. Gerçek gönderim için:
```bash
export OBS_SMTP_HOST="smtp.example.com"
export OBS_SMTP_PORT="587"
export OBS_SMTP_USER="obs@eyluluni.edu.tr"
export OBS_SMTP_PASS="uygulama-sifresi"
export OBS_SMS_WEBHOOK_URL="https://sms.example.com/send"
```

### Demo Giriş Bilgileri
- **Öğrenci:** `20230001` · Şifre `ogrenci123` (`20230001` – `20230034`)
- **Rektör (Tam Yetki):** `rektor` · Şifre `rektor123`
- **Güvenlik:** `guvenlik` · Şifre `guvenlik123`
- **Akademisyenler:** `hoca` (BIL301 + Danışman), `aral` (BIL305), `yazgan` (BIL307) · Şifre `hoca123`

Uçtan uca API testi: `python3 test_api.py` (**129/129** kontrol).

## Dosyalar
- `server.py` — HTTP sunucusu + temel REST API (15 dk hareketsizlik oturum zaman aşımı, RBAC, dosya yükleme)
- `extra_routes.py` — Duyurular, ders seçimi, dijital kimlik/QR, E-İmzalı Belgeler, staj, not itirazı, analitik, CSV aktarım ve kampüs yaşam API'leri
- `bildirim_kanali.py` — Yapılandırılabilir gerçek SMTP e-posta ve SMS webhook gönderici
- `schema.py` & `seed.py` & `portraits.py` — SQLite şema, migrasyon, örnek veriler ve vesikalık SVG üretici
- `static/` — `index.html`, `style.css`, `app.js`, `extra_pages.js`, `avatars/*.svg`
