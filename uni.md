# Eylül Üniversitesi — Öğrenci Bilgilendirme Sistemi (OBS) ve Akıllı Kampüs Rehberi

Bu doküman, **Eylül Üniversitesi Öğrenci Bilgilendirme Sistemi (OBS)** kapsamında geliştirilen **tüm yenilikçi özellikleri**, sistemde aktif olarak çalışan **tüm modülleri**, teknik/güvenlik mimarisini ve **modern bir üniversite kampüsünde bulunması gereken bütüncül dijital ekosistemi** tek çatı altında özetler.

---

## 1. Yenilikçi ve Öne Çıkan Özellikler

1. **Tek Kullanımlık Yenilenen Turnike Geçiş Karekodu & Gizlilik Odaklı Güvenlik Mimarisi**
   - Her öğrencinin dijital kimlik kartında yer alan **Turnike Geçiş Karekodu**, her geçişte otomatik olarak tek kullanımlık yeni bir koda dönüşür; eski veya ekran görüntüsü alınmış kodlar turnike tarafından anında reddedilir (`HTTP 409`).
   - Acil durum veya turnike okuma sorunlarında **Kampüs Güvenlik Görevlisi** kendi sade panelinden (`Turnike Geçiş İşlemi`) yalnızca öğrencinin **Ad Soyad** ve **Öğrenci Numarası** bilgilerini görerek (fotoğraf ve kişisel özlük verilerine erişmeden) seçenekli gerekçe listesi (ve *Diğer* açıklaması) ile **Geçiş İzni Ver** işlemini gerçekleştirir.
   - Rektörlük her geçişi tek tek onaylamakla uğraşmaz; yalnızca tarih seçilebilir, yazdırılabilir ve Excel/CSV olarak indirilebilir **Gün Sonu Güvenlik Raporu**nu görüntüler.

2. **Sınav Notu Açıklandığında Ayrıntılı Gerçek E-posta (SMTP) ve SMS Bildirimi**
   - Herhangi bir vize, final veya özel harf notu (`DV`, `KP` / Kopya, `DZ`, `EK`, `YT`, `YZ`, `MU`, `TR`, `ÇK`) girildiği anda öğrenciye **ders adı, aldığı puan, sınıf ortalaması** ve hesaplanabiliyorsa **dönem ortalaması + harf notu** bilgisiyle otomatik E-posta ve SMS gönderilir.
   - Rektörlük panelinden (`SMTP & SMS Ayarları`) gerçek SMTP sunucusu (ör. Gmail / kurumsal mail) ve SMS Webhook API bilgileri girilerek canlı gönderim ve test yapılabilir.

3. **Hedef GANO ve Etkileşimli Sanal Transkript (Alttan Ders + Açılır Eski Dönemler)**
   - Öğrenci ulaşmak istediği **Hedef GANO** değerini belirleyip mevcut ve geçmiş dönem notlarını simüle ederek hedef ortalamaya ulaşmak için hangi derslerden hangi harf notlarını alması gerektiğini anlık görebilir.
   - Geçmiş dönemler birbirinden bağımsız açılıp kapanabilen akordeonlar halindedir; önceki dönemlerde `DC / DD / FD / FF` alınan derslerin yeniden alınması senaryosu anlık olarak **GANO**, **DNO** ve ortalama grafiğine yansır.

4. **Çift Yönlü Mesajlaşma, Rol Bazlı Duyurular ve Tüm Cihazlardan Senkronize Bildirim Merkezi**
   - **Mesajlaşma:** Öğrenciler danışmanına, ders hocalarına ve Rektörlüğe konu başlığıyla mesaj gönderebilir; akademisyenler ve Rektörlük gelen öğrenci mesajlarını sohbet penceresinden yanıtlayabilir.
   - **Rol Bazlı Duyurular:** Akademisyenler yalnızca kendi verdikleri dersin öğrencilerine E-posta ve SMS duyuru gönderebilir; Rektörlük ise tüm üniversiteye genel duyuru yayınlayabilir.
   - **Çoklu Cihaz Senkronizasyonu & Pop-up Detay:** Duyurular ve bildirimler doğrudan `Ana Sayfa` içindedir. Herhangi bir bildirim, duyuru veya mesaj **bir cihazda (bilgisayar, telefon veya tablet)** okunduğunda veritabanında anında okundu olarak işlenir; başka bir cihazdan girildiğinde tekrar okunmamış görünmez. Uzun mesajlara tıklandığında geniş **pop-up pencere** açılarak metnin tamamı kesilmeden okunur.

