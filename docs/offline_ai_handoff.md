# Çevrimdışı geliştirici ve AI devir notu

Bu rehberi Object Studio’nun kaynak koduyla birlikte yerel geliştiriciye veya çevrimdışı AI’ya verin. Güncel kanıtlar için [handoff.md](handoff.md), kapsam için [AGENTS.md](../AGENTS.md), kabul ölçütleri için [specs/](../specs/) belgelerini okuyun. Object Studio yalnızca depodaki yetkili sentetik laboratuvar örnekleriyle doğrulanır.

## Küçük bağlamla çalışmaya başlama

Proje kökünü açın. Model dosya okuyamıyorsa önce `AGENTS.md`, [devir notunun](handoff.md) ilgili bölümü ve aşağıdaki kaynak haritasından tek bir işlev ile testini verin. Terminal erişimi yoksa komutu yerel geliştirici çalıştırsın. Modele yalnız sentetik girdi, beklenen sonuç ve gerektiği kadar ayıklanmış hata metni verin. Kodun çalışması için model gerekmez.

1. Bir oturumda tek belirti seçin. Örneğin **aynı sekmedeki iki alan tek etiketi paylaşıyor**. Mevcut davranışı önce testle gösterin. [Etiket inceleme görevi](../.agents/skills/fixture-review/SKILL.md) doğrudan metin olarak da kullanılabilir.
2. Kırılmanın ilk görüldüğü aşamayı bulun. Pencere yoksa oturumu, pencere var ama çocuk yoksa sağlayıcıyı, ham nesne var ama katalogda yoksa `capture.normalize` ve `catalog.Catalog.merge` işlevlerini inceleyin. Diğer inceleyicinin gözlemi yeni bir sentetik test önerebilir. Uygulama diğer aracın kurallarını kendiliğinden öğrenmez.
3. Değişiklikten sonra aynı testi tekrarlayın. Aşağıdaki doğrulama sırasını izleyin. [Doğrudan başlatma](direct_desktop.md) ve kayıtlı model sonuçlarını ayrı yazın. Tek bir ortamda geçen testi tüm platformlara genellemeyin.
4. Oturum kesilmeden önce `docs/handoff.md` içinde güncel hedefi, değişen dosyaları, son geçen ve ilk başarısız komutu, kalan tek sonraki adımı belirtin. Git varsa `git status --short` ve `git diff --stat` ile kaydedilmemiş işi kontrol edin. Arşivde Git yoksa sürüm numarasını ve değişen kaynakların yerel kopyasını saklayın. Yeni oturumda önce son testi tekrarlayın.

## Erişilebilirlikte alternatifleri sırayla sınama

Bu kararlar yalnızca projedeki sentetik testler içindir. Aynı ekranı gören iki inceleyici farklı kaynaklardan veri alabilir. Yirmi dolu alan görmek, diğer sağlayıcıda aynı alanların veya yazma izninin bulunduğunu kanıtlamaz.

