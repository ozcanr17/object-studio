# SikuliX ile sentetik nesne testleri

## Çalışma anında işlem desteği ve kontrol

`Fixture` aynı arayüzü CPython 2.7 ve SikuliX Jython’a sunar. Inspector kapalıyken başlatılan Python 3 süreç, yerel sağlayıcıyı veya açıkça seçilen laboratuvar kanalını kullanır. Katalogdaki nesne değişkenlerini hedef olarak verin.

| İş | Python API |
|---|---|
| Güncel işlem listesi, doğrulanabilir alanlar, kaynak ve tanıma dayanağı | `session.capabilities(target)` |
| Özellik, konum ve hücre okuma | `get`, `component_region`, `cell` |
| Metin değişikliği ve betik içinde metin taşıma | `set_text`, `clear`, `copy`, `paste` |
| Onay kutusu, radyo ve switch için istenen durum | `set_checked(target, True)` veya `set(target, True)` |
| Seçim ve ağaç | `select`, `expand`, `collapse` |
| Sayı ve tarih | `set_value`, `increment`, `decrement` |
| Düğme veya sekme | `click`, `activate_tab`, yönetilen oturumda `switch` |

Aynı Boolean durumu tekrar ayarlamak ikinci kez tıklamaz. Seçili radyoyu kapatmak için grubun diğer üyesini seçin. Kopyalama metni betiğe döndürür. Katalog dışındaki işlemler ve özellikler için destek sağlayıcıya göre değişir. Okuma ve yazma öncesinde güncel hedef tekilliği yeniden kontrol edilir.

```python
target = objects.qt_settings_window_general_name_textbox
session.paste(target, u"Demo")
session.assert_all(target, {"value": u"Demo", "enabled": True}, seconds=3)
```

`assert_all` bütün beklenen değerleri aynı tarama turunda karşılaştırır. Örneğin tablo satırını `{"table_row": {"ID": "3", "Quantity": "15"}, "rows": 40}` ile kontrol edin. Sütunlar görünür ve tekil olmalıdır. `tolerances={"value": 0.1}` sayısal mutlak tolerans ekler. `applied_value` kontrolü onay durumunu da bekler. Eşleşme hatasında beklenen ve görülen değerler, okunamayan alanda alan adı bildirilir. `expect_all` aynı sonucu bir sözlük olarak döndürür. `timeout` hedefi bulma süresi, `seconds` doğrulama süresidir.

`examples/automation_contract.sikuli` Qt ve JavaFX akışını örnekler. SikuliX’te arşivin `Object-Studio` dizinini çalışma dizini yapın veya `OBJECT_STUDIO_CHECKOUT` ile belirtin. JavaFX laboratuvarını Preloader ile başlatmak için `Fixture(root, "javafx", preloader=True)` kullanın.

## Fonksiyon taslaklarını düzenleyin

1. **Dışa Aktar → Fonksiyon Taslakları** yolunda bir tür seçin. **Taslağı Düzenle** ile mevcut bir tanımı değiştirin veya yeni bir tane yazın.
2. İmza tek satırda `def benim_islemim(session, target, ...):` biçiminde olmalı. Gövde girintili olmalı. İçe aktarımları işlevin içinde yapın ve varsa varsayılan parametreleri sayı, metin veya `None` gibi sabit değerlerle yazın.
3. **Taslağı Kaydet** ile değişiklik bu bilgisayarda saklanır. **Önizlemeye Dön** kaydedilmiş sürümün çıktısını gösterir. **Varsayılanı Getir** içeriği düzenleyiciye yükler. Varsayılana kalıcı dönmek için ardından kaydedin.
4. **Tüm taslaklar** çıktısı `object_studio_functions.py` olur. Bir türü katalog değişkenine bağlarsanız o fonksiyon `target` yerine `objects` bekler.
5. **Fonksiyon Kataloğu** kaydedilen taslakları her geçerli Python adına ve tekil seçiciye uygular. `object_studio_catalog_functions.py` ve `<proje>_objects_lib.py` birlikte kullanılır. Dışa aktarım mevcut dosyayı korur. Bu dosyalardaki kullanıcı değişikliklerini birleştirmek için yeni bir klasöre dışa aktarın.

