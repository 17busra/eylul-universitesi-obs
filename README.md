# Eylül Üniversitesi — Öğrenci Bilgilendirme Sistemi (OBS) & Akıllı Kampüs Platformu

**Sıfır harici bağımlılıkla** (yalnızca Python 3 standart kütüphanesi + SQLite + modern HTML/CSS/JS) geliştirilmiş; **Öğrenci, Akademisyen, Kampüs Güvenlik ve Rektörlük** olmak üzere 4 farklı rolü tek çatı altında birleştiren, güvenlik odaklı ve uçtan uca test edilmiş (**149/149 otomatik API testi**) yeni nesil üniversite bilgi sistemi.

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/17busra/eylul-universitesi-obs)
> Yukarıdaki butona tıklayarak (GitHub hesabınızla) hiçbir kurulum yapmadan tarayıcıda canlı önizlemeyi başlatabilirsiniz; sunucu `8000` portunda otomatik açılır.

---

## Yenilikçi ve Öne Çıkan Özellikler

1. **Tek Kullanımlık Yenilenen Turnike Geçiş Karekodu & Gizlilik Odaklı Güvenlik Mimarisi**
   - Dijital öğrenci kimliğindeki **Turnike Geçiş Karekodu** her geçişte otomatik yenilenir; eski veya ekran görüntüsü alınmış kodlar reddedilir (`409`).
   - **Kampüs Güvenlik Paneli** gizlilik odaklı tasarlanmıştır: güvenlik görevlisi öğrencilerin fotoğrafına veya özlük verilerine erişemez (`403`); yalnızca **Ad Soyad + Öğrenci No** ve seçenekli gerekçe listesi (*+ Diğer*) ile geçiş izni verir.
   - **Rektörlük** her geçişi tek tek onaylamaz; tarih seçilebilir, yazdırılabilir ve Excel/CSV olarak indirilebilir **Gün Sonu Güvenlik Raporu**nu izler.

2. **Sınav Notu Açıklandığında Ayrıntılı Gerçek E-posta (SMTP) ve SMS Bildirimi**
   - Herhangi bir vize, final veya özel harf notu (`DV, KP/Kopya, DZ, EK, YT, YZ, MU, TR, ÇK`) girildiğinde her öğrencinin kayıtlı e-posta ve telefonuna **ders, aldığı puan, sınıf ortalaması, dönem ortalaması ve harf notu** otomatik gönderilir.
   - Rektörlük panelinden (`SMTP & SMS Ayarları`) gerçek SMTP sunucusu ve SMS API'si şifreli (**HMAC-SHA256**) olarak kaydedilip canlı test edilebilir; ayar girilmezse güvenli yerel simülasyon modunda çalışır.

3. **Hedef GANO & Etkileşimli Sanal Transkript**
   - Öğrenci ulaşmak istediği **Hedef GANO**'yu belirleyip güncel derslerin yanında **bağımsız açılır/kapanır eski dönemleri** ve alttan (`DC/DD/FD/FF`) alınabilecek dersleri canlı simüle edebilir.

4. **Çift Yönlü Mesajlaşma, Rol Bazlı Duyurular & Çoklu Cihaz Senkron Bildirim Merkezi**
   - Duyurular, bildirimler ve E-posta/SMS kayıtları doğrudan **Ana Sayfa** içindedir; tıklanınca uzun mesajları tam gösteren geniş **pop-up pencere** açılır.
   - Bir cihazda okunan bildirim veya mesaj sunucuda anında okundu işlenir; telefon, tablet veya başka bilgisayardan girildiğinde tekrar okunmamış görünmez.
   - Hocalar yalnızca kendi derslerine, Rektörlük ise tüm üniversiteye duyuru gönderebilir.

5. **6 Renk Paleti (3 Aydınlık + 3 Karanlık) & Cihaza Duyarlı Emojisiz Arayüz**
   - **Aydınlık:** *Gül, Adaçayı, Okyanus* · **Karanlık:** *Gece Moru, Orman Gecesi, Bordo Gece*.
   - Masaüstünde genişliği sürüklenerek ayarlanabilen yan panel, mobil/dokunmatik cihazlara özel **`×`** kapatma tuşu ve dar pencerelerde sıfır yatay taşma.

