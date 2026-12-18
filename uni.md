# Eylül Üniversitesi — Öğrenci Bilgilendirme Sistemi (OBS) ve Akıllı Kampüs Rehberi

Bu doküman, **Eylül Üniversitesi Öğrenci Bilgilendirme Sistemi (OBS)** kapsamında geliştirilen **tüm yenilikçi özellikleri**, sistemde aktif olarak çalışan **tüm modülleri**, teknik/güvenlik mimarisini ve **modern bir üniversite kampüsünde bulunması gereken bütüncül dijital ekosistemi** tek çatı altında özetler.

---

## 1. Yenilikçi ve Öne Çıkan Özellikler

1. **Tek Kullanımlık Yenilenen Turnike Geçiş Karekodu & Gizlilik Odaklı Güvenlik Mimarisi**
   - Her öğrencinin dijital kimlik kartında yer alan **Turnike Geçiş Karekodu**, her geçişte otomatik olarak tek kullanımlık yeni bir koda dönüşür; eski veya ekran görüntüsü alınmış kodlar turnike tarafından anında reddedilir (`HTTP 409`).
   - Öğrenci ekranında güvenlik PIN'i bulunmaz; acil durum veya turnike okuma sorunlarında **Kampüs Güvenlik Görevlisi** kendi sade panelinden (`Turnike Geçiş İşlemi`) yalnızca öğrencinin **Ad Soyad** ve **Öğrenci Numarası** bilgilerini görerek (fotoğraf ve kişisel özlük verilerine erişmeden) seçenekli gerekçe listesi (ve *Diğer* açıklaması) ile **Geçiş İzni Ver** işlemini gerçekleştirir.
   - Rektörlük her geçişi tek tek onaylamakla uğraşmaz; yalnızca tarih seçilebilir, yazdırılabilir ve Excel/CSV olarak indirilebilir **Gün Sonu Güvenlik Raporu**nu görüntüler.

2. **Onay Süreçli 5070 Sayılı E-İmzalı Belge Üretimi ve Anlık Kod Doğrulama**
   - Öğrenci istediği resmî belgeyi (Öğrenci Belgesi, Transkript Özeti, Disiplin Cezası Yoktur, Staj Zorunluluk, Harç Durumu) sistemden talep eder.
   - Talep önce **Rektörlük** onayına düşer; onaylandığı anda 5070 sayılı Elektronik İmza Kanunu mührü, benzersiz doğrulama kodu (`EIMZA-...`), **SHA-256** imza özeti ve karekod ile elektronik olarak imzalanır, öğrenciye SMS ve E-posta ile bildirilir.
   - Kurumlar veya üçüncü kişiler herhangi bir belge kodunu **E-İmza Doğrulama** ekranından saniyeler içinde doğrulayabilir.

3. **Etkileşimli Sanal Transkript (Alttan Ders Senkronizasyonu + Açılır Eski Dönemler)**
   - Öğrenci sadece güncel dönem derslerini değil, geçmiş dönemlerdeki derslerini de birbirinden bağımsız açılıp kapanabilen dönem akordeonları içinde simüle edebilir.
   - Önceki dönemlerde `DC / DD / FD / FF` alınan derslerin yeniden alınması senaryosu anlık olarak **GANO**, **DNO** ve hedef ortalama grafiğine yansır.

4. **Akıllı Ders Seçimi (Kayıt Yenileme) Motoru**
   - Kayıt dönemi Rektörlük tarafından tek tıkla açılıp kapatılabilir ve tarih aralığı yönetilebilir (kayıt dönemi dışında otomatik kilitlidir).
   - Açık olduğunda **45 AKTS** üst sınırını, zorunlu/seçmeli ve alttan (`DC/DD/FD/FF/DZ/KP`) ders havuzunu, **canlı ders saati çakışma tespitini** ve danışman onay akışını uçtan uca yönetir.

5. **Sınav Notu Açıklandığında Ayrıntılı Gerçek E-posta (SMTP) ve SMS Bildirimi**
   - Herhangi bir vize, final veya özel harf notu (`DV`, `KP` / Kopya, `DZ`, `EK`, `YT`, `YZ`, `MU`, `TR`, `ÇK`) girildiği anda öğrenciye **ders adı, aldığı puan, sınıf ortalaması** ve hesaplanabiliyorsa **dönem ortalaması + harf notu** bilgisiyle otomatik E-posta ve SMS gönderilir.
   - Rektörlük panelinden (`SMTP & SMS Ayarları`) gerçek SMTP sunucusu (ör. Gmail / kurumsal mail) ve SMS Webhook API bilgileri girilerek canlı gönderim ve test yapılabilir.