Örnek katalog adı `qt_settings_window_general_name_textbox` için `set_qt_settings_window_general_name_textbox(session, objects, u"Demo")` üretilir. Genel taslağı kullanıyorsanız aynı nesne için `set_textbox(session, objects.qt_settings_window_general_name_textbox, u"Demo")` çağrılır.

### Yalnızca seçili nesneye fonksiyon ekleyin

1. Türü seçin ve önizlemenin üstündeki katalog listesinden nesnenin Python adını seçin.
2. **Nesneye Özel Düzenle** ile bir fonksiyon ekleyin. Mevcut bir fonksiyonu uyarlamak için **Türden Fonksiyon Al…** ile düzenleyiciye kopyalayın.
3. **Taslağı Kaydet** ile kaydedin. Özel tanımla adı aynı olan tür fonksiyonu bu nesnede özel tanımdan gelir. Diğer tür fonksiyonları miras alınır. Aynı türün diğer nesneleri kendi tanımlarıyla devam eder.
4. **Fonksiyon Kataloğu** çıktısında örneğin `verify_name(session, objects)` imzasını görürsünüz. Burada `verify` işlem adı, `name` nesnenin Python adıdır.

Özel taslak, nesnenin teknik seçicisiyle yerel ayarlara kaydedilir. Python adını değiştirip kataloğu yeniden üretirseniz fonksiyon yeni adı kullanır. **Özeli Temizle** ve ardından **Taslağı Kaydet** ile nesnenin bütün fonksiyonları yeniden tür taslağından gelir. Dışa aktarılan Python modülü fonksiyonları çalıştırmak veya başka bilgisayarda düzenlemek için taşınabilir.

| Parametre | Davranış |
|---|---|
| `window_name=None` | Katalog penceresi kullanılır. Verilen ad tam pencere başlığı veya temel başlık olabilir. |
| `contains=False` | `True` ise `window_name` başlığın içinde aranır. Birden çok pencereye uyan veya katalog penceresini değiştiren bir ad hata verir. |
| `region=None` | Ekranda `(x, y, genişlik, yükseklik)` veya SikuliX Region. Nesne verilen bölgeye tamamen sığmalıdır. Bölgeyle arama hedefte başka sekme açmaz. |

`select_tab` seçimin sonucu için Boolean döndürür. `get_options`, `find_in_list` ve `select` sırasıyla seçenekleri okur, eşleşen öğeleri bulur ve tekil öğeyi seçer. `unselect_checkbox` işareti kaldırır. `check_row_table` aynı satırdaki görünür sütunları kontrol eder. `check` desteklenen bir özelliği sınar. `get_region` ölçülmüş ekran bölgesini döndürür. `seconds` doğrulama veya açılma süresini ayarlar.

Ana laboratuvar penceresi `with Fixture(root, kind) as session` ile açılır. `open_window` pencerenin açık olduğunu sınar veya verilen `opener` fonksiyonunu çağırıp aynı oturumda görünmesini bekler. Testin açtığı ana laboratuvar penceresi kapatılabilir. İkincil pencere kapatma sağlayıcıya bağlıdır. Fonksiyonlar başka uygulamalar için çalıştırılabilir dosya yolu almaz.

Paketle gelen `examples/function_drafts.sikuli` senaryosu yeni API’yi çalıştırır. Önceki `object_studio_templates.py` ve `object_studio_catalog_checks.py` örnekleri mevcut betiklerle uyumluluk için ayrıca paketlenir.

## Inspector'dan kontrol kopyalama

Tarama durduktan sonra tekil bir nesne seçin. **Kontrol** penceresinde alanı, beklenen değeri ve süreyi ayarlayın. Tablo için aynı satırda bulunacak sütunları işaretleyin. **Test kodu** önizlemeyi açar. **Kodu kopyala** ile yalnızca gördüğünüz betik panoya gider. Kod çalıştırılmaz ve nesne katalog dosyası değişmez.

