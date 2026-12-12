# çevrimdışı ortam için geliştirici ve AI devir notu

Bu belgeyi kaynak kodla birlikte yerel geliştiriciye veya çevrimdışı AI aracına verin. Güncel testleri [handoff.md](handoff.md), veri sözleşmesini [objects_format.md](objects_format.md), çalışma sınırlarını [AGENTS.md](../AGENTS.md) içinde okuyun.

## Programlar ve diller

| Gereksinim | Görevi |
|---|---|
| Python ve PyQt5 5.15 | Object Studio arayüzü ve Qt laboratuvarı. Kaynak kod Python 3.6 sözdizimiyle uyumludur. Windows proje ortamı Python 3.11 kullanır. |
| Windows UI Automation ve PowerShell | Windows’ta Qt örneğinin ağacını ve sağlayıcı özelliklerini okumak için. |
| JDK 11 ve Javac | Java Swing örneğini derlemek ve çalıştırmak için. Windows’ta x64 Java Access Bridge DLL’si gerekir. |
| X11, AT-SPI ve PyAT-SPI | Linux grafik oturumunda örneklerin erişilebilirlik verisi için. Swing’de uygun Java ATK Wrapper gerekir. GTK ve PyGObject, isteğe bağlı GTK örneğine aittir. |
| Git ve metin düzenleyici | Kaynak, kabul kriterleri ve değişiklik geçmişiyle çalışmak için. |
| SikuliX ve Jython 2.7 | Üretilen veri modülünü tüketici tarafında kullanmak için isteğe bağlı. |

Windows’ta `start.bat` dosyasına çift tıklayın. Linux grafik oturumunda `./start.sh` çalıştırın. Paketleri hedef sistem ve Python sürümü için hazırlayın. Sanal ortamı hedefte yetkili yerel arşivlerden oluşturun. [Kurulum](offline_setup.md) · [Windows manifesti](../requirements/windows.txt) · [Linux manifesti](../requirements/linux.txt) · [RHEL RPM envanteri](../requirements/linux-rhel8-rpm.txt)

## Geliştirme sırası

1. `main.py` PyQt5 arayüzünü başlatır. `object_studio/ui.py` Inspector, otomatik etiket, sarı çerçeve, önizleme ve kayıt akışını yönetir.
2. `object_studio/capture.py` harness örneklerini başlatır, platform sonucunu ortak kayda dönüştürür ve etiket ilişkilerini kurar. `object_studio/platforms/` sağlayıcı alanlarını okur. `catalog.py` seçici ile sağlayıcı gözlemini ayrı tutar.
3. `object_studio/objects.py` veri modülünü yazar ve geri okur. Her bileşen sola dayalı ayrı bir Python atamasıdır. `OBJECTS["components"]` atamaları dosya sonunda indeksler. `object_studio/export.py` önizleme, çakışma denetimi, yedek ve atomik yazımı sağlar. Yeni bir alan için önce sentetik fixture’da sağlayıcının gerçekten ne verdiğini ölçün. Değeri, durumu ve kaynağı `observation.provider_properties` içinde taşıyın.
4. Tüketicinin beklediği alanları ve türleri onaylı sentetik örnekle belgeleyin. Ayrı eşleme modülünü `OBJECTS["components"]` üzerinde doğrulayın. Özel ad, kimlik, grup veya yol varsa sağlayıcıdaki karşılığını belirleyin. Geçici adresi kalıcı kimliğe çevirmeyin. `identity_candidates` alanında görülen adayların yeniden başlatmalarda kararlı olup olmadığını sentetik örneklerde ölçün.
5. Her değişikliği normal uygulama akışıyla, harness’ın başlattığı sentetik pencerelerde test edin. Unit, masaüstü ve yeniden içe alma sonuçlarını [handoff.md](handoff.md) dosyasına tarih, platform, komut ve kanıtla ekleyin. RHEL ve CentOS sonuçlarını ayrı kaydedin.

