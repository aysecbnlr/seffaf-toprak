# Şeffaf Toprak — Doğal ve Güvenilir Üretici Ağı

**Sakarya Üniversitesi — Programlamaya Giriş Dersi Proje Ödevi**

Doğal üretim yapan küçük köy çiftçileri, bu köylerden bizzat ürün tedarik edip uzaktaki tüketicilere ulaştıran yerel dağıtıcılar ve temiz gıda arayan tüketiciler için tamamen **Python**, **Streamlit** ve **Folium** altyapısıyla geliştirilmiş harita tabanlı üretici ve yerel tedarik platformu.

## Öğrenci ve Ders Bilgileri

* **Ders:** Programlamaya Giriş
* **Ad Soyad:** Ayşe Çobanlar
* **Öğrenci No:** B254400012

---

## Projenin Amacı

Günümüzde tüketiciler tükettikleri et, süt, peynir, sebze ve meyvelerin gerçekten hangi köyde ve hangi yöntemlerle üretildiğini bilmek istemektedir. Küçük ölçekli köy çiftçileri ise ürünlerini kendi bölgeleri dışındaki tüketicilere ulaştırmakta zorlanmaktadır.

**Şeffaf Toprak**, üreticileri, yerel köy dağıtıcılarını ve tüketicileri şeffaf bir dijital harita üzerinde buluşturarak:
1. Tüketicinin kendi şehrindeki doğal üreticileri kolayca keşfetmesini,
2. Şehirde yetişmeyen ürünlerde ekranı boş bırakmak yerine otomatik olarak Türkiye'deki üretici bölgelere yönlendirmesini,
3. Et, süt ve süt ürünleri gibi hassas gıdalar için yalnızca **soğuk zincir** (`soguk_zincir: true`) muhafazasına sahip yerel dağıtıcıları eşleştirmesini sağlar.

---

## Öne Çıkan Özellikler

* **Konum Bazlı Başlangıç ve Çok Katmanlı Akıllı Filtreleme:** Sol paneldeki **Konumun** seçicisinden şehir seçilir (Varsayılan: **Sakarya**). Açılır-kapanır (`st.expander`) 5 ana kategori (**Et, Süt, Süt Ürünleri, Sebze, Meyve**) altında 32 farklı ürün çoklu seçim kutucuklarıyla filtrelenebilir.
* **Ürün Odaklı Akıllı Bölge Mantığı (`logic.py`):**
  * Seçilen ürün kullanıcının şehrinde üretiliyorsa öncelikle yerel çiftlikler listelenir.
  * Örneğin Sakarya seçiliyken **Portakal**, **Limon** veya **İncir** gibi şehirde yetişmeyen bir ürün seçilirse sistem ekranı boş bırakmaz; Antalya, Mersin veya Aydın'daki üretici çiftlikleri otomatik olarak haritada ve harita altındaki kartlarda gösterir, üst kısımda bilgilendirme mesajı verir.
* **İnteraktif Türkiye Haritası (`Folium`) ve Çiftlik Kartları:** Çiftlikler şehir içi (yeşil), üretici bölge (turuncu) ve seçili (kırmızı) pinlerle haritada gösterilir. Harita pinine veya harita altındaki kartlara tıklandığında sağdaki **Çiftlik Detay Kartı** güncellenir.
* **Seçili Çiftlik Müşteri Yorumları:** Detay kartının alt bölümünde her çiftliğin ortalama yıldız puanı, toplam değerlendirme sayısı ve kullanıcı yorumları (kullanıcı adı, yıldız puanı, tarih ve yorum metni) listelenir; henüz yorumu olmayan yeni çiftlikler için sıcak bir boş durum mesajı gösterilir.
* **Doğal Üreticiler Vitrini ve Yerel Dağıtıcılar:** **Üreticiler** sekmesinde arama, şehir ve kategori çipleriyle filtrelenen 3 sütunlu üretici kartları ile köylerden tedarik yapan yerel dağıtıcıların bilgileri incelenebilir.
* **Sepet, Yerinden Al ve Dağıtıcıdan Satın Al Akışı:**
  * **Yerinden Al (Çiftlikten Teslim):** `0 ₺` teslimat ücretiyle açık adres, ziyaret saatleri, Google Haritalar yol tarifi bağlantısı ve gelme tarihi/saati randevusu.
  * **Dağıtıcıdan Satın Al (Adrese Teslim):** Çiftlikten köyden bizzat ürün tedarik edip müşterinin şehrine teslimat yapan, soğuk zincir kuralına uygun yerel dağıtıcı seçimi ve sipariş onayı.
* **3 Rol Tabanlı Yapı ve Bildirim Gizliliği (`data/bildirimler.json`):**
  * **Müşteri (Varsayılan Ziyaretçi):** Haritayı gezer, sepete ürün ekler ve sipariş/randevu oluşturur; üretici ve dağıtıcı panelleri gizlidir.
  * **Üretici:** Giriş/kayıt sonrası yalnızca kendi çiftliğine gelen yerinden alım randevularını ve ürün/saat yönetim aracını görür.
  * **Dağıtıcı:** Giriş/kayıt sonrası yalnızca kendi bölgesine düşen müşteri siparişlerini, hangi köyden/çiftlikten hangi ürünü tedarik edeceğini ve dağıtım bölgelerini yönetir.
* **Aydınlık / Karanlık Tema (Light & Dark Mode):** Üst menüdeki animasyonlu gündüz/gece anahtarıyla yüksek kontrastlı sıcak krem (**Light**) ve koyu orman (**Dark**) temaları arasında anlık geçiş yapılır.

