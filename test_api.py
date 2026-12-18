"""Çalışan sunucuya karşı basit uçtan uca API testi:  python3 test_api.py"""
import json
import sys
import urllib.error
import urllib.request

BASE = "http://localhost:8000"
hatalar = 0


def istek(yol, method="GET", body=None, token=None):
    req = urllib.request.Request(BASE + yol, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", **({"Authorization": "Bearer " + token} if token else {})})
    try:
        with urllib.request.urlopen(req) as r:
            ham = r.read()
            return r.status, (json.loads(ham) if r.headers.get_content_type() == "application/json" else ham)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def multipart_istek(yol, alanlar, dosyalar, token=None):
    sinir = "----LaleTestBoundary9876"
    parcalar = []
    for k, v in alanlar.items():
        parcalar.append(f"--{sinir}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
    for k, (ad, tip, veri) in dosyalar.items():
        parcalar.append(f"--{sinir}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{ad}\"\r\nContent-Type: {tip}\r\n\r\n".encode("utf-8") + veri + b"\r\n")
    parcalar.append(f"--{sinir}--\r\n".encode("utf-8"))
    govde = b"".join(parcalar)
    req = urllib.request.Request(BASE + yol, method="POST", data=govde,
                                 headers={"Content-Type": f"multipart/form-data; boundary={sinir}",
                                          **({"Authorization": "Bearer " + token} if token else {})})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def kontrol(ad, kosul):
    global hatalar
    print(("✓ " if kosul else "✗ ") + ad)
    hatalar += 0 if kosul else 1


s, _ = istek("/api/ben")
kontrol("Yetkisiz erişim 401", s == 401)
s, _ = istek("/api/giris", "POST", {"ogrenci_no": "20230001", "sifre": "yanlis"})
kontrol("Yanlış şifre 401", s == 401)
s, r = istek("/api/giris", "POST", {"ogrenci_no": "20230001", "sifre": "ogrenci123"})
kontrol("Giriş", s == 200)
t = r["token"]

for yol in ["/api/ben", "/api/ozet", "/api/acil", "/api/program", "/api/sinif", "/api/devamsizlik", "/api/materyaller", "/api/odevler",
            "/api/icerikler", "/api/sinav-sonuclari", "/api/sinav-takvimi", "/api/transkript", "/api/muaf", "/api/muafiyet-talepleri",
            "/api/hazirlik", "/api/anketler", "/api/anketler/1", "/api/hesaplar", "/api/ucretler", "/api/faturalar", "/api/iliski-kesme"]:
    s, d = istek(yol, token=t)
    kontrol(f"GET {yol}", s == 200 and d)

s, d = istek("/api/materyaller/1/indir", token=t)
kontrol("Materyal indir", s == 200 and b"Hafta" in d)
s, d = istek("/api/materyaller/1/onizle", token=t)
kontrol("Materyal önizle", s == 200 and "icerik" in d)
s, d = istek("/api/program/ics", token=t)
kontrol("Ders programı ICS dışa aktarım", s == 200 and b"BEGIN:VCALENDAR" in d and b"RRULE:FREQ=WEEKLY" in d)

# acil durum
s, d = istek("/api/acil", "POST", {"ad_soyad": "Test Kişi", "yakinlik": "Arkadaş", "telefon": "123"}, t)
kontrol("Geçersiz telefon reddedilir", s == 400)
s, d = istek("/api/acil", "POST", {"ad_soyad": "Test Kişi", "yakinlik": "Arkadaş", "telefon": "0555 111 22 33"}, t)
kontrol("Acil kişi eklenir", s == 200 and any(k["ad_soyad"] == "Test Kişi" for k in d["kisiler"]))
kid = [k for k in d["kisiler"] if k["ad_soyad"] == "Test Kişi"][0]["id"]
s, d = istek(f"/api/acil/{kid}", "DELETE", token=t)
kontrol("Acil kişi silinir", s == 200 and not any(k["id"] == kid for k in d["kisiler"]))

# iban
s, d = istek("/api/hesaplar", "POST", {"banka": "QNB", "iban": "TR00 1234", "hesap_sahibi": "x"}, t)
kontrol("Geçersiz IBAN reddedilir", s == 400)

# ödev + dosya yükleme
s, od = istek("/api/odevler", token=t)
acik = [o for o in od if o["durum"] == "Bekliyor"][0]
s, d = multipart_istek(f"/api/odevler/{acik['id']}/teslim", {"metin": "dosyalı teslim"}, {"dosya": ("rapor.pdf", "application/pdf", b"%PDF-1.4 demo")}, t)
kontrol("Ödev dosya yüklemeli teslim", s == 200 and d.get("dosya_adi") == "rapor.pdf")
s, d = istek(f"/api/odevler/{acik['id']}/dosya", token=t)
kontrol("Ödev dosyası indir", s == 200 and d == b"%PDF-1.4 demo")
s, d = istek(f"/api/odevler/{acik['id']}/teslim", "DELETE", token=t)
kontrol("Ödev geri çek (dosya temizlenir)", s == 200)
s, d = istek(f"/api/odevler/{acik['id']}/dosya", token=t)
kontrol("Geri çekilen ödev dosyası 404", s == 404)
gecmis = [o for o in od if o["suresi_gecti"]][0]
s, d = istek(f"/api/odevler/{gecmis['id']}/teslim", "POST", {"metin": "x"}, t)
kontrol("Süresi geçen ödev reddedilir", s == 400)

# ödeme
s, u = istek("/api/ucretler", token=t)
bekleyen = [x for x in u["ucretler"] if not x["odeme_tarihi"]][0]
s, d = istek(f"/api/ucretler/{bekleyen['id']}/ode", "POST", {"yontem": "Kredi Kartı", "kart_no": "1234 5678 9012 3456", "skt": "12/28", "cvv": "123"}, t)
kontrol("Geçersiz kart reddedilir", s == 400)
s, d = istek(f"/api/ucretler/{bekleyen['id']}/ode", "POST", {"yontem": "Kredi Kartı", "kart_no": "4242 4242 4242 4242", "skt": "12/28", "cvv": "123"}, t)
kontrol("Ödeme alınır + fatura", s == 200 and d["toplam_kalan"] == 0)
s, f = istek("/api/faturalar", token=t)
kontrol("Fatura oluştu", any(x["ucret_id"] == bekleyen["id"] for x in f))

# anket
s, d = istek("/api/anketler/1/cevapla", "POST", {"cevaplar": {"1": 5}}, t)
kontrol("Eksik anket reddedilir", s == 400)
s, d = istek("/api/anketler/1/cevapla", "POST", {"cevaplar": {"1": 5, "2": 4, "3": 5, "4": 3, "5": "Karma", "6": "Güzel"}}, t)
kontrol("Anket gönderilir", s == 200)
s, d = istek("/api/anketler/1/cevapla", "POST", {"cevaplar": {}}, t)
kontrol("Anket ikinci kez gönderilemez", s == 400)

# muafiyet, ilişik kesme
s, d = istek("/api/muafiyet-talepleri", "POST", {"ders_adi": "Test", "kaynak_kurum": "X", "akts": 3, "aciklama": "y"}, t)
kontrol("Muafiyet talebi", s == 200 and d[0]["durum"] == "İnceleniyor")
s, d = istek(f"/api/muafiyet-talepleri/{d[0]['id']}", "DELETE", token=t)
kontrol("Muafiyet talebi geri çekilir", s == 200)
s, d = istek("/api/iliski-kesme", "POST", {"neden": "Mezuniyet"}, t)
kontrol("İlişik kesme başvurusu", s == 200 and len(d["talepler"][0]["adimlar"]) == 5)
s, d2 = istek(f"/api/iliski-kesme/{d['talepler'][0]['id']}", "DELETE", token=t)
kontrol("İlişik kesme iptal", s == 200 and not d2["talepler"])


# personel (akademisyen / yönetici) rol & ders yetkileri
s, _ = istek("/api/personel/ozet", token=t)
kontrol("Öğrenci token'ı personel API'sine giremez (401)", s == 401)
s, pr = istek("/api/personel/giris", "POST", {"kullanici_adi": "hoca", "sifre": "hoca123"})
kontrol("Akademisyen girişi (hoca)", s == 200 and pr.get("rol") == "akademisyen")
pt = pr["token"]
s, _ = istek("/api/ben", token=pt)
kontrol("Personel token'ı öğrenci API'sine giremez (401)", s == 401)

for yol in ["/api/personel/ben", "/api/personel/ozet", "/api/personel/dersler", "/api/personel/notlar",
            "/api/personel/yoklama", "/api/personel/odevler", "/api/personel/materyaller"]:
    s, d = istek(yol, token=pt)
    kontrol(f"Hoca GET {yol}", s == 200 and d is not None)

# hoca sadece kendi dersini (BIL301) görür, idari sayfalara giremez
s, h_ders = istek("/api/personel/dersler", token=pt)
kontrol("Hoca yalnızca kendi dersini görür (BIL301)", s == 200 and len(h_ders) == 1 and h_ders[0]["kod"] == "BIL301")
s, _ = istek("/api/personel/muafiyet", token=pt)
kontrol("Hoca muafiyet ekranına giremez (403)", s == 403)
s, _ = istek("/api/personel/iliski-kesme", token=pt)
kontrol("Hoca ilişik kesme ekranına giremez (403)", s == 403)

# rektör (yönetici) girişi: tüm 6 ders + idari işlemler
s, yr = istek("/api/personel/giris", "POST", {"kullanici_adi": "rektor", "sifre": "rektor123"})
kontrol("Rektör girişi (tam yönetici yetkisi)", s == 200 and yr.get("rol") == "yonetici")
yt = yr["token"]
s, y_ders = istek("/api/personel/dersler", token=yt)
kontrol("Yönetici tüm dersleri görür (6 ders)", s == 200 and len(y_ders) == 6)
baska_ders = [d for d in y_ders if d["kod"] == "BIL305"][0]

# hoca başka hocanın dersine (BIL305) erişemez veya not/yoklama/materyal değiştiremez
s, _ = istek(f"/api/personel/notlar?ders_id={baska_ders['id']}", token=pt)
kontrol("Hoca başka hocanın ders notlarını göremez (403)", s == 403)
s, nd = istek("/api/personel/notlar", token=pt)
ogr1 = nd["ogrenciler"][0]
s, _ = istek("/api/personel/notlar", "PUT", {"ders_id": baska_ders["id"], "notlar": [{"ogrenci_id": ogr1["ogrenci_id"], "vize": 90, "final": 90}]}, pt)
kontrol("Hoca başka hocanın ders notunu değiştiremez (403)", s == 403)
s, _ = istek("/api/personel/yoklama", "POST", {"ders_id": baska_ders["id"], "tarih": "2026-12-17", "saat": 2,
                                               "kayitlar": [{"ogrenci_id": ogr1["ogrenci_id"], "durum": "Katıldı"}]}, pt)
kontrol("Hoca başka hocanın dersine yoklama giremez (403)", s == 403)
s, _ = istek("/api/personel/odevler", "POST", {"ders_id": baska_ders["id"], "baslik": "Yasak", "aciklama": "x", "son_tarih": "2026-12-30", "agirlik": 10}, pt)
kontrol("Hoca başka hocanın dersine ödev ekleyemez (403)", s == 403)

# hoca kendi dersinde not, yoklama, materyal değiştirebilir
s, nd2 = istek("/api/personel/notlar", "PUT", {"ders_id": nd["ders_id"], "notlar": [{"ogrenci_id": ogr1["ogrenci_id"], "vize": 80, "final": 90}]}, pt)
kontrol("Hoca kendi dersinde not girer + otomatik harf (BA)", s == 200 and nd2["ogrenciler"][0]["harf"] == "BA")
s, yd = istek("/api/personel/yoklama", token=pt)
s, yk = istek("/api/personel/yoklama", "POST", {"ders_id": yd["ders_id"], "tarih": "2026-12-17", "saat": 2,
                                                "kayitlar": [{"ogrenci_id": ogr1["ogrenci_id"], "durum": "Katıldı"}]}, pt)
kontrol("Hoca kendi dersinde yoklama kaydeder", s == 200 and yk.get("tamam"))
s, md = multipart_istek("/api/personel/materyaller", {"ders_id": str(nd["ders_id"]), "baslik": "Test PDF Slayt", "tur": "Slayt", "hafta": "14"},
                        {"dosya": ("slayt14.pdf", "application/pdf", b"%PDF-1.4 slayt")}, pt)
kontrol("Hoca kendi dersine dosyalı materyal yükler", s == 200 and md["materyaller"][0]["dosya_adi"] == "slayt14.pdf")
yeni_mid = md["materyaller"][0]["id"]
s, _ = istek(f"/api/personel/materyaller/{yeni_mid}", "DELETE", token=pt)
kontrol("Hoca kendi materyalini siler", s == 200)

# yönetici başka hocanın ders notunu da değiştirebilir + muafiyet & ilişik kesme onaylar
s, yn = istek("/api/personel/notlar", "PUT", {"ders_id": baska_ders["id"], "notlar": [{"ogrenci_id": ogr1["ogrenci_id"], "vize": 85, "final": 95}]}, yt)
kontrol("Yönetici tüm hocaların ders notunu değiştirebilir (AA)", s == 200 and yn["ogrenciler"][0]["harf"] == "AA")
s, mf = istek("/api/personel/muafiyet", token=yt)
bek_mf = [x for x in mf if x["durum"] == "İnceleniyor"][0]
s, mf2 = istek(f"/api/personel/muafiyet/{bek_mf['id']}", "PUT", {"durum": "Onaylandı", "ders_kodu": "SEC999", "cevap": "Uygun."}, yt)
kontrol("Yönetici muafiyet onaylar", s == 200 and any(x["id"] == bek_mf["id"] and x["durum"] == "Onaylandı" for x in mf2))
s, ik = istek("/api/personel/iliski-kesme", token=yt)
if ik:
    adim = [a for a in ik[0]["adimlar"] if a["durum"] == "Bekliyor"][0]
    s, ik2 = istek(f"/api/personel/iliski-kesme/adim/{adim['id']}", "PUT", {"durum": "Onaylandı"}, yt)
    kontrol("Yönetici ilişik kesme adımını onaylar", s == 200)
s, _ = istek("/api/personel/cikis", "POST", token=yt)

# mesajlaşma + kimlik fotoğrafları + sıralama + personel öğrenci detayı
s, ben_d = istek("/api/ben", token=t)
kontrol("Öğrenci kimlik fotoğrafı tanımlı", s == 200 and (ben_d.get("foto") or "").startswith("/avatars/"))
kontrol("Öğrenci sınıf ve bölüm sıralaması hesaplanır", s == 200 and 1 <= ben_d.get("sinif_sira", 0) <= ben_d.get("sinif_toplam", 0) and 1 <= ben_d.get("bolum_sira", 0) <= ben_d.get("bolum_toplam", 0))
s, og_det = istek(f"/api/personel/ogrenci/{ogr1['ogrenci_id']}", token=pt)
kontrol("Hoca öğrenci fotoğrafından öğrenci bilgilerine ulaşır", s == 200 and og_det.get("sinif_sira") and og_det.get("bolum_sira"))
s, foto_svg = istek(ben_d["foto"])
kontrol("Kimlik fotoğrafı SVG dosyası erişilebilir", s == 200 and b"<svg" in foto_svg)
s, ml = istek("/api/mesajlar", token=t)
kontrol("Öğrenci mesaj listesi", s == 200 and len(ml["sohbetler"]) >= 2 and ml["okunmamis"] >= 1)
ilk_pid = ml["kisiler"][0]["id"]
s, ms = istek(f"/api/mesajlar/{ilk_pid}", token=t)
kontrol("Öğrenci sohbet açar (okundu işlenir)", s == 200 and len(ms["mesajlar"]) >= 2)
s, mg = istek("/api/mesajlar", "POST", {"personel_id": ilk_pid, "konu": "Test Konu", "icerik": "Merhaba hocam, test mesajı."}, t)
kontrol("Öğrenci mesaj gönderir", s == 200 and mg["mesajlar"][-1]["icerik"] == "Merhaba hocam, test mesajı.")

# personel mesajlaşma
s, pml = istek("/api/personel/mesajlar", token=pt)
kontrol("Personel mesaj listesi", s == 200 and pml["okunmamis"] >= 1)
s, pmg = istek("/api/personel/mesajlar", "POST", {"ogrenci_id": ogr1["ogrenci_id"], "icerik": "Merhaba, mesajınızı aldım."}, pt)
kontrol("Personel öğrenciye yanıt verir", s == 200 and pmg["mesajlar"][-1]["gonderen_rol"] == "personel")

# ================================================================ YENİ MODÜL TESTLERİ
# 1) Özel harf notu (DV, KP / Kopya) + transkript EN/TR AKTS ve hazırlık bilgisi
s, nd_oz = istek("/api/personel/notlar", "PUT", {"ders_id": nd["ders_id"], "notlar": [
    {"ogrenci_id": nd["ogrenciler"][1]["ogrenci_id"], "vize": "", "final": "", "ozel_harf": "DV"},
    {"ogrenci_id": nd["ogrenciler"][2]["ogrenci_id"], "vize": "0", "final": "0", "ozel_harf": "KP"},
]}, pt)
kontrol("Hoca özel harf notu girebilir (DV & KP)", s == 200 and nd_oz["ogrenciler"][1]["harf"] == "DV" and nd_oz["ogrenciler"][2]["harf"] == "KP")
s, tr_yeni = istek("/api/transkript", token=t)
kontrol("Transkript İngilizce/Türkçe AKTS ve hazırlık durumu döner", s == 200 and tr_yeni.get("hazirlik_basarili") is True and tr_yeni.get("ing_akts", 0) > 0 and tr_yeni.get("tr_akts", 0) > 0)

# 2) Duyuru sistemi (Mail + SMS iletim kaydı + RBAC)
s, _ = istek("/api/personel/duyurular", "POST", {"kapsam": "genel", "baslik": "Yasak", "icerik": "Hoca genel atamaz", "mail_gonder": True, "sms_gonder": True}, pt)
kontrol("Hoca tüm üniversiteye genel duyuru atamaz (403)", s == 403)
s, pd = istek("/api/personel/duyurular", "POST", {"kapsam": "ders", "ders_id": nd["ders_id"], "baslik": "BIL301 Ek Ders", "icerik": "Perşembe 15:00 ek ders.", "mail_gonder": True, "sms_gonder": True}, pt)
kontrol("Hoca kendi dersine Mail+SMS duyuru gönderir", s == 200 and pd["duyurular"][0]["baslik"] == "BIL301 Ek Ders" and len(pd["iletimler"]) >= 2)
s, od = istek("/api/duyurular?okundu=1", token=t)
kontrol("Öğrenci duyuruları, bildirimleri ve Mail/SMS kayıtlarını görür", s == 200 and any(x["baslik"] == "BIL301 Ek Ders" for x in od["duyurular"]) and len(od["iletimler"]) >= 2 and od["okunmamis"] == 0)

# 3) Ders seçimi (kayıt dönemi kapalı -> 403; yönetici açınca çakışma + AKTS + danışman onayı)
s, ds = istek("/api/ders-secimi", token=t)
kontrol("Ders seçimi varsayılan olarak kapalıdır ve katalog döner", s == 200 and ds.get("kayit_acik") is False and len(ds["katalog"]) >= 6 and ds["max_akts"] == 45)
sec304 = [x["id"] for x in ds["katalog"] if x["kod"] == "SEC304"][0]
sec306 = [x["id"] for x in ds["katalog"] if x["kod"] == "SEC306"][0]
uygun_ids = [x["id"] for x in ds["katalog"] if x["kod"] != "SEC306"]
s, _ = istek("/api/ders-secimi", "POST", {"ders_ids": uygun_ids, "gonder": True}, t)
kontrol("Kayıt dönemi kapalıyken ders seçimi reddedilir (403)", s == 403)
s, yr_ds = istek("/api/personel/giris", "POST", {"kullanici_adi": "rektor", "sifre": "rektor123"})
yt_ds = yr_ds["token"]
s, _ = istek("/api/personel/ders-secimi/donem", "PUT", {"kayit_acik": True, "kayit_baslangic": "2027-02-08", "kayit_bitis": "2027-02-14"}, yt_ds)
kontrol("Rektör kayıt dönemini açabilir", s == 200)
s, _ = istek("/api/ders-secimi", "POST", {"ders_ids": [sec304, sec306], "gonder": True}, t)
kontrol("Çakışan saatli dersler reddedilir (400)", s == 400)
s, ds2 = istek("/api/ders-secimi", "POST", {"ders_ids": uygun_ids, "gonder": True}, t)
kontrol("Geçerli ders seçimi danışman onayına gönderilir", s == 200 and ds2["secim"]["durum"] == "Onay Bekliyor")
s, pds_resp = istek("/api/personel/ders-secimi", token=pt)
benim_ds = [x for x in pds_resp["secimler"] if x["ogrenci_no"] == "20230001"][0]
s, pds2 = istek(f"/api/personel/ders-secimi/{benim_ds['id']}", "PUT", {"durum": "Onaylandı", "danisman_notu": "Uygundur."}, pt)
kontrol("Danışman ders seçimini onaylar", s == 200 and any(x["id"] == benim_ds["id"] and x["durum"] == "Onaylandı" for x in pds2["secimler"]))
istek("/api/personel/ders-secimi/donem", "PUT", {"kayit_acik": False, "kayit_baslangic": "2027-02-08", "kayit_bitis": "2027-02-14"}, yt_ds)
istek("/api/personel/cikis", "POST", token=yt_ds)

# 4) Dijital kimlik + Tek kullanımlık QR + Anti-passback + Güvenlik onayı
s, kk = istek("/api/kampus-kimlik", token=t)
kontrol("Dijital kimlik ve tek kullanımlık QR döner", s == 200 and kk["durum"]["aktif_kod"].startswith("EU-20230001-"))
ilk_kod = kk["durum"]["aktif_kod"]
if kk["durum"]["iceride"] == 0:
    s, _ = istek("/api/kampus-kimlik/islem", "POST", {"islem": "Çıkış", "kod": ilk_kod}, t)
    kontrol("Giriş yapmadan çıkış engellenir (409)", s == 409)
    s, kk2 = istek("/api/kampus-kimlik/islem", "POST", {"islem": "Giriş", "kod": ilk_kod}, t)
    kontrol("Kampüs girişi başarılı ve karekod yenilenir", s == 200 and kk2["durum"]["iceride"] == 1 and kk2["durum"]["aktif_kod"] != ilk_kod)
else:
    s, kk2 = istek("/api/kampus-kimlik/islem", "POST", {"islem": "Çıkış", "kod": ilk_kod}, t)
    s, kk2 = istek("/api/kampus-kimlik/islem", "POST", {"islem": "Giriş", "kod": kk2["durum"]["aktif_kod"]}, t)
    kontrol("Kampüs girişi başarılı ve karekod yenilenir", s == 200 and kk2["durum"]["iceride"] == 1)
s, _ = istek("/api/kampus-kimlik/islem", "POST", {"islem": "Çıkış", "kod": ilk_kod}, t)
kontrol("Eski/kullanılmış karekod reddedilir (409)", s == 409)
yeni_kod = kk2["durum"]["aktif_kod"]
s, _ = istek("/api/kampus-kimlik/islem", "POST", {"islem": "Giriş", "kod": yeni_kod}, t)
kontrol("Çıkış yapmadan tekrar giriş engellenir (409)", s == 409)
s, kk4 = istek("/api/kampus-kimlik/islem", "POST", {"islem": "Geçiş", "kod": yeni_kod}, t)
kontrol("Tek kullanımlık turnike geçişi başarılı ve karekod yenilenir", s == 200 and kk4["durum"]["aktif_kod"] != yeni_kod)

# 5) Staj başvurusu + PDF staj defteri yükleme/indirme + onay
s, st_l = istek("/api/stajlar", "POST", {"staj_turu": "Zorunlu Staj II", "kurum": "Ege Ar-Ge", "sehir": "İzmir", "baslangic": "2027-07-05", "bitis": "2027-08-02", "gun_sayisi": 20, "konu": "Backend ve veritabanı geliştirme"}, t)
kontrol("Öğrenci staj başvurusu oluşturur", s == 200 and st_l[0]["kurum"] == "Ege Ar-Ge")
st_id = st_l[0]["id"]
s, st_l2 = multipart_istek(f"/api/stajlar/{st_id}/defter", {}, {"dosya": ("staj_defterim.pdf", "application/pdf", b"%PDF-1.4 staj defteri")}, t)
kontrol("Öğrenci staj defteri PDF yükler", s == 200 and st_l2[0]["defter_adi"] == "staj_defterim.pdf")
s, st_pdf = istek(f"/api/stajlar/{st_id}/defter", token=t)
kontrol("Yüklenen staj defteri indirilebilir", s == 200 and st_pdf.startswith(b"%PDF-1.4"))
s, pst = istek(f"/api/personel/stajlar/{st_id}", "PUT", {"durum": "Onaylandı", "komisyon_notu": "Staj yeri uygundur."}, pt)
kontrol("Danışman staj başvurusunu onaylar", s == 200 and any(x["id"] == st_id and x["durum"] == "Onaylandı" for x in pst))

# 6) Not itirazı (ilk 5 gün kuralı) + hocanın kabul edip puanı otomatik güncellemesi
s, ss = istek("/api/sinav-sonuclari", token=t)
eski_sinav = [sv for dn in ss if not dn["aktif"] for d in dn["dersler"] for sv in d["sinavlar"] if sv["puan"] is not None][0]
s, _ = istek("/api/not-itirazlari", "POST", {"sinav_id": eski_sinav["id"], "talep_turu": "Maddi Hata İtirazı", "aciklama": "Süresi geçmiş sınav"}, t)
kontrol("5 günü geçen sınav notuna itiraz reddedilir (400)", s == 400)
bil301_ders = [d for dn in ss for d in dn["dersler"] if d["kod"] == "BIL301"][0]
bil301_vize = [sv for sv in bil301_ders["sinavlar"] if sv["tur"] == "Vize"][0]
s, it_l = istek("/api/not-itirazlari", "POST", {"sinav_id": bil301_vize["id"], "talep_turu": "Maddi Hata İtirazı", "aciklama": "3. soru puan toplama kontrolü rica ederim."}, t)
kontrol("Öğrenci ilk 5 gün içinde not itiraz talebi açar", s == 200 and it_l[0]["kod"] == "BIL301")
it_id = it_l[0]["id"]
s, pit = istek(f"/api/personel/itirazlar/{it_id}", "PUT", {"durum": "Kabul Edildi", "yeni_puan": 92, "yanit": "Puan 92 olarak düzeltildi."}, pt)
kontrol("Hoca itirazı kabul eder ve puanı günceller", s == 200 and any(x["id"] == it_id and x["yeni_puan"] == 92 for x in pit))

# Tekil bildirim okundu (tüm cihazlarda senkron kalır)
s, b_pre = istek("/api/duyurular", token=t)
okunmamis_b = [b for b in b_pre["bildirimler"] if not b["okundu"]]
if okunmamis_b:
    s, tek_ok = istek(f"/api/bildirimler/{okunmamis_b[0]['id']}/okundu", "POST", {}, t)
    s2, b_post = istek("/api/duyurular", token=t)
    kontrol("Tekil bildirim okununca sunucuda kalıcı okundu işlenir", s == 200 and s2 == 200 and b_post["okunmamis"] == tek_ok["okunmamis"])

# 7) Akademisyen ders analitiği + RBAC
s, an = istek("/api/personel/analitik", token=pt)
kontrol("Hoca kendi dersinin analitiğini görür (dağılım + risk listesi)", s == 200 and an["ders"]["kod"] == "BIL301" and len(an["dagilim"]) == 12)
s, _ = istek(f"/api/personel/analitik?ders_id={baska_ders['id']}", token=pt)
kontrol("Hoca başka hocanın ders analitiğini göremez (403)", s == 403)

# 8) Güvenlik direkt acil geçiş verir; rektör/yönetici yalnızca gün sonu raporunu görür
s, _ = istek("/api/personel/guvenlik", token=pt)
kontrol("Hoca güvenlik ekranına giremez (403)", s == 403)
s, gr = istek("/api/personel/giris", "POST", {"kullanici_adi": "guvenlik", "sifre": "guvenlik123"})
kontrol("Güvenlik görevlisi girişi", s == 200 and gr.get("rol") == "guvenlik")
gt = gr["token"]
s, gv_g = istek("/api/personel/guvenlik", token=gt)
kontrol("Güvenlik yalnızca Ad Soyad ve Öğrenci No görür", s == 200 and gv_g["mod"] == "guvenlik" and len(gv_g["ogrenciler"]) >= 30 and "foto" not in gv_g["ogrenciler"][0])
s, _ = istek(f"/api/personel/ogrenci/{ogr1['ogrenci_id']}", token=gt)
kontrol("Güvenlik detaylı öğrenci özlük bilgisine erişemez (403)", s == 403)
s, gv2 = istek("/api/personel/guvenlik/gecis", "POST", {"ogrenci_id": ogr1["ogrenci_id"], "guvenlik_notu": "Acil sağlık geçişi"}, gt)
kontrol("Güvenlik geçiş izni verir", s == 200 and gv2["hareketler"][0]["guvenlik_onayi"] == 1)
s, _ = istek("/api/personel/cikis", "POST", token=gt)
s, yr2 = istek("/api/personel/giris", "POST", {"kullanici_adi": "rektor", "sifre": "rektor123"})
yt2 = yr2["token"]
s, gv_r = istek("/api/personel/guvenlik", token=yt2)
kontrol("Rektör yalnızca gün sonu raporunu görür (mod=rapor)", s == 200 and gv_r["mod"] == "rapor" and gv_r["gunluk_acil"] >= 1)
s, _ = istek("/api/personel/guvenlik/gecis", "POST", {"ogrenci_id": ogr1["ogrenci_id"], "islem": "Geçiş", "guvenlik_notu": "Rektör deneme"}, yt2)
kontrol("Rektör doğrudan geçiş işlemi yapamaz (403)", s == 403)
s, _ = istek("/api/personel/cikis", "POST", token=yt2)

# 9) Not girişinde ders + sınıf ortalaması + harf notu içeren SMS ve E-posta bildirimi
s, od_not = istek("/api/duyurular", token=t)
not_bild = [b for b in od_not["bildirimler"] if b["tur"] == "not" and "Sınıf Ort:" in b["mesaj"] and "Harf Notu:" in b["mesaj"]]
not_sms = [i for i in od_not["iletimler"] if i["kanal"] == "SMS" and "Not Bildirimi" in i["konu"]]
not_mail = [i for i in od_not["iletimler"] if i["kanal"] == "E-posta" and "Not Bildirimi" in i["konu"]]
kontrol("Not girilince ders, sınıf ortalaması ve harf notlu SMS+E-posta gider", s == 200 and len(not_bild) >= 1 and len(not_sms) >= 1 and len(not_mail) >= 1)

# 10) E-İmzalı Belgeler (önce onay, sonra e-imza) + Rektör girişi + SMTP/SMS ayarları + 15 dk oturum
s, eb = istek("/api/e-imzali-belgeler", token=t)
kontrol("Öğrenci e-imzalı belgelerini listeler", s == 200 and len(eb["belgeler"]) >= 2 and len(eb["turler"]) >= 4)
s, eb2 = istek("/api/e-imzali-belgeler", "POST", {"belge_turu": "Staj Zorunluluk Belgesi (E-İmzalı)", "aciklama": "Yaz stajı başvurusu"}, t)
kontrol("Öğrenci e-imzalı belge talebi oluşturur (Onay Bekliyor)", s == 200 and eb2.get("yeni_id") and eb2["belgeler"][0]["durum"] == "Onay Bekliyor")
s, _ = istek(f"/api/e-imzali-belgeler/{eb2['yeni_id']}", token=t)
kontrol("Onaylanmamış belge henüz imzalı indirilemez (400)", s == 400)
s, _ = istek("/api/personel/belgeler", token=pt)
kontrol("Hoca tüm e-imzalı belgeler paneline giremez (403)", s == 403)
s, rek = istek("/api/personel/giris", "POST", {"kullanici_adi": "rektor", "sifre": "rektor123"})
kontrol("Rektör girişi ve 15 dk oturum süresi döner", s == 200 and rek.get("rol") == "yonetici" and rek.get("oturum_zaman_asimi_dk") == 15)
s, rbel = istek("/api/personel/belgeler", token=rek["token"])
kontrol("Rektör tüm e-imzalı belge taleplerini görür", s == 200 and len(rbel) >= 3)
s, rbel2 = istek(f"/api/personel/belgeler/{eb2['yeni_id']}", "PUT", {"durum": "Onayla"}, rek["token"])
kontrol("Rektör belgeyi onaylar ve e-imzalar", s == 200 and any(x["id"] == eb2["yeni_id"] and x["durum"] == "Geçerli (E-İmzalı)" and x["dogrulama_kodu"].startswith("EIMZA-") for x in rbel2))
s, eb_det = istek(f"/api/e-imzali-belgeler/{eb2['yeni_id']}", token=t)
kontrol("Onay sonrası e-imzalı belge detayı ve 5070 SHA-256 özeti döner", s == 200 and eb_det["belge"]["imza_ozeti"].startswith("SHA256:"))
s, eb_dog = istek(f"/api/e-imzali-belgeler/dogrula?kod={eb_det['belge']['dogrulama_kodu']}")
kontrol("Onaylı e-imzalı belge doğrulama kodu doğrulanır", s == 200 and eb_dog.get("gecerli") is True)
s, ka = istek("/api/personel/kanal-ayarlari", "PUT", {"smtp_host": "", "smtp_port": 587, "smtp_pass": "GizliTest123!", "sms_url": "", "sms_key": "SmsAnahtar99"}, rek["token"])
kontrol("Rektör SMTP/SMS kanal ayarlarını şifreli kaydedebilir", s == 200 and ka.get("tamam") and ka["kanal_durumu"]["smtp_pass_var"] and ka["kanal_durumu"]["sms_key_var"])
s, kt = istek("/api/personel/kanal-test", "POST", {"eposta": "test@eyluluni.edu.tr", "telefon": "05301234567"}, rek["token"])
kontrol("Rektör E-posta ve SMS kanal testi çalıştırabilir", s == 200 and "eposta" in kt["sonuc"] and "sms" in kt["sonuc"])
s, oil = istek("/api/personel/ogrenci-iletisim", token=rek["token"])
kontrol("Rektör tüm öğrencilerin e-posta ve telefon listesini görür", s == 200 and len(oil) >= 30 and "@" in oil[0]["eposta"])
s, oil_u = istek(f"/api/personel/ogrenci-iletisim/{oil[0]['id']}", "PUT", {"eposta": "elif.gercek@eyluluni.edu.tr", "telefon": "0532 111 22 33"}, rek["token"])
kontrol("Rektör öğrenci e-posta ve telefonunu güncelleyebilir", s == 200 and oil_u.get("tamam"))
s, uz = istek("/api/oturum/uzat", "POST", {}, t)
kontrol("Oturum uzatma (keepalive) çalışır", s == 200 and uz.get("oturum_zaman_asimi_dk") == 15)

# 11) Excel/CSV dışa aktarım + Akademik Takvim / Yemekhane / Ring
s, n_csv = istek(f"/api/personel/notlar/disa-aktar?ders_id={nd['ders_id']}", token=pt)
kontrol("Hoca kendi dersinin not listesini CSV dışa aktarır", s == 200 and n_csv.startswith(b"\xef\xbb\xbf") and "Öğrenci No".encode("utf-8") in n_csv)
s, y_csv = istek(f"/api/personel/yoklama/disa-aktar?ders_id={nd['ders_id']}", token=pt)
kontrol("Hoca kendi dersinin yoklama özetini CSV dışa aktarır", s == 200 and y_csv.startswith(b"\xef\xbb\xbf") and "Devamsız".encode("utf-8") in y_csv)
s, _ = istek(f"/api/personel/notlar/disa-aktar?ders_id={baska_ders['id']}", token=pt)
kontrol("Hoca başka dersin not CSV'sini indiremez (403)", s == 403)
s, g_csv = istek("/api/personel/guvenlik/disa-aktar", token=rek["token"])
kontrol("Rektör gün sonu güvenlik raporunu CSV dışa aktarır", s == 200 and g_csv.startswith(b"\xef\xbb\xbf") and "Geçiş Türü".encode("utf-8") in g_csv)
s, ky = istek("/api/kampus-yasam", token=t)
kontrol("Akademik takvim, yemekhane menüsü ve ring saatleri döner", s == 200 and len(ky["takvim"]) >= 8 and len(ky["yemekhane"]) >= 5 and len(ky["ringler"]) >= 4)

# 12) Yemekhane bakiye yükleme & turnike entegrasyonu (tek kullanımlık QR)
s, ym = istek("/api/yemekhane", token=t)
kontrol("Yemekhane bakiyesi ve aktif QR döner", s == 200 and ym["bakiye"] >= 100 and ym["aktif_kod"].startswith("EU-"))
eski_bak, eski_qr = ym["bakiye"], ym["aktif_kod"]
s, ym2 = istek("/api/yemekhane/yukle", "POST", {"tutar": 100}, t)
kontrol("Yemekhane bakiyesine online yükleme yapılır", s == 200 and abs(ym2["bakiye"] - (eski_bak + 100)) < 0.01)
s, ym3 = istek("/api/yemekhane/turnike", "POST", {"kod": eski_qr}, t)
kontrol("Yemekhane turnike geçişi 35 TL düşer ve QR yenilenir", s == 200 and abs(ym3["bakiye"] - (eski_bak + 65)) < 0.01 and ym3["aktif_kod"] != eski_qr)
s, _ = istek("/api/yemekhane/turnike", "POST", {"kod": eski_qr}, t)
kontrol("Yemekhane turnikesinde eski QR reddedilir (409)", s == 409)

# 13) Kampüs Sağlık / Revir & PDR + Sağlık raporu → Devamsızlık otomatik aktarım
s, sg = istek("/api/saglik", token=t)
kontrol("Sağlık randevu ve rapor listesi döner", s == 200 and len(sg["birimler"]) == 3)
s, sg2 = istek("/api/saglik/randevu", "POST", {"birim": "Revir (Genel Muayene)", "tarih": "2026-12-23", "saat": "10:30", "not_": "Kontrol"}, t)
kontrol("Öğrenci revir randevusu alır", s == 200 and any(r["tarih"] == "2026-12-23" for r in sg2["randevular"]))
s, sg3 = multipart_istek("/api/saglik/rapor", {"kurum": "Kampüs Reviri", "baslangic": "2026-12-16", "bitis": "2026-12-17", "aciklama": "İstirahat"},
                         {"dosya": ("rapor.pdf", "application/pdf", b"%PDF-1.4 rapor")}, t)
kontrol("Öğrenci sağlık raporu PDF yükler", s == 200 and sg3["raporlar"][0]["dosya_adi"] == "rapor.pdf")
rap_id = sg3["raporlar"][0]["id"]
s, psg = istek(f"/api/personel/saglik/rapor/{rap_id}", "PUT", {"durum": "Onaylandı"}, rek["token"])
kontrol("Rektör sağlık raporunu onaylar ve yoklamaya otomatik Raporlu aktarır", s == 200 and any(x["id"] == rap_id and x["durum"] == "Onaylandı" and x["aktarilan_ders"] >= 1 for x in psg["raporlar"]))

# 14) Engelsiz Kampüs & Acil Yardım (SOS) + Güvenlik müdahalesi + Rektör Gün Sonu Raporu
s, es = istek("/api/engelsiz-sos", token=t)
kontrol("Engelsiz kampüs rotaları ve SOS konumları döner", s == 200 and len(es["rotalar"]) >= 4 and len(es["konumlar"]) >= 5)
s, es2 = istek("/api/sos", "POST", {"konum": "Merkez Kütüphane", "aciklama": "Acil destek talebi"}, t)
kontrol("Öğrenci tek tuşla SOS çağrısı gönderir", s == 200 and es2["cagrilar"][0]["durum"] == "Aktif")
sos_id = es2["cagrilar"][0]["id"]
s, gr_s = istek("/api/personel/giris", "POST", {"kullanici_adi": "guvenlik", "sifre": "guvenlik123"})
gt_s = gr_s["token"]
s, g_sos = istek(f"/api/personel/guvenlik/sos/{sos_id}", "PUT", {"durum": "Müdahale Edildi", "mudahale_notu": "Ekip ulaştı"}, gt_s)
kontrol("Güvenlik SOS çağrısına müdahale eder", s == 200 and any(x["id"] == sos_id and x["durum"] == "Müdahale Edildi" for x in g_sos["sos_cagrilari"]))
istek("/api/personel/cikis", "POST", token=gt_s)
s, r_gun = istek("/api/personel/guvenlik", token=rek["token"])
kontrol("Rektör gün sonu raporunda SOS çağrısı görünür", s == 200 and len(r_gun.get("gunluk_sos") or []) >= 1)

s, _ = istek("/api/personel/cikis", "POST", token=rek["token"])

s, _ = istek("/api/personel/cikis", "POST", token=pt)
s, _ = istek("/api/personel/ben", token=pt)
kontrol("Personel çıkışından sonra token geçersiz", s == 401)

s, _ = istek("/api/cikis", "POST", token=t)
s, _ = istek("/api/ben", token=t)
kontrol("Çıkıştan sonra token geçersiz", s == 401)
print("\nHATA:", hatalar)
sys.exit(1 if hatalar else 0)
