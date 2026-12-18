"""Veritabanı şeması (SQLite)."""

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS donemler (
  id INTEGER PRIMARY KEY, ad TEXT NOT NULL, baslangic TEXT, bitis TEXT, aktif INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS derslikler (
  id INTEGER PRIMARY KEY, kod TEXT UNIQUE, bina TEXT, kat INTEGER, kapasite INTEGER, tur TEXT
);
CREATE TABLE IF NOT EXISTS siniflar (
  id INTEGER PRIMARY KEY, bolum TEXT, fakulte TEXT, sinif INTEGER, sube TEXT, ogretim_yili TEXT,
  danisman TEXT, danisman_eposta TEXT, baskan_ogrenci_id INTEGER, ana_derslik_id INTEGER REFERENCES derslikler(id)
);
CREATE TABLE IF NOT EXISTS ogrenciler (
  id INTEGER PRIMARY KEY, ogrenci_no TEXT UNIQUE NOT NULL, sifre_hash TEXT, sifre_tuz TEXT,
  ad TEXT, soyad TEXT, tc_kimlik TEXT, dogum_tarihi TEXT, dogum_yeri TEXT, cinsiyet TEXT, kan_grubu TEXT,
  eposta TEXT, telefon TEXT, adres TEXT, il TEXT, kayit_tarihi TEXT, kayit_turu TEXT, ogrenim_turu TEXT,
  burs_orani INTEGER DEFAULT 0, burs_adi TEXT, hazirlik INTEGER DEFAULT 0, avatar TEXT, foto TEXT,
  sinif_id INTEGER REFERENCES siniflar(id)
);
CREATE TABLE IF NOT EXISTS acil_kisiler (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  ad_soyad TEXT NOT NULL, yakinlik TEXT, telefon TEXT NOT NULL, oncelik INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS kurum_telefonlari (
  id INTEGER PRIMARY KEY, ad TEXT, telefon TEXT, aciklama TEXT, ikon TEXT
);
CREATE TABLE IF NOT EXISTS dersler (
  id INTEGER PRIMARY KEY, kod TEXT UNIQUE, ad TEXT, akts INTEGER, kredi INTEGER, donem_no INTEGER,
  tur TEXT, hoca TEXT, dil TEXT DEFAULT 'Türkçe', aciklama TEXT, kaynaklar TEXT, degerlendirme TEXT
);
CREATE TABLE IF NOT EXISTS ders_konulari (
  id INTEGER PRIMARY KEY, ders_id INTEGER REFERENCES dersler(id) ON DELETE CASCADE, sira INTEGER, konu TEXT
);
CREATE TABLE IF NOT EXISTS kayitlar (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  ders_id INTEGER REFERENCES dersler(id), donem_id INTEGER REFERENCES donemler(id),
  puan REAL, harf TEXT
);
CREATE TABLE IF NOT EXISTS ders_programi (
  id INTEGER PRIMARY KEY, ders_id INTEGER REFERENCES dersler(id), gun INTEGER, baslangic TEXT, bitis TEXT,
  saat INTEGER, derslik_id INTEGER REFERENCES derslikler(id)
);
CREATE TABLE IF NOT EXISTS yoklama (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  ders_id INTEGER REFERENCES dersler(id), tarih TEXT, saat INTEGER, durum TEXT
);
CREATE TABLE IF NOT EXISTS materyaller (
  id INTEGER PRIMARY KEY, ders_id INTEGER REFERENCES dersler(id), baslik TEXT, tur TEXT, hafta INTEGER,
  tarih TEXT, icerik TEXT, dosya_adi TEXT, dosya_yolu TEXT, dosya_tipi TEXT
);
CREATE TABLE IF NOT EXISTS odevler (
  id INTEGER PRIMARY KEY, ders_id INTEGER REFERENCES dersler(id), baslik TEXT, aciklama TEXT,
  verilis TEXT, son_tarih TEXT, agirlik INTEGER
);
CREATE TABLE IF NOT EXISTS teslimler (
  id INTEGER PRIMARY KEY, odev_id INTEGER REFERENCES odevler(id) ON DELETE CASCADE,
  ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  metin TEXT, baglanti TEXT, dosya_adi TEXT, dosya_yolu TEXT, dosya_tipi TEXT,
  tarih TEXT, puan REAL, geri_bildirim TEXT,
  UNIQUE(odev_id, ogrenci_id)
);
CREATE TABLE IF NOT EXISTS sinavlar (
  id INTEGER PRIMARY KEY, ders_id INTEGER REFERENCES dersler(id), donem_id INTEGER REFERENCES donemler(id),
  tur TEXT, tarih TEXT, saat TEXT, sure INTEGER, derslik_id INTEGER REFERENCES derslikler(id),
  gozetmen TEXT, agirlik INTEGER, ortalama REAL
);
CREATE TABLE IF NOT EXISTS sinav_sonuclari (
  id INTEGER PRIMARY KEY, sinav_id INTEGER REFERENCES sinavlar(id) ON DELETE CASCADE,
  ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE, puan REAL, giris_tarihi TEXT,
  UNIQUE(sinav_id, ogrenci_id)
);
CREATE TABLE IF NOT EXISTS muaf_dersler (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  ders_kodu TEXT, ders_adi TEXT, akts INTEGER, kaynak TEXT, tarih TEXT, harf TEXT
);
CREATE TABLE IF NOT EXISTS muafiyet_talepleri (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  ders_adi TEXT, kaynak_kurum TEXT, akts INTEGER, aciklama TEXT, tarih TEXT, durum TEXT, cevap TEXT
);
CREATE TABLE IF NOT EXISTS hazirlik_sinavlari (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  tarih TEXT, ad TEXT, okuma INTEGER, dinleme INTEGER, yazma INTEGER, konusma INTEGER, toplam INTEGER, sonuc TEXT
);
CREATE TABLE IF NOT EXISTS hazirlik_notlari (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  donem TEXT, ad TEXT, puan REAL, agirlik INTEGER
);
CREATE TABLE IF NOT EXISTS hazirlik_yoklama (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  donem TEXT, hafta INTEGER, tarih TEXT, toplam_saat INTEGER, devamsiz_saat INTEGER
);
CREATE TABLE IF NOT EXISTS anketler (
  id INTEGER PRIMARY KEY, baslik TEXT, aciklama TEXT, son_tarih TEXT, sorular TEXT
);
CREATE TABLE IF NOT EXISTS anket_cevaplari (
  id INTEGER PRIMARY KEY, anket_id INTEGER REFERENCES anketler(id) ON DELETE CASCADE,
  ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE, cevaplar TEXT, tarih TEXT,
  UNIQUE(anket_id, ogrenci_id)
);
CREATE TABLE IF NOT EXISTS banka_hesaplari (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  banka TEXT, iban TEXT, hesap_sahibi TEXT, sube TEXT, varsayilan INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS ucretler (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  donem_id INTEGER REFERENCES donemler(id), aciklama TEXT, tutar REAL, vade TEXT,
  odeme_tarihi TEXT, odeme_yontemi TEXT
);
CREATE TABLE IF NOT EXISTS faturalar (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  ucret_id INTEGER REFERENCES ucretler(id), fatura_no TEXT UNIQUE, tarih TEXT, aciklama TEXT,
  matrah REAL, kdv_orani INTEGER, kdv REAL, toplam REAL
);
CREATE TABLE IF NOT EXISTS iliski_kesme_talepleri (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  neden TEXT, aciklama TEXT, tarih TEXT, durum TEXT
);
CREATE TABLE IF NOT EXISTS iliski_kesme_adimlari (
  id INTEGER PRIMARY KEY, talep_id INTEGER REFERENCES iliski_kesme_talepleri(id) ON DELETE CASCADE,
  birim TEXT, durum TEXT, aciklama TEXT, tarih TEXT
);
CREATE TABLE IF NOT EXISTS oturumlar (
  token TEXT PRIMARY KEY, ogrenci_id INTEGER REFERENCES ogrenciler(id) ON DELETE CASCADE,
  olusturma TEXT, son_aktivite TEXT
);
CREATE TABLE IF NOT EXISTS personel (
  id INTEGER PRIMARY KEY, kullanici_adi TEXT UNIQUE NOT NULL, sifre_hash TEXT NOT NULL, sifre_tuz TEXT NOT NULL,
  ad_soyad TEXT NOT NULL, unvan TEXT, rol TEXT NOT NULL, eposta TEXT, avatar TEXT, foto TEXT
);
CREATE TABLE IF NOT EXISTS personel_oturumlar (
  token TEXT PRIMARY KEY, personel_id INTEGER REFERENCES personel(id) ON DELETE CASCADE,
  olusturma TEXT, son_aktivite TEXT
);
CREATE TABLE IF NOT EXISTS mesajlar (
  id INTEGER PRIMARY KEY,
  ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  personel_id INTEGER NOT NULL REFERENCES personel(id) ON DELETE CASCADE,
  gonderen_rol TEXT NOT NULL,
  konu TEXT,
  icerik TEXT NOT NULL,
  tarih TEXT NOT NULL,
  okundu INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS duyurular (
  id INTEGER PRIMARY KEY, baslik TEXT NOT NULL, icerik TEXT NOT NULL,
  kapsam TEXT NOT NULL DEFAULT 'genel', ders_id INTEGER REFERENCES dersler(id),
  gonderen_id INTEGER REFERENCES personel(id), tarih TEXT NOT NULL,
  mail_gonderildi INTEGER DEFAULT 0, sms_gonderildi INTEGER DEFAULT 0, hedef_sayisi INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS bildirimler (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  baslik TEXT NOT NULL, mesaj TEXT NOT NULL, kanal TEXT DEFAULT 'Sistem',
  tur TEXT DEFAULT 'duyuru', tarih TEXT NOT NULL, okundu INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS iletim_kayitlari (
  id INTEGER PRIMARY KEY, duyuru_id INTEGER REFERENCES duyurular(id) ON DELETE CASCADE,
  ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  kanal TEXT NOT NULL, alici TEXT NOT NULL, konu TEXT NOT NULL, durum TEXT NOT NULL, tarih TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ders_secimleri (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  donem_id INTEGER NOT NULL REFERENCES donemler(id),
  durum TEXT NOT NULL DEFAULT 'Taslak', toplam_akts INTEGER DEFAULT 0,
  tarih TEXT, danisman_notu TEXT,
  UNIQUE(ogrenci_id, donem_id)
);
CREATE TABLE IF NOT EXISTS ders_secim_kalemleri (
  id INTEGER PRIMARY KEY, secim_id INTEGER NOT NULL REFERENCES ders_secimleri(id) ON DELETE CASCADE,
  ders_id INTEGER NOT NULL REFERENCES dersler(id), alttan INTEGER DEFAULT 0,
  UNIQUE(secim_id, ders_id)
);
CREATE TABLE IF NOT EXISTS kampus_durum (
  ogrenci_id INTEGER PRIMARY KEY REFERENCES ogrenciler(id) ON DELETE CASCADE,
  iceride INTEGER DEFAULT 0, son_islem_tarihi TEXT,
  aktif_kod TEXT NOT NULL, kod_olusturma TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS kampus_hareketleri (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  islem TEXT NOT NULL, kod TEXT NOT NULL,
  guvenlik_onayi INTEGER DEFAULT 0, guvenlik_notu TEXT, tarih TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS stajlar (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  staj_turu TEXT NOT NULL, kurum TEXT NOT NULL, sehir TEXT,
  baslangic TEXT NOT NULL, bitis TEXT NOT NULL, gun_sayisi INTEGER NOT NULL,
  konu TEXT, defter_adi TEXT, defter_yolu TEXT, defter_tipi TEXT,
  durum TEXT NOT NULL DEFAULT 'Başvuru İnceleniyor', komisyon_notu TEXT, tarih TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS not_itirazlari (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  sinav_id INTEGER NOT NULL REFERENCES sinavlar(id) ON DELETE CASCADE,
  ders_id INTEGER NOT NULL REFERENCES dersler(id),
  talep_turu TEXT NOT NULL, aciklama TEXT NOT NULL, tarih TEXT NOT NULL,
  durum TEXT NOT NULL DEFAULT 'İnceleniyor', yeni_puan REAL, yanit TEXT, yanit_tarihi TEXT
);
CREATE TABLE IF NOT EXISTS e_imzali_belgeler (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  belge_turu TEXT NOT NULL, dogrulama_kodu TEXT NOT NULL UNIQUE,
  imza_ozeti TEXT NOT NULL, imzalayan TEXT NOT NULL,
  tarih TEXT NOT NULL, gecerlilik_tarihi TEXT NOT NULL,
  durum TEXT NOT NULL DEFAULT 'Geçerli (E-İmzalı)'
);
CREATE TABLE IF NOT EXISTS sistem_ayarlari (
  anahtar TEXT PRIMARY KEY, deger TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS akademik_takvim (
  id INTEGER PRIMARY KEY, donem TEXT NOT NULL, baslik TEXT NOT NULL,
  baslangic TEXT NOT NULL, bitis TEXT, kategori TEXT NOT NULL, aciklama TEXT
);
CREATE TABLE IF NOT EXISTS yemekhane_menu (
  id INTEGER PRIMARY KEY, tarih TEXT NOT NULL, gun_adi TEXT NOT NULL,
  corba TEXT NOT NULL, ana_yemek TEXT NOT NULL, yardimci TEXT NOT NULL,
  ek TEXT NOT NULL, kalori INTEGER DEFAULT 780
);
CREATE TABLE IF NOT EXISTS ring_saatleri (
  id INTEGER PRIMARY KEY, hat_adi TEXT NOT NULL, guzergah TEXT NOT NULL,
  kalkis_saatleri TEXT NOT NULL, aralik TEXT NOT NULL, not_ TEXT
);
CREATE TABLE IF NOT EXISTS yemekhane_bakiye (
  ogrenci_id INTEGER PRIMARY KEY REFERENCES ogrenciler(id) ON DELETE CASCADE,
  bakiye REAL NOT NULL DEFAULT 0, son_guncelleme TEXT
);
CREATE TABLE IF NOT EXISTS yemekhane_islemler (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  tur TEXT NOT NULL, tutar REAL NOT NULL, kalan_bakiye REAL NOT NULL,
  aciklama TEXT, tarih TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS saglik_randevular (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  birim TEXT NOT NULL, tarih TEXT NOT NULL, saat TEXT NOT NULL,
  not_ TEXT, durum TEXT NOT NULL DEFAULT 'Onaylandı', olusturma TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS saglik_raporlari (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  kurum TEXT NOT NULL, baslangic TEXT NOT NULL, bitis TEXT NOT NULL,
  aciklama TEXT, dosya_adi TEXT, dosya_yolu TEXT, dosya_tipi TEXT,
  durum TEXT NOT NULL DEFAULT 'İnceleniyor', yanit TEXT,
  aktarilan_ders INTEGER DEFAULT 0, tarih TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sos_cagrilari (
  id INTEGER PRIMARY KEY, ogrenci_id INTEGER NOT NULL REFERENCES ogrenciler(id) ON DELETE CASCADE,
  konum TEXT NOT NULL, aciklama TEXT, durum TEXT NOT NULL DEFAULT 'Aktif',
  mudahale_eden TEXT, mudahale_notu TEXT, tarih TEXT NOT NULL, cozum_tarihi TEXT
);
"""


def migrasyon_uygula(conn):
    """Mevcut veritabanında eksik sütunlar varsa güvenli şekilde ekler."""
    for tablo, sutun, tip in (
        ("ogrenciler", "foto", "TEXT"),
        ("personel", "foto", "TEXT"),
        ("dersler", "dil", "TEXT DEFAULT 'Türkçe'"),
        ("oturumlar", "son_aktivite", "TEXT"),
        ("personel_oturumlar", "son_aktivite", "TEXT"),
        ("kampus_hareketleri", "islem_yapan", "TEXT"),
        ("e_imzali_belgeler", "aciklama", "TEXT"),
        ("sinav_sonuclari", "giris_tarihi", "TEXT"),
        ("iletim_kayitlari", "icerik", "TEXT"),
        ("materyaller", "dosya_adi", "TEXT"),
        ("materyaller", "dosya_yolu", "TEXT"),
        ("materyaller", "dosya_tipi", "TEXT"),
        ("teslimler", "dosya_adi", "TEXT"),
        ("teslimler", "dosya_yolu", "TEXT"),
        ("teslimler", "dosya_tipi", "TEXT"),
    ):
        mevcut = {r[1] for r in conn.execute(f"PRAGMA table_info({tablo})")}
        if sutun not in mevcut:
            conn.execute(f"ALTER TABLE {tablo} ADD COLUMN {sutun} {tip}")
    conn.commit()