---

## Kullanılan Teknolojiler ve Temel Python Yapıları

Proje, karmaşık veritabanı veya ağır soyutlamalar yerine Python'un temel yapı taşları kullanılarak sınıf içi sunumda satır satır açıklanabilecek sadelikte geliştirilmiştir:

| Teknoloji / Yapı | Projede Kullanım Amacı |
| :--- | :--- |
| **Python 3** | Ana programlama dili (`logic.py` ve `app.py`) |
| **Streamlit** | Tek komutla çalışan web arayüzü, sütun düzeni, `session_state` yönetimi ve özel CSS |
| **Folium & `streamlit-folium`** | İnteraktif Türkiye haritası, renkli pinler ve tıklama algılama |
| **JSON (`json` modülü)** | Çiftlik, yerel dağıtıcı ve kalıcı bildirim verilerinin düzenli saklanması |
| **Sözlükler (`dict`) ve Listeler (`list`)** | Çiftlik/dağıtıcı kayıtları, yorumlar, sepet kalemleri ve şehir koordinatları |
| **Fonksiyonlar (`def`) ve Modülerlik** | İş mantığının (`logic.py`) arayüz kodundan (`app.py`) temiz biçimde ayrılması |
| **Döngüler (`for`) ve Koşullar (`if / elif / else`)** | Akıllı bölge filtreleme, soğuk zincir kontrolü ve bildirim yönlendirme algoritmaları |

---

## Klasör Yapısı

```text
seffaf-toprak/
├── .streamlit/
│   └── config.toml           # Marka renk paleti ve açık tema yapılandırması
├── data/
│   ├── bildirimler.json      # Üretici ve dağıtıcı bildirim kayıtları
│   ├── ciftlikler.json       # 15 köy çiftliği verisi (koordinat, hikaye, ürünler, yorumlar)
│   └── distributorler.json   # 8 yerel köy tedarikçisi / dağıtıcı verisi
├── app.py                    # Ana Streamlit web arayüzü, harita, tema ve sayfa akışı
├── logic.py                  # Filtreleme, bölge eşleştirme, fiyatlandırma ve bildirim mantığı
├── requirements.txt          # Gerekli Python kütüphaneleri
├── .gitignore                # Git deposu hariç tutma kuralları
└── README.md                 # Proje dokümantasyonu ve yapay zeka kullanım raporu
```

---

## Kurulum ve Çalıştırma Adımları

Projeyi yerel bilgisayarınızda çalıştırmak için Python 3'ün kurulu olması yeterlidir.

1. **Projeyi bilgisayarınıza indirin ve klasöre girin:**
   ```bash
   git clone <depo-baglantisi>
   cd seffaf-toprak
   ```

2. **Gerekli kütüphaneleri yükleyin:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Web uygulamasını tek komutla başlatın:**
   ```bash
   python -m streamlit run app.py
   ```
   *(Sisteminizde `streamlit` komutu PATH'e ekliyse doğrudan `streamlit run app.py` de çalışır.)*

4. Tarayıcınızda otomatik olarak `http://localhost:8501` adresi açılacaktır.

---

## Yapay Zeka Kullanım Süreci

Bu proje, **Programlamaya Giriş** dersi yönergeleri doğrultusunda **Google Antigravity** yapay zeka geliştirme ortamı ile iş birliği içinde geliştirilmiştir. Yapay zeka süreci tek seferde kod üretmekten ziyade adım adım tasarım, kodlama, hata ayıklama ve iyileştirme aşamalarında aktif yardımcı olarak kullanılmıştır:

1. **Fikir ve Mimari Planlama:** Doğal üretici, yerel köy dağıtıcısı ve tüketici arasındaki eşleştirme problemi netleştirildi; karmaşık SQL veritabanı yerine okunabilirliği yüksek JSON dosyaları ve modüler `logic.py` + `app.py` mimarisi tasarlandı.
2. **Veri Modelleme (`data/`):** Türkiye'nin farklı coğrafi bölgelerindeki (Sakarya, Antalya, Mersin, Aydın, Bursa, Kocaeli, Balıkesir, Trabzon) gerçekçi ilçe koordinatları, yöresel ürün dağılımları, yerel dağıtıcı rotaları ve örnek müşteri yorumları JSON şemasına dönüştürüldü.
3. **Algoritma Geliştirme (`logic.py`):** "Ürün şehirde yoksa ekran boş kalmasın, üretici bölgelere yönlendirsin" mantığı, et/süt ürünleri için soğuk zincir kontrolü ve siparişi Yerinden Al / Dağıtıcıdan Satın Al seçimine göre ilgili hesaba yönlendiren bildirim kuralları temel `for` döngüleri ve `if / else` koşullarıyla Türkçe yorum satırlarıyla yazıldı.
4. **Arayüz, Harita ve Tema Entegrasyonu (`app.py`):** Özel CSS ile editoryal kart tasarımı, Folium harita pin etkileşimi, **Üreticiler** vitrini, sepet/sipariş akışı, rol tabanlı giriş/kayıt ekranı ve Light/Dark Mode desteği oluşturuldu.
5. **Hata Ayıklama ve Doğrulama:** Kontrast ve okunabilirlik testleri, buton odak çerçevelerinin temizlenmesi, kırık görsel URL'lerinin düzeltilmesi ve `streamlit.testing.v1.AppTest` ile tüm sayfa geçişlerinin otomatik doğrulaması yapıldı.
