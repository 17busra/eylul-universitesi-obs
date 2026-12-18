# Proje Durum Özeti (`DEVAM.md`)

**Son Güncelleme:** 18 Aralık 2026  
**Proje:** Eylül Üniversitesi — Öğrenci Bilgilendirme Sistemi (OBS)  
**Durum:** Tüm planlanan modüller tamamlandı — `http://localhost:8000` adresinde çalışıyor

---

## 1. Tamamlanan Çalışmalar

### Temel Portal, Veritabanı, RBAC ve Arayüz
- **Veritabanı (`schema.py`, `seed.py`, `ogrenci.db`)**: 34 öğrenci (`20230001`–`20230034`), 5 personel hesabı (`rektor`, `guvenlik`, `hoca`, `aral`, `yazgan`), resmî SVG vesikalık portreler (`static/avatars/*.svg`).
- **Arayüz**: Tamamen emojisiz SVG ikonlu tasarım, **3 Aydınlık** (`Gül`, `Adaçayı`, `Okyanus`) + **3 Karanlık** (`Gece Moru`, `Orman Gecesi`, `Bordo Gece`) tema, dar masaüstü pencerelerinde sıfır yatay taşma, masaüstünde genişliği ayarlanabilir yan panel ve mobil/dokunmatik cihazlara özel **`×`** kapatma tuşu.
- **Profil & Güvenlik**: Öğrenci, akademisyen, güvenlik ve rektör kendi kişisel bilgilerine yalnızca sağ üst profilden ulaşır. **15 dakikalık** OWASP/OBS standart hareketsizlik oturum zaman aşımı hem sunucuda hem ön yüzde aktiftir.

### Akademik, İletişim, Belge, Güvenlik ve Kampüs Modülleri
1. **Not Yönetimi & Transkriptler**: `DV, KP, DZ, EK, YT, YZ, MU, TR, ÇK` özel harf notları; 4 transkriptin altında **Açıklamalar**, **Kısaltmalar** ve **Not Baremi** tabloları; bağımsız açılır/kapanır eski dönemli **Sanal Transkript**.
2. **Duyurular, Bildirimler & Gerçek SMTP/SMS Altyapısı (`bildirim_kanali.py`)**:
   - Duyurular, Bildirimlerim ve E-posta & SMS kayıtları doğrudan `Ana Sayfa` içindedir; herhangi bir öğeye tıklandığında geniş **pop-up pencere** açılarak uzun mesajların tamamı okunur.
   - Herhangi bir not girildiğinde ders, not, sınıf ortalaması ve harf notu içeren SMS + E-posta otomatik gönderilir.
   - Ortam değişkenleri (`OBS_SMTP_HOST`, `OBS_SMTP_PORT`, `OBS_SMTP_USER`, `OBS_SMTP_PASS`, `OBS_SMS_WEBHOOK_URL`) tanımlanırsa gerçek SMTP e-posta ve SMS webhook gönderimi aktif olur; tanımlı değilse simülasyon modunda çalışır.
3. **Ders Seçimi (Kayıt Yenileme)**: Varsayılan olarak **kapalı** (`8 Şubat 2027 – 14 Şubat 2027`), Rektör `#/p-ders-secimi` üzerinden açıp kapatabilir; açıkken 45 AKTS sınırı, canlı saat çakışma kontrolü ve danışman onayı çalışır.
4. **Dijital Kimlik, Tek Kullanımlık Turnike QR & Sade Güvenlik Paneli**:
   - Öğrenci ekranında yalnızca her geçişte yenilenen **`TURNİKE GEÇİŞ KAREKODU`** bulunur (öğrenci ekranında güvenlik PIN'i yoktur).
   - **Güvenlik (`guvenlik` / `guvenlik123`)**: Sade `Turnike Geçiş İşlemi` ekranında yalnızca `Ad Soyad` ve `Öğrenci Numarası` ile seçenekli gerekçe listesi (+ `Diğer` serbest açıklama alanı) üzerinden **`Geçiş İzni Ver`** işlemini yapar; öğrenci özlük verilerine erişemez (`403`).
   - **Rektör (`rektor` / `rektor123`)**: Tarih seçilebilir **Kampüs Güvenlik — Gün Sonu Raporu**nu görüntüler, yazdırır ve CSV olarak indirir.
5. **E-İmzalı Belgeler, Staj Takip, Not İtirazı & Ders Analitiği**:
   - 5070 sayılı Elektronik İmza Kanunu mührü, karekod ve doğrulama kodlu (`EIMZA-...`) E-İmzalı Belgeler (`#/e-imzali-belgeler`, `#/p-belgeler`).
   - Staj başvurusu + PDF/DOCX staj defteri yükleme/onay (`#/staj`, `#/p-staj`), tek tıkla Not İtiraz / Bütünleme (`#/sinav-sonuclari`, `#/p-itirazlar`), 12 harfli not dağılım grafiği + devamsızlık risk listesi (`#/p-analitik`).
6. **Toplu Excel / CSV Dışa Aktarım**: Not listesi (`#/p-notlar`), yoklama özeti (`#/p-yoklama`) ve gün sonu güvenlik raporu (`#/p-guvenlik`) Türkçe karakter uyumlu UTF-8 BOM `.csv` olarak indirilebilir.
7. **Akademik Takvim, Yemekhane Menüsü & Kampüs Ring Saatleri (`#/kampus-yasam`)**: 2026–2027 akademik takvimi, haftalık yemekhane menüsü ve 4 kampüs ring hattı eklendi.
8. **Git Deposu & Paketleme**: `.gitignore` oluşturuldu ve proje yerel Git deposu olarak ilk commit ile kayıt altına alındı.

---

## 2. Demo Giriş Bilgileri

| Rol | Kullanıcı Adı / No | Şifre | Yetki Özeti |
|---|---|---|---|
| **Öğrenci** | `20230001` (`20230001`–`20230034`) | `ogrenci123` | Tüm öğrenci modülleri |
| **Rektör (Tam Yetki)** | `rektor` | `rektor123` | Tüm yönetici yetkileri + E-İmzalı Belgeler + Kayıt dönemi + Güvenlik Gün Sonu Raporu + CSV |
| **Güvenlik** | `guvenlik` | `guvenlik123` | Sade `Turnike Geçiş İşlemi` (yalnızca Ad Soyad + Öğrenci No + seçenekli gerekçe) |
| **Akademisyenler** | `hoca` (BIL301 + Danışman), `aral` (BIL305), `yazgan` (BIL307) | `hoca123` | Yalnızca kendi dersleri (RBAC) + CSV |

---

## 3. Doğrulama Durumu
- **API Testleri (`python3 test_api.py`):** **129 / 129 geçti (`HATA: 0`)**.
- **Tarayıcı Doğrulaması:** Tüm yeni modüller, pop-up bildirim penceresi, güvenlik gerekçe seçici (`Diğer`), CSV düğmeleri ve `Akademik Takvim & Kampüs` **0 JS konsol hatasıyla** doğrulandı.