- **Mevcut oturum · Seçici dahil** seçeneğinde test kendi seçicisini taşır. Kodu açık bir `with Fixture(...) as session:` bloğuna girintili yapıştırın. Nesnenin bulunduğu pencere o testte açılmış olmalıdır.
- **Mevcut oturum · Katalog değişkeni** birden fazla testin aynı nesne tanımını paylaşmasını sağlar. Tekil, geçerli Python adı gerekir. Testlerle birlikte güncel tutacağınız kataloğu **Temel alanlar** ile dışa aktarın. Aşağıdaki örnekte proje adı `inventory`. `inventory_objects_lib.sikuli` klasörünü Python arama yoluna ekleyin. Yalnızca kendi ürettiğiniz, doğrulanmış modülü içe aktarın.
- **Tam betik · Yeni laboratuvar oturumu** ana pencere için tüm betiği hazırlar. Betiği çalıştırmak yeni bir laboratuvar açar. Inspector'daki elle yaptığınız işlemler tekrar oynatılmaz. Örneğin bir değeri değiştirdikten sonra sınamak için bu adımı kendi betiğinizde kontrol satırından önce uygulayın.

```python
import os
import sys
root = os.environ["OBJECT_STUDIO_CHECKOUT"]
sys.path.insert(0, root)
sys.path.insert(0, os.path.join(root, "inventory_objects_lib.sikuli"))
from object_studio.fixture_client import Fixture
import inventory_objects_lib as objects

with Fixture(root, "javafx") as session:
    session.switch("Lists")
    expected = {"ID": "3", "Quantity": "15"}
    target = objects.javafx_settings_window_lists_table_inventory_table
    observed = session.assert_matches(target, "table_row", expected, seconds=2)
```

Linux'ta Object-Studio klasöründe `export OBJECT_STUDIO_CHECKOUT="$PWD"` çalıştırın. SikuliX'i aynı terminalden açın veya tam betiği `kontrol.py` olarak kaydedip `python3 kontrol.py` çalıştırın. SikuliX IDE'de yeni betiğe yapıştırıp kaydedebilirsiniz. Inspector penceresi kapalı kalabilir. Python ve Jython bu paketteki `fixture_client.py` sürümünü kullanmalı.

`assert_matches` eşleşen değeri döndürür. Süre dolarsa okunabilen son değer ile bekleneni içeren `AssertionError` verir. Sağlayıcıdan hiç ölçüm gelmezse `RuntimeError` verir. Sonucu kendi kodunuzla değerlendirmek için `session.expect(...)` kullanın. Beklenen değerler koda açık yazılır. Önizlemeyi paylaşmadan önce içeriğini kontrol edin.

## Bağımsız Linux laboratuvarı

Object Studio penceresini kapatabilirsiniz. [Linux oturum rehberindeki](linux_sessions.md) doğrudan komutlarla kendi Qt veya erişilebilir JavaFX laboratuvarınızı açın. Hedef açık ve **General** sayfası görünür kalsın. Aynı kabuktan, proje kökünde **açtığınız hedefe karşılık gelen** satırı çalıştırın. PID değerini yeni süreçten alın. Menüden başlatılmış kendi laboratuvarınızda hesabı ve PID’yi ayrıca doğrulayın.

```bash
export OBJECT_STUDIO_PYTHON=/usr/bin/python3.6
export OBJECT_STUDIO_SIKULIX_JAR=/yol/kurulu-sikulix-ide-linux.jar
STUDIO_LAB_KIND=qt STUDIO_LAB_PID="$QT_PID" bash tools/sikulix.sh --independent
STUDIO_LAB_KIND=javafx STUDIO_LAB_PID="$FX_PID" bash tools/sikulix.sh --independent
```

SikuliX için **Koşum makinesi** bölümündeki yerel JAR’lar gerekir. Aynı sınamayı SikuliX olmadan çalıştırmak için ilgili satırdaki `bash tools/sikulix.sh --independent` kısmını `"$OBJECT_STUDIO_PYTHON" examples/independent_lab.sikuli/independent_lab.py` ile değiştirin. Betikte sabit PID saklamayın.

[Betik](../examples/independent_lab.sikuli/independent_lab.py), `Fixture(checkout, kind, existing_pid=pid)` ile ayrı bir Python yardımcı süreci açar. Bu süreç doğrulanmış laboratuvara AT-SPI ile erişir. Hedefe özel komut dosyası göndermez. Inspector’ın çalışması gerekmez. Yardımcı için PyQt5, gi ve pyatspi aynı Python ortamında bulunmalıdır. Yardımcı kapanınca önceden açık hedef çalışmaya devam eder.

