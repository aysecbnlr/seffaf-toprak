"""
Şeffaf Toprak - Temel İş Mantığı Modülü (logic.py)

Bu modül; JSON dosyalarından veri okuma, ürün odaklı akıllı bölge
filtrelemesi yapma, soğuk zincir gereksinimini belirleme ve uygun
distribütörleri eşleştirme fonksiyonlarını içerir.

Programlamaya Giriş dersi kapsamında temel Python yapıları
(fonksiyonlar, sözlükler, listeler, döngüler ve koşullu ifadeler)
kullanılarak sade ve anlaşılır şekilde yazılmıştır.
"""

import json
import math
import os
from datetime import datetime


# Kullanıcının seçebileceği şehirlerin listesi (varsayılan ilk eleman: Sakarya)
SEHIRLER = [
    "Sakarya",
    "İstanbul",
    "Kocaeli",
    "Bursa",
    "Ankara",
    "İzmir",
    "Antalya",
    "Mersin",
    "Aydın",
    "Balıkesir",
    "Trabzon",
]

# Şehirlerin merkez enlem ve boylam koordinatları (harita odaklama ve mesafe hesabı için)
SEHIR_KOORDINATLARI = {
    "Sakarya": [40.7569, 30.3783],
    "İstanbul": [41.0082, 28.9784],
    "Kocaeli": [40.8533, 29.8815],
    "Bursa": [40.1885, 29.0610],
    "Ankara": [39.9334, 32.8597],
    "İzmir": [38.4237, 27.1428],
    "Antalya": [36.8969, 30.7133],
    "Mersin": [36.8121, 34.6415],
    "Aydın": [37.8560, 27.8416],
    "Balıkesir": [39.6484, 27.8826],
    "Trabzon": [41.0027, 39.7168],
}

# Sol paneldeki çok katmanlı kategori ve ürün seçenekleri
KATEGORI_URUNLERI = {
    "Et": [
        "Dana Eti",
        "İnek Eti",
        "Koyun Eti",
        "Kuzu Eti",
        "Keçi Eti",
        "Köy Tavuğu",
    ],
    "Süt": [
        "İnek Sütü",
        "Manda Sütü",
        "Koyun Sütü",
        "Keçi Sütü",
    ],
    "Süt Ürünleri": [
        "Tereyağı",
        "Kaymak",
        "Köy Peyniri",
        "Kaşar",
        "Lor",
        "Yoğurt",
    ],
    "Sebze": [
        "Domates",
        "Salatalık",
        "Biber",
        "Patlıcan",
        "Patates",
        "Soğan",
        "Yeşillikler",
    ],
    "Meyve": [
        "Portakal",
        "Limon",
        "Elma",
        "Armut",
        "Çilek",
        "İncir",
        "Üzüm",
        "Ceviz",
        "Fındık",
    ],
}

# Soğuk zincir (+4°C / -18°C) gerektiren hassas gıda kategorileri
SOGUK_ZINCIR_KATEGORILERI = ["Et", "Süt", "Süt Ürünleri"]


def json_veri_yukle(dosya_adi):
    """
    data/ klasöründeki belirtilen JSON dosyasını okur ve Python listesi olarak döndürür.
    """
    # Bu dosyanın bulunduğu klasörün tam yolunu buluruz (her bilgisayarda sorunsuz çalışması için)
    temel_klasor = os.path.dirname(os.path.abspath(__file__))
    dosya_yolu = os.path.join(temel_klasor, "data", dosya_adi)

    with open(dosya_yolu, "r", encoding="utf-8") as dosya:
        veriler = json.load(dosya)

    return veriler


def ciftlikleri_getir():
    """
    ciftlikler.json dosyasındaki tüm çiftlik sözlüklerini liste olarak getirir.
    """
    return json_veri_yukle("ciftlikler.json")


def distributorleri_getir():
    """
    distributorler.json dosyasındaki tüm distribütör sözlüklerini liste olarak getirir.
    """
    return json_veri_yukle("distributorler.json")


def soguk_zincir_urunlerini_al():
    """
    Et, Süt ve Süt Ürünleri kategorilerindeki tüm ürünleri tek bir listede toplar.
    """
    hassas_urunler = []

    for kategori in SOGUK_ZINCIR_KATEGORILERI:
        if kategori in KATEGORI_URUNLERI:
            for urun in KATEGORI_URUNLERI[kategori]:
                hassas_urunler.append(urun)

    return hassas_urunler


