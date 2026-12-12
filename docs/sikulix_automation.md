# SikuliX ile sentetik nesne testleri

## Inspector hangi yolu kullanıyor?

1. Qt nesnelerini Windows’ta UI Automation, Linux’ta AT-SPI üzerinden okur. JavaFX laboratuvarı kendi kontrol modelini yayımlar ve Inspector kaynağı **Sentetik · JavaFX örnek modeli** olarak gösterir.
2. Her işlemde çalışan örneğin oturumu ve tam pencere başlığı belirlenir. Katalogdaki `locator` güncel ağaçta yeniden çözülür. Gerekirse bilinen iç sekme açılır. Tekillik ve işlem desteği yeniden doğrulanır.
3. Yazma, seçim, tıklama ve işaretleme isteği geçici oturum dizinine atomik olarak yazılır. Örnek, isteği kendi olay döngüsünde Qt veya JavaFX kontrol API’siyle yürütür. İşlem alındıktan sonra Inspector sağ paneli yeni bir okumayla günceller.
4. **Oku** güncel gözlemi döndürür. **Kontrol** bir alanı belirli süre boyunca beklenen değerle karşılaştırır. **Doğrulanan son değer** için örneğin Apply ile yayımladığı `applied_value` alanını seçin. İşlem onayı, arayüzdeki düzenleme değeri ve uygulanan değer farklı gözlemlerdir.

Bu akışı Object Studio’nun başlattığı proje örnekleriyle kullanın. [İşlem ve gözlem kodu](../object_studio/capture.py)

## Aynı işlem katmanını betikte kullanın

Dışa aktarılan `<proje>_objects.sikuli/<proje>_objects.py` modülü nesne verisini taşır. İşlemler Python 2.7/Jython uyumlu `Fixture` istemcisindedir. İstemci Python 3 ile `fixture_rpc` çalıştırıcısını başlatır ve standart giriş/çıkışta JSON kullanır. Okuma ve değiştirme işlemleri Inspector ile aynı seçici ve sağlayıcı katmanından geçer. Yerel Python yolunu `python_executable` parametresiyle veya `OBJECT_STUDIO_PYTHON` ortam değişkeniyle belirtebilirsiniz. Linux’ta Qt testini grafik oturumunda, AT-SPI ile PyQt5’i yükleyebilen bir Python 3 ortamında çalıştırın. [İstemci](../object_studio/fixture_client.py) · [Çalıştırıcı](../object_studio/fixture_rpc.py)

| İşlem | İstemci metodu ve sonuç |
| --- | --- |
| Alan, durum, renk ve seçenek oku | `get(obj, property_name, region=None, timeout=None)`. Örnek alanlar `value`, `selected`, `selection`, `options`, `enabled` ve `foreground`. Desteklenmeyen alan hata verir. |
| Yaz, sil veya tıkla | `set_text`, `clear`, `click`. Genel `set` metin, sayı/tarih, liste ve onay kutusuna ilgili işlemi yönlendirir. |
| Seç veya işaret durumunu ayarla | `select(obj, option)` benzersiz seçenek etiketini kullanır. `set_checked(obj, True/False)`, `check` ve `uncheck` onay durumunu hedefler. |
| Metin taşı | `copy` metni betiğe döndürür. `paste` betikteki metni hedef alana yazar. |
| Sekme, tablo hücresi ve bölge | `switch(tab_path)` tam sekme yolunu alır. `cell(obj, row, column)` sıfır tabanlı satır ve sütunla okur. `window_region` ve `component_region` güncel ekran sınırlarını döndürür. |
| Uygulanmış değeri doğrula | `verify_applied(obj, seconds=5)` örneğin onayladığı güncel taslağı bekler. Önce örnekte kendi Apply düğmesine tıklayın, ardından dönen değeri testin beklediği sabitle karşılaştırın. |

## `@staticmethod` kütüphanesinin sözleşmesi

- Her metoda `session` ve dışa aktarılan nesne kaydını açıkça verin. Oturumu test başında `with Fixture(...)` ile açın. Bir oturumda komutları sırayla yürütün.
- Karşılaştırma için `property_name` ve türü belli `expected` kullanın. `False`, boş metin ve okunamayan değer farklı sonuçlardır. Liste seçimini `selection`, onay kutusunu `selected`, uygulanan ayarı `applied_value` üzerinden sınayın.
- `timeout` tekil nesne edinme sınırıdır. `seconds` ise doğrulamanın toplam bekleme bütçesidir. Tekrar okuma gerekiyorsa her okumaya kalan bütçeyi verin. Zaman aşımı raporuna pencere, sekme, seçici, alan, beklenen ve son okunabilen değeri ekleyin. Bir yazma isteğinin sonucu belirsizse tekrar tıklamadan önce güncel durumu okuyun.
- `region=(x, y, width, height)` isteğe bağlı ekran alanı sınırıdır. Konumu test sırasında ölçün. Katalogdaki eski koordinatları ya da Python takma adını kimlik olarak kullanmayın.
- Uygulanabilirlik için güncel sağlayıcı verisini kullanın. Erişilebilir değer ve model rengi ekran görüntüsü olmadan sınanabilir. Piksel görünümü, örtülme veya çizim doğruluğu için ayrı görsel test yazın. Çalışan örneğin sentetik modelinden gelen bir gözlemi yerel erişilebilirlik kanıtı olarak kullanmayın.

Aşağıdaki betik Qt örneğinin General sekmesindeki Name ve Apply nesnelerini kullanır. `checkout` yolunu ve `playground_objects` dizinini kendi yerel klasörlerinize göre ayarlayın. Serbest alan ve değer beklemesini betik API’sine eklemek için ortak `wait_for_property` yordamını çalıştırıcı üzerinden kullanın.

```python
import os
import sys

checkout = r"C:\Object-Studio"
sys.path.insert(0, checkout)
sys.path.insert(0, os.path.join(checkout, "examples", "playground_objects.sikuli"))

from object_studio.fixture_client import Fixture
from playground_objects import qt_settings_window_general_name_textbox as name
from playground_objects import qt_settings_window_general_apply_button as apply_button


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