| Belirti | Önce neyi sınamalı | Sonuç nasıl kaydedilmeli |
|---|---|---|
| Hiç pencere yok | [Oturum denetimi](linux_sessions.md), kullanıcı, grafik oturumu ve test girişinin doğrulanması | Pencere eşleşmedi, veri yolu yok ve hedef desteklenmiyor durumlarını ayırın. |
| Yalnızca kök var | Aynı masaüstünde bilinen Qt testiyle sağlayıcıyı doğrulayın. JavaFX için aşağıdaki ayrı laboratuvarları karşılaştırın. | Kökü gördüyseniz bile alt nesne sayısını ayrıca yazın. Eksik ağacı etiket tahmini tamamlayamaz. |
| Rol var, ad yok | [AT-SPI etiket ilişkileri](https://docs.gtk.org/atspi2/enum.RelationType.html) ve [Qt erişilebilirlik arayüzü](https://doc.qt.io/qt-6/qaccessibleinterface.html) üzerinden yayımlanan ilişki, ad ve kapsama bakın. | Tekil ilişkiyi yerleşim çıkarımından ayırın. Birden fazla aday varsa bağlamayın. |
| Değer var, yazma yok | Windows için [UI Automation kalıplarını](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/ui-automation-control-patterns-overview), Linux için yayımlanan Action, Value, Selection ve EditableText arayüzlerini karşılaştırın. | Desteklenmeyen eylemi sunmayın. İşlem kabulü ve ardından okunan durumu ayrı kaydedin. |
| Satırlar eksik | Laboratuvarda listeyi açıp görünür satırlar değişirken tekrar okuyun. Beklenen ve okunan hücre sayısını karşılaştırın. | Kısmi görünümü tam veri saymayın. [Ölçümler](third_party_audit.md) ile karşılaştırın. |

Windows Swing/AWT için [Java Access Bridge](https://docs.oracle.com/en/java/javase/11/access/java-access-bridge-overview.html), Linux Swing/AWT için uyumlu Java ATK Wrapper ayrı test yollarıdır. [JavaFX Node erişilebilirlik bilgileri](https://openjfx.io/javadoc/25/javafx.graphics/javafx/scene/Node.html) sahne içinde var olabilir. Bunların işletim sistemine aktarımı ayrıca ölçülür. Model, Preloader ve AccessibleFxLab farklı deneylerdir. Standart JavaFX penceresine sonradan bu yetenekleri kazandırmazlar. Bu bağlantılar referanstır. Testleri çalıştırmak için ağ gerekmez.

## Yeni oturum için JavaFX ve diğer Inspector

[Inspector ile Preloader](offline_setup.md#inspector-ile-javafx-preloader) tam uygulama testidir. `tests/java/FxStartupCheck.java` ise yalnızca tek seferlik okuma deneyi. İkisini ayrı değerlendirin. Çalışan entegrasyon `playground/java/preloader/InventoryPreloader.java` ve `capture.scan_javafx_model` kullanır. Preloader sınıfını derlemek için `tools.build_fx_preloader` yeterlidir. Uygulama JAR’ını yeniden üretmeyin. `tests/test_preloader.py` başlatma koşullarını, `tests/preloader_linux.py` gerçek iki pencereli akışı kontrol eder. Uygulamadaki model ve Preloader kaynağı ayrı kalmalıdır.

Sahadaki ilk koşum için [adım adım devir planını ve geri getirilecek dosyaları](handoff.md#ikinci-bir-inceleyiciyle-karşılaştırma) izleyin. Diğer Inspector’ın yetenekleri bilinmiyor. [Karşılaştırma rehberi](inspector_comparison.md) ve [doldurulabilir tablo](inspector_comparison.csv) ile aynı laboratuvarda gözlem yapın. Veri sözleşmesi alınmadan API veya seçici uydurmayın. Önce yalnızca izinli sentetik çıktılardaki farkları raporlayın.

## Hesap ve sağlayıcıyı ayırt edin

[Linux oturum rehberinden](linux_sessions.md) başlayın. Terminaldeki root ile masaüstü menüsünün kullanıcısı farklı olabilir. Aynı UID, grafik oturumu, AT-SPI erişimi ve desteklenen laboratuvar kimliğini ayrı ayrı doğrulayın. Hesaplar arası erişim açmayın. Eksik sağlayıcıyı boş veri olarak kaydetmeyin.

Doğrudan başlatılan proje laboratuvarlarında yol `fixture_registry.IndependentLab` → `capture` → Linux'ta `platforms/atspi.py`, Windows'ta `platforms/windows.py` şeklindedir. `lab_actions` gerçek arayüzlerden izin verilen işlemleri türetir. `lab_action` güncel adresi ve durumu sınar. `fixture_client.Fixture(existing_pid=...)` Linux'ta Inspector açmadan kullanılabilir. [SikuliX sınaması](sikulix_automation.md#bağımsız-linux-laboratuvarı)

Standart JavaFX, kayıtlı sentetik model ve `AccessibleFxLab.java` farklı deneylerdir. Sonuncusu `FxPlayground.java` ile sahneyi paylaşır, etkin sayfanın bazı denetimlerini Java ATK Wrapper’a sunar. Tam JDK 11 ile sınandı. Java 25’te önce `jdk.unsupported.desktop` modülünü doğrulayın. Sonraki testte gerçek kontrolün durumunu bağımsız bir sonuç alanından okuyun. Bir düğmeye basılmasını iş sonucuyla eş tutmayın. Java kaynakları değişirse laboratuvar JAR’ını güncelleyin.

[JAR’ı değiştirmeden açılış testi](offline_setup.md#javafx-uygulama-jarını-değiştirmeden-okuma) Java 11 ve 25’te çalıştı. Burada ayrı bir JavaFX Preloader test sınıfı başlangıçta yüklenir. Uygulama kodu ve JAR değişmese de başlatma komutu değişir. Yalnız mevcut açık pencerenin incelenmesine izin veriliyorsa bu testin sonuçlarını AT-SPI kapsamına dahil etmeyin. İlk CSS eşleşmesi açılır listenin içindeki listeyi döndürebilir. Kapsamı üst bileşen ve beklenen tür ile doğrulayın.

## İlk açılış

| Platform | Inspector | Bağımsız örnekler |
| --- | --- | --- |
| Windows x64 | `start.bat` | `open-qt.bat`, `open-javafx.bat` |
| RHEL 8.10 ve CentOS 8 x64, X11 | `bash start.sh` | `bash open-qt.sh`, `bash open-javafx.sh` |

Linux’ta önce `bash setup-linux.sh --check` çalıştırın. Bu komut paket kurmadan ve ağa çıkmadan Python modüllerini, grafik oturumunu ve sentetik çalışma ortamlarını denetler. Studio ve örnekleri aynı kullanıcı, grafik oturumu ve kaynak klasöründen açın. Root laboratuvar testi için üç başlatıcıyı da aynı root oturumunda çalıştırın. Arşiv, yorumlayıcı seçimi, eksik RPM’ler ve X11 oturumu için [çevrimdışı kurulum](offline_setup.md) ve [platform paketleri](offline_packages.md) belgelerini kullanın.

**Canlı Tarama → örnek pencerenin içi** veya **Tıklayarak Seç → Name** akışını sınayın. Hedef eşlemesini `fixture_registry.clicked_target`, Linux pencere çözümünü `platforms/x11_windows.py` yönetir. Önce `tests.test_click_target` ile çakışma ve oturum sürümünü, sonra grafik oturumunda `python -m tests.sample_smoke javafx` ile gerçek tıklamaları kontrol edin. Linux masaüstü testi fare girdisi üretmek için `xdotool` kullanır. Inspector seçimi doğrudan X11 ve XCB üzerinden yapar.

Inspector, PyQt5 5.15 ile Python kaynaklarından açılır. Python 3.6 sözdizimini koruyun. Windows geliştirme ortamı Python 3.11 kullanır. Python, yardım veya stil düzenlemesinden sonra uygulamayı yeniden açmanız yeterlidir. Hazır JavaFX örneği, JAR ve platforma uygun OpenJFX ile açılır. `FxPlayground.java` veya JAR’a eklenen `inventory.css` değişirse yalnızca JavaFX örneğini JDK 11 ve OpenJFX ile yeniden paketleyin. Windows hazırlama makinesinde `tools.package_offline.build_javafx()` bunu yapar. `playground/java/build.sh` eski Swing/AWT laboratuvarı içindir. [JavaFX kurulumu](offline_setup.md#javafx-ve-vmware-paylaşılan-kaynak-klasörü)

## AT-SPI hangi nesneleri bulabilir?

Linux’ta PyAT-SPI, erişilebilirlik sağlayıcısının yayımladığı nesne ağacıyla konuşur. Sağlayıcı daha önce test etmediğimiz bir denetimin rolünü, metnini, sayısal değerini, durumunu veya seçimini yayımlarsa bu bilgi okunabilir. AT-SPI özel bir çizimin iç parçalarını, bellekteki verileri veya sanallaştırılmış denetimlerin yayımlanmayan satırlarını kendi başına oluşturamaz. Rol bilgisi tek başına yazma veya seçme işlemini garanti etmez. [AT-SPI arayüzleri](https://docs.gtk.org/atspi2/)

- **Qt laboratuvarı** Windows’ta UI Automation, Linux’ta AT-SPI üzerinden gözlenir. Bazı liste ve tablo değerleri ayrı kaynak etiketiyle sentetik modelden tamamlanır.
- **JavaFX laboratuvarı** varsayılan olarak denetimlerin durumunu kendi yerel sentetik modelinden bildirir. CentOS’ta iki OpenJFX sürümünde gerçek sağlayıcı yalnız pencereyi yayımladı. **AWT ve Swing** için gerçek AT-SPI okuması uyumlu Java ATK Wrapper ile ayrıca doğrulandı. Yeniden ölçüm için `bash start.sh --check-atspi --json .evidence/linux-atspi.json` kullanın. [Java çalışma ortamı ve köprü](offline_setup.md#awt-ve-swing-ile-gerçek-at-spi)
- **JavaFX sahne ağacı** aynı JVM’de açık API’lerle okunur. `FxPlayground.java`, Canlı Tarama’da standart denetimleri sekme kapsamıyla ve `JavaFX scene graph` kaynağıyla özel yerel oturum dizinine yayımlar. `tests/java/FxSceneProbe.java` doğrudan sahne ağacını, `tests/sample_smoke.py` ise bağımsız örnekten Inspector’a kadar gerçek akışı sınar. Çizilmiş bir gösterge için anlamsal değer, onu süren modelden bildirilir. [Yeniden üretim komutları](offline_setup.md#javafx-sahne-ağacını-at-spi-olmadan-sınama)
- **Özel çizim** sağlayıcıda tek bir çizim alanı olarak görünebilir. Sentetik bir kontrol erişilebilirlik arayüzüne veya örnek veri sözleşmesine sayısal değer eklerse o değeri kaynağıyla birlikte okuyun. Piksel ölçümü yalnız ölçülen görsel kanıttır.
- **Eksik gözlem** durumunu koruyun. `unsupported` sağlayıcının özelliği sunmadığını, `unavailable` okumanın tamamlanamadığını, `unknown` bilginin doğrulanamadığını belirtir. `false`, sıfır ve boş değer desteklenen bir okumanın gerçek sonucu olabilir.

Windows ve CentOS üzerindeki sentetik testler ile RHEL 8.10’da açık kalan doğrulamalar [handoff.md](handoff.md) içindedir. Yeni bir oturum için bağımlılıkları ve sağlayıcı çıktısını ayrıca ölçün.

## Kaynak haritası

| Yapılacak iş | Başlanacak yer |
| --- | --- |
| Inspector, kontrol alanları ve iki dilli yardım | `main.py`, `object_studio/ui.py`, `object_studio/i18n.py`, `object_studio/ui_text.py` |
| Sentetik oturum, pencere kapsamı, okuma ve eylemler | `object_studio/capture.py`, `object_studio/fixture_registry.py`, `object_studio/platforms/`, `playground/` |
| Etiket, alias, gözlem ve kimlik | `object_studio/catalog.py`, `object_studio/comparison.py` |
| Dışa aktarım, alan seçimi ve yeniden açma | `object_studio/objects.py`, `object_studio/export_fields.py`, `object_studio/export.py` |
| Dışa Aktar → Fonksiyon Taslakları | `object_studio/function_templates.py`, `tests/test_function_templates.py`, `docs/sikulix_automation.md`. Kullanıcı taslakları tür bazında ayarlarda saklanır. Paketleyici fabrika taslaklarını `examples/object_studio_functions.py` olarak üretir. Önceki kontrol betikleri için `drafts.py` korunur. |
| Python/Jython 2.7 sentetik test istemcisi | `object_studio/fixture_client.py`, `object_studio/fixture_rpc.py`, [SikuliX sözleşmesi](sikulix_automation.md) |
| Başlatıcılar ve platform arşivi | `start.bat`, `start.sh`, `setup-linux.sh`, `requirements/`, `tools/package_offline.py` |

Kaynak etiketi, Python alias’ı ve teknik locator ayrı kalır. HWND, XID, PID, erişilebilirlik yolu ve ekran koordinatları anlık teşhis verisidir. Eşleşme belirsizse işlem yapılmaz. Yeni bir özellikte önce sağlayıcının gerçekten ne bildirdiğini sentetik örnekte ölçün. Değer ve kaynakla birlikte destek durumunu, gerektiğinde ham alanı `observation.provider_properties` içinde saklayın. [Nesne dosyası sözleşmesi](objects_format.md)

## Bir değişikliği nasıl devralmalı?

Aşağıdaki metni çevrimdışı AI’ya çalışma isteği olarak verin.

> Object Studio’nun kaynak ağacındasın. Önce AGENTS.md, specs ve docs/handoff.md dosyalarını oku. Son talebe ilgili sentetik Qt veya JavaFX örneğinde tekrar üretilebilen bir testle başla. Ham sağlayıcı gözlemini ve katalog kaydını ayrı incele. Eksik bir alanın gerçekten yayımlanıp yayımlanmadığını ölç. Gerekli en küçük ortak değişikliği yap. Türkçe ve İngilizce UI metinlerini birlikte güncelle. Python 3.6 ve 3.11 uyumluluğunu, çevrimdışı başlatmayı ve önceki katalogların açılmasını koru. Yalnızca depodaki sentetik laboratuvar pencerelerini kullan. Sonucu komut, platform, kullanıcı, veri kaynağı ve PASS/FAIL/BLOCKED/NOT RUN olarak docs/handoff.md içine yaz.

1. Önce `python -m unittest discover -s tests -q` çalıştırın. Hedefte kullanılan Python yorumlayıcısını belirtin.
2. Grafik oturumunda `python -m tests.sample_smoke qt javafx --evidence .evidence/samples` ile pencere, sekme, kontrol ve sonuçları gerçek örneklerde sınayın. Linux’ta `setup-linux.sh --check` sonucunu da kaydedin. Paketi doğrularken arşivden çıkan başlatıcıları ayrıca çalıştırın.
3. **Kontrol** için eşleşme, zaman aşımı ve gereken yerde iptal senaryosu kullanın. Apply testi için taslak değerden ayrı, örneğin yayımladığı uygulanan değeri okuyun. Renk değişimini tek başına kabul kanıtı saymayın.
4. Dışa aktarım değiştiyse `<proje>_objects_lib.sikuli/<proje>_objects_lib.py` dosyasını önizleyin, kaydedin ve tekrar açın. Temel alanların ve el ile düzenlenmiş verinin korunduğunu doğrulayın. [SikuliX ve Jython test akışı](sikulix_automation.md)