def soguk_zincir_gerekli_mi(secilen_urunler, ciftlik_urunleri=None):
    """
    Seçilen ürünler arasında Et, Süt veya Süt Ürünleri varsa True döndürür.
    Kullanıcı henüz hiç ürün seçmediyse, çiftliğin kendi ürünlerine bakarak karar verir.
    """
    hassas_urunler = soguk_zincir_urunlerini_al()

    # Öncelik: Kullanıcının filtrede işaretlediği ürünler
    if len(secilen_urunler) > 0:
        for urun in secilen_urunler:
            if urun in hassas_urunler:
                return True
        return False

    # Kullanıcı henüz filtre seçmediyse çiftliğin ürettiği ürünleri kontrol et
    if ciftlik_urunleri is not None:
        for urun in ciftlik_urunleri:
            if urun in hassas_urunler:
                return True

    return False


def akilli_ciftlik_filtrele(ciftlikler, kullanici_sehri, secilen_urunler):
    """
    Ürün odaklı akıllı bölge mantığını uygular:
    1. Hiç ürün seçilmemişse, öncelikle kullanıcının şehrindeki çiftlikleri getirir.
       (Eğer şehirde kayıtlı çiftlik yoksa Türkiye genelini listeler.)
    2. Ürünler seçilmişse, her ürün için önce kullanıcının şehrinde arama yapar.
    3. Şehirde bulunmayan ürünler için ekranı boş bırakmaz; o ürünü üreten
       diğer şehirlerdeki çiftlikleri otomatik olarak listeye ekler ve bilgi mesajı döner.
    """
    # Durum 1: Kullanıcı henüz herhangi bir ürün kutucuğu işaretlememişse
    if len(secilen_urunler) == 0:
        yerel_ciftlikler = []
        for ciftlik in ciftlikler:
            if ciftlik["sehir"] == kullanici_sehri:
                yerel_ciftlikler.append(ciftlik)

        if len(yerel_ciftlikler) > 0:
            return {
                "ciftlikler": yerel_ciftlikler,
                "bolge_disi_var_mi": False,
                "sehirde_olmayan_urunler": [],
                "bilgi_mesaji": "",
            }
        else:
            # Örneğin İstanbul, Ankara veya İzmir seçiliyse tüm üretici bölgeleri göster
            return {
                "ciftlikler": ciftlikler,
                "bolge_disi_var_mi": True,
                "sehirde_olmayan_urunler": [],
                "bilgi_mesaji": (
                    f"{kullanici_sehri} ilinde kayıtlı yerel çiftlik bulunamadı; "
                    "Türkiye genelindeki üretici bölgeler listeleniyor."
                ),
            }

    # Durum 2: Kullanıcı en az bir ürün seçtiyse
    yerel_eslesenler = []
    bolgesel_eslesenler = []
    sehirde_olmayan_urunler = []
    eklenen_idler = []  # Aynı çiftliği iki kere listeye eklememek için ID takibi

    for urun in secilen_urunler:
        # Adım A: Önce kullanıcının kendi şehrinde bu ürünü üreten çiftlikleri ara
        bu_urunun_yerel_ciftlikleri = []
        for ciftlik in ciftlikler:
            if ciftlik["sehir"] == kullanici_sehri and urun in ciftlik["urunler"]:
                bu_urunun_yerel_ciftlikleri.append(ciftlik)

        # Şehirde bulunduysa yerel listeye ekle
        if len(bu_urunun_yerel_ciftlikleri) > 0:
            for ciftlik in bu_urunun_yerel_ciftlikleri:
                if ciftlik["id"] not in eklenen_idler:
                    yerel_eslesenler.append(ciftlik)
                    eklenen_idler.append(ciftlik["id"])
        else:
            # Adım B: Kullanıcının şehrinde bu ürün yoksa üretici bölgelere yönel
            sehirde_olmayan_urunler.append(urun)
            for ciftlik in ciftlikler:
                if urun in ciftlik["urunler"]:
                    if ciftlik["id"] not in eklenen_idler:
                        bolgesel_eslesenler.append(ciftlik)
                        eklenen_idler.append(ciftlik["id"])

    # Önce yerel çiftlikler, ardından üretici bölgelerdeki çiftlikler sıralanır
    sonuc_listesi = yerel_eslesenler + bolgesel_eslesenler

    if len(sehirde_olmayan_urunler) > 0:
        bolge_disi_var_mi = True
        bilgi_mesaji = (
            "Seçtiğiniz ürün şehrinizde bulunamadı, "
            "üretici bölgelerdeki çiftlikler listeleniyor."
        )
    else:
        bolge_disi_var_mi = False
        bilgi_mesaji = ""

    return {
        "ciftlikler": sonuc_listesi,
        "bolge_disi_var_mi": bolge_disi_var_mi,
        "sehirde_olmayan_urunler": sehirde_olmayan_urunler,
        "bilgi_mesaji": bilgi_mesaji,
    }