5. **6 Kişiselleştirilebilir Renk Paleti (3 Aydınlık + 3 Karanlık) ve Cihaza Duyarlı Emojisiz Arayüz**
   - Kullanıcılar hesap menüsünden anında **3 Aydınlık Tema** (*Gül, Adaçayı, Okyanus*) ve **3 Karanlık Tema** (*Gece Moru, Orman Gecesi, Bordo Gece*) arasında geçiş yapabilir; seçim kalıcı olarak saklanır.
   - Tamamen emojisiz, ince çizgili SVG ikonlu modern tasarım; masaüstünde genişliği sürüklenerek ayarlanabilen yan panel; mobil/dokunmatik cihazlara özel **`×`** kapatma tuşu ve arka plan karartması; dar pencerelerde sıfır yatay taşma.

6. **Canlı Özet İstatistik Kartları (Öğrenci, Akademisyen ve Rektörlük Dashboard'u)**
   - **Akademisyen / Rektörlük Paneli:** Giriş yapıldığı anda `Derslerimdeki öğrenci` (ör. 34), `Sorumlu olduğum ders` (ör. 1 veya 6), `Puanlanacak ödev` (ör. 13) ve `Okunmamış mesaj` (ör. 2) verilerini canlı özet kartları halinde gösterir.
   - **Öğrenci Ana Sayfası:** Aynı şekilde `Genel Not Ortalaması (GANO)`, `Tamamlanan AKTS ve Mezuniyet Yüzdesi`, `Bu Dönem Aldığım Ders` ve `Kalan Ödeme` bilgilerini tek bakışta sunar.

7. **Onay Süreçli 5070 Sayılı E-İmzalı Belge Üretimi ve Anlık Kod Doğrulama**
   - Öğrenci istediği resmî belgeyi (Öğrenci Belgesi, Transkript Özeti, Disiplin Cezası Yoktur, Staj Zorunluluk, Harç Durumu) sistemden talep eder.
   - Talep önce **Rektörlük** onayına düşer; onaylandığı anda 5070 sayılı Elektronik İmza Kanunu mührü, benzersiz doğrulama kodu (`EIMZA-...`), **SHA-256** imza özeti ve karekod ile elektronik olarak imzalanır, öğrenciye SMS ve E-posta ile bildirilir.
   - Kurumlar veya üçüncü kişiler herhangi bir belge kodunu **E-İmza Doğrulama** ekranından saniyeler içinde doğrulayabilir.

8. **Akıllı Ders Seçimi (Kayıt Yenileme) Motoru**
   - Kayıt dönemi Rektörlük tarafından tek tıkla açılıp kapatılabilir ve tarih aralığı yönetilebilir (kayıt dönemi dışında otomatik kilitlidir).
   - Açık olduğunda **45 AKTS** üst sınırını, zorunlu/seçmeli ve alttan (`DC/DD/FD/FF/DZ/KP`) ders havuzunu, **canlı ders saati çakışma tespitini** ve danışman onay akışını uçtan uca yönetir.

9. **Uçtan Uca Staj Takip Modülü**
   - Öğrenciler zorunlu/gönüllü staj başvurusu oluşturabilir, gerçek **PDF / DOCX Staj Defteri** yükleyip indirebilir ve danışman/komisyon onay sürecini canlı takip edebilir.

10. **5 Günlük Not İtiraz / Bütünleme Talebi Sistemi**
    - Öğrenci kendi **`Sınav Sonuçları`** panelinden, sınav notu sisteme girildikten sonraki **ilk 5 gün içinde** tek tıkla *Maddi Hata İtirazı* veya *Bütünleme Talebi* açabilir (5 günlük yasal süre dolduğunda sistem itirazı otomatik kapatır).
    - Ders hocası talebi kendi panelinden inceleyip kabul ederek yeni puan girdiğinde öğrencinin sınav puanı, sınıf ortalaması ve dönem sonu harf notu otomatik güncellenir; öğrenciye SMS ve E-posta ile bildirim gider.

11. **Akademisyen Ders Analitiği ve Devamsızlık Risk Radarı (Tüm Özellikler)**
    - **Yetkili Ders Seçici (RBAC):** Her akademisyen yalnızca kendi sorumlu olduğu derslerin analitiğini görüntüler; başka hocanın dersine erişim sunucuda `403` ile engellenir.
    - **4 Özet Analitik Kartı:** Seçili dersteki **Kayıtlı Öğrenci Sayısı**, **Vize Ortalaması**, **Final Ortalaması** ve **Başarı Oranı (%)**.
    - **12 Harfli Not Dağılım Çubuk Grafiği:** `AA, BA, BB, CB, CC, DC, DD, FD, FF, DZ, KP, DV` harflerinin öğrenci sayılarını renk kodlu sütunlarla gösterir; final henüz girilmemişse **Vize Bazlı Tahmini**, girildiyse **Kesinleşmiş** rozetiyle bilgi verir.
    - **Otomatik Devamsızlık Risk Listesi:** %30 devamsızlık sınırının **%50 ve üzerine** ulaşan öğrencileri otomatik olarak listeler; her öğrenci için kullanılan/sınır devamsızlık saatini, yüzdelik ilerleme çubuğunu ve risk durumunu (*Dikkat*, *Kritik*, *Devamsızlıktan kaldı*) gösterir. Listeden öğrencinin fotoğrafına tıklanarak doğrudan öğrenci bilgi kartı açılabilir.

12. **Yemekhane Bakiye Yükleme & Tek Kullanımlık QR Turnike Entegrasyonu**
    - Öğrenciler yemekhane kartlarına çevrim içi hızlı tutarlarla (`+50 / +100 / +250 / +500 ₺`) bakiye yükleyebilir; yemekhane turnikesinde tek kullanımlık karekod okutulduğunda öğün ücreti (`35 ₺`) otomatik düşer ve karekod anında yenilenir.

13. **Kampüs Sağlık / Revir & PDR + Sağlık Raporu → Devamsızlığa Otomatik Aktarım**
    - Öğrenciler Revir, Psikolojik Danışmanlık (PDR) ve Diş Sağlığı randevusu alabilir; PDF/PNG/JPG sağlık raporu yükleyebilir.
    - Rektörlük raporu onayladığı anda ilgili tarih aralığındaki ders yoklamaları otomatik olarak **`Raporlu`** durumuna güncellenir ve öğrenciye SMS + E-posta bildirimi gider.

14. **Engelsiz Kampüs Erişilebilir Rota Haritası & Tek Tuşla Acil Yardım (SOS)**
    - Kampüs içi rampa, asansör ve hissedilebilir kılavuz yolları gösteren etkileşimli SVG harita ile konum seçerek tek tuşla kampüs güvenliğine acil çağrı (**SOS**) gönderme; güvenlik panelinde anlık müdahale ve Rektörlük Gün Sonu Raporu entegrasyonu.

15. **OWASP Uyumlu 15 Dakikalık Oturum Güvenliği, Şifreli SMTP/SMS & Sıkı Yetkilendirme (RBAC)**
    - Hem sunucu tarafında (`son_aktivite`) hem ön yüzde **15 dakikalık** hareketsizlik oturum zaman aşımı bulunur; 14. dakikada *"Oturumu Sürdür"* uyarısı açılır.
    - SMTP/SMS gizli anahtarları veritabanında **HMAC-SHA256** ile şifrelenerek saklanır; Excel/CSV dışa aktarımları formül enjeksiyonuna karşı korumalıdır; 149/149 otomatik API testiyle doğrulanmıştır.

---

## 2. Sistemdeki Tüm Özellikler (Rol Bazlı Tam Liste)

### A. Öğrenci Portalı
- **Ana Sayfa:** Kişisel karşılama, **4 canlı özet istatistik kartı** (GANO, Tamamlanan AKTS, Dönem Dersi, Kalan Ödeme), bugünkü dersler, yaklaşan ödevler ve sınavlar, devamsızlık uyarıları, **Ana Sayfa içi Duyurular, Bildirimlerim ve E-posta & SMS Merkezi** (pop-up detay pencereli ve tüm cihazlarda senkron okundu takipli).
- **Profil (Yalnızca Sağ Üst Profilden Erişim):** Kimlik ve kayıt bilgileri, resmî kimlik sisteminden tanımlı salt okunur vesikalık fotoğraf, **Bölüm Sıralaması**, GANO, iletişim bilgisi güncelleme ve şifre değiştirme.
- **Dijital Kimlik & Belge:** Dijital öğrenci kartı, tek kullanımlık yenilenen **Turnike Geçiş Karekodu**, geçiş geçmişi ve yazdırılabilir **Resmî Öğrenci Belgesi**.
- **E-İmzalı Belgeler:** 5 farklı belge türü için onaylı e-imza talebi oluşturma, talep durumu takibi, imzalanmış belgeyi QR/SHA-256 mührüyle PDF yazdırma ve doğrulama kodu sorgulama.
- **Ders Seçimi (Kayıt Yenileme):** Kayıt dönemi durumu, ders kataloğu, alttan ders seçimi, 45 AKTS çubuğu, canlı saat çakışma kontrolü ve danışman onayı takibi.
- **Haftalık Ders Programı:** Günlük/haftalık kart görünümü ve **`.ics` Takvim Dışa Aktarımı** (Google Calendar / Apple Calendar / Outlook uyumlu).
- **Ders Devamsızlık Durumu:** Ders bazlı %30 devamsızlık sınırı, kullanılan/kalan saat ve kritik seviye rozetleri.
- **Ders Materyalleri:** PDF, slayt, ders notu satır içi **Önizleme** ve gerçek dosya indirme.
- **Ödev Sistemi:** Gerçek dosya yükleme (`PDF, DOCX, ZIP, PNG, TXT` — 10 MB), teslim güncelleme, geri çekme, süre kontrolü ve hoca geri bildirimi/puanı görüntüleme.
- **Ders İçerikleri:** 14 haftalık müfredat, değerlendirme ağırlıkları ve kaynak listesi.
- **Sınav Sonuçları & 5 Günlük Not İtiraz / Bütünleme:** Vize, final, sınıf ortalaması, harf notu ve not girildikten sonraki ilk 5 gün içinde tek tıkla **İtiraz / Büt** talebi açma + yanıt takibi.
- **Sınav ve Gözetmenlik Takvimi:** Yaklaşan/geçmiş sınavlar, derslik, bina, süre, gözetmen bilgisi ve yazdırma.
- **4 Transkript Görünümü:** *Transkript (Öğrenci)* (GANO trend grafiği), *Transkript (Kontrol)* (mezuniyet/AKTS kontrolü), *Transkript* (yazdırılabilir resmî belge) ve *Transkript (Sanal)* (**Hedef GANO** ve etkileşimli simülasyon). Hepsinin altında **Açıklamalar**, **Kısaltmalar** ve **Not Baremi** tabloları.
- **Muafiyet & Hazırlık:** Muaf Olduğum Dersler, Ders Muafiyet Talepleri, Hazırlık Yeterlilik Sınavı, Hazırlık Notları ve Hazırlık Yoklama Listesi.
- **Mali İşler:** Banka Hesaplarım (IBAN doğrulamalı), Ücret ve Ödeme Bilgileri (ödeme simülasyonu + anlık fatura kesimi) ve Faturalarım.
- **Staj Takip:** Staj başvurusu oluşturma, PDF/DOCX **Staj Defteri** yükleme/indirme ve komisyon/danışman onayı takibi.
- **Akademik Takvim, Yemekhane (Bakiye + Turnike) & Ring:** 2026–2027 Akademik Takvimi, haftalık kalorili **Yemekhane Menüsü**, online **Yemekhane Bakiye Yükleme**, tek kullanımlık QR ile **Yemekhane Turnike Geçişi** (`35 ₺`) ve **Kampüs Ring Saatleri**.
- **Sağlık / Revir & PDR:** Revir, Psikolojik Danışmanlık (PDR) ve Diş Sağlığı randevu alma/iptal; **Sağlık Raporu** (PDF/JPG/PNG) yükleme ve onaylandığında ilgili tarihlerdeki ders yoklamalarına otomatik **`Raporlu`** aktarımı.
- **Engelsiz Kampüs & Acil Yardım (SOS):** Rampa/asansör/kılavuz yol gösterimli **Erişilebilir Kampüs Rota Haritası** ve konum seçerek tek tuşla kampüs güvenlik birimine acil çağrı (**SOS**) gönderme.
- **Mesajlarım, Anketlerim, Acil Durum İletişim, Sınıf Bilgilerim, İlişik Kesme:** Danışman/hoca/rektörlük ile mesajlaşma, ders değerlendirme anketleri, öncelikli acil iletişim kişileri, sınıf arkadaşları listesi ve birim onaylı ilişik kesme süreci.

### B. Akademisyen Paneli (`hoca`, `aral`, `yazgan`)
- **Yönetim Özeti & Profil:** **4 canlı istatistik kartı** (`Derslerimdeki öğrenci`, `Sorumlu olduğum ders`, `Puanlanacak ödev`, `Okunmamış mesaj`), profil fotoğrafından kişisel bilgilere ve listelerdeki öğrenci fotoğraflarından **Öğrenci Bilgi Kartı**na tek tıkla erişim.
- **Not Yönetimi:** Yalnızca kendi derslerinde vize/final veya özel harf (`DV, KP, DZ, EK, YT, YZ, MU, TR, ÇK`) girişi, otomatik ortalama/harf hesabı, öğrencilere otomatik ayrıntılı SMS/E-posta gönderimi ve **Excel/CSV Dışa Aktarım**.
- **Yoklama Girişi:** Tarih bazlı hızlı yoklama (*Katıldı / Devamsız / Raporlu*, *Hepsi Katıldı*) ve **Excel/CSV Dışa Aktarım**.
- **Ödev & Puanlama / Materyal Yükleme:** Yeni ödev yayınlama, öğrenci teslim dosyasını indirip puanlama, dosyalı ders materyali yükleme/silme.
- **Not İtirazları:** Öğrenci itiraz/bütünleme taleplerini inceleme; kabul edilip yeni puan girildiğinde sınav puanı ve dönem harf notunun otomatik güncellenmesi.
- **Ders Analitiği:** 4 KPI kartı, 12 harfli not dağılım çubuk grafiği (`AA–DV`), vize/final ortalaması, başarı oranı ve %30 sınırına yaklaşan devamsızlık risk listesi.
- **Duyuru (Mail & SMS) & Öğrenci Mesajları:** Yalnızca kendi derslerine E-posta ve SMS duyuru gönderme, öğrenci mesajlarını yanıtlama.
- **Danışman Yetkileri:** Danışman akademisyen için **Ders Seçimi Onayları** ve **Staj Onayları**.

### C. Kampüs Güvenlik Paneli (`guvenlik`)
- **Sade Turnike Geçiş İşlemi:** Yalnızca öğrencinin **Ad Soyad** ve **Öğrenci Numarası** seçimi, standart seçenekli gerekçe listesi (+ *Diğer* serbest metin alanı), **Geçiş İzni Ver** işlemi, öğrencinin karekodunun otomatik yenilenmesi ve bugünkü geçişlerin sade listesi.
- **Gizlilik Koruması:** Güvenlik hesabı akademik sayfalara, öğrenci fotoğraflarına ve detaylı öğrenci özlük bilgilerine erişemez (`HTTP 403`).

### D. Rektörlük Paneli (`rektor`)
- Tüm akademik ve idari süreçlerin tek merkezden yönetimi:
- **E-İmzalı Belge Onay & İmzalama:** Öğrenci taleplerini inceleme, **Onayla ve E-İmzala** (5070 + SHA-256 + `EIMZA-...` üretimi) veya gerekçeli **Reddet**.
- **Ders Seçimi Kayıt Dönemi Kontrolü:** Kayıt dönemini açma/kapatma ve başlangıç–bitiş tarihlerini yönetme.
- **Üniversite Geneli Duyurular & Gerçek SMTP/SMS Ayarları:** Tüm üniversiteye genel duyuru yayınlama, panelden SMTP sunucu/uygulama şifresi ve SMS Webhook yapılandırması + **Canlı Test Gönderimi**.
- **Kampüs Güvenlik — Gün Sonu Raporu:** Tarih seçilebilir günlük toplam/standart/acil geçiş istatistikleri, yazdırma ve **Excel/CSV Dışa Aktarım**.
- **Muafiyet Talepleri Onayı, Sağlık Raporu Onay & Yoklamaya Otomatik Aktarım (`#/p-saglik`), İlişik Kesme Birim Onayları, Staj Onayları ve Tüm Derslerde Gözetim.**

---

## 3. Teknik ve Güvenlik Altyapısı

- **Sıfır Harici Bağımlılık:** Yalnızca Python 3 standart kütüphanesi (`http.server`, `sqlite3`, `smtplib`, `hashlib`, `csv`, `urllib`) + vanilla HTML/CSS/JS.
- **Veri Güvenliği:** PBKDF2-HMAC-SHA256 (120.000 tur) şifre hashleme, rastgele token tabanlı oturum, **15 dakikalık** sunucu + istemci hareketsizlik zaman aşımı, giriş denemesi hız sınırlaması (rate limit), güvenli HTTP başlıkları (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`).
- **Otomatik Doğrulama & Versiyon Kontrolü:** `test_api.py` ile uçtan uca 135+ otomatik API testi, `.gitignore` ve yerel Git deposu.

---

## 4. Kampüste Bulunması Gereken Bütüncül Dijital Ekosistem (Mevcut + Genişleme Vizyonu)

Modern ve öğrenci dostu bir üniversite kampüsünde bulunması gereken temel hizmetlerin sistemdeki karşılığı ve gelecek faz önerileri:

| Kampüs Alanı | Sistemdeki Durum | Açıklama / Gelecek Faz Önerisi |
|---|---|---|
| **Akademik Yönetim (Ders, Not, Transkript, Sınav)** | Aktif | Tüm öğrenci + personel modülleri ve canlı KPI kartları uçtan uca çalışıyor |
| **Akıllı Turnike & Dijital Kimlik (Tek Kullanımlık QR)** | Aktif | Karekod yenileme, sade güvenlik paneli, Rektör gün sonu raporu |
| **Resmî E-İmzalı Belge & Doğrulama** | Aktif | Talep → Rektörlük onayı → 5070 e-imza → kod doğrulama |
| **Yemekhane Bakiye Yükleme, Turnike & Ring** | Aktif | Online yemekhane bakiye yükleme, tek kullanımlık QR ile turnike geçişi (`35 ₺`), haftalık menü ve 4 hatlı ring saatleri |
| **Akademik Takvim & Çok Kanallı İletişim** | Aktif | Akademik takvim, mesajlaşma, gerçek SMTP E-posta & SMS altyapısı |
| **Staj & Kariyer Takibi** | Aktif | Başvuru, PDF/DOCX staj defteri ve komisyon onayı |
| **Kampüs Sağlık / Revir & Psikolojik Danışmanlık** | Aktif | Revir & PDR randevusu, sağlık raporu yükleme ve onaylandığında devamsızlık sistemine otomatik `Raporlu` aktarım |
| **Engelsiz Kampüs & Acil Yardım (SOS)** | Aktif | Erişilebilir kampüs rota haritası (rampa/asansör/kılavuz yol) ve tek tuşla güvenliğe konum bildiren SOS çağrısı + Rektör gün sonu raporu |
