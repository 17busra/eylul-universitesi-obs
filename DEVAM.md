# Proje Durum Özeti ve Devam Planı (`DEVAM.md`)

**Son Güncelleme:** 18 Aralık 2026  
**Proje:** Eylül Üniversitesi — Öğrenci Bilgilendirme Sistemi (OBS)  
**Durum:** Aktif ve güncel — `http://localhost:8000` adresinde çalışıyor (`git` temiz)

---

## 1. Tamamlanan Çalışmalar

### Aşama 1–4 — Temel Portal, RBAC, Tasarım, İletişim ve Kampüs Modülleri
- **Veritabanı (`schema.py`, `seed.py`, `ogrenci.db`)**: 34 öğrenci (`20230001`–`20230034`), 5 personel hesabı (`rektor`, `guvenlik`, `hoca`, `aral`, `yazgan`), resmî SVG vesikalık portreler (`static/avatars/*.svg`).
- **Arayüz**: Emojisiz SVG ikonlu tasarım, **3 Aydınlık** (`Gül`, `Adaçayı`, `Okyanus`) + **3 Karanlık** (`Gece Moru`, `Orman Gecesi`, `Bordo Gece`) tema, dar masaüstü pencerelerinde sıfır yatay taşma, masaüstünde genişliği sürüklenebilir yan panel, mobil/dokunmatik cihazlara özel **`×`** kapatma tuşu + arka plan karartması.
- **Profil & Oturum Güvenliği**: Kişisel bilgilere yalnızca sağ üst profil alanından erişim; **15 dakikalık** OWASP/OBS standart hareketsizlik oturum zaman aşımı (sunucu `son_aktivite` + ön yüz 14. dakika *"Oturumu Sürdür"* uyarısı).
- **Akademik & Kampüs Modülleri**: Özel harf notları (`DV, KP, DZ, EK, YT, YZ, MU, TR, ÇK`), 4 transkript + *Açıklamalar / Kısaltmalar / Not Baremi* + **Hedef GANO & Sanal Transkript**, varsayılan kapalı **Ders Seçimi (Kayıt Yenileme)** + Rektör kayıt dönemi kontrolü, **Staj Takip** (PDF/DOCX staj defteri), **Akademisyen Ders Analitiği** (4 KPI kartı + 12 harfli `AA–DV` grafik + devamsızlık risk listesi), **Excel/CSV (UTF-8 BOM)** dışa aktarım (notlar, yoklama, gün sonu güvenlik raporu), **Akademik Takvim & Yemekhane & Ring Saatleri** (`#/kampus-yasam`).

### Aşama 5 — Son Tamamlanan Güncellemeler (18 Aralık 2026)
1. **Rektör & Yönetici Birleştirildi, "Tam Yetki" Etiketi Sadeleştirildi**: Tek **`rektor` / `rektor123`** hesabı; arayüzde `Rektörlük Paneli` ve `Rektör` olarak görünür.
2. **Sade ve Gizlilik Odaklı Güvenlik Paneli (`guvenlik` / `guvenlik123`)**:
   - Öğrenci kimlik kartındaki güvenlik PIN'i/butonu kaldırıldı; yalnızca her geçişte yenilenen **`TURNİKE GEÇİŞ KAREKODU`** bulunur.
   - Güvenlik ekranı (`Turnike Geçiş İşlemi`) yalnızca öğrencinin **Ad Soyad** ve **Öğrenci Numarası** bilgilerini gösterir (fotoğraf ve detaylı özlük bilgilerine erişemez, `403`).
   - Geçiş gerekçesi seçenekli hale getirildi; **`Diğer`** seçilince serbest metin alanı açılır, **`Geçiş İzni Ver`** ile kayıt oluşturulur.
   - Rektör `#/p-guvenlik` ekranında yalnızca tarih seçilebilir **Gün Sonu Raporu**nu görüntüler, yazdırır ve CSV olarak indirir.
3. **E-İmzalı Belgelerde Onay → İmzalama Akışı (`#/e-imzali-belgeler`, `#/p-belgeler`)**:
   - Öğrenci belge talebi oluşturur (`Onay Bekliyor`); onaylanmadan PDF/imza açılamaz (`400`).
   - Rektör **`Onayla ve E-İmzala`** dediğinde 5070 sayılı kanun mührü, `EIMZA-...` doğrulama kodu ve SHA-256 özeti üretilir; öğrenciye otomatik E-posta + SMS gider.