6. **Akademisyen Ders Analitiği ve Devamsızlık Risk Radarı**
   - Her akademisyen yalnızca kendi yetkili dersleri için 12 harfli (`AA`–`DV`) not dağılım çubuk grafiğini, vize/final ortalamalarını, başarı oranını ve **%30 devamsızlık sınırına yaklaşan riskli öğrencilerin otomatik listesini** anlık izler.

7. **OWASP Uyumlu 15 Dakikalık Oturum Güvenliği & Rol Bazlı Sıkı Yetkilendirme (RBAC)**
   - Hem sunucu tarafında (`son_aktivite`) hem ön yüzde **15 dakikalık** hareketsizlik oturum zaman aşımı bulunur; 14. dakikada *"Oturumu Sürdür"* uyarısı açılır.
   - Rektör, Akademisyen, Güvenlik ve Öğrenci rolleri birbirinden kesin sınırlarla ayrılmıştır; akademisyenler yalnızca kendi derslerinde işlem yapabilir, güvenlik personeli öğrencilerin özlük verilerine erişemez.

8. **Modern, Kişiselleştirilebilir ve Cihaza Duyarlı Tasarım**
   - Tamamen emojisiz, ince çizgili SVG ikonlu sade arayüz.
   - **3 Aydınlık Tema** (*Gül, Adaçayı, Okyanus*) + **3 Karanlık Tema** (*Gece Moru, Orman Gecesi, Bordo Gece*).
   - Masaüstünde genişliği sürüklenerek ayarlanabilen yan panel; mobil/dokunmatik cihazlara özel **`×`** kapatma tuşu ve arka plan karartması; dar pencerelerde sıfır yatay taşma.
   - Ana sayfa içine gömülü **Duyurular & Bildirimler** merkezi ve uzun mesajların tamamını rahatça okumak için **geniş pop-up detay pencereleri**.

---

## 2. Sistemdeki Tüm Özellikler (Rol Bazlı Tam Liste)

### A. Öğrenci Portalı
- **Ana Sayfa:** Kişisel karşılama, GANO / AKTS / ders sayısı / kalan ödeme özet kartları, bugünkü dersler, yaklaşan ödevler ve sınavlar, devamsızlık uyarıları, **Ana Sayfa içi Duyurular, Bildirimlerim ve E-posta & SMS Merkezi** (pop-up detay pencereli).
- **Profil (Yalnızca Sağ Üst Profilden Erişim):** Kimlik ve kayıt bilgileri, resmî kimlik sisteminden tanımlı salt okunur vesikalık fotoğraf, **Bölüm Sıralaması**, GANO, iletişim bilgisi güncelleme ve şifre değiştirme.
- **Dijital Kimlik & Belge:** Dijital öğrenci kartı, tek kullanımlık yenilenen **Turnike Geçiş Karekodu**, geçiş geçmişi ve yazdırılabilir **Resmî Öğrenci Belgesi**.
- **E-İmzalı Belgeler:** 5 farklı belge türü için onaylı e-imza talebi oluşturma, talep durumu takibi, imzalanmış belgeyi QR/SHA-256 mührüyle PDF yazdırma ve doğrulama kodu sorgulama.
- **Ders Seçimi (Kayıt Yenileme):** Kayıt dönemi durumu, ders kataloğu, alttan ders seçimi, 45 AKTS çubuğu, canlı saat çakışma kontrolü ve danışman onayı takibi.
- **Haftalık Ders Programı:** Günlük/haftalık kart görünümü ve **`.ics` Takvim Dışa Aktarımı** (Google Calendar / Apple Calendar / Outlook uyumlu).
- **Ders Devamsızlık Durumu:** Ders bazlı %30 devamsızlık sınırı, kullanılan/kalan saat ve kritik seviye rozetleri.
- **Ders Materyalleri:** PDF, slayt, ders notu satır içi **Önizleme** ve gerçek dosya indirme.
- **Ödev Sistemi:** Gerçek dosya yükleme (`PDF, DOCX, ZIP, PNG, TXT` — 10 MB), teslim güncelleme, geri çekme, süre kontrolü ve hoca geri bildirimi/puanı görüntüleme.
- **Ders İçerikleri:** 14 haftalık müfredat, değerlendirme ağırlıkları ve kaynak listesi.
- **Sınav Sonuçları & Tek Tıkla İtiraz / Bütünleme:** Vize, final, sınıf ortalaması, harf notu ve her sınavın yanında **İtiraz / Büt** talebi açma + yanıt takibi.
- **Sınav ve Gözetmenlik Takvimi:** Yaklaşan/geçmiş sınavlar, derslik, bina, süre, gözetmen bilgisi ve yazdırma.
- **4 Transkript Görünümü:** *Transkript (Öğrenci)* (GANO trend grafiği), *Transkript (Kontrol)* (mezuniyet/AKTS kontrolü), *Transkript* (yazdırılabilir resmî belge) ve *Transkript (Sanal)* (etkileşimli simülasyon). Hepsinin altında **Açıklamalar**, **Kısaltmalar** ve **Not Baremi** tabloları.
- **Muafiyet & Hazırlık:** Muaf Olduğum Dersler, Ders Muafiyet Talepleri, Hazırlık Yeterlilik Sınavı, Hazırlık Notları ve Hazırlık Yoklama Listesi.
- **Mali İşler:** Banka Hesaplarım (IBAN doğrulamalı), Ücret ve Ödeme Bilgileri (ödeme simülasyonu + anlık fatura kesimi) ve Faturalarım.
- **Staj Takip:** Staj başvurusu oluşturma, PDF/DOCX **Staj Defteri** yükleme/indirme ve komisyon/danışman onayı takibi.
- **Akademik Takvim & Kampüs:** 2026–2027 Akademik Takvimi, haftalık **Yemekhane Menüsü** (kalori bilgili) ve **Kampüs Ring Saatleri**.
- **Mesajlarım, Anketlerim, Acil Durum İletişim, Sınıf Bilgilerim, İlişik Kesme:** Danışman/hoca/rektörlük ile kalıcı okundu takipli mesajlaşma, ders değerlendirme anketleri, öncelikli acil iletişim kişileri, sınıf arkadaşları listesi ve birim onaylı ilişik kesme süreci.

