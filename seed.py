"""Örnek (demo) veri üretici. Tüm veri SQLite veritabanına yazılır."""
import hashlib
import json
import os
import random
import secrets
import sqlite3
from datetime import date, timedelta

import portraits

DEMO_SIFRE = "ogrenci123"
BUGUN = date(2026, 12, 16)


def sifre_hashle(sifre, tuz=None):
    tuz = tuz or secrets.token_hex(8)
    h = hashlib.pbkdf2_hmac("sha256", sifre.encode(), tuz.encode(), 120_000).hex()
    return h, tuz


def tr_ascii(s):
    tablo = str.maketrans("çğıöşüÇĞİÖŞÜâÂîÎûÛ", "cgiosuCGIOSUaAiIuU")
    return s.translate(tablo).lower()


def iban_uret(rng, banka_kodu):
    hesap = "".join(str(rng.randint(0, 9)) for _ in range(16))
    bban = banka_kodu + "0" + hesap
    kalan = int(bban + "292700") % 97  # TR = 29 27
    kd = f"{98 - kalan:02d}"
    return f"TR{kd}{bban}"


def tc_uret(rng):
    d = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(8)]
    d10 = ((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10
    d.append(d10)
    d.append(sum(d) % 10)
    return "".join(map(str, d))


def harf_notu(p):
    for esik, h in [(90, "AA"), (85, "BA"), (80, "BB"), (75, "CB"), (70, "CC"), (60, "DC"), (50, "DD"), (40, "FD")]:
        if p >= esik:
            return h
    return "FF"


INGILIZCE_KODLAR = {
    "BIL101", "BIL102", "BIL103", "BIL104", "ING101", "ING102",
    "MAT102", "MAT201", "MAT203", "BIL201", "BIL202", "BIL204", "BIL206", "BIL208",
    "BIL301", "BIL303", "BIL305", "BIL307", "BIL309",
    "BIL302", "BIL304", "BIL306", "BIL308", "SEC302", "SEC304",
}


def clip(x, a=0, b=100):
    return max(a, min(b, x))


# ---------------------------------------------------------------- ders verileri
HOCALAR = [
    "Prof. Dr. Ayşe Nur Karaman", "Doç. Dr. Cemal Erten", "Dr. Öğr. Üyesi Gül Sevim Aral",
    "Prof. Dr. Nilüfer Aksoy", "Dr. Öğr. Üyesi Tolga Demirci", "Doç. Dr. Pınar Eryılmaz",
    "Öğr. Gör. Dr. Selma Ortaç", "Dr. Öğr. Üyesi Berna Yazgan", "Prof. Dr. Hakan Sönmez",
    "Öğr. Gör. Leyla Tuncel",
]
ARS_GOR = ["Arş. Gör. Rümeysa Ateş", "Arş. Gör. Kübra Avcı", "Arş. Gör. Damla Işık", "Arş. Gör. Sevgi Çınar",
           "Arş. Gör. Batuhan Eren", "Arş. Gör. Özlem Duman", "Arş. Gör. Tuğba Karataş"]

# kod, ad, akts, kredi, dönem_no, tür, hoca_index, açıklama, konular
DERSLER = [
    ("MAT101", "Matematik I", 6, 4, 1, "Zorunlu", 3, "Tek değişkenli fonksiyonların limit, türev ve integral kavramları ile uygulamaları.", "Limit ve süreklilik|Türev ve uygulamaları|Belirsiz integral|Belirli integral ve uygulamaları|Diziler ve seriler"),
    ("FIZ101", "Fizik I", 5, 4, 1, "Zorunlu", 8, "Mekaniğin temel ilkeleri: kinematik, dinamik, iş-enerji ve momentum.", "Vektörler|Doğrusal hareket|Newton yasaları|İş ve enerji|Momentum ve çarpışmalar"),
    ("BIL101", "Bilgisayar Programlamaya Giriş", 7, 4, 1, "Zorunlu", 4, "Algoritma geliştirme ve Python ile temel programlama.", "Algoritma ve akış diyagramları|Değişkenler ve veri tipleri|Koşullar ve döngüler|Fonksiyonlar|Listeler ve sözlükler|Dosya işlemleri"),
    ("BIL103", "Bilgisayar Mühendisliğine Giriş", 5, 3, 1, "Zorunlu", 1, "Mesleğe giriş, sayı sistemleri ve bilgisayarın temel bileşenleri.", "Meslek ve etik|Sayı sistemleri|Boolean cebiri|Bilgisayar donanımı|Proje yönetimine giriş"),
    ("TDB101", "Türk Dili I", 2, 2, 1, "Zorunlu", 9, "Dil bilgisi, yazılı ve sözlü anlatım becerileri.", "Dil ve kültür|Ses ve yazım bilgisi|Anlatım biçimleri|Kompozisyon|Resmî yazışmalar"),
    ("ATA101", "Atatürk İlkeleri ve İnkılap Tarihi I", 2, 2, 1, "Zorunlu", 9, "Osmanlı'nın son dönemi ve Millî Mücadele.", "Osmanlı'da yenileşme|Millî Mücadele hazırlık|Kurtuluş Savaşı|Cumhuriyet'in ilanı|İnkılaplar"),
    ("ING101", "Mesleki İngilizce I", 3, 3, 1, "Zorunlu", 6, "Mühendislik alanına yönelik okuma ve yazma becerileri.", "Technical vocabulary|Reading manuals|E-mail writing|Presentations|Report writing"),

    ("MAT102", "Matematik II", 6, 4, 2, "Zorunlu", 3, "Çok değişkenli fonksiyonlar, çoklu integraller ve diferansiyel denklemlere giriş.", "Çok değişkenli fonksiyonlar|Kısmi türevler|Çoklu integraller|Vektör analizi|Diferansiyel denklemler"),
    ("FIZ102", "Fizik II", 5, 4, 2, "Zorunlu", 8, "Elektrik, manyetizma ve dalgalar.", "Elektrik alan|Gauss yasası|Manyetik alan|İndüksiyon|Elektromanyetik dalgalar"),
    ("BIL102", "Nesne Yönelimli Programlama", 7, 4, 2, "Zorunlu", 4, "Java ile sınıflar, kalıtım, çok biçimlilik ve arayüzler.", "Sınıflar ve nesneler|Kalıtım|Çok biçimlilik|Arayüzler|İstisna yönetimi|Koleksiyonlar"),
    ("BIL104", "Ayrık Matematik", 5, 3, 2, "Zorunlu", 5, "Mantık, kümeler, sayma teknikleri ve çizge kuramı.", "Önermeler mantığı|Kümeler ve bağıntılar|Sayma teknikleri|Çizgeler|Ağaçlar"),
    ("TDB102", "Türk Dili II", 2, 2, 2, "Zorunlu", 9, "Akademik yazım ve sözlü iletişim.", "Akademik metin|Rapor yazımı|Sunum teknikleri|Edebî türler|Bilimsel üslup"),
    ("ATA102", "Atatürk İlkeleri ve İnkılap Tarihi II", 2, 2, 2, "Zorunlu", 9, "Cumhuriyet dönemi iç ve dış politika.", "Cumhuriyet dönemi|Dış politika|Ekonomi politikaları|Eğitim ve kültür|Günümüz Türkiyesi"),
    ("ING102", "Mesleki İngilizce II", 3, 3, 2, "Zorunlu", 6, "İleri düzey teknik okuma ve sunum becerileri.", "Technical articles|Writing abstracts|Listening to lectures|Oral presentations|CV and interviews"),

    ("MAT201", "Lineer Cebir", 5, 3, 3, "Zorunlu", 3, "Matris cebiri, vektör uzayları ve özdeğerler.", "Matrisler|Determinantlar|Vektör uzayları|Lineer dönüşümler|Özdeğer ve özvektörler"),
    ("BIL201", "Veri Yapıları", 7, 4, 3, "Zorunlu", 1, "Temel veri yapıları ve bunların verimli kullanımı.", "Diziler ve bağlı listeler|Yığın ve kuyruk|Ağaçlar|Dengeli ağaçlar|Hash tabloları|Çizgeler"),
    ("BIL203", "Mantık Devreleri", 6, 4, 3, "Zorunlu", 8, "Sayısal sistem tasarımı, birleşimsel ve ardışıl devreler.", "Lojik kapılar|Karnaugh haritaları|Birleşimsel devreler|Flip-floplar|Sayaçlar ve kaydediciler"),
    ("MAT203", "Olasılık ve İstatistik", 5, 3, 3, "Zorunlu", 5, "Olasılık dağılımları ve istatistiksel çıkarım.", "Olasılık aksiyomları|Rassal değişkenler|Dağılımlar|Örnekleme|Hipotez testleri"),
    ("BIL205", "Bilgisayar Mimarisi", 5, 3, 3, "Zorunlu", 1, "İşlemci tasarımı, bellek hiyerarşisi ve komut kümeleri.", "Komut kümesi mimarisi|Veri yolu|Boru hattı|Önbellek|Giriş/çıkış sistemleri"),
    ("KAR201", "Kariyer Planlama", 2, 2, 3, "Zorunlu", 9, "Kariyer hedefleri, özgeçmiş ve mülakat teknikleri.", "Kariyer farkındalığı|Özgeçmiş hazırlama|Mülakat teknikleri|Sektör tanıtımı|Staj planlama"),

    ("BIL202", "Algoritma Analizi", 6, 4, 4, "Zorunlu", 1, "Algoritma karmaşıklığı ve temel tasarım teknikleri.", "Asimptotik analiz|Böl ve yönet|Açgözlü algoritmalar|Dinamik programlama|NP-tamlık"),
    ("BIL204", "Veritabanı Yönetim Sistemleri", 7, 4, 4, "Zorunlu", 2, "İlişkisel model, SQL, normalizasyon ve işlem yönetimi.", "ER modelleme|İlişkisel cebir|SQL|Normalizasyon|İşlem yönetimi|NoSQL'e giriş"),
    ("BIL206", "İşletim Sistemleri", 6, 4, 4, "Zorunlu", 8, "Süreç, bellek ve dosya sistemi yönetimi.", "Süreçler ve iş parçacıkları|CPU zamanlama|Senkronizasyon|Bellek yönetimi|Dosya sistemleri"),
    ("BIL208", "Web Programlama", 5, 3, 4, "Zorunlu", 7, "HTML, CSS, JavaScript ve sunucu taraflı geliştirme.", "HTML ve CSS|JavaScript|DOM ve olaylar|REST API|Kimlik doğrulama"),
    ("MAT204", "Sayısal Analiz", 4, 3, 4, "Zorunlu", 5, "Sayısal yöntemlerle denklem çözümü ve integral.", "Hata analizi|Kök bulma|İnterpolasyon|Sayısal türev ve integral|Lineer sistemler"),
    ("SOS202", "Sanat ve Estetik", 2, 2, 4, "Seçmeli", 9, "Sanat tarihine ve estetik kuramlarına giriş.", "Sanat nedir?|Antik dönem|Rönesans|Modern sanat|Türk sanatı"),

    ("BIL301", "Yazılım Mühendisliği", 6, 4, 5, "Zorunlu", 1,
     "Yazılım geliştirme süreçleri, gereksinim analizi, tasarım, test ve proje yönetimi.",
     "Yazılım mühendisliğine giriş|Yazılım süreç modelleri|Çevik yöntemler ve Scrum|Gereksinim analizi|Kullanım senaryoları ve UML|Yazılım mimarisi|Tasarım kalıpları I|Ara sınav haftası|Tasarım kalıpları II|Yazılım testi|Test otomasyonu|Sürüm kontrolü ve CI/CD|Yazılım proje yönetimi|Dönem projesi sunumları"),
    ("BIL303", "Bilgisayar Ağları", 6, 4, 5, "Zorunlu", 4,
     "Ağ katmanları, protokoller, yönlendirme ve ağ güvenliğine giriş.",
     "Ağlara giriş|OSI ve TCP/IP modelleri|Fiziksel katman|Veri bağı katmanı|Ethernet ve Wi-Fi|IP adresleme|Ara sınav haftası|Yönlendirme algoritmaları|Taşıma katmanı: TCP|UDP ve tıkanıklık kontrolü|Uygulama katmanı: HTTP, DNS|Ağ güvenliği|Kablosuz ve mobil ağlar|Genel tekrar"),
    ("BIL305", "Yapay Zekâya Giriş", 6, 4, 5, "Zorunlu", 2,
     "Arama algoritmaları, bilgi temsili ve makine öğrenmesinin temelleri.",
     "Yapay zekâya giriş|Akıllı ajanlar|Bilgisiz arama|Bilgili arama (A*)|Kısıt tatmini|Oyun oynama (Minimax)|Mantıksal ajanlar|Ara sınav haftası|Olasılıksal akıl yürütme|Denetimli öğrenme|Karar ağaçları|Yapay sinir ağları|Pekiştirmeli öğrenme|Etik ve toplumsal etkiler"),
    ("BIL307", "Mobil Uygulama Geliştirme", 5, 3, 5, "Zorunlu", 7,
     "Çapraz platform mobil uygulama geliştirme ve kullanıcı arayüzü tasarımı.",
     "Mobil ekosistem|Arayüz tasarım ilkeleri|Bileşenler ve düzenler|Durum yönetimi|Gezinme|Yerel depolama|Ağ istekleri ve API|Ara sınav haftası|Sensörler ve konum|Bildirimler|Animasyonlar|Test ve hata ayıklama|Yayınlama süreci|Proje sunumları"),
    ("BIL309", "Biçimsel Diller ve Otomata", 4, 3, 5, "Zorunlu", 5,
     "Sonlu otomatlar, düzenli ifadeler ve bağlamdan bağımsız dilbilgileri.",
     "Giriş ve temel kavramlar|Sonlu otomatlar (DFA)|Belirsiz otomatlar (NFA)|Düzenli ifadeler|Pompalama önermesi|Düzenli dillerin özellikleri|Bağlamdan bağımsız dilbilgisi|Ara sınav haftası|Yığıt otomatları|CFG normal formları|Turing makineleri|Karar verilebilirlik|Karmaşıklık sınıfları|Genel tekrar"),
    ("SEC301", "Girişimcilik ve İnovasyon", 3, 2, 5, "Seçmeli", 9,
     "Girişimcilik süreci, iş modeli geliştirme ve inovasyon yönetimi.",
     "Girişimcilik nedir?|Fırsat tanıma|İş modeli kanvası|Pazar araştırması|Müşteri geliştirme|Finansal planlama|Ürün-pazar uyumu|Ara sınav haftası|Yatırımcı ilişkileri|Fikri mülkiyet|Ekip kurma|Pazarlama stratejileri|Büyüme ve ölçekleme|Girişim sunumları"),
]

DERSLIKLER = [
    ("M-201", "Mühendislik Fakültesi A Blok", 2, 60, "Derslik"),
    ("M-202", "Mühendislik Fakültesi A Blok", 2, 60, "Derslik"),
    ("M-203", "Mühendislik Fakültesi A Blok", 2, 48, "Derslik"),
    ("M-204", "Mühendislik Fakültesi A Blok", 2, 48, "Derslik"),
    ("A-105", "Merkez Bina", 1, 90, "Derslik"),
    ("LAB-1", "Mühendislik Fakültesi B Blok", 0, 30, "Bilgisayar Laboratuvarı"),
    ("LAB-2", "Mühendislik Fakültesi B Blok", 0, 30, "Bilgisayar Laboratuvarı"),
    ("AMFİ-1", "Merkez Bina", 0, 240, "Amfi"),
]

# Güncel dönem haftalık programı: ders kodu, gün(1-5), başlangıç, bitiş, saat, derslik
PROGRAM = [
    ("BIL301", 1, "09:00", "10:50", 2, "M-201"),
    ("BIL303", 1, "11:00", "12:50", 2, "M-202"),
    ("SEC301", 1, "14:00", "15:50", 2, "A-105"),
    ("BIL305", 2, "09:00", "10:50", 2, "M-203"),
    ("BIL307", 2, "13:00", "14:50", 2, "LAB-2"),
    ("BIL309", 3, "10:00", "11:50", 2, "M-202"),
    ("BIL301", 3, "13:00", "14:50", 2, "LAB-1"),
    ("BIL303", 4, "09:00", "10:50", 2, "M-201"),
    ("BIL305", 4, "11:00", "12:50", 2, "M-203"),
    ("BIL307", 5, "10:00", "11:50", 2, "M-204"),
    ("BIL309", 5, "13:00", "14:50", 2, "M-202"),
]

DONEMLER = [
    (1, "2024-2025 Güz", "2024-09-23", "2025-01-17", 0),
    (2, "2024-2025 Bahar", "2025-02-17", "2025-06-13", 0),
    (3, "2025-2026 Güz", "2025-09-22", "2026-01-16", 0),
    (4, "2025-2026 Bahar", "2026-02-16", "2026-06-12", 0),
    (5, "2026-2027 Güz", "2026-09-21", "2027-01-15", 1),
]
VIZE_BASLARI = {1: date(2024, 11, 4), 2: date(2025, 4, 7), 3: date(2025, 11, 3), 4: date(2026, 4, 6), 5: date(2026, 11, 2)}
FINAL_BASLARI = {1: date(2025, 1, 6), 2: date(2025, 6, 2), 3: date(2026, 1, 5), 4: date(2026, 6, 1), 5: date(2027, 1, 4)}
UCRET_DONEM = {1: 85000, 2: 85000, 3: 102000, 4: 102000, 5: 120000}

ISIMLER = [
    ("Elif Naz", "Yılmaz", "K"), ("Zeynep", "Kaya", "K"), ("Defne", "Aydın", "K"), ("Ecrin", "Demir", "K"),
    ("Meryem", "Çelik", "K"), ("Asya", "Şahin", "K"), ("Azra", "Koç", "K"), ("Nehir", "Arslan", "K"),
    ("Ceren", "Öztürk", "K"), ("İrem", "Kurt", "K"), ("Melis", "Aksoy", "K"), ("Duygu", "Erdoğan", "K"),
    ("Hande", "Yıldız", "K"), ("Selin", "Çetin", "K"), ("Yağmur", "Polat", "K"), ("Buse", "Güneş", "K"),
    ("Gizem", "Aslan", "K"), ("Sude", "Korkmaz", "K"), ("Ebrar", "Özkan", "K"), ("Rabia", "Türk", "K"),
    ("Nisa", "Bulut", "K"), ("Pelin", "Doğan", "K"),
    ("Mert", "Karaca", "E"), ("Efe", "Başaran", "E"), ("Kerem", "Yalçın", "E"), ("Emir", "Acar", "E"),
    ("Arda", "Tekin", "E"), ("Kaan", "Özer", "E"), ("Burak", "Yüksel", "E"), ("Yusuf", "Alkan", "E"),
    ("Ege", "Sarı", "E"), ("Barış", "Uçar", "E"), ("Can", "Taş", "E"), ("Deniz", "Güler", "E"),
]
ILLER = ["İstanbul", "Ankara", "İzmir", "Bursa", "Antalya", "Eskişehir", "Kocaeli", "Trabzon", "Konya", "Samsun"]
SEMTLER = ["Moda Mah. Gül Sk.", "Çankaya Mah. Lale Cd.", "Alsancak Mah. Papatya Sk.", "Nilüfer Mah. Zambak Cd.",
           "Konyaaltı Mah. Menekşe Sk.", "Tepebaşı Mah. Sümbül Cd.", "İzmit Mah. Karanfil Sk."]
BANKALAR = [("Ziraat Bankası", "00010"), ("İş Bankası", "00064"), ("Garanti BBVA", "00062"),
            ("Akbank", "00046"), ("Yapı Kredi", "00067"), ("QNB", "00111")]
GERI_BILDIRIMLER = ["Düzenli ve eksiksiz bir çalışma, tebrikler!", "Çözümler doğru, açıklamalar biraz daha ayrıntılı olabilir.",
                    "Güzel bir çalışma. Kod yorumlarına dikkat ediniz.", "Temel fikir doğru, bazı hatalar var.",
                    "Harika! Ek kaynak kullanımı takdire şayan."]

ANKETLER = [
    ("Ders ve Öğretim Elemanı Değerlendirme Anketi — 2026 Güz",
     "Bu dönem aldığınız derslerin genel kalitesini değerlendirmenizi rica ederiz. Yanıtlarınız anonim olarak raporlanır.",
     "2027-01-08",
     [{"id": 1, "tip": "puan", "soru": "Ders içerikleri açık ve anlaşılırdı."},
      {"id": 2, "tip": "puan", "soru": "Öğretim elemanları derse hazırlıklıydı."},
      {"id": 3, "tip": "puan", "soru": "Ders materyallerine zamanında ulaşabildim."},
      {"id": 4, "tip": "puan", "soru": "Sınavlar ders kazanımlarıyla uyumluydu."},
      {"id": 5, "tip": "secim", "soru": "Dersleri hangi şekilde takip etmeyi tercih edersiniz?", "secenekler": ["Yüz yüze", "Çevrim içi", "Karma"]},
      {"id": 6, "tip": "metin", "soru": "Eklemek istediğiniz görüş ve öneriler:"}]),
    ("Öğrenci Memnuniyet Anketi",
     "Üniversitemizin sunduğu hizmetlerden memnuniyetinizi ölçmek istiyoruz.",
     "2027-02-15",
     [{"id": 1, "tip": "puan", "soru": "Kütüphane hizmetlerinden memnunum."},
      {"id": 2, "tip": "puan", "soru": "Kampüs yemekhane hizmetlerinden memnunum."},
      {"id": 3, "tip": "puan", "soru": "Öğrenci işleri birimine kolay ulaşabiliyorum."},
      {"id": 4, "tip": "puan", "soru": "Kampüste kendimi güvende hissediyorum."},
      {"id": 5, "tip": "metin", "soru": "Kampüs yaşamını iyileştirmek için önerileriniz:"}]),
    ("Kariyer ve Staj Eğilim Anketi",
     "Staj ve kariyer planlamanızı destekleyecek etkinlikleri belirlememize yardımcı olun.",
     "2027-01-30",
     [{"id": 1, "tip": "secim", "soru": "Yaz stajınızı hangi alanda yapmak istersiniz?", "secenekler": ["Yazılım Geliştirme", "Veri Bilimi / Yapay Zekâ", "Ağ ve Siber Güvenlik", "Mobil Uygulama", "Henüz karar vermedim"]},
      {"id": 2, "tip": "puan", "soru": "Kariyer günleri etkinliklerinden faydalanıyorum."},
      {"id": 3, "tip": "metin", "soru": "Görmek istediğiniz şirketler / konuşmacılar:"}]),
]


def hafta_sonu_atla(i):
    return i + 2 * (i // 5)


def seed(conn):
    rng = random.Random(2026)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.executemany("INSERT INTO donemler VALUES (?,?,?,?,?)", DONEMLER)
    c.executemany("INSERT INTO derslikler (kod,bina,kat,kapasite,tur) VALUES (?,?,?,?,?)", DERSLIKLER)
    derslik_id = {r[0]: r[1] for r in c.execute("SELECT kod, id FROM derslikler")}

    kurum = [
        ("Acil Çağrı Merkezi", "112", "Ambulans, itfaiye ve polis için tek numara", "phone"),
        ("Polis İmdat", "155", "Acil polis yardımı", "shield"),
        ("Orman / İtfaiye", "110", "Yangın ihbar hattı", "phone"),
        ("AFAD Afet Hattı", "122", "Afet ve acil durum koordinasyonu", "alert"),
        ("ALO 183 Sosyal Destek", "183", "Kadın, çocuk ve aile için sosyal destek hattı", "heart"),
        ("Kampüs Güvenlik (7/24)", "0212 555 01 12", "Kampüs içi acil durumlar", "shield"),
        ("Üniversite Sağlık Merkezi", "0212 555 01 20", "Hafta içi 08:00-17:00", "heart"),
        ("Psikolojik Danışma ve Rehberlik", "0212 555 01 35", "Randevulu danışmanlık hizmeti", "heart"),
    ]
    c.executemany("INSERT INTO kurum_telefonlari (ad,telefon,aciklama,ikon) VALUES (?,?,?,?)", kurum)

    # Dersler
    for kod, ad, akts, kredi, dno, tur, hoca, acik, konular in DERSLER:
        dil = "İngilizce" if kod in INGILIZCE_KODLAR else "Türkçe"
        c.execute(
            "INSERT INTO dersler (kod,ad,akts,kredi,donem_no,tur,hoca,dil,aciklama,kaynaklar,degerlendirme) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (kod, ad, akts, kredi, dno, tur, HOCALAR[hoca], dil, acik,
             "Ders notları ve kütüphanede bulunan temel kaynak kitaplar.", "Vize %40, Final %60"),
        )
        ders_id = c.lastrowid
        for i, k in enumerate(konular.split("|"), 1):
            c.execute("INSERT INTO ders_konulari (ders_id,sira,konu) VALUES (?,?,?)", (ders_id, i, k))
    ders = {r["kod"]: dict(r) for r in conn.execute("SELECT * FROM dersler")}
    donem_dersleri = {}
    for d in ders.values():
        donem_dersleri.setdefault(d["donem_no"], []).append(d)

    # Haftalık program (güncel dönem)
    for kod, gun, bas, bit, saat, dl in PROGRAM:
        c.execute("INSERT INTO ders_programi (ders_id,gun,baslangic,bitis,saat,derslik_id) VALUES (?,?,?,?,?,?)",
                  (ders[kod]["id"], gun, bas, bit, saat, derslik_id[dl]))

    # Sınıf (kohort)
    c.execute("INSERT INTO siniflar (bolum,fakulte,sinif,sube,ogretim_yili,danisman,danisman_eposta,ana_derslik_id) VALUES (?,?,?,?,?,?,?,?)",
              ("Bilgisayar Mühendisliği", "Mühendislik Fakültesi", 3, "A", "2026-2027",
               "Doç. Dr. Cemal Erten", "cemal.erten@eyluluni.edu.tr", derslik_id["M-201"]))
    sinif_id = c.lastrowid

    # Sınavlar (tüm dönemler)
    sinav_ids = {}  # (ders_kod, tur) -> id
    saatler = ["09:30", "11:00", "13:30", "15:00"]
    for dno, dlist in donem_dersleri.items():
        for i, d in enumerate(dlist):
            for tur, baslar, agirlik in (("Vize", VIZE_BASLARI, 40), ("Final", FINAL_BASLARI, 60)):
                tarih = baslar[dno] + timedelta(days=hafta_sonu_atla(i))
                gozet = ", ".join(rng.sample(ARS_GOR, 2))
                dl = "AMFİ-1" if tur == "Final" and d["akts"] >= 6 else rng.choice(["M-201", "M-202", "M-203", "M-204", "A-105"])
                sure = 90 if tur == "Vize" else 100
                c.execute(
                    "INSERT INTO sinavlar (ders_id,donem_id,tur,tarih,saat,sure,derslik_id,gozetmen,agirlik) VALUES (?,?,?,?,?,?,?,?,?)",
                    (d["id"], dno, tur, tarih.isoformat(), saatler[i % 4], sure, derslik_id[dl], gozet, agirlik))
                sinav_ids[(d["kod"], tur)] = c.lastrowid

    # Materyaller & ödevler (güncel dönem)
    konular = {}
    for r in conn.execute("SELECT ders_id, sira, konu FROM ders_konulari ORDER BY ders_id, sira"):
        konular.setdefault(r["ders_id"], []).append(r["konu"])
    vizler_odev = []
    for d in donem_dersleri[5]:
        k = konular[d["id"]]
        for w in range(1, 14):
            if w == 8:
                continue
            tur = "Ders Notu" if w % 2 else "Slayt"
            ic = (f"{d['ad']} — Hafta {w}\nKonu: {k[w-1]}\nÖğretim Elemanı: {d['hoca']}\n\n"
                  f"Bu dosya demo amaçlı oluşturulmuş ders materyalidir.\n"
                  f"• Konuyla ilgili temel kavramlar\n• Örnek problemler ve çözümleri\n• Haftalık okuma önerileri\n")
            tarih = date(2026, 9, 21) + timedelta(days=7 * (w - 1) + (d["id"] % 3))
            c.execute("INSERT INTO materyaller (ders_id,baslik,tur,hafta,tarih,icerik) VALUES (?,?,?,?,?,?)",
                      (d["id"], f"Hafta {w}: {k[w-1]}", tur, w, tarih.isoformat(), ic))
        for w, baslik in ((5, "Alıştırma Seti 1"), (11, "Alıştırma Seti 2")):
            c.execute("INSERT INTO materyaller (ders_id,baslik,tur,hafta,tarih,icerik) VALUES (?,?,?,?,?,?)",
                      (d["id"], baslik, "Alıştırma", w, (date(2026, 9, 21) + timedelta(days=7 * (w - 1))).isoformat(),
                       f"{d['ad']} — {baslik}\n\n1) ...\n2) ...\n3) ...\n"))
        c.execute("INSERT INTO materyaller (ders_id,baslik,tur,hafta,tarih,icerik) VALUES (?,?,?,?,?,?)",
                  (d["id"], "Dönem Okuma Listesi", "Okuma", 1, "2026-09-21", f"{d['ad']} için önerilen kaynaklar listesi."))
        c.execute("INSERT INTO odevler (ders_id,baslik,aciklama,verilis,son_tarih,agirlik) VALUES (?,?,?,?,?,?)",
                  (d["id"], f"{d['kod']} Ödev 1", f"{d['ad']} dersinin ilk 5 haftasını kapsayan problemler. Çözümlerinizi açıklamalarıyla birlikte yükleyiniz.",
                   "2026-10-12", "2026-11-06", 10))
        c.execute("INSERT INTO odevler (ders_id,baslik,aciklama,verilis,son_tarih,agirlik) VALUES (?,?,?,?,?,?)",
                  (d["id"], f"{d['kod']} Dönem Projesi / Ödev 2", f"{d['ad']} dersi dönem sonu uygulama çalışması. Rapor ve bağlantı (GitHub/Drive) ile teslim ediniz.",
                   "2026-11-23", "2026-12-" + str(21 + d["id"] % 5), 15))
    odevler = [dict(r) for r in conn.execute("SELECT * FROM odevler")]

    # Anketler
    for baslik, acik, son, sorular in ANKETLER:
        c.execute("INSERT INTO anketler (baslik,aciklama,son_tarih,sorular) VALUES (?,?,?,?)",
                  (baslik, acik, son, json.dumps(sorular, ensure_ascii=False)))

    # ---------------------------------------------------------------- öğrenciler
    hash_, tuz = sifre_hashle(DEMO_SIFRE)
    yakinliklar = [("Anne", "K"), ("Baba", "E"), ("Kardeş", None), ("Teyze", "K")]
    fatura_sayac = 1
    for idx, (ad, soyad, cins) in enumerate(ISIMLER):
        no = f"2023{idx + 1:04d}"
        dogum = date(2004, 1, 1) + timedelta(days=rng.randint(0, 600))
        il = ILLER[idx % len(ILLER)]
        tel = "05%s%s %s %s %s" % (rng.choice("3 4 5".split()), rng.randint(0, 9), rng.randint(100, 999), rng.randint(10, 99), rng.randint(10, 99))
        burs = 25 if idx == 0 else rng.choice([0, 0, 0, 25, 50])
        burs_adi = {0: None, 25: "Başarı Bursu", 50: "Başarı Bursu (Tam Yarım)"}[burs]
        eposta = f"{tr_ascii(ad).replace(' ', '')}.{tr_ascii(soyad)}@ogr.eyluluni.edu.tr"
        hazirlik_katildi = True if idx == 0 else rng.random() < 0.5
        av = ""
        foto = f"/avatars/{no}.svg"
        c.execute(
            """INSERT INTO ogrenciler (ogrenci_no,sifre_hash,sifre_tuz,ad,soyad,tc_kimlik,dogum_tarihi,dogum_yeri,cinsiyet,kan_grubu,
               eposta,telefon,adres,il,kayit_tarihi,kayit_turu,ogrenim_turu,burs_orani,burs_adi,hazirlik,avatar,foto,sinif_id)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (no, hash_, tuz, ad, soyad, tc_uret(rng), dogum.isoformat(), il, "Kadın" if cins == "K" else "Erkek",
             rng.choice(["A Rh+", "0 Rh+", "B Rh+", "AB Rh+", "A Rh-", "0 Rh-"]), eposta, tel,
             f"{rng.choice(SEMTLER)} No:{rng.randint(1, 80)} D:{rng.randint(1, 12)}, {il}", il, "2023-09-04",
             "ÖSYM Yerleştirme", "Örgün Öğretim", burs, burs_adi, 1 if hazirlik_katildi else 0,
             av, foto, sinif_id))
        sid = c.lastrowid

        # Acil durum kişileri
        for j, (yak, _) in enumerate(yakinliklar[: 2 + (idx % 2)]):
            isim = rng.choice(["Ayşe", "Fatma", "Hatice", "Emine", "Hülya"]) if yak in ("Anne", "Teyze") else rng.choice(["Mehmet", "Mustafa", "Ahmet", "Ali", "Hasan"])
            if yak == "Kardeş":
                isim = rng.choice(["Ece", "Can", "Deniz", "Su"])
            c.execute("INSERT INTO acil_kisiler (ogrenci_id,ad_soyad,yakinlik,telefon,oncelik) VALUES (?,?,?,?,?)",
                      (sid, f"{isim} {soyad}", yak, "05%s%s %s %s %s" % (rng.choice("345"), rng.randint(0, 9), rng.randint(100, 999), rng.randint(10, 99), rng.randint(10, 99)), j + 1))

        # Hazırlık
        if hazirlik_katildi:
            hedef = rng.randint(40, 55)
            parcalar = [clip(hedef + rng.randint(-8, 8)) for _ in range(4)]
            c.execute("INSERT INTO hazirlik_sinavlari (ogrenci_id,tarih,ad,okuma,dinleme,yazma,konusma,toplam,sonuc) VALUES (?,?,?,?,?,?,?,?,?)",
                      (sid, "2023-09-12", "Hazırlık Yeterlilik Sınavı (Eylül 2023)", *parcalar, round(sum(parcalar) / 4), "Başarısız"))
            hedef = rng.randint(68, 88)
            parcalar = [clip(hedef + rng.randint(-6, 6)) for _ in range(4)]
            c.execute("INSERT INTO hazirlik_sinavlari (ogrenci_id,tarih,ad,okuma,dinleme,yazma,konusma,toplam,sonuc) VALUES (?,?,?,?,?,?,?,?,?)",
                      (sid, "2024-06-14", "Hazırlık Yeterlilik Sınavı (Haziran 2024)", *parcalar, round(sum(parcalar) / 4), "Başarılı"))
            yet = rng.randint(58, 85)
            for donem, bas in (("2023-2024 Güz", date(2023, 9, 25)), ("2023-2024 Bahar", date(2024, 2, 19))):
                for ad_, agr in (("Kısa Sınav 1", 10), ("Ara Sınav", 25), ("Yazma Portfolyosu", 15), ("Konuşma Sınavı", 15), ("Dönem Sonu Sınavı", 35)):
                    c.execute("INSERT INTO hazirlik_notlari (ogrenci_id,donem,ad,puan,agirlik) VALUES (?,?,?,?,?)",
                              (sid, donem, ad_, clip(yet + rng.randint(-12, 12)), agr))
                for hf in range(1, 15):
                    dev = 0 if rng.random() < 0.7 else rng.randint(1, 4)
                    c.execute("INSERT INTO hazirlik_yoklama (ogrenci_id,donem,hafta,tarih,toplam_saat,devamsiz_saat) VALUES (?,?,?,?,?,?)",
                              (sid, donem, hf, (bas + timedelta(days=7 * (hf - 1))).isoformat(), 20, dev))
        else:
            hedef = rng.randint(68, 90)
            parcalar = [clip(hedef + rng.randint(-6, 6)) for _ in range(4)]
            c.execute("INSERT INTO hazirlik_sinavlari (ogrenci_id,tarih,ad,okuma,dinleme,yazma,konusma,toplam,sonuc) VALUES (?,?,?,?,?,?,?,?,?)",
                      (sid, "2023-09-12", "Hazırlık Yeterlilik Sınavı (Eylül 2023)", *parcalar, round(sum(parcalar) / 4), "Başarılı"))

        # Muaf dersler
        muaf_kodlari = []
        if idx == 0:
            muaf_kodlari = [("TDB101", "Anadolu Üniversitesi (Açıköğretim)"), ("TDB102", "Anadolu Üniversitesi (Açıköğretim)")]
        elif not hazirlik_katildi:
            muaf_kodlari = [("ING101", "Hazırlık Yeterlilik Sınavı Başarısı"), ("ING102", "Hazırlık Yeterlilik Sınavı Başarısı")]
        elif rng.random() < 0.2:
            muaf_kodlari = [("FIZ101", "Önceki kurum (Yatay geçiş)"), ("FIZ102", "Önceki kurum (Yatay geçiş)")]
        for kod, kaynak in muaf_kodlari:
            d = ders[kod]
            c.execute("INSERT INTO muaf_dersler (ogrenci_id,ders_kodu,ders_adi,akts,kaynak,tarih,harf) VALUES (?,?,?,?,?,?,?)",
                      (sid, kod, d["ad"], d["akts"], kaynak, "2024-10-03" if d["donem_no"] == 1 else "2025-02-24", "MU"))
        muaf_set = {k for k, _ in muaf_kodlari}

        # Muafiyet talepleri
        if idx == 0:
            c.executemany("INSERT INTO muafiyet_talepleri (ogrenci_id,ders_adi,kaynak_kurum,akts,aciklama,tarih,durum,cevap) VALUES (?,?,?,?,?,?,?,?)", [
                (sid, "Sosyal Seçmeli: Sanat Tarihi", "İstanbul Üniversitesi (Açıköğretim)", 3, "Yaz okulunda aldığım ve başarıyla tamamladığım dersin muafiyetini talep ediyorum.", "2026-12-02", "İnceleniyor", None),
                (sid, "Temel Fizik Laboratuvarı", "Ankara Üniversitesi", 2, "Önceki kurumda alınan laboratuvar dersi.", "2025-03-10", "Reddedildi", "Ders içeriği program çıktılarıyla yeterince örtüşmemektedir."),
                (sid, "Girişimcilik", "Bahçeşehir Üniversitesi (Yaz Okulu)", 3, "Yaz okulu transkriptim ektedir.", "2025-10-05", "Onaylandı", "Talebiniz Bölüm Muafiyet Komisyonu tarafından uygun bulunmuştur."),
            ])
        elif rng.random() < 0.4:
            c.execute("INSERT INTO muafiyet_talepleri (ogrenci_id,ders_adi,kaynak_kurum,akts,aciklama,tarih,durum,cevap) VALUES (?,?,?,?,?,?,?,?)",
                      (sid, "Sosyal Seçmeli Ders", "Diğer üniversite", 2, "Önceki kurumda alınmış ders.", "2026-11-20", "İnceleniyor", None))

        # Kayıtlar & notlar
        yetenek = 81 if idx == 0 else clip(rng.gauss(72, 9), 56, 95)
        for dno in range(1, 6):
            for d in donem_dersleri[dno]:
                if d["kod"] in muaf_set:
                    continue
                if dno < 5:
                    vize = clip(round(yetenek + rng.gauss(0, 9)), 20, 100)
                    final = clip(round(yetenek + rng.gauss(0, 9)), 30, 100)
                    puan = round(vize * 0.4 + final * 0.6, 1)
                    if puan < 50:
                        final = clip(final + 20)
                        puan = round(vize * 0.4 + final * 0.6, 1)
                    c.execute("INSERT INTO kayitlar (ogrenci_id,ders_id,donem_id,puan,harf) VALUES (?,?,?,?,?)", (sid, d["id"], dno, puan, harf_notu(puan)))
                    eski_gt = FINAL_BASLARI[dno].isoformat()
                    c.execute("INSERT INTO sinav_sonuclari (sinav_id,ogrenci_id,puan,giris_tarihi) VALUES (?,?,?,?)", (sinav_ids[(d["kod"], "Vize")], sid, vize, eski_gt))
                    c.execute("INSERT INTO sinav_sonuclari (sinav_id,ogrenci_id,puan,giris_tarihi) VALUES (?,?,?,?)", (sinav_ids[(d["kod"], "Final")], sid, final, eski_gt))
                else:
                    c.execute("INSERT INTO kayitlar (ogrenci_id,ders_id,donem_id,puan,harf) VALUES (?,?,?,?,?)", (sid, d["id"], 5, None, None))
                    vize = clip(round(yetenek + rng.gauss(0, 9)), 25, 100)
                    # BIL301 vizesi 2 gün önce girilmiş (5 günlük itiraz süresi açık); diğer dersler 10 gün önce (süresi dolmuş)
                    v_gt = (date.today() - timedelta(days=2 if d["kod"] == "BIL301" else 10)).isoformat()
                    c.execute("INSERT INTO sinav_sonuclari (sinav_id,ogrenci_id,puan,giris_tarihi) VALUES (?,?,?,?)", (sinav_ids[(d["kod"], "Vize")], sid, vize, v_gt))

        # Yoklama (güncel dönem)
        p_dev = 0.04 + rng.random() * 0.07
        ozel = {(0, "BIL305"): 0.26, (0, "BIL309"): 0.17} if idx == 0 else {}
        for kod, gun, bas, bit, saat, dl in PROGRAM:
            p = ozel.get((idx, kod), p_dev)
            g = date(2026, 9, 21)
            while g <= BUGUN:
                if g.isoweekday() == gun:
                    r = rng.random()
                    durum = "Devamsız" if r < p else ("Raporlu" if r < p + 0.015 else "Katıldı")
                    c.execute("INSERT INTO yoklama (ogrenci_id,ders_id,tarih,saat,durum) VALUES (?,?,?,?,?)",
                              (sid, ders[kod]["id"], g.isoformat(), saat, durum))
                g += timedelta(days=1)

        # Ödev teslimleri
        for o in odevler:
            if o["ders_id"] not in {x["id"] for x in donem_dersleri[5]}:
                continue
            if o["baslik"].endswith("Ödev 1") and "Proje" not in o["baslik"]:
                if rng.random() < 0.93:
                    c.execute("INSERT INTO teslimler (odev_id,ogrenci_id,metin,baglanti,tarih,puan,geri_bildirim) VALUES (?,?,?,?,?,?,?)",
                              (o["id"], sid, "Çözümlerim ekteki bağlantıdadır.", None, "2026-11-0%d" % rng.randint(1, 6),
                               clip(round(yetenek + rng.randint(-10, 14))), rng.choice(GERI_BILDIRIMLER)))
            else:
                if rng.random() < (0.5 if idx else 0.0):
                    c.execute("INSERT INTO teslimler (odev_id,ogrenci_id,metin,baglanti,tarih,puan,geri_bildirim) VALUES (?,?,?,?,?,?,?)",
                              (o["id"], sid, "Proje raporum ve kaynak kodlarım bağlantıdadır.", "https://github.com/ornek/proje",
                               "2026-12-1%d" % rng.randint(0, 5), None, None))
        # Banka hesapları
        for j in range(1 + idx % 2):
            b, kod = BANKALAR[(idx + j * 2) % len(BANKALAR)]
            c.execute("INSERT INTO banka_hesaplari (ogrenci_id,banka,iban,hesap_sahibi,sube,varsayilan) VALUES (?,?,?,?,?,?)",
                      (sid, b, iban_uret(rng, kod), f"{ad} {soyad}".upper().replace("i", "İ"), f"{il} Şubesi", 1 if j == 0 else 0))

        # Ücretler
        for dno in range(1, 6):
            tutar_toplam = UCRET_DONEM[dno] * (100 - burs) / 100
            if dno == 5:
                vadeler = ["2026-09-15", "2026-11-15", "2026-12-30"]
            else:
                bas = DONEMLER[dno - 1][2]
                y, m = int(bas[:4]), int(bas[5:7])
                vadeler = [f"{y}-{m:02d}-15", (date(y, m, 15) + timedelta(days=62)).replace(day=15).isoformat()]
            n = len(vadeler)
            etiket = DONEMLER[dno - 1][1]
            for t, vade in enumerate(vadeler, 1):
                tutar = round(tutar_toplam / n, 2)
                odendi = True
                if dno == 5:
                    odendi = t == 1 or (t == 2 and (idx == 0 or rng.random() < 0.85)) or (t == 3 and idx != 0 and rng.random() < 0.3)
                odeme = None
                yontem = None
                if odendi:
                    odeme = (date.fromisoformat(vade) - timedelta(days=rng.randint(0, 9))).isoformat()
                    yontem = rng.choice(["Kredi Kartı", "Havale / EFT", "Kredi Kartı"])
                c.execute("INSERT INTO ucretler (ogrenci_id,donem_id,aciklama,tutar,vade,odeme_tarihi,odeme_yontemi) VALUES (?,?,?,?,?,?,?)",
                          (sid, dno, f"{etiket} Dönemi Öğrenim Ücreti — {t}. Taksit", tutar, vade, odeme, yontem))
                if odendi:
                    uid = c.lastrowid
                    kdv = round(tutar - tutar / 1.10, 2)
                    c.execute("INSERT INTO faturalar (ogrenci_id,ucret_id,fatura_no,tarih,aciklama,matrah,kdv_orani,kdv,toplam) VALUES (?,?,?,?,?,?,?,?,?)",
                              (sid, uid, f"EU{odeme[:4]}{fatura_sayac:07d}", odeme, f"{etiket} Dönemi Öğrenim Ücreti — {t}. Taksit",
                               round(tutar - kdv, 2), 10, kdv, tutar))
                    fatura_sayac += 1

        # Anket cevabı (bazıları doldurmuş)
        if idx % 3 == 1:
            c.execute("INSERT INTO anket_cevaplari (anket_id,ogrenci_id,cevaplar,tarih) VALUES (?,?,?,?)",
                      (2, sid, json.dumps({"1": 4, "2": 3, "3": 5, "4": 5, "5": "Daha fazla çalışma alanı olabilir."}, ensure_ascii=False), "2026-12-01"))

        # İlişik kesme örneği
        if idx == 5:
            c.execute("INSERT INTO iliski_kesme_talepleri (ogrenci_id,neden,aciklama,tarih,durum) VALUES (?,?,?,?,?)",
                      (sid, "Kendi isteğiyle ayrılma", "Yurt dışı eğitim nedeniyle.", "2026-12-10", "Süreç devam ediyor"))
            tid = c.lastrowid
            for birim, durum, ac in (("Kütüphane", "Onaylandı", "Ödünç kitap bulunmamaktadır."), ("Mali İşler", "Bekliyor", None),
                                     ("Yurt Müdürlüğü", "Onaylandı", "Yurt kaydı bulunmamaktadır."), ("Öğrenci İşleri", "Bekliyor", None),
                                     ("Bölüm Başkanlığı", "Bekliyor", None)):
                c.execute("INSERT INTO iliski_kesme_adimlari (talep_id,birim,durum,aciklama,tarih) VALUES (?,?,?,?,?)",
                          (tid, birim, durum, ac, "2026-12-11" if durum == "Onaylandı" else None))

    # Sınıf başkanı & sınav ortalamaları
    baskan = c.execute("SELECT id FROM ogrenciler WHERE ogrenci_no='20230008'").fetchone()[0]
    c.execute("UPDATE siniflar SET baskan_ogrenci_id=?", (baskan,))
    c.execute("UPDATE sinavlar SET ortalama = (SELECT ROUND(AVG(puan),1) FROM sinav_sonuclari WHERE sinav_id = sinavlar.id)")
    personel_ekle(conn)
    mesajlar_ekle(conn)
    yeni_modulleri_doldur(conn)
    fotograflari_senkronla(conn, os.path.join(os.path.dirname(os.path.abspath(__file__)), "static"))
    conn.commit()


PERSONEL_LISTE = [
    ("hoca", "hoca123", "Doç. Dr. Cemal Erten", "Danışman · Bilgisayar Müh.", "akademisyen", "cemal.erten@eyluluni.edu.tr", "H", "E", True),
    ("rektor", "rektor123", "Prof. Dr. Selim Karaca", "Rektör · Eylül Üniversitesi", "yonetici", "rektor@eyluluni.edu.tr", "R", "E", True),
    ("guvenlik", "guvenlik123", "Mustafa Kaya", "Kampüs Güvenlik Görevlisi", "guvenlik", "guvenlik@eyluluni.edu.tr", "G", "E", True),
    ("aral", "hoca123", "Dr. Öğr. Üyesi Gül Sevim Aral", "Öğretim Üyesi · Yapay Zekâ", "akademisyen", "gul.aral@eyluluni.edu.tr", "A", "K", True),
    ("yazgan", "hoca123", "Dr. Öğr. Üyesi Berna Yazgan", "Öğretim Üyesi · Mobil Uygulama", "akademisyen", "berna.yazgan@eyluluni.edu.tr", "Y", "K", True),
]


def personel_ekle(conn):
    """Demo akademisyen ve yönetici hesaplarını (yoksa) ekler."""
    mevcut = {r[0] for r in conn.execute("SELECT kullanici_adi FROM personel")}
    for ka, sf, ad, unvan, rol, ep, av, _, _ in PERSONEL_LISTE:
        if ka in mevcut:
            continue
        h, t = sifre_hashle(sf)
        conn.execute(
            "INSERT INTO personel (kullanici_adi,sifre_hash,sifre_tuz,ad_soyad,unvan,rol,eposta,avatar,foto) VALUES (?,?,?,?,?,?,?,?,?)",
            (ka, h, t, ad, unvan, rol, ep, av, f"/avatars/p_{ka}.svg"),
        )
    conn.commit()


def mesajlar_ekle(conn):
    """Örnek öğrenci–danışman/personel mesajlaşma kayıtlarını (yoksa) ekler."""
    if conn.execute("SELECT COUNT(*) FROM mesajlar").fetchone()[0] > 0:
        return
    ogr_map = {r[0]: r[1] for r in conn.execute("SELECT ogrenci_no, id FROM ogrenciler")}
    pers_map = {r[0]: r[1] for r in conn.execute("SELECT kullanici_adi, id FROM personel")}
    if "20230001" not in ogr_map or "hoca" not in pers_map:
        return
    ornekler = [
        (ogr_map["20230001"], pers_map["hoca"], "ogrenci", "Yazılım Mühendisliği Proje Konusu",
         "Hocam merhaba, BIL301 dönem projesi için ekip arkadaşlarımla öneri raporumuzu hazırladık. Salı günü ofis saatinde görüşebilir miyiz?",
         "2026-12-15T10:15:00", 1),
        (ogr_map["20230001"], pers_map["hoca"], "personel", "Yazılım Mühendisliği Proje Konusu",
         "Merhaba Elif, tabii ki. Salı 14:30'da M-201 yanındaki ofisime uğrayabilirsiniz. Taslak akış şemanızı da getirirseniz üzerinden geçelim.",
         "2026-12-15T13:40:00", 0),
        (ogr_map["20230001"], pers_map["rektor"], "personel", "Öğrenci Kimlik Fotoğrafı ve Final Haftası",
         "Merhaba Elif Naz, kimlik fotoğrafınız kayıt sisteminden profilinize tanımlanmıştır. Final sınav takviminizi kontrol etmeyi unutmayınız. Başarılar dileriz.",
         "2026-12-16T09:05:00", 0),
        (ogr_map["20230001"], pers_map["aral"], "ogrenci", "Yapay Zekâ Devamsızlık Durumu",
         "Hocam merhaba, geçtiğimiz haftaki sağlık raporumu Öğrenci İşleri'ne teslim ettim. Yoklama listesine ne zaman yansır acaba?",
         "2026-12-16T15:20:00", 1),
        (ogr_map["20230025"], pers_map["hoca"], "ogrenci", "BIL301 Ödev 2 Hakkında",
         "Hocam iyi günler, Ödev 2 raporunda UML diyagramlarını ayrı PDF olarak mı ekleyelim yoksa tek dosyada mı yükleyelim?",
         "2026-12-17T09:30:00", 0),
        (ogr_map["20230002"], pers_map["hoca"], "ogrenci", "Staj Başvuru Onayı",
         "Merhaba hocam, yaz stajı ön onay formunu imzalatmak için bu hafta hangi gün uygunsunuz?",
         "2026-12-17T11:10:00", 0),
        (ogr_map["20230026"], pers_map["rektor"], "ogrenci", "Transkript Belgesi Talebi",
         "Merhaba, burs başvurusu için ıslak imzalı transkript belgemi Öğrenci İşleri'nden yarın teslim alabilir miyim?",
         "2026-12-17T12:05:00", 0),
    ]
    conn.executemany(
        "INSERT INTO mesajlar (ogrenci_id,personel_id,gonderen_rol,konu,icerik,tarih,okundu) VALUES (?,?,?,?,?,?,?)",
        ornekler,
    )
    conn.commit()


def fotograflari_senkronla(conn, static_dir):
    """Tüm öğrenci ve personelin kimlik portre SVG'lerini üretir ve foto yollarını günceller."""
    kisiler = []
    for r in conn.execute("SELECT id, ogrenci_no, cinsiyet, foto FROM ogrenciler"):
        cins = "E" if r[2] == "Erkek" else "K"
        foto = f"/avatars/{r[1]}.svg"
        if r[3] != foto:
            conn.execute("UPDATE ogrenciler SET foto=? WHERE id=?", (foto, r[0]))
        kisiler.append((r[1], cins, False))
    p_meta = {ka: (cins, olgun) for ka, _, _, _, _, _, _, cins, olgun in PERSONEL_LISTE}
    for r in conn.execute("SELECT id, kullanici_adi, foto FROM personel"):
        cins, olgun = p_meta.get(r[1], ("K", True))
        kod = f"p_{r[1]}"
        foto = f"/avatars/{kod}.svg"
        if r[2] != foto:
            conn.execute("UPDATE personel SET foto=? WHERE id=?", (foto, r[0]))
        kisiler.append((kod, cins, olgun))
    portraits.dosyalari_uret(os.path.join(static_dir, "avatars"), kisiler)
    conn.commit()


BAHAR_DERSLERI = [
    ("BIL302", "Derleyici Tasarımı", 6, 4, 6, "Zorunlu", "Doç. Dr. Cemal Erten", "İngilizce",
     "Sözcüksel çözümleme, sözdizimi analizi ve kod üretimi.", 1, "09:00", "10:50", 2, "M-201"),
    ("BIL304", "Bilgi Güvenliği ve Kriptografi", 6, 4, 6, "Zorunlu", "Dr. Öğr. Üyesi Tolga Demirci", "İngilizce",
     "Simetrik/asimetrik şifreleme, kimlik doğrulama ve ağ güvenliği.", 2, "10:00", "11:50", 2, "M-202"),
    ("BIL306", "Makine Öğrenmesi", 6, 4, 6, "Zorunlu", "Dr. Öğr. Üyesi Gül Sevim Aral", "İngilizce",
     "Denetimli, denetimsiz öğrenme, model değerlendirme ve derin öğrenmeye giriş.", 3, "09:00", "10:50", 2, "M-203"),
    ("BIL308", "Bulut Bilişim ve Dağıtık Sistemler", 6, 4, 6, "Zorunlu", "Dr. Öğr. Üyesi Berna Yazgan", "İngilizce",
     "Konteyner mimarisi, mikroservisler ve ölçeklenebilir sistemler.", 4, "09:00", "10:50", 2, "LAB-1"),
    ("SEC302", "Veri Görselleştirme", 4, 3, 6, "Seçmeli", "Doç. Dr. Pınar Eryılmaz", "İngilizce",
     "Etkileşimli veri görselleştirme ve karar destek panelleri.", 2, "14:00", "15:50", 2, "M-204"),
    ("SEC304", "İnsan Bilgisayar Etkileşimi", 4, 3, 6, "Seçmeli", "Dr. Öğr. Üyesi Berna Yazgan", "İngilizce",
     "Kullanılabilirlik ilkeleri, prototipleme ve kullanıcı araştırması.", 4, "13:00", "14:50", 2, "A-105"),
    ("SEC306", "Proje Yönetimi ve Girişim", 4, 3, 6, "Seçmeli", "Öğr. Gör. Leyla Tuncel", "Türkçe",
     "Çevik proje yönetimi, bütçeleme ve risk analizi (SEC304 ile çakışır).", 4, "13:00", "14:50", 2, "M-201"),
]


def yeni_modulleri_doldur(conn):
    """Ders seçimi (6. dönem), duyurular/bildirimler, kampüs QR, staj ve not itirazı örnek verileri."""
    # Mevcut derslerin dil sütununu senkronla
    for r in conn.execute("SELECT id, kod, dil FROM dersler"):
        hedef_dil = "İngilizce" if r[1] in INGILIZCE_KODLAR else "Türkçe"
        if r[2] != hedef_dil:
            conn.execute("UPDATE dersler SET dil=? WHERE id=?", (hedef_dil, r[0]))

    # 6. dönem (Kayıt Yenileme / Ders Seçimi dönemi)
    if not conn.execute("SELECT 1 FROM donemler WHERE id=6").fetchone():
        conn.execute("INSERT INTO donemler VALUES (6, '2026-2027 Bahar', '2027-02-15', '2027-06-11', 0)")
    derslik_id = {r[0]: r[1] for r in conn.execute("SELECT kod, id FROM derslikler")}
    for kod, ad, akts, kredi, dno, tur, hoca, dil, acik, gun, bas, bit, saat, dl in BAHAR_DERSLERI:
        ex = conn.execute("SELECT id FROM dersler WHERE kod=?", (kod,)).fetchone()
        if not ex:
            cur = conn.execute(
                "INSERT INTO dersler (kod,ad,akts,kredi,donem_no,tur,hoca,dil,aciklama,kaynaklar,degerlendirme) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (kod, ad, akts, kredi, dno, tur, hoca, dil, acik, "Ders notları ve önerilen kaynaklar.", "Vize %40, Final %60"),
            )
            did = cur.lastrowid
            conn.execute(
                "INSERT INTO ders_programi (ders_id,gun,baslangic,bitis,saat,derslik_id) VALUES (?,?,?,?,?,?)",
                (did, gun, bas, bit, saat, derslik_id.get(dl, 1)),
            )

    ogrler = [dict(r) for r in conn.execute("SELECT id, ogrenci_no, ad, soyad, eposta, telefon FROM ogrenciler")]
    ogr_map = {o["ogrenci_no"]: o for o in ogrler}
    pers_map = {r[0]: r[1] for r in conn.execute("SELECT kullanici_adi, id FROM personel")}
    ders_map = {r[0]: r[1] for r in conn.execute("SELECT kod, id FROM dersler")}

    # Duyurular & bildirimler + E-posta/SMS iletim kayıtları
    if conn.execute("SELECT COUNT(*) FROM duyurular").fetchone()[0] == 0 and pers_map:
        d_list = [
            ("2026-2027 Bahar Dönemi Ders Seçimi Takvimi",
             "2026-2027 Bahar dönemi ders seçimi (kayıt yenileme) ve ekle-sil işlemleri 8 Şubat 2027 – 14 Şubat 2027 tarihleri arasında açılacaktır. Kayıt döneminde en fazla 45 AKTS olacak şekilde zorunlu, seçmeli ve varsa alttan derslerinizi seçip danışman onayına göndermeniz gerekmektedir.",
             "genel", None, pers_map.get("rektor", 1), "2026-12-16T09:00:00", 1, 1),
            ("BIL301 Dönem Projesi Sunum Takvimi",
             "Yazılım Mühendisliği dönem projesi sunumları 28-29 Aralık tarihlerinde LAB-1 salonunda yapılacaktır. Sunum slaytlarınızı Ödev Sistemi üzerinden PDF olarak yükleyiniz. Her ekip için sunum süresi 15 dakika, soru-cevap süresi 5 dakika olarak planlanmıştır.",
             "ders", ders_map.get("BIL301"), pers_map.get("hoca", 1), "2026-12-17T10:30:00", 1, 1),
            ("Final Sınavları Kimlik ve Karekod Kontrolü",
             "Final sınavlarına girişlerde güncel Dijital Öğrenci Kimlik Kartı veya öğrenci kimliği ibrazı zorunludur. Kampüs giriş-çıkışlarında turnikedeki tek kullanımlık karekodunuzu okutunuz; acil bir durumda kampüs güvenlik biriminden yardım alabilirsiniz.",
             "genel", None, pers_map.get("rektor", 1), "2026-12-17T14:00:00", 1, 0),
        ]
        for baslik, icerik, kapsam, did, gid, tar, mg, sg in d_list:
            cur = conn.execute(
                "INSERT INTO duyurular (baslik,icerik,kapsam,ders_id,gonderen_id,tarih,mail_gonderildi,sms_gonderildi,hedef_sayisi) VALUES (?,?,?,?,?,?,?,?,?)",
                (baslik, icerik, kapsam, did, gid, tar, mg, sg, len(ogrler)),
            )
            duy_id = cur.lastrowid
            kanal = " + ".join(k for k, f in (("Sistem", 1), ("E-posta", mg), ("SMS", sg)) if f)
            for o in ogrler:
                conn.execute(
                    "INSERT INTO bildirimler (ogrenci_id,baslik,mesaj,kanal,tur,tarih,okundu) VALUES (?,?,?,?,?,?,0)",
                    (o["id"], baslik, icerik, kanal, "duyuru", tar),
                )
                if mg:
                    conn.execute(
                        "INSERT INTO iletim_kayitlari (duyuru_id,ogrenci_id,kanal,alici,konu,durum,tarih) VALUES (?,?,?,?,?,?,?)",
                        (duy_id, o["id"], "E-posta", o["eposta"], baslik, "Gönderildi", tar),
                    )
                if sg:
                    conn.execute(
                        "INSERT INTO iletim_kayitlari (duyuru_id,ogrenci_id,kanal,alici,konu,durum,tarih) VALUES (?,?,?,?,?,?,?)",
                        (duy_id, o["id"], "SMS", o["telefon"], baslik, "İletildi", tar),
                    )

    # Kampüs QR durumları (her öğrenciye benzersiz tek kullanımlık karekod)
    for o in ogrler:
        if not conn.execute("SELECT 1 FROM kampus_durum WHERE ogrenci_id=?", (o["id"],)).fetchone():
            kod = f"EU-{o['ogrenci_no']}-{secrets.token_hex(4).upper()}"
            conn.execute(
                "INSERT INTO kampus_durum (ogrenci_id,iceride,son_islem_tarihi,aktif_kod,kod_olusturma) VALUES (?,0,NULL,?,?)",
                (o["id"], kod, "2026-12-17T08:30:00"),
            )
    if conn.execute("SELECT COUNT(*) FROM kampus_hareketleri").fetchone()[0] == 0 and "20230001" in ogr_map:
        o1 = ogr_map["20230001"]["id"]
        conn.executemany(
            "INSERT INTO kampus_hareketleri (ogrenci_id,islem,kod,guvenlik_onayi,guvenlik_notu,tarih) VALUES (?,?,?,?,?,?)",
            [
                (o1, "Giriş", "EU-20230001-A91F2C04", 0, None, "2026-12-16T08:47:12"),
                (o1, "Çıkış", "EU-20230001-B74E8D11", 0, None, "2026-12-16T16:12:40"),
            ],
        )

    # Staj örnek kayıtları
    if conn.execute("SELECT COUNT(*) FROM stajlar").fetchone()[0] == 0 and "20230001" in ogr_map:
        conn.execute(
            """INSERT INTO stajlar (ogrenci_id,staj_turu,kurum,sehir,baslangic,bitis,gun_sayisi,konu,durum,komisyon_notu,tarih)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (ogr_map["20230001"]["id"], "Zorunlu Staj I", "Anadolu Teknoloji A.Ş.", "İstanbul",
             "2026-07-06", "2026-08-07", 25, "Web uygulaması ön yüz ve API geliştirme", "Tamamlandı",
             "Staj defteri ve kurum değerlendirmesi komisyon tarafından onaylanmıştır.", "2026-06-15"),
        )
        if "20230025" in ogr_map:
            conn.execute(
                """INSERT INTO stajlar (ogrenci_id,staj_turu,kurum,sehir,baslangic,bitis,gun_sayisi,konu,durum,tarih)
                   VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (ogr_map["20230025"]["id"], "Zorunlu Staj I", "Ege Bulut Sistemleri", "İzmir",
                 "2027-06-21", "2027-07-23", 25, "Veritabanı ve mikroservis geliştirme", "Başvuru İnceleniyor", "2026-12-14"),
            )

    # Not itirazı örneği (20230025 -> BIL301 Vize)
    if conn.execute("SELECT COUNT(*) FROM not_itirazlari").fetchone()[0] == 0 and "20230025" in ogr_map and "BIL301" in ders_map:
        sv = conn.execute("SELECT id FROM sinavlar WHERE ders_id=? AND donem_id=5 AND tur='Vize'", (ders_map["BIL301"],)).fetchone()
        if sv:
            conn.execute(
                "INSERT INTO not_itirazlari (ogrenci_id,sinav_id,ders_id,talep_turu,aciklama,tarih,durum) VALUES (?,?,?,?,?,?,?)",
                (ogr_map["20230025"]["id"], sv[0], ders_map["BIL301"], "Maddi Hata İtirazı",
                 "3. sorudaki UML diyagramı puanlamasının tekrar incelenmesini talep ediyorum.", "2026-12-16", "İnceleniyor"),
            )

    # Örnek bekleyen ders seçimi (20230002 -> danışman onayı bekliyor)
    if conn.execute("SELECT COUNT(*) FROM ders_secimleri").fetchone()[0] == 0 and "20230002" in ogr_map:
        sec_ders = [ders_map[k] for k in ("BIL302", "BIL304", "BIL306", "BIL308", "SEC302") if k in ders_map]
        cur = conn.execute(
            "INSERT INTO ders_secimleri (ogrenci_id,donem_id,durum,toplam_akts,tarih) VALUES (?,6,'Onay Bekliyor',28,'2026-12-17')",
            (ogr_map["20230002"]["id"],),
        )
        sid_ = cur.lastrowid
        for did in sec_ders:
            conn.execute("INSERT INTO ders_secim_kalemleri (secim_id,ders_id,alttan) VALUES (?,?,0)", (sid_, did))

    # Örnek e-imzalı belgeler (20230001: 1 imzalanmış, 1 rektörlük onayı bekleyen)
    if conn.execute("SELECT COUNT(*) FROM e_imzali_belgeler").fetchone()[0] == 0 and "20230001" in ogr_map:
        o1_id = ogr_map["20230001"]["id"]
        conn.execute(
            """INSERT INTO e_imzali_belgeler (ogrenci_id,belge_turu,dogrulama_kodu,imza_ozeti,imzalayan,tarih,gecerlilik_tarihi,durum)
               VALUES (?,?,?,?,?,?,?,'Geçerli (E-İmzalı)')""",
            (o1_id, "Öğrenci Belgesi (E-İmzalı)", "EIMZA-2026-8F4A21C9", "SHA256:9A4E7C10B2F8D311E50C8842A6B19D3F",
             "Prof. Dr. Selim Karaca · Rektörlük", "2026-12-15T11:20:00", "2027-03-15"),
        )
        conn.execute(
            """INSERT INTO e_imzali_belgeler (ogrenci_id,belge_turu,dogrulama_kodu,imza_ozeti,imzalayan,tarih,gecerlilik_tarihi,durum)
               VALUES (?,?,?,?,?,?,?,'Onay Bekliyor')""",
            (o1_id, "Disiplin Cezası Yoktur Belgesi (E-İmzalı)", "TALEP-2026-3C91D7B4", "",
             "Rektörlük Onayı Bekleniyor", "2026-12-17T15:05:00", ""),
        )

    # Sistem ayarları: ders seçimi yalnızca kayıt döneminde açılır (varsayılan kapalı)
    for k, v in (
        ("ders_secim_acik", "0"),
        ("ders_secim_baslangic", "2027-02-08"),
        ("ders_secim_bitis", "2027-02-14"),
    ):
        conn.execute("INSERT OR IGNORE INTO sistem_ayarlari (anahtar, deger) VALUES (?,?)", (k, v))

    # Akademik takvim (2026-2027 Güz & Bahar)
    if conn.execute("SELECT COUNT(*) FROM akademik_takvim").fetchone()[0] == 0:
        takvim = [
            ("2026-2027 Güz", "Güz Dönemi Derslerinin Başlaması", "2026-09-21", None, "Ders", "Tüm fakültelerde dersler başlar."),
            ("2026-2027 Güz", "Ara Sınav (Vize) Haftası", "2026-11-09", "2026-11-15", "Sınav", "Güz dönemi ara sınavları uygulanır."),
            ("2026-2027 Güz", "Derslerin Sona Ermesi", "2026-12-25", None, "Ders", "14 haftalık güz dönemi dersleri tamamlanır."),
            ("2026-2027 Güz", "Yarıyıl Sonu (Final) Sınavları", "2026-12-28", "2027-01-08", "Sınav", "Final sınavları sınav takvimine göre yapılır."),
            ("2026-2027 Güz", "Bütünleme Sınavları", "2027-01-18", "2027-01-22", "Sınav", "Bütünleme hakkı olan öğrenciler için sınav haftası."),
            ("2026-2027 Bahar", "Bahar Dönemi Ders Seçimi ve Kayıt Yenileme", "2027-02-08", "2027-02-14", "Kayıt", "OBS üzerinden ders seçimi ve danışman onayı yapılır."),
            ("2026-2027 Bahar", "Bahar Dönemi Derslerinin Başlaması", "2027-02-15", None, "Ders", "Bahar yarıyılı dersleri başlar."),
            ("2026-2027 Bahar", "Bahar Ara Sınav (Vize) Haftası", "2027-04-05", "2027-04-11", "Sınav", "Bahar dönemi ara sınavları."),
            ("2026-2027 Bahar", "Bahar Final Sınavları", "2027-06-07", "2027-06-18", "Sınav", "Yarıyıl sonu final sınavları."),
            ("2026-2027 Bahar", "Mezuniyet Töreni", "2027-06-28", None, "Etkinlik", "Eylül Üniversitesi Merkez Kampüs Stadyumu."),
        ]
        conn.executemany(
            "INSERT INTO akademik_takvim (donem,baslik,baslangic,bitis,kategori,aciklama) VALUES (?,?,?,?,?,?)",
            takvim,
        )

    # Yemekhane haftalık menü
    if conn.execute("SELECT COUNT(*) FROM yemekhane_menu").fetchone()[0] == 0:
        menuler = [
            ("2026-12-14", "Pazartesi", "Mercimek Çorbası", "Orman Kebabı", "Pirinç Pilavı", "Cacık / Mevsim Meyvesi", 820),
            ("2026-12-15", "Salı", "Ezogelin Çorbası", "Izgara Tavuk Göğsü", "Sebzeli Bulgur Pilavı", "Ayran / Sütlaç", 790),
            ("2026-12-16", "Çarşamba", "Domates Çorbası", "Etli Kuru Fasulye", "Şehriyeli Pilav", "Turşu / Kemalpaşa Tatlısı", 860),
            ("2026-12-17", "Perşembe", "Yayla Çorbası", "Fırın Köfte & Patates", "Penne Makarna", "Mevsim Salatası / Yoğurt", 840),
            ("2026-12-18", "Cuma", "Tarhana Çorbası", "Zeytinyağlı Türlü & Et Sote", "Erişte", "Komposto / İrmik Helvası", 810),
        ]
        conn.executemany(
            "INSERT INTO yemekhane_menu (tarih,gun_adi,corba,ana_yemek,yardimci,ek,kalori) VALUES (?,?,?,?,?,?,?)",
            menuler,
        )

    # Kampüs ring saatleri
    if conn.execute("SELECT COUNT(*) FROM ring_saatleri").fetchone()[0] == 0:
        ringler = [
            ("R1 — Merkez Kampüs İç Ring", "Ana Kapı → Rektörlük → Mühendislik Fak. → Kütüphane → Yemekhane → Yurtlar",
             "07:45 – 21:00", "Her 10 dk", "Hafta içi kesintisiz; sınav haftalarında 22:30'a kadar."),
            ("R2 — Metro / Şehir Merkezi Ringi", "Eylül Metro İstasyonu → Ana Kapı → Mühendislik Fak. → Teknokent",
             "07:30 – 20:30", "Her 15 dk", "Sabah 08:00–09:30 arası her 8 dakikada bir ek sefer."),
            ("R3 — Öğrenci Yurtları Ekspres", "Kız/Erkek Yurtları → Yemekhane → Eğitim & Mühendislik Blokları",
             "08:00 – 19:00", "Her 12 dk", "Yalnızca hafta içi eğitim günlerinde çalışır."),
            ("R4 — Hafta Sonu Kütüphane Ringi", "Metro İstasyonu → Ana Kapı → Merkez Kütüphane",
             "09:00 – 20:00", "Her 30 dk", "Cumartesi ve Pazar günleri çalışır."),
        ]
        conn.executemany(
            "INSERT INTO ring_saatleri (hat_adi,guzergah,kalkis_saatleri,aralik,not_) VALUES (?,?,?,?,?)",
            ringler,
        )

    # Yemekhane bakiyesi ve örnek işlemler
    for o in ogrler:
        if not conn.execute("SELECT 1 FROM yemekhane_bakiye WHERE ogrenci_id=?", (o["id"],)).fetchone():
            bak = 185.0 if o["ogrenci_no"] == "20230001" else 140.0
            conn.execute("INSERT INTO yemekhane_bakiye (ogrenci_id,bakiye,son_guncelleme) VALUES (?,?,?)",
                         (o["id"], bak, "2026-12-17T12:15:00"))
    if conn.execute("SELECT COUNT(*) FROM yemekhane_islemler").fetchone()[0] == 0 and "20230001" in ogr_map:
        o1_id = ogr_map["20230001"]["id"]
        conn.executemany(
            "INSERT INTO yemekhane_islemler (ogrenci_id,tur,tutar,kalan_bakiye,aciklama,tarih) VALUES (?,?,?,?,?,?)",
            [
                (o1_id, "Yükleme", 220.0, 220.0, "Online bakiye yükleme (Kart)", "2026-12-15T09:10:00"),
                (o1_id, "Turnike Geçişi", -35.0, 185.0, "Öğle yemeği — Yemekhane Turnike", "2026-12-17T12:15:00"),
            ],
        )

    # Örnek sağlık randevusu ve sağlık raporu (20230001)
    if conn.execute("SELECT COUNT(*) FROM saglik_randevular").fetchone()[0] == 0 and "20230001" in ogr_map:
        o1_id = ogr_map["20230001"]["id"]
        conn.execute(
            "INSERT INTO saglik_randevular (ogrenci_id,birim,tarih,saat,not_,durum,olusturma) VALUES (?,?,?,?,?,?,?)",
            (o1_id, "Psikolojik Danışmanlık (PDR)", "2026-12-22", "14:00", "Sınav dönemi stres yönetimi görüşmesi", "Onaylandı", "2026-12-17T10:00:00"),
        )
    if conn.execute("SELECT COUNT(*) FROM saglik_raporlari").fetchone()[0] == 0 and "20230002" in ogr_map:
        o2_id = ogr_map["20230002"]["id"]
        conn.execute(
            """INSERT INTO saglik_raporlari (ogrenci_id,kurum,baslangic,bitis,aciklama,durum,tarih)
               VALUES (?,?,?,?,?,'İnceleniyor',?)""",
            (o2_id, "Eylül Üniversitesi Kampüs Reviri", "2026-12-14", "2026-12-15", "Üst solunum yolu enfeksiyonu — 2 günlük istirahat", "2026-12-16"),
        )

    conn.commit()
