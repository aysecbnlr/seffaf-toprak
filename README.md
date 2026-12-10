# Şeffaf Toprak

Sakarya Üniversitesi Programlamaya Giriş dersi proje ödevim.

Şeffaf Toprak, doğal üretim yapan küçük köy çiftçileriyle temiz gıda arayan tüketicileri ve köylerden ürün tedarik eden yerel dağıtıcıları buluşturan Python tabanlı, harita destekli bir web uygulamasıdır.

## Öğrenci Bilgileri

* Ders: Programlamaya Giriş
* Ad Soyad: Ayşe Çobanlar
* Öğrenci No: B254400012

## Projenin Amacı

Köylerde doğal yöntemlerle üretim yapan küçük çiftçiler, ürünlerini büyük aracılar olmadan kendi bölgeleri dışındaki alıcılara ulaştırmakta zorlanıyor. Tüketiciler ise aldığı etin, sütün, peynirin veya meyve-sebzenin gerçekten hangi köyden geldiğini ve nasıl üretildiğini görmek istiyor.

Bu uygulamayı bu iki tarafı bir harita üzerinde buluşturmak için geliştirdim:
1. Kullanıcı kendi şehrindeki doğal üreticileri harita ve kartlar üzerinden kolayca görebiliyor.
2. Aranan ürün kullanıcının şehrinde yetişmiyorsa ekran boş kalmıyor, sistem otomatik olarak o ürünün yetiştiği şehirlerdeki çiftlikleri gösteriyor.
3. Et, süt ve süt ürünleri gibi bozulabilecek gıdalar için yalnızca soğuk zincir desteği bulunan yerel dağıtıcılar eşleştiriliyor.

## Uygulamada Neler Var?

* **Konum ve Ürün Filtreleme:** Sol panelden şehir seçilebiliyor (varsayılan olarak Sakarya geliyor). Et, Süt, Süt Ürünleri, Sebze ve Meyve kategorilerinin altından 32 farklı ürün işaretlenebiliyor.
* **Akıllı Bölge Eşleştirme (`logic.py`):** Seçilen ürün kullanıcının şehrinde varsa önce yakındaki çiftlikler listeleniyor. Örneğin Sakarya seçiliyken Portakal veya İncir işaretlenirse, sistem Antalya, Mersin ya da Aydın'daki çiftlikleri haritada açıp üstte kısa bir bilgi notu gösteriyor.
* **Harita ve Çiftlik Kartları (`Folium`):** Çiftlikler haritada konumlarına göre renkli pinlerle görünüyor. Haritadaki bir pine ya da haritanın altındaki çiftlik kartlarına tıklandığında sağ tarafta o çiftliğin detay kartı açılıyor.
* **Müşteri Yorumları:** Seçili çiftliğin detay kartında ortalama puanı, toplam değerlendirme sayısı ve önceki müşteri yorumları görünüyor. Henüz yorumu olmayan yeni çiftliklerde ise bilgilendirici bir boş durum mesajı çıkıyor.
* **Üreticiler Vitrini:** Üst menüdeki Üreticiler sekmesinde tüm çiftlikler arama kutusu, şehir ve kategori filtreleriyle incelenebiliyor; alt kısımda köylerden alım yapan yerel dağıtıcılar listeleniyor.
* **Sepet ve Teslimat Seçenekleri:** Sepete ürün eklendikten sonra kullanıcı isterse çiftlikten `0 ₺` farkla yerinden alım randevusu oluşturabiliyor, isterse o köye ulaşan bir yerel dağıtıcıdan adrese teslim sipariş verebiliyor.
* **Kullanıcı Rolleri ve Bildirimler:** Siteye ilk giren ziyaretçiler Müşteri olarak gezer ve bildirim panellerini görmez. Üst menüden Üretici veya Dağıtıcı olarak giriş ya da kayıt yapıldığında yalnızca o hesaba ait randevular veya köy tedarik siparişleri listelenir.
* **Aydınlık ve Karanlık Tema:** Üst bardaki tema anahtarıyla açık krem ve koyu tema arasında geçiş yapılabiliyor.

## Kullanılan Teknolojiler

Uygulama harici bir veritabanı kurulumu gerektirmeden, temel Python yapılarıyla sade ve anlaşılır olacak şekilde yazıldı:

* **Python 3:** Ana uygulama ve filtreleme mantığı (`app.py`, `logic.py`)
* **Streamlit:** Web arayüzü, sayfa yönetimi (`session_state`) ve özel CSS stilleri
* **Folium ve `streamlit-folium`:** Etkileşimli Türkiye haritası ve pin seçimi
* **JSON dosyaları (`data/`):** Çiftliklerin, yerel dağıtıcıların ve bildirimlerin saklanması

## Klasör Yapısı

```text
seffaf-toprak/
├── .streamlit/
│   └── config.toml           # Tema ve renk ayarları
├── data/
│   ├── bildirimler.json      # Üretici randevu ve dağıtıcı sipariş kayıtları
│   ├── ciftlikler.json       # 15 köy çiftliğinin konum, ürün ve yorum verileri
│   └── distributorler.json   # 8 yerel köy dağıtıcısının rota ve araç bilgileri
├── app.py                    # Streamlit arayüzü ve harita bileşenleri
├── logic.py                  # Filtreleme, fiyatlandırma ve bildirim yönlendirme fonksiyonları
├── requirements.txt          # Gerekli kütüphaneler
├── .gitignore
└── README.md
```

## Kurulum ve Çalıştırma

Bilgisayarınızda Python 3 yüklü olması yeterlidir.

1. Projeyi indirin ve klasöre geçin:
   ```bash
   git clone https://github.com/aysecbnlr/seffaf-toprak.git
   cd seffaf-toprak
   ```

2. Gerekli kütüphaneleri kurun:
   ```bash
   pip install -r requirements.txt
   ```

3. Uygulamayı başlatın:
   ```bash
   python -m streamlit run app.py
   ```
   (`streamlit` komutu sisteminizde doğrudan tanımlıysa `streamlit run app.py` şeklinde de çalıştırabilirsiniz.)

4. Tarayıcıda açılan `http://localhost:8501` adresinden uygulamayı kullanabilirsiniz.

## Yapay Zeka Kullanım Süreci

Bu projeyi geliştirirken Google Antigravity aracından yararlandım. Süreci tek adımda çıktı almak yerine parça parça ilerleterek yönettim:

1. **Planlama ve Veri Yapısı:** İlk aşamada harita tabanlı çiftlik bulma fikrini ve köylerden ürün alıp şehre ulaştıran yerel dağıtıcı modelini netleştirdim. Veritabanı kurulumu yerine JSON dosyalarıyla çalışmaya karar verip `ciftlikler.json` ve `distributorler.json` dosyalarını hazırladım.
2. **Algoritmalar (`logic.py`):** Şehirde ürün bulunmadığında başka bölgeleri gösterme, et/süt ürünleri için soğuk zincir kontrolü, fiyat hesaplama ve randevu/sipariş bildirimlerini doğru hesaba yönlendirme fonksiyonlarını temel döngü ve koşul yapılarıyla yazdım.
3. **Arayüz ve Harita (`app.py`):** Folium harita pinleriyle sağdaki detay kartının eşzamanlı güncellenmesini, müşteri yorumları alanını, Üreticiler vitrinini, sepet akışını ve açık/koyu tema geçişini düzenledim.
4. **Test ve Hata Ayıklama:** Koyu temada yazıların okunmaması, aktif buton kenarlıkları, kırık görsel linkleri ve rol bildirimlerinin gizliliği gibi sorunları adım adım test ederek düzelttim.