### B. Akademisyen Paneli (`hoca`, `aral`, `yazgan`)
- **Yönetim Özeti & Profil:** Yetkili ders özeti, okunmamış mesajlar, profil fotoğrafından kişisel bilgilere ve listelerdeki öğrenci fotoğraflarından **Öğrenci Bilgi Kartı**na tek tıkla erişim.
- **Not Yönetimi:** Yalnızca kendi derslerinde vize/final veya özel harf (`DV, KP, DZ, EK, YT, YZ, MU, TR, ÇK`) girişi, otomatik ortalama/harf hesabı, öğrencilere otomatik ayrıntılı SMS/E-posta gönderimi ve **Excel/CSV Dışa Aktarım**.
- **Yoklama Girişi:** Tarih bazlı hızlı yoklama (*Katıldı / Devamsız / Raporlu*, *Hepsi Katıldı*) ve **Excel/CSV Dışa Aktarım**.
- **Ödev & Puanlama / Materyal Yükleme:** Yeni ödev yayınlama, öğrenci teslim dosyasını indirip puanlama, dosyalı ders materyali yükleme/silme.
- **Not İtirazları:** Öğrenci itiraz/bütünleme taleplerini inceleme; kabul edilip yeni puan girildiğinde sınav puanı ve dönem harf notunun otomatik güncellenmesi.
- **Ders Analitiği:** Harf dağılım çubuk grafiği, sınıf ortalamaları, başarı oranı ve devamsızlık risk listesi.
- **Duyuru (Mail & SMS) & Öğrenci Mesajları:** Kendi derslerine E-posta ve SMS duyuru gönderme, öğrenci mesajlarını yanıtlama.
- **Danışman Yetkileri:** Danışman akademisyen için **Ders Seçimi Onayları** ve **Staj Onayları**.

### C. Kampüs Güvenlik Paneli (`guvenlik`)
- **Sade Turnike Geçiş İşlemi:** Yalnızca öğrencinin **Ad Soyad** ve **Öğrenci Numarası** seçimi, standart seçenekli gerekçe listesi (+ *Diğer* serbest metin alanı), **Geçiş İzni Ver** işlemi, öğrencinin karekodunun otomatik yenilenmesi ve bugünkü geçişlerin sade listesi.
- **Gizlilik Koruması:** Güvenlik hesabı akademik sayfalara, öğrenci fotoğraflarına ve detaylı öğrenci özlük bilgilerine erişemez (`HTTP 403`).

