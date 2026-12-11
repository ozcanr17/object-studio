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

1. `main.py` PyQt5 arayüzünü başlatır. `object_studio/ui.py` Inspector, özel etiket, sarı çerçeve, önizleme ve kayıt akışını yönetir.
2. `object_studio/capture.py` harness örneklerini başlatır, platform sonucunu ortak kayda dönüştürür ve etiket ilişkilerini kurar. `object_studio/platforms/` sağlayıcı alanlarını okur. `catalog.py` kalıcı seçiciyi ve kullanıcı etiketini ayrı tutar.
3. `object_studio/objects.py` veri modülünü yazar ve geri okur. `object_studio/export.py` önizleme, çakışma denetimi, yedek ve atomik yazımı sağlar. Yeni bir alan için önce sentetik fixture’da sağlayıcının gerçekten ne verdiğini ölçün. Değeri, durumu ve kaynağı `observation.provider_properties` içinde taşıyın.
4. Tüketicinin beklediği alanları ve türleri onaylı sentetik örnekle belgeleyin. Ayrı eşleme modülünü `OBJECTS["components"]` üzerinde doğrulayın. Özel ad, kimlik, grup veya yol varsa sağlayıcıdaki karşılığını belirleyin. Geçici adresi kalıcı kimliğe çevirmeyin. Kullanıcı etiketi ve tüketiciye ait eşleme tablosu ayrıdır.
5. Her değişikliği normal uygulama akışıyla, harness’ın başlattığı sentetik pencerelerde test edin. Unit, masaüstü ve yeniden içe alma sonuçlarını [handoff.md](handoff.md) dosyasına tarih, platform, komut ve kanıtla ekleyin. RHEL ve CentOS sonuçlarını ayrı kaydedin.

## İlk doğrulama

Qt örneğini açıp tarayın. Swing için JDK 11 ile Windows’ta `playground/java/build.ps1`, Linux’ta `bash playground/java/build.sh` kullanın. Linux bağımlılık envanteri için `bash tools/check_environment.sh` çalıştırın. Canlı taramada sekmeleri gezin ve kataloğu kaydedin. Kataloğu yeniden açıp özel etiketi, sağlayıcı alanlarını ve bileşen durumunu kontrol edin.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.windows_gui --objects-evidence
```

Hedef ortamın paketleri ve özel kontrol sağlayıcıları ayrı doğrulama gerektirir. Yerel laboratuvar yalnız proje sahibi sentetik pencereleri gözlemler.