6. **Canlı Özet İstatistik Kartları (Dashboard KPI'ları)**
   - Akademisyen/Rektör için `Derslerimdeki öğrenci`, `Sorumlu olduğum ders`, `Puanlanacak ödev`, `Okunmamış mesaj`; öğrenci için `GANO`, `Tamamlanan AKTS (%)`, `Dönem Dersi`, `Kalan Ödeme`.

7. **Onay Süreçli 5070 Sayılı E-İmzalı Belgeler & Anlık Kod Doğrulama**
   - Öğrenci belge talep eder (`Onay Bekliyor`) → Rektör **`Onayla ve E-İmzala`** dediğinde 5070 sayılı kanun mührü, **SHA-256** imza özeti, karekod ve `EIMZA-...` doğrulama kodu üretilir; üçüncü kişiler kodu anında doğrulayabilir.

8. **Akıllı Ders Seçimi (Kayıt Yenileme) & 5 Günlük Not İtirazı**
   - Kayıt dönemi Rektörlük tarafından açılıp kapatılır; açıkken **45 AKTS** sınırı, **canlı saat çakışma kontrolü** ve danışman onayı çalışır.
   - Sınav notu sisteme girildikten sonraki **ilk 5 gün içinde** tek tıkla **İtiraz / Büt** açılabilir; hocanın kabulüyle puan ve harf notu otomatik güncellenir.

9. **Akademisyen Ders Analitiği & Devamsızlık Risk Radarı**
   - Ders bazlı (RBAC) 4 KPI kartı, **12 harfli (`AA–DV`) not dağılım çubuk grafiği** ve %30 devamsızlık sınırına yaklaşan öğrencilerin otomatik risk listesi.

10. **Yemekhane Bakiye/Turnike, Sağlık/Revir Rapor Aktarımı & Engelsiz Kampüs (SOS)**
    - **Yemekhane:** Online bakiye yükleme + tek kullanımlık QR ile yemekhane turnike geçişi (`35 ₺`) + haftalık kalorili menü ve 4 hatlı ring saatleri.
    - **Sağlık / Revir & PDR:** Randevu alma/iptal ve yüklenen sağlık raporu onaylandığında ilgili tarihlerdeki ders yoklamalarının otomatik **`Raporlu`** işlenmesi.
    - **Engelsiz Kampüs & SOS:** Erişilebilir kampüs SVG rota haritası ve tek tuşla güvenliğe konum bildiren acil çağrı (**SOS**).

11. **Güvenlik, Uçtan Uca Staj Takibi & Excel/CSV Dışa Aktarım**
    - OWASP uyumlu **15 dakikalık** sunucu + istemci hareketsizlik oturum zaman aşımı, PBKDF2-HMAC-SHA256 şifre hashleme, PDF/DOCX ödev & staj defteri yükleme, `.ics` ders programı aktarımı ve formül enjeksiyonuna karşı korumalı UTF-8 BOM **Excel/CSV** dışa aktarım.

---

## Hızlı Başlangıç

```bash
git clone <repo-url>
cd proje1
python3 server.py            # → http://localhost:8000
python3 server.py --sifirla  # veritabanını sıfırlayıp örnek verilerle başlatır
```

### Demo Giriş Bilgileri

| Rol | Kullanıcı Adı / No | Şifre | Yetki |
|---|---|---|---|
| **Öğrenci** | `20230001` (`20230001`–`20230034`) | `ogrenci123` | Tüm öğrenci modülleri |
| **Rektör** | `rektor` | `rektor123` | Tüm akademik/idari yönetim, E-İmzalı Belge onayı, Kayıt dönemi, SMTP/SMS, Gün Sonu Raporu |
| **Güvenlik** | `guvenlik` | `guvenlik123` | Sade Turnike Geçiş İşlemi & SOS müdahale |
| **Akademisyenler** | `hoca` (BIL301 + Danışman), `aral` (BIL305), `yazgan` (BIL307) | `hoca123` | Yalnızca kendi dersleri (RBAC) |

### Otomatik API Testleri
Sunucu çalışırken tüm 149 uçtan uca testi çalıştırmak için:
```bash
python3 test_api.py
```

---

## Proje Yapısı
- `server.py` — HTTP sunucusu, kimlik doğrulama, 15 dk oturum zaman aşımı ve temel REST API
- `extra_routes.py` — Duyuru, ders seçimi, dijital kimlik/QR, E-İmzalı Belgeler, staj, not itirazı, analitik, yemekhane, sağlık, SOS ve CSV API'leri
- `bildirim_kanali.py` — HMAC-SHA256 şifreli gerçek SMTP E-posta ve SMS webhook motoru
- `schema.py`, `seed.py`, `portraits.py` — SQLite şeması, otomatik migrasyon, örnek veri ve biyometrik SVG portre üretici
- `static/` — `index.html`, `style.css`, `app.js`, `extra_pages.js`, `avatars/*.svg`

---

## Yasal Uyarı & Demo Bildirimi

- **Ticari veya Gerçek Hizmet Değildir:** Bu proje yalnızca **eğitim ve portfolyo amaçlı** açık kaynaklı bir simülasyondur. Gerçek bir üniversite, ödeme sistemi veya abonelik hizmeti değildir.
- **Gerçek Kişisel Veri & Ödeme İşlemi Yoktur:** Sistemdeki tüm öğrenci, akademisyen, not, iletişim ve ödeme verileri **tamamen yapay demo verisidir**. Gerçek kredi kartı, gerçek para transferi veya otomatik yenilenen abonelik işlemi yapılmaz; lütfen deneme sırasında gerçek kişisel verilerinizi (TC, telefon, e-posta, kart bilgisi) girmeyiniz.
- **Merkezi Sunucu / Kullanıcı İçeriği Barındırılmaz:** Uygulama yalnızca kullanıcının kendi bilgisayarında (`localhost`) veya kendi izole GitHub Codespaces ortamında çalışır; geliştirici tarafından merkezi bir sunucuda kullanıcı verisi veya içerik toplanmaz.
- **Geliştirici & İletişim:** Bu proje [17busra](https://github.com/17busra) tarafından geliştirilmiştir. Geri bildirim veya iletişim için GitHub profili / Issues sekmesi kullanılabilir.