Test, Name ve Enabled değerlerini okur, değiştirir ve yeniden okur. JavaFX’te ayrıca Apply’a basar ve Status alanında `Applied: Lab 42` sonucunu bekler. Sonunda metin ve işaret durumunu geri yüklemeyi dener. Apply ile kabul edilmiş değeri geri uygulamaz. Yalnız sıfırlanabilir laboratuvar verisi kullanın. Başarı satırındaki kayıt sayısı pencereyi ve varsa gizli nesneleri içerir. Bu yol için liste seçimi, sekme açma ve pencere taşıma gibi yönetilen oturum yeteneklerini varsaymayın.

## Kayıtlı oturumda Inspector hangi yolu kullanıyor?

1. Qt nesnelerini Windows’ta UI Automation, Linux’ta AT-SPI üzerinden okur. JavaFX laboratuvarı kendi kontrol modelini yayımlar ve Inspector kaynağı **Sentetik · Uygulama modeli** olarak gösterir.
2. Her işlemde çalışan örneğin oturumu ve tam pencere başlığı belirlenir. Katalogdaki `locator` güncel ağaçta yeniden çözülür. Gerekirse bilinen iç sekme açılır. Tekillik ve işlem desteği yeniden doğrulanır.
3. Yazma, seçim, tıklama ve işaretleme isteği geçici oturum dizinine atomik olarak yazılır. Örnek, isteği kendi olay döngüsünde Qt veya JavaFX kontrol API’siyle yürütür. İşlem alındıktan sonra Inspector sağ paneli yeni bir okumayla günceller.
4. **Oku** güncel gözlemi döndürür. **Kontrol** bir alanı belirli süre boyunca beklenen değerle karşılaştırır. **Doğrulanan son değer** için örneğin Apply ile yayımladığı `applied_value` alanını seçin. İşlem onayı, arayüzdeki düzenleme değeri ve uygulanan değer farklı gözlemlerdir.

Inspector’da bu akışı proje başlatıcılarının açtığı kayıtlı sentetik örneklerle kullanın. Betik istemcisi kendi sentetik test oturumunu açar. [İşlem ve gözlem kodu](../object_studio/capture.py)

## Aynı işlem katmanını betikte kullanın

Dışa aktarılan `<proje>_objects_lib.sikuli/<proje>_objects_lib.py` modülü nesne verisini taşır. İşlemler Python 2.7/Jython uyumlu `Fixture` istemcisindedir. İstemci Python 3 ile `fixture_rpc` çalıştırıcısını başlatır ve standart giriş/çıkışta JSON kullanır. Okuma ve değiştirme işlemleri Inspector ile aynı seçici ve sağlayıcı katmanından geçer. Yerel Python yolunu `python_executable` parametresiyle veya `OBJECT_STUDIO_PYTHON` ortam değişkeniyle belirtebilirsiniz. Linux’ta Qt testini grafik oturumunda, AT-SPI ile PyQt5’i yükleyebilen bir Python 3 ortamında çalıştırın. [İstemci](../object_studio/fixture_client.py) · [Çalıştırıcı](../object_studio/fixture_rpc.py)