### D. Rektörlük Paneli (`rektor` — Birleştirilmiş Tam Yönetici Yetkisi)
- Tüm akademisyen yetkileri (tüm 6 ders) + tüm idari süreçler tek hesapta:
- **E-İmzalı Belge Onay & İmzalama:** Öğrenci taleplerini inceleme, **Onayla ve E-İmzala** (5070 + SHA-256 + `EIMZA-...` üretimi) veya gerekçeli **Reddet**.
- **Ders Seçimi Kayıt Dönemi Kontrolü:** Kayıt dönemini açma/kapatma ve başlangıç–bitiş tarihlerini yönetme.
- **Gerçek SMTP & SMS Sağlayıcı Ayarları:** Panelden SMTP sunucu, uygulama şifresi ve SMS Webhook yapılandırması + **Canlı Test Gönderimi**.
- **Kampüs Güvenlik — Gün Sonu Raporu:** Tarih seçilebilir günlük toplam/standart/acil geçiş istatistikleri, yazdırma ve **Excel/CSV Dışa Aktarım**.
- **Üniversite Geneli Duyurular, Muafiyet Talepleri Onayı, İlişik Kesme Birim Onayları, Staj Onayları.**

---

## 3. Teknik ve Güvenlik Altyapısı

- **Sıfır Harici Bağımlılık:** Yalnızca Python 3 standart kütüphanesi (`http.server`, `sqlite3`, `smtplib`, `hashlib`, `csv`, `urllib`) + vanilla HTML/CSS/JS.
- **Veri Güvenliği:** PBKDF2-HMAC-SHA256 (120.000 tur) şifre hashleme, rastgele token tabanlı oturum, **15 dakikalık** sunucu + istemci hareketsizlik zaman aşımı, giriş denemesi hız sınırlaması (rate limit), güvenli HTTP başlıkları (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`).
- **Otomatik Doğrulama & Versiyon Kontrolü:** `test_api.py` ile uçtan uca 130+ otomatik API testi, `.gitignore` ve yerel Git deposu.

---

## 4. Kampüste Bulunması Gereken Bütüncül Dijital Ekosistem (Mevcut + Genişleme Vizyonu)

Modern ve öğrenci dostu bir üniversite kampüsünde bulunması gereken temel hizmetlerin sistemdeki karşılığı ve gelecek faz önerileri:

| Kampüs Alanı | Sistemdeki Durum | Açıklama / Gelecek Faz Önerisi |
|---|---|---|
| **Akademik Yönetim (Ders, Not, Transkript, Sınav)** | Aktif | Tüm 29 öğrenci + 15 personel modülü uçtan uca çalışıyor |
| **Akıllı Turnike & Dijital Kimlik (Tek Kullanımlık QR)** | Aktif | Karekod yenileme, sade güvenlik paneli, Rektör gün sonu raporu |
| **Resmî E-İmzalı Belge & Doğrulama** | Aktif | Talep → Rektörlük onayı → 5070 e-imza → kod doğrulama |
| **Yemekhane & Kampüs Ulaşım (Ring)** | Aktif | Haftalık kalorili yemekhane menüsü ve 4 hatlı ring saatleri |
| **Akademik Takvim & Çok Kanallı İletişim** | Aktif | Akademik takvim, mesajlaşma, gerçek SMTP E-posta & SMS altyapısı |
| **Staj & Kariyer Takibi** | Aktif | Başvuru, PDF/DOCX staj defteri ve komisyon onayı |
| **Kütüphane & Çalışma Salonu Rezervasyonu** | Vizyon | Kitap ödünç/iade takibi, sessiz çalışma odası ve bilgisayar masası rezervasyonu |
| **Kampüs Sağlık / Revir & Psikolojik Danışmanlık** | Vizyon | Revir randevusu, sağlık raporu yükleme ve devamsızlık sistemine otomatik aktarım |
| **Öğrenci Kulüpleri & Kampüs Etkinlikleri** | Vizyon | Kulüp üyelikleri, etkinlik takvimi ve karekodlu katılım sertifikası |
| **Yurt, Burs & Yemekhane Bakiye Yükleme** | Vizyon | Yurt izin/bakım talebi, yemekhane kartına online bakiye yükleme ve turnike entegrasyonu |
| **Engelsiz Kampüs & Acil Yardım (SOS)** | Vizyon | Kampüs içi erişilebilir rota haritası ve tek tuşla güvenliğe konum bildiren acil çağrı |
| **Kariyer Merkezi & Mezun Ağı** | Vizyon | İş/staj ilanları, CV havuzu ve mezun mentorluk eşleştirme sistemi |