4. **Gerçek E-posta (SMTP) ve SMS Yapılandırma & Canlı Test Paneli (`bildirim_kanali.py`, `#/p-duyurular`)**:
   - Rektör panelindeki **`SMTP & SMS Ayarları`** penceresinden SMTP sunucu, uygulama şifresi ve SMS Webhook URL/API anahtarı veritabanına kaydedilip **Canlı Test Gönderimi** yapılabilir (boşsa simülasyon modunda çalışır).
5. **Tüm Cihazlarda Senkron Bildirim & Pop-up Detay Penceresi (`POST /api/bildirimler/<id>/okundu`)**:
   - Ana sayfadaki **Duyurular**, **Bildirimlerim** ve **E-posta & SMS** satırlarına tıklayınca geniş **pop-up pencere** açılır; okunan bildirim veya duyuru sunucuda anında `okundu=1` işlenerek telefon/bilgisayar/tablet arasında senkron kalır.
6. **Not İtirazında İlk 5 Gün Kuralı (`sinav_sonuclari.giris_tarihi`)**:
   - Öğrenci `Sınav Sonuçları` ekranından yalnızca notun sisteme girildiği **ilk 5 gün içinde** `İtiraz / Büt` açabilir; 5 gün geçince düğme kapanır ve sunucu `400` döner.
7. **Kapsamlı Proje Dokümanı (`uni.md`)**:
   - En başta istenen sırayla 12 yenilikçi özellik, ardından tüm rollerin eksiksiz özellikleri, teknik güvenlik mimarisi ve kampüs ekosistemi yazıldı.
8. **Yemekhane Bakiye & Turnike, Sağlık / Revir & PDR, Engelsiz Kampüs & SOS**:
   - **Yemekhane Bakiye & Turnike (`#/kampus-yasam`)**: Online bakiye yükleme, tek kullanımlık QR ile yemekhane turnike geçişi (`35 ₺` düşüş + QR yenileme) ve işlem geçmişi.
   - **Kampüs Sağlık / Revir & PDR (`#/saglik`, `#/p-saglik`)**: Revir/PDR/Diş randevu alma & iptal, sağlık raporu yükleme (PDF/PNG/JPG) ve Rektörlük onayıyla ilgili tarihlerdeki yoklamalara otomatik **`Raporlu`** aktarımı.
   - **Engelsiz Kampüs & Acil Yardım SOS (`#/engelsiz-sos`, `#/p-guvenlik`)**: Erişilebilir kampüs SVG rota haritası, tek tuşla konum bildiren SOS çağrısı, güvenlik müdahalesi ve Rektör gün sonu SOS raporu.

---

## 2. Demo Giriş Bilgileri

| Rol | Kullanıcı Adı / No | Şifre | Yetki Özeti |
|---|---|---|---|
| **Öğrenci** | `20230001` (`20230001`–`20230034`) | `ogrenci123` | Tüm öğrenci modülleri |
| **Rektör** | `rektor` | `rektor123` | Tüm akademik/idari yönetim, E-İmzalı Belge onayı, Kayıt dönemi, SMTP/SMS ayarları, Gün Sonu Raporu & CSV |
| **Güvenlik** | `guvenlik` | `guvenlik123` | Sade `Turnike Geçiş İşlemi` (yalnızca Ad Soyad + Öğrenci No + seçenekli gerekçe + `Diğer`) |
| **Akademisyenler** | `hoca` (BIL301 + Danışman), `aral` (BIL305), `yazgan` (BIL307) | `hoca123` | Yalnızca kendi dersleri (RBAC) + Ders Analitiği + CSV |

---

## 3. Doğrulama & Git Durumu
- **API Testleri (`python3 test_api.py`):** **147 / 147 geçti (`HATA: 0`)**.
- **Tarayıcı Doğrulaması:** Masaüstü (`1280×900`, `1024×768`, `900×768`) ve mobil (`390×844`) ekranlarda **0 JS konsol hatası, 0 yatay taşma, 0 emoji**.
- **Git:** `.gitignore` oluşturuldu ve tüm geliştirmeler yerel Git deposuna commit edildi.

---

## 4. Yarın Devam Edilecek Nokta
1. Sunucu çalışmıyorsa başlat: `cd /Users/busra/Downloads/proje1 && python3 server.py` (veritabanını sıfırlamak için `--sifirla`).
2. İstenirse `uni.md` üzerindeki vizyon modüllerinden (ör. Kütüphane Rezervasyonu, Revir Randevu, Kulüp & Etkinlik, Yemekhane Bakiye) veya canlı SMTP/SMS kurulumundan devam edilebilir.