| İşlem | İstemci metodu ve sonuç |
| --- | --- |
| Alan, durum, renk ve seçenek oku | `get(obj, property_name, region=None, timeout=None)`. Örnek alanlar `value`, `selected`, `selection`, `options`, `enabled` ve `foreground`. Desteklenmeyen alan hata verir. |
| Yaz, sil veya tıkla | `set_text`, `clear`, `click`. Genel `set` metin, sayı/tarih, liste ve onay kutusuna ilgili işlemi yönlendirir. |
| Seç veya işaret durumunu ayarla | `select(obj, option)` benzersiz seçenek etiketini kullanır. `set_checked(obj, True/False)`, `check` ve `uncheck` onay durumunu hedefler. |
| Metin taşı | `copy` metni betiğe döndürür. `paste` betikteki metni hedef alana yazar. |
| Sekme, tablo hücresi ve bölge | `switch(tab_path)` tam sekme yolunu alır. `cell(obj, row, column)` sıfır tabanlı satır ve sütunla okur. `window_region` ve `component_region` güncel ekran sınırlarını döndürür. |
| Uygulanmış değeri doğrula | `verify_applied(obj, seconds=5)` örneğin onayladığı güncel taslağı bekler. Önce örnekte kendi Apply düğmesine tıklayın, ardından dönen değeri testin beklediği sabitle karşılaştırın. |
| Güncel seçimi veya tablo satırını kontrol et | `expect(obj, "selection", [u"Tools"], seconds=5)` seçili değerleri karşılaştırır. `expect(table, "table_row", {"ID": "3", "Quantity": "15"}, seconds=5)` bütün sütunları aynı görünür satırda arar. Sonuç `matched`, `expected` ve `observed` alanlarını verir. |
| Ağaç dalını aç, kapat veya seç | `expand(tree, path)`, `collapse(tree, path)` ve `select(tree, path)`. Örneğin `u"Node A \u203a Computer 02 \u203a Inventory App"`. Dal işlemlerine çocukları olan düğümü verin. `get(tree, "expanded")` açık dal yollarını döndürür. |
| Grup bölgesini ölç | `component_region(group)` güncel `(x, y, genişlik, yükseklik)` değerini döndürür. `get(group, "region")` aynı ölçümü sağlayıcı kaynağı üzerinden verir. Bu bölgeyi `read(child, region=region)` ile grubun içindeki bir nesneyi doğrulamak için kullanın. |

**Seç** örneğin seçim modelini günceller ve liste öğesini görünür alana kaydırır. `get(obj, "selection")` ile sonucu okuyun. Örneklerde **Ctrl+C** seçilen liste öğesini panoya alır. `copy(obj)` tek seçili öğeyi doğrudan betiğe döndürür. `table_row` filtreden elenen satırları ve gizli sütunları dışarıda bırakır. Sadece kaydırma alanının dışında kalan satırlar tabloya dahil kalır. Sütun adları görünür ve tekil olmalıdır. Boş metni sınamak için sütunu beklenen boş metinle gönderin.

## `@staticmethod` kütüphanesinin sözleşmesi

- Her metoda `session` ve dışa aktarılan nesne kaydını açıkça verin. Oturumu test başında `with Fixture(...)` ile açın. Bir oturumda komutları sırayla yürütün.
- Karşılaştırma için `property_name` ve türü belli `expected` kullanın. `False`, boş metin ve okunamayan değer farklı sonuçlardır. Liste seçimini `selection`, onay kutusunu `selected`, uygulanan ayarı `applied_value` üzerinden sınayın.
- `timeout` tekil nesne edinme sınırıdır. `seconds` ise doğrulamanın toplam bekleme bütçesidir. Tekrar okuma gerekiyorsa her okumaya kalan bütçeyi verin. Zaman aşımı raporuna pencere, sekme, seçici, alan, beklenen ve son okunabilen değeri ekleyin. Bir yazma isteğinin sonucu belirsizse tekrar tıklamadan önce güncel durumu okuyun.
- `region=(x, y, width, height)` isteğe bağlı ekran alanı sınırıdır. Konumu test sırasında ölçün. Katalogdaki eski koordinatları ya da Python takma adını kimlik olarak kullanmayın.
- Uygulanabilirlik için güncel sağlayıcı verisini kullanın. Erişilebilir değer ve model rengi ekran görüntüsü olmadan sınanabilir. Piksel görünümü, örtülme veya çizim doğruluğu için ayrı görsel test yazın. Çalışan örneğin sentetik modelinden gelen bir gözlemi yerel erişilebilirlik kanıtı olarak kullanmayın.

Aşağıdaki betik Qt örneğinin General sekmesindeki Name ve Apply nesnelerini kullanır. `checkout` yolunu ve `playground_objects_lib` dizinini kendi yerel klasörlerinize göre ayarlayın. Diğer okunabilir alanlar için `expect` kullanın. Inspector ve betik aynı doğrulama yordamını kullanır.