def uygun_distributorleri_bul(distributorler, ciftlik_sehri, kullanici_sehri, soguk_zincir_sarti):
    """
    Seçilen çiftliğin şehri ile kullanıcının şehri arasında dağıtım yapan
    distribütörleri bulur.

    Eğer soguk_zincir_sarti True ise sadece soğuk zincir desteği olan
    distribütörleri listeler ve gıda güvenliği nedeniyle elenen sayısını da döndürür.
    """
    uygun_olanlar = []
    elenen_sayisi = 0

    for dist in distributorler:
        aktif_sehirler = dist["aktif_sehirler"]

        # Hem çiftlik şehri hem de kullanıcı şehri distribütörün ağında olmalı
        rota_uygun_mu = (ciftlik_sehri in aktif_sehirler) and (kullanici_sehri in aktif_sehirler)

        if rota_uygun_mu:
            # Soğuk zincir gerekiyorsa ama distribütörde yoksa ele
            if soguk_zincir_sarti and not dist["soguk_zincir"]:
                elenen_sayisi = elenen_sayisi + 1
            else:
                uygun_olanlar.append(dist)

    return uygun_olanlar, elenen_sayisi


def google_harita_linki_olustur(enlem, boylam):
    """
    Verilen enlem ve boylam bilgisine göre Google Haritalar yol tarifi bağlantısı üretir.
    """
    return f"https://www.google.com/maps/dir/?api=1&destination={enlem},{boylam}"


