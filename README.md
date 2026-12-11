# Object Studio

Object Studio, projedeki bağımsız sentetik masaüstü fixture’larını erişilebilirlik üzerinden inceleyen ve okunabilir test şablonları üreten yerel bir Qt uygulamasıdır. Windows x64 üzerinde Qt ve Swing keşfi doğrulandı. Aynı kaynak ağacı Linux için AT-SPI adaptörü ve başlangıç komutu içerir. RHEL 8.10 ile CentOS masaüstü doğrulaması hedef VM’lerde yapılacak.

## Windows’ta açın

Hazırlanmış geliştirme klasöründe PowerShell veya Komut İstemi üzerinden `start.bat` çalıştırın.

```powershell
.\start.bat
```

Yeni ve çevrimdışı ortamlar için [kurulum belgesini](docs/offline_setup.md) kullanın. Uygulama Python kaynaklarından başlar. İsteğe bağlı Swing fixture’ını yeniden derlemek için JDK 11 ile `playground/java/build.ps1` veya `playground/java/build.sh` çalıştırılır.

1. **Qt örnek uygulaması** için **Örneği Aç** ve ardından **Tara** düğmesine basın. Önceden kaydedilmiş bir liste için doğrudan **Katalog Aç** kullanılabilir.
2. Sol ağaçta pencere ve sekmelerden bir bileşen seçin. Sağ bölümde Python adı, özellikler, seçenekler veya tablo verisi açılır. **Tablo Görünümü** sütunlu bileşen listesini gösterir. Adı düzenlemek için F2 kullanılabilir.
3. **Tıklayarak Seç** ile örnek pencereden tek bir bileşeni bulun. **Canlı Tarama** için ekrandaki açık örnek pencereye tıklayın. Sekmeleri, iç içe sekmeleri ve ana örnek pencereden açtığınız ikincil pencereleri gezin. Alt durum çubuğu bulunan tekil bileşen sayısını gösterir. Ardından **Taramayı Durdur** ve **Listeye Ekle** seçeneklerini kullanın.
4. Ctrl veya Shift ile satırları seçip **Seçilenleri Dışa Aktar** düğmesine basın. **Klasör Seç** ile değişiklikleri inceleyin ve **Dosyaları Kaydet** ile onaylayın.

Adım adım açıklamalar için **Yardım** sayfasını veya F1’i kullanın.

Qt ve Swing örneklerinde bir bileşen seçtiğinizde sağ panel geçerli işlemleri gösterir. **Oku** düğmesi metni, işaret veya seçim durumunu, liste kapsamını ya da tablo boyutunu sağ panelde gösterir. Listeler mevcut seçenekleri okumayı ve seçmeyi destekler. Pencere veya sekmeye sağ tıklayıp **Yeniden Adlandır** ile katalog adını düzenleyebilirsiniz.

**Ayarlar** menüsünden yazı tipini, ağırlığını ve boyutunu seçebilirsiniz. Windows’ta varsayılan Segoe UI, Segoe UI bulunmadığında Noto Sans kullanılır.

Tablo başlıkları yerel sıralama yapar. **Satır / Sütun → Git** sıralama sonrasında da özgün koordinatı kullanır. Seçili hücre, CSV veya JSON panoya kopyalanabilir.

## Python 2.7 ve SikuliX

Inspector’da bir veya birden fazla Qt/Swing bileşeni seçip **SikuliX Projesi…** düğmesine basın. Proje adı olarak örneğin `playground` girin. **Klasör Seç** ile önizlemeyi tamamlayıp **Dosyaları Kaydet**’e basın. Bu işlem seçtiğiniz klasörün içinde proje adını taşıyan bir dizin oluşturur.

| Paket | İçerik |
|---|---|
| `playground.sikuli` | Seçilen sentetik bileşenleri kullanan çalıştırılabilir betik |
| `playground_lib.sikuli` | Varsayılanlar ve kendi işlevlerinizi ekleyebileceğiniz Python dosyası |
| `playground_lib_gen.sikuli` | Bileşene özel işlevler, ortak işlemler, katalog ve yerel fixture istemcisi |
| `playground_image_lib.sikuli` | Bileşen ve seçenek anahtarları ile ekleyebileceğiniz yerel sentetik referans görselleri için kayıtlar |