```python
import os
import sys

checkout = r"C:\Object-Studio"
sys.path.insert(0, checkout)
sys.path.insert(0, os.path.join(checkout, "examples", "playground_objects_lib.sikuli"))

from object_studio.fixture_client import Fixture
from playground_objects_lib import qt_settings_window_general_name_textbox as name
from playground_objects_lib import qt_settings_window_general_apply_button as apply_button


class ObjectChecks(object):
    @staticmethod
    def set_and_confirm(session, obj, apply_button, expected,
                        region=None, lookup_seconds=3, verify_seconds=5):
        session.set_text(obj, expected, region=region, timeout=lookup_seconds)
        session.click(apply_button, timeout=lookup_seconds)
        actual = session.verify_applied(obj, seconds=verify_seconds)
        if actual != expected:
            raise AssertionError("Expected %r, read %r" % (expected, actual))
        return actual


with Fixture(checkout, "qt") as session:
    ObjectChecks.set_and_confirm(session, name, apply_button, u"Sample check")
```

Çalışan uçtan uca örnek için [Python 2.7/Jython testine](../tests/fixture_27.py), kayıt alanları için [dışa aktarma sözleşmesine](objects_format.md) bakın.

## Koşum makinesi

| Kullanım | Gerekenler |
| --- | --- |
| Windows’ta Qt örneği | Object Studio kaynakları veya Windows x64 arşivi, Python 3.11 ve uyumlu PyQt5. Windows UI Automation için normal etkileşimli masaüstü oturumu. |
| EL8’de Qt örneği | Grafik masaüstü ve oturum D-Bus/AT-SPI. Aynı Python ortamında `PyQt5.QtWidgets`, `gi` ve `pyatspi`. EL8 paketleri için RPM envanterini kullanın. |
| JavaFX örneği | Platforma uygun Java 11 ve JavaFX çalışma ortamı, hazır örnek JAR’ı. Linux’ta GTK 3 ve grafik oturumu. Bu örneğin sentetik model akışı PyAT-SPI olmadan çalışabilir. |
| CPython 2.7 istemcisi | Python 2.7 ve yukarıdaki Python 3 çalışma ortamı. İstemci Python 3 koşucusunu başlatır. Kaynak klasörü ve `_objects_lib.py` dosyası koşum bilgisayarında bulunmalı. |
| SikuliX 2.0.5 istemcisi | SikuliX/Jython, Java 11 ve yukarıdaki Python 3 çalışma ortamı. Varsayılan seçim için Linux’ta `start.sh` koşucu tarafından çağrılır. Özel yorumlayıcı yolu gerekiyorsa `OBJECT_STUDIO_PYTHON` verin. |

Linux’ta önce testin koşacağı kullanıcıyla grafik terminalinde `bash setup-linux.sh --check` çalıştırın. X11 üzerinde `su` sonrası varsayılan istemci yolu `start.sh` üzerinden ayrı oturumu hazırlar. Python yolunu elle verdiğinizde koşucu doğrudan çağrılır ve gerekli grafik oturumu test sürecinin ortamından gelmelidir. Doğrulanmış sentetik örneği ve katalog dosyasını aynı sürümden alın. RPM kurulumunu yerel onaylı kaynakla hazırlayın. [Linux kurulumu ve teşhis](offline_setup.md) · [EL8 paket envanteri](../requirements/linux-rhel8-rpm.txt)

### Koleksiyon senaryosunu çalıştırın

Örnekte liste öğesi güncel seçeneklerden aranır, seçilir ve betiğe kopyalanır. Tablo testi, iki sütunun aynı satırda eşleştiğini ve farklı satırlardaki değerlerin yanlışlıkla kabul edilmediğini doğrular. Sonra grup bölgesi alınır ve ağaçtaki uygulama tam yoluyla seçilir. Her adımın süresi betik çıktısına yazılır. [SikuliX örneği](../examples/collections_demo.sikuli/collections_demo.py)

Paketteki `examples/collections_demo.sikuli` klasörünü kurulu SikuliX IDE’de açıp çalıştırabilirsiniz. Komut satırından çalıştırmak için Linux IDE JAR’ının **mevcut mutlak yolunu** verin. Eski kaynak kurulumlarındaki ayrık Windows IDE ve OpenCV JAR’ları da desteklenir. [SikuliX 2.0.5](https://github.com/oculix-org/SikuliX1/releases/tag/v2.0.5)

```bash
OBJECT_STUDIO_SIKULIX_JAR=/yol/kurulu-sikulix-ide-linux.jar bash tools/sikulix.sh
```