Varsayılan `_objects.py` profili **Temel alanlar** olarak işaretlenir. Kimlik, seçici ve kontrol durumuna ek olarak ihtiyacınız olan alanları **Alanları seç** ile ekleyebilir veya **Tüm alanlar** ile sağlayıcının bütün gözlemlerini saklayabilirsiniz. Sentetik Qt ve Swing betiğinde güncel seçenekler `Fixture.get(component, "options")` ile canlı okunur. [Alan sözleşmesi](objects_format.md)

## İlk doğrulama

Qt örneğini açıp tarayın. Swing için JDK 11 ile Windows’ta `playground/java/build.ps1`, Linux’ta `bash playground/java/build.sh` kullanın. Linux bağımlılık envanteri için `bash tools/check_environment.sh` çalıştırın. Canlı taramada sekmeleri gezin ve kataloğu kaydedin. Kataloğu yeniden açıp etiket ilişkisini, sağlayıcı alanlarını ve bileşen durumunu kontrol edin.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.windows_gui --objects-evidence
```

Hedef ortamın paketleri ve özel kontrol sağlayıcıları ayrı doğrulama gerektirir. Yerel laboratuvar yalnız proje sahibi sentetik pencereleri gözlemler.

## Canlı işlemler ve doğrulama

Inspector’da **Oku** seçili bileşenin güncel erişilebilirlik görüntüsünü alır. Yazma, silme, seçim ve tıklama gibi komutlar tekil eşleşme doğrulandıktan sonra örneğin geçici yerel oturumuna iletilir. Qt veya Swing örneği komutu kendi arayüzünde uygular. Sonuç tekrar okunur ve ayrıntı paneline yansır. Uygun yerel çalışma ortamı hazırsa bu akış internet bağlantısı olmadan çalışır. Canlı işlemler Object Studio’nun başlattığı sentetik Qt ve Swing örneklerine aittir.

`tests/fixture_27.py` betiği `fixture_client.py` ile gerçek Qt ve Swing örneklerinde ekran görüntüsü kaydetmeden işlem yapar. `get` güncel bir özelliği okur. `set` alan türüne göre metin, sayı/tarih, seçenek veya onay durumu ayarlar. `copy` metni betiğe döndürür ve `paste` aynı değeri başka bir metin alanına yazar. `switch` örnekteki bir sekme yolunu açar. Ekran sınırı, görünürlük, seçim ve sağlayıcı rengi için her ölçümü kaynağı ve destek durumu ile birlikte değerlendirin. Piksel düzeyindeki görünüm, özel çizimler ve tüm ekrandaki kapatılma bu özelliklerden kesin olarak çıkarılamaz.

**Standart Java.** Swing kullanmayan Java masaüstü yazılımları `java.awt` denetimleri veya özel çizim kullanabilir. Windows’ta bunları birbirinden ayırmak için projedeki **Saf Java AWT örneği** bağımsız keşif ve okuma kanıtı sağlar. Gerçek destek kullanılan denetimin erişilebilirlik bağlamına bağlıdır. Swing’e özgü değiştirme kanalı AWT örneğinde bulunmaz. Sonraki erişim çalışmaları için sağlayıcının rol, değer, durum ve sınırlarını aynı türdeki sentetik denetim üzerinde ayrı ölçün.

Renk, sağlayıcı veya örnek açık bir değer bildirdiğinde kaynak etiketiyle saklanır. Ön plan, arka plan ve kenarlık ayrı gözlemlerdir. Aynı metin birden fazla renkte kalabilir. Durum anlamını ancak sentetik örneğin davranış sözleşmesi doğruluyorsa eşleyin.

Bir alanı düzenledikten sonra uygulanan değeri bağımsız bir okuma ile karşılaştırın. Sentetik General örneğinde taslak Name kutusunda, uygulanan değer ayrı ve salt okunur Status alanında yer alır. Farklı bir taslak yazın, Apply öncesinde eski onayın veya doğrulanmamış durumun kaldığını kontrol edin, sonra Apply sonrasında bağımsız değeri okuyun. Aynı değeri yeniden yazmak yeni bir uygulama olayını kanıtlamaz. Böyle bir ayrım gerekiyorsa sentetik örnekte artan bir onay sayacı veya yeni durum bildirimi ekleyip onu test edin.