SikuliX’i `.\tools\sikulix.ps1` ile açın ve proje içindeki `playground.sikuli` paketini çalıştırın. Betik Qt/Swing örneklerini yerel Python 3 çalıştırıcısı üzerinden açar. Çalışma çevrimdışıdır. Görsel kayıtlar referans içindir. Örnek, bileşenleri erişilebilirlik seçicileriyle bulur.

`playground_lib.py` içinde varsayılan pencereyi ve Windows için `DEFAULT_POSITION` değerini ayarlayabilirsiniz. Üretilen kitaplıkta seçili bileşene özel işlevlerin yanında `run_action`, `supported_actions` ve `component_region` bulunur. İşlemler `window`, `exact`, `region` ve `timeout` seçeneklerini kabul eder. Örneğin `window="Settings", exact=False` tek eşleşme olduğunda örnek ayarlar penceresini seçer. `region`, SikuliX Region nesnesi veya ekran koordinatlarında `(x, y, genişlik, yükseklik)` değeridir. Tablo hücresi okuma sıfır tabanlı satır ve sütun numarası ya da tekil sütun başlığıyla yapılabilir.

**Dışa Aktar → Proje Önizle** ile `components_lib.py`, `fixture_client.py` ve `examples/fixture_example.py` oluşturabilirsiniz. Bunlar CPython 2.7 ve Jython 2.7 ile kullanılabilir. İstemci, Object Studio proje dizinindeki Python 3 ortamıyla yerel Qt veya Swing örneğini açar ve `with` bloğu bitince kapatır.

```python
from fixture_client import Fixture
from components_lib import qt_settings_window_general_name_textbox as name

with Fixture(r'C:\ObjectStudio', 'qt') as fixture:
    fixture.set_text(name, u'Yeni metin')
    assert fixture.read_property(name, 'value') == u'Yeni metin'
    fixture.clear(name)
    assert fixture.read_property(name, 'value') == u''
```

Örnekte kendi proje dizininizi kullanın ve `components_lib.sikuli` dizinini betiğin modül arama yoluna ekleyin. `Fixture` ayrıca `click`, `select`, `set_checked`, `set_value`, `open_tab` ve sıfır tabanlı `cell` işlemlerini sunar. Değeri okunamayan bir özellik açık hata verir.

SikuliX 2.0.5 Windows JAR’ını `.tools/sikulixide-2.0.5-win.jar` olarak saklayın. Java 11 ile `.\tools\sikulix.ps1` IDE’yi açar, `.\tools\sikulix.ps1 -Script tests/fixture_27.py` yerel örneklerin işlem testini çalıştırır. [SikuliX indirme sayfası](https://github.com/oculix-org/SikuliX1/blob/master/pages/downloads.html)

Gerçek Qt ve Swing taramasından dışa aktarılan bileşenlerle çalışan IDE örneğini hazırlayın.

```powershell
.\.venv\Scripts\python.exe -m tools.prepare_sikulix_demo
.\tools\sikulix.ps1
```

IDE’de **Dosya → Aç** ile `.evidence\sikulix-demo\fixture_demo.sikuli` paketini açıp **Çalıştır**’a basın. Mesaj panelinde her iki örnek için metin yazma, okuma ve silme, onay kutusunu işaretleme ve listeden seçim sonuçları görünür.

## Linux’ta açın

```bash
bash tools/check_environment.sh
OBJECT_STUDIO_PYTHON=python3.6 bash start.sh
```

Qt, Swing ve isteğe bağlı GTK fixture’ları için ilgili yorumlayıcı ve erişilebilirlik paketleri [Linux bağımlılıklarında](requirements/offline.md) listelenir.

## Doğrulayın

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.windows_gui
```

Windows GUI testi etkileşimli masaüstü ve derlenmiş Swing fixture’ı gerektirir. Yalnız proje fixture’larını başlatır ve ekran görüntülerini yerel `.evidence/` klasörüne alır. Canlı erişim kanıtı ve platform durumları [handoff belgesinde](docs/handoff.md), mimari [architecture.md](docs/architecture.md) dosyasındadır.