def kus_ucusu_mesafe_hesapla(enlem1, boylam1, enlem2, boylam2):
    """
    İki coğrafi nokta arasındaki yaklaşık kuş uçuşu mesafeyi (kilometre) hesaplar.
    Haversine formülü kullanılır.
    """
    dunya_yaricapi_km = 6371.0

    lat1 = math.radians(enlem1)
    lon1 = math.radians(boylam1)
    lat2 = math.radians(enlem2)
    lon2 = math.radians(boylam2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    mesafe = dunya_yaricapi_km * c
    return round(mesafe, 1)


# Tüm 32 ürün için örnek birim fiyat ve ölçü birimi sözlüğü
URUN_FIYATLARI = {
    # Et ürünleri
    "Dana Eti": {"fiyat": 540, "birim": "kg"},
    "İnek Eti": {"fiyat": 490, "birim": "kg"},
    "Koyun Eti": {"fiyat": 510, "birim": "kg"},
    "Kuzu Eti": {"fiyat": 590, "birim": "kg"},
    "Keçi Eti": {"fiyat": 560, "birim": "kg"},
    "Köy Tavuğu": {"fiyat": 240, "birim": "kg"},
    # Süt ürünleri (çiğ süt)
    "İnek Sütü": {"fiyat": 42, "birim": "lt"},
    "Manda Sütü": {"fiyat": 78, "birim": "lt"},
    "Koyun Sütü": {"fiyat": 70, "birim": "lt"},
    "Keçi Sütü": {"fiyat": 68, "birim": "lt"},
    # İşlenmiş süt ürünleri
    "Tereyağı": {"fiyat": 420, "birim": "kg"},
    "Kaymak": {"fiyat": 390, "birim": "kg"},
    "Köy Peyniri": {"fiyat": 280, "birim": "kg"},
    "Kaşar": {"fiyat": 360, "birim": "kg"},
    "Lor": {"fiyat": 160, "birim": "kg"},
    "Yoğurt": {"fiyat": 95, "birim": "kg"},
    # Sebzeler
    "Domates": {"fiyat": 55, "birim": "kg"},
    "Salatalık": {"fiyat": 48, "birim": "kg"},
    "Biber": {"fiyat": 65, "birim": "kg"},
    "Patlıcan": {"fiyat": 58, "birim": "kg"},
    "Patates": {"fiyat": 30, "birim": "kg"},
    "Soğan": {"fiyat": 28, "birim": "kg"},
    "Yeşillikler": {"fiyat": 35, "birim": "demet"},
    # Meyveler ve kuruyemişler
    "Portakal": {"fiyat": 45, "birim": "kg"},
    "Limon": {"fiyat": 42, "birim": "kg"},
    "Elma": {"fiyat": 50, "birim": "kg"},
    "Armut": {"fiyat": 62, "birim": "kg"},
    "Çilek": {"fiyat": 115, "birim": "kg"},
    "İncir": {"fiyat": 240, "birim": "kg"},
    "Üzüm": {"fiyat": 85, "birim": "kg"},
    "Ceviz": {"fiyat": 260, "birim": "kg"},
    "Fındık": {"fiyat": 290, "birim": "kg"},
}


def urun_fiyati_getir(urun_adi):
    """
    Verilen ürün adına ait birim fiyat ve ölçü birimi bilgisini döndürür.
    """
    if urun_adi in URUN_FIYATLARI:
        return URUN_FIYATLARI[urun_adi]
    return {"fiyat": 120, "birim": "kg"}


def ucret_metnini_sayiya_cevir(ucret_metni):
    """
    '75 TL' gibi bir ücret metninden sadece rakamları okuyup tam sayıya çevirir.
    """
    rakamlar = ""
    for karakter in str(ucret_metni):
        if karakter.isdigit():
            rakamlar = rakamlar + karakter

    if len(rakamlar) == 0:
        return 0
    return int(rakamlar)


def siparis_tutari_hesapla(sepet_kalemleri, teslimat_tipi, secili_distributor=None):
    """
    Sepetteki ürünlerin ara toplamını, seçilen teslimat yöntemine göre
    taşıma ücretini ve genel toplamı hesaplar.
    """
    urun_toplami = 0
    for kalem in sepet_kalemleri:
        urun_toplami = urun_toplami + (kalem["birim_fiyat"] * kalem["adet"])

    if teslimat_tipi == "distributor" and secili_distributor is not None:
        teslimat_ucreti = ucret_metnini_sayiya_cevir(
            secili_distributor.get("tahmini_ucret", "75 TL")
        )
    else:
        teslimat_ucreti = 0

    genel_toplam = urun_toplami + teslimat_ucreti

    return {
        "urun_toplami": urun_toplami,
        "dagitici_payi": 0,
        "teslimat_ucreti": teslimat_ucreti,
        "genel_toplam": genel_toplam,
    }


def sepet_icin_uygun_distributorleri_bul(distributorler, sepet_kalemleri, kullanici_sehri):
    """
    Sepetteki tüm ürünlerin çiftlik şehirlerini ve kullanıcının şehrini kapsayan,
    gerekli ise soğuk zincir desteğine sahip distribütörleri filtreler.
    """
    urun_adlari = []
    ciftlik_sehirleri = []
    for kalem in sepet_kalemleri:
        urun_adlari.append(kalem["urun"])
        if kalem["ciftlik_sehir"] not in ciftlik_sehirleri:
            ciftlik_sehirleri.append(kalem["ciftlik_sehir"])

    soguk_sart = soguk_zincir_gerekli_mi(urun_adlari)
    uygun_olanlar = []

    for dist in distributorler:
        aktif_sehirler = dist["aktif_sehirler"]
        # Kullanıcının şehri mutlaka aktif ağda olmalı
        if kullanici_sehri not in aktif_sehirler:
            continue

        # Sepetteki ürünlerin bulunduğu tüm çiftlik şehirlerine ulaşabilmeli
        tum_sehirler_uygun = True
        for c_sehir in ciftlik_sehirleri:
            if c_sehir not in aktif_sehirler:
                tum_sehirler_uygun = False
                break

        if not tum_sehirler_uygun:
            continue

        # Soğuk zincir gerekiyorsa yalnızca soğuk zincirli araçları al
        if soguk_sart and not dist["soguk_zincir"]:
            continue

        uygun_olanlar.append(dist)

    return uygun_olanlar, soguk_sart


def yeni_ciftlik_sozlugu_olustur(
    mevcut_ciftlikler,
    ad,
    sehir,
    ilce,
    uretim_yontemi,
    urunler,
    acik_adres,
    telefon,
    hikaye,
):
    """
    Üretici kayıt formundan gelen bilgilerle ciftlikler.json yapısına uyumlu
    yeni bir çiftlik sözlüğü oluşturur.
    """
    en_yuksek_id = 0
    for ciftlik in mevcut_ciftlikler:
        if ciftlik["id"] > en_yuksek_id:
            en_yuksek_id = ciftlik["id"]

    yeni_id = en_yuksek_id + 1

    # Şehir merkezine göre küçük bir koordinat farkı vererek pinlerin üst üste binmesini önle
    merkez = SEHIR_KOORDINATLARI.get(sehir, [39.0, 35.0])
    sapma = (yeni_id % 5 + 1) * 0.025
    enlem = round(merkez[0] + sapma, 4)
    boylam = round(merkez[1] - sapma, 4)

    ilk_urunler = ", ".join(urunler[:2]) if len(urunler) > 0 else "Doğal Köy Ürünleri"

    return {
        "id": yeni_id,
        "ad": ad.strip(),
        "sehir": sehir,
        "ilce": ilce.strip(),
        "enlem": enlem,
        "boylam": boylam,
        "hikaye": hikaye.strip(),
        "uretim_yontemi": uretim_yontemi.strip(),
        "urunler": list(urunler),
        "acik_adres": acik_adres.strip(),
        "ziyaret_saatleri": "Hafta içi ve Cumartesi: 09:00 - 18:00",
        "telefon": telefon.strip(),
        "gorsel": "https://images.unsplash.com/photo-1500595046743-cd271d694d30?auto=format&fit=crop&w=800&q=80",
        "puan": 5.0,
        "kategori_ozeti": ilk_urunler,
        "yorumlar": [],
    }


def ciftlik_yorum_ozeti_hesapla(ciftlik):
    """
    Seçili çiftliğe ait müşteri yorumlarını okur, toplam yorum sayısını
    ve ortalama yıldız puanını hesaplayarak sözlük halinde döndürür.
    """
    yorumlar = ciftlik.get("yorumlar", [])
    if not isinstance(yorumlar, list):
        yorumlar = []

    yorum_sayisi = len(yorumlar)
    if yorum_sayisi == 0:
        return {
            "yorumlar": [],
            "yorum_sayisi": 0,
            "ortalama_puan": 0.0,
        }

    puan_toplami = 0
    for y in yorumlar:
        puan_toplami = puan_toplami + float(y.get("puan", 5))

    ortalama_puan = round(puan_toplami / yorum_sayisi, 1)
    return {
        "yorumlar": yorumlar,
        "yorum_sayisi": yorum_sayisi,
        "ortalama_puan": ortalama_puan,
    }


def yeni_distributor_sozlugu_olustur(
    mevcut_distributorler,
    ad,
    aktif_sehirler,
    ulasabildigi_koyler,
    soguk_zincir,
    teslimat_gunleri,
    tahmini_ucret_tl,
    hizmet_payi_yuzde,
    arac_tipi,
    telefon,
):
    """
    Dağıtıcı kayıt formundan gelen bilgilerle distributorler.json yapısına uyumlu
    yeni bir distribütör sözlüğü oluşturur.
    """
    en_yuksek_id = 0
    for dist in mevcut_distributorler:
        if dist["id"] > en_yuksek_id:
            en_yuksek_id = dist["id"]

    yeni_id = en_yuksek_id + 1

    return {
        "id": yeni_id,
        "ad": ad.strip(),
        "aktif_sehirler": list(aktif_sehirler),
        "satis_sehirleri": list(aktif_sehirler),
        "ulasabildigi_koyler": list(ulasabildigi_koyler),
        "tedarik_koyleri": list(ulasabildigi_koyler),
        "soguk_zincir": bool(soguk_zincir),
        "teslimat_gunleri": teslimat_gunleri.strip(),
        "tahmini_ucret": f"{int(tahmini_ucret_tl)} ₺",
        "hizmet_payi_yuzde": int(hizmet_payi_yuzde),
        "arac_tipi": arac_tipi.strip(),
        "tedarik_modeli": "Köyden Bizzat Tedarik • Doğrudan Müşteriye Satış",
        "telefon": telefon.strip(),
    }


def bildirimleri_getir():
    """
    data/bildirimler.json dosyasındaki tüm bildirim kayıtlarını okur.
    Dosya henüz yoksa boş liste döndürür.
    """
    temel_klasor = os.path.dirname(os.path.abspath(__file__))
    dosya_yolu = os.path.join(temel_klasor, "data", "bildirimler.json")

    if not os.path.exists(dosya_yolu):
        return []

    with open(dosya_yolu, "r", encoding="utf-8") as dosya:
        veriler = json.load(dosya)

    return veriler


def bildirimleri_kaydet(bildirimler):
    """
    Güncel bildirim listesini data/bildirimler.json dosyasına kalıcı olarak yazar.
    """
    temel_klasor = os.path.dirname(os.path.abspath(__file__))
    dosya_yolu = os.path.join(temel_klasor, "data", "bildirimler.json")

    with open(dosya_yolu, "w", encoding="utf-8") as dosya:
        json.dump(bildirimler, dosya, ensure_ascii=False, indent=2)


def akilli_bildirim_yonlendir(
    sepet_kalemleri,
    teslimat_tipi,
    siparis_no,
    musteri_adi,
    musteri_telefon,
    toplam_tutar,
    gelme_tarihi_saati="",
    teslimat_adresi="",
    secili_distributor=None,
):
    """
    Akıllı Bildirim Yönlendirme Kuralı:
    - teslimat_tipi == 'yerinden' ise bildirim doğrudan ilgili Üreticiye (çiftliğe) gider.
    - teslimat_tipi == 'distributor' ise bildirim ürünün alınacağı çiftlik bilgisiyle
      birlikte seçilen Distribütöre gider.
    """
    mevcut_bildirimler = bildirimleri_getir()
    en_yuksek_id = 0
    for b in mevcut_bildirimler:
        if b["id"] > en_yuksek_id:
            en_yuksek_id = b["id"]

    tarih_damgasi = datetime.now().strftime("%d.%m.%Y %H:%M")
    yeni_eklenenler = []

    if teslimat_tipi == "yerinden":
        # Sepette birden fazla çiftlik varsa her üreticiye kendi ürünlerinin bildirimi gider
        ciftlik_gruplari = {}
        for kalem in sepet_kalemleri:
            c_ad = kalem["ciftlik_ad"]
            if c_ad not in ciftlik_gruplari:
                ciftlik_gruplari[c_ad] = {
                    "bilgi": f"{c_ad} ({kalem['ciftlik_ilce']}, {kalem['ciftlik_sehir']})",
                    "urunler": [],
                    "ara_toplam": 0,
                }
            birim_etiket = "L" if kalem["birim"] == "lt" else kalem["birim"]
            ciftlik_gruplari[c_ad]["urunler"].append(
                f"{kalem['adet']} {birim_etiket} {kalem['urun']}"
            )
            ciftlik_gruplari[c_ad]["ara_toplam"] = (
                ciftlik_gruplari[c_ad]["ara_toplam"]
                + (kalem["birim_fiyat"] * kalem["adet"])
            )

        for c_ad, grup in ciftlik_gruplari.items():
            en_yuksek_id = en_yuksek_id + 1
            yeni_bildirim = {
                "id": en_yuksek_id,
                "siparis_no": siparis_no,
                "tarih_damgasi": tarih_damgasi,
                "alici_tipi": "uretici",
                "alici_adi": c_ad,
                "musteri_adi": musteri_adi.strip(),
                "musteri_telefon": musteri_telefon.strip(),
                "urunler": grup["urunler"],
                "kaynak_ciftlikler": [grup["bilgi"]],
                "tedarik_listesi": [f"{grup['bilgi']}: {', '.join(grup['urunler'])}"],
                "uretici_tutari": grup["ara_toplam"],
                "dagitici_farki": 0,
                "toplam_tutar": grup["ara_toplam"],
                "gelme_tarihi_saati": gelme_tarihi_saati,
                "teslimat_adresi": "",
                "okundu": False,
            }
            mevcut_bildirimler.append(yeni_bildirim)
            yeni_eklenenler.append(yeni_bildirim)

    elif teslimat_tipi == "distributor" and secili_distributor is not None:
        urun_listesi = []
        kaynak_ciftlikler = []
        tedarik_gruplari = {}
        uretici_tutari = 0

        for kalem in sepet_kalemleri:
            birim_etiket = "L" if kalem["birim"] == "lt" else kalem["birim"]
            urun_ifadesi = f"{kalem['adet']} {birim_etiket} {kalem['urun']}"
            urun_listesi.append(f"{urun_ifadesi} ({kalem['ciftlik_ad']})")
            ciftlik_konum = f"{kalem['ciftlik_ad']} ({kalem['ciftlik_ilce']} / {kalem['ciftlik_sehir']})"

            if ciftlik_konum not in kaynak_ciftlikler:
                kaynak_ciftlikler.append(ciftlik_konum)
            if ciftlik_konum not in tedarik_gruplari:
                tedarik_gruplari[ciftlik_konum] = []
            tedarik_gruplari[ciftlik_konum].append(urun_ifadesi)

            uretici_tutari = uretici_tutari + (kalem["birim_fiyat"] * kalem["adet"])

        tedarik_listesi = []
        for c_konum, c_urunler in tedarik_gruplari.items():
            tedarik_listesi.append(f"{c_konum} üreticisinden: {', '.join(c_urunler)}")

        dagitici_farki = toplam_tutar - uretici_tutari
        if dagitici_farki < 0:
            dagitici_farki = 0

        en_yuksek_id = en_yuksek_id + 1
        yeni_bildirim = {
            "id": en_yuksek_id,
            "siparis_no": siparis_no,
            "tarih_damgasi": tarih_damgasi,
            "alici_tipi": "distributor",
            "alici_adi": secili_distributor["ad"],
            "musteri_adi": musteri_adi.strip(),
            "musteri_telefon": musteri_telefon.strip(),
            "urunler": urun_listesi,
            "kaynak_ciftlikler": kaynak_ciftlikler,
            "tedarik_listesi": tedarik_listesi,
            "uretici_tutari": uretici_tutari,
            "dagitici_farki": dagitici_farki,
            "toplam_tutar": toplam_tutar,
            "gelme_tarihi_saati": "",
            "teslimat_adresi": teslimat_adresi.strip(),
            "okundu": False,
        }
        mevcut_bildirimler.append(yeni_bildirim)
        yeni_eklenenler.append(yeni_bildirim)

    bildirimleri_kaydet(mevcut_bildirimler)
    return yeni_eklenenler, mevcut_bildirimler


def bildirimi_okundu_isaretle(bildirim_id):
    """
    Belirtilen ID'ye sahip bildirimi okundu (onaylandı) olarak işaretler
    ve güncellenmiş listeyi data/bildirimler.json dosyasına kaydeder.
    """
    bildirimler = bildirimleri_getir()
    for bildirim in bildirimler:
        if bildirim["id"] == bildirim_id:
            bildirim["okundu"] = True
            break

    bildirimleri_kaydet(bildirimler)
    return bildirimler


def okunmamis_bildirim_sayisi(bildirimler):
    """
    Henüz okunmamış (okundu == False) bildirimlerin sayısını döndürür.
    """
    sayac = 0
    for bildirim in bildirimler:
        if not bildirim.get("okundu", False):
            sayac = sayac + 1
    return sayac


def kullaniciya_ozel_bildirimleri_getir(bildirimler, user_role, aktif_kullanici_adi):
    """
    Rol tabanlı bildirim gizliliği kuralı:
    - Müşteri modunda ('musteri') hiçbir bildirim dönmez (boş liste).
    - Üretici modunda ('uretici') sadece giriş yapan çiftliğe ait yerinden alım bildirimleri döner.
    - Dağıtıcı modunda ('dagitici') sadece giriş yapan dağıtıcıya ait tedarik ve satış siparişleri döner.
    """
    if user_role == "musteri" or aktif_kullanici_adi == "":
        return []

    hedef_tip = "uretici" if user_role == "uretici" else "distributor"
    ozel_liste = []

    for bildirim in bildirimler:
        if (
            bildirim.get("alici_tipi") == hedef_tip
            and bildirim.get("alici_adi") == aktif_kullanici_adi
        ):
            ozel_liste.append(bildirim)

    return ozel_liste
