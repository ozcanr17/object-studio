# Mimari

Object Studio tek PyQt5 masaüstü uygulamasıdır. Ürün UI’ı Qt 5.15.0 API tabanını ve Python 3.6 sözdizimini hedefler. Studio Python kaynaklarından açılır. Java laboratuvarı kaynakları değiştiğinde ilgili JAR ayrı hazırlanır ve çevrimdışı dağıtıma hazır olarak eklenir.

| Katman | Sorumluluk |
|---|---|
| `main.py`, `object_studio/ui.py`, `object_studio/ui_text.py` | Türkçe ve İngilizce iki panelli Inspector, nesne ağacı, tablo görünümü, çevrimdışı yardım ve dışa aktarma |
| `capture.py`, `fixture_registry.py` | Sentetik örnek oturumları, kayıtlı hedefler, pencere kapsamı ve sağlayıcı gözlemlerini ortak modele dönüştürme |
| `platforms/` | Qt için Windows UI Automation, Swing ve AWT için Windows Java Access Bridge, Linux için PyAT-SPI ve X11 Pick. Her modül ilgili platformda yüklenir. |
| `catalog.py` | Gözlemler, kalıcı locator, kaynak ve özellik durumu, katalog birleştirme ve alias doğrulama |
| `export.py` | Ortak JSON ve Jython 2.7 sözdizimli deklaratif tanımlar, diff, çakışma denetimi, yedek ve kayıt |
| `playground/` | Bağımsız Qt ve JavaFX laboratuvarları ve önceki Swing, AWT ve GTK test örnekleri |

## Yakalama ve nesne kimliği

Windows adaptörü erişim ağacını yetkili sentetik sürecin PID’sine ait, beklenen başlıklı pencere handle’ından açar. Linux adaptörü AT-SPI kayıt defterindeki örnek PID’sinin pencerelerini okur. X11 Pick, aktif pencere PID’sini ve örnek koordinatlarını doğrular. İkincil pencereler kendi köklerinden okunur. Platform çağrıları kaynak bilgisi taşır. JavaFX laboratuvarının varsayılan sentetik modeli, kendi denetimlerinin gerçek durumunu ayrı bir kaynak olarak bildirir.

Canlı Tarama ve Tıklayarak Seç önce tıklamayı bekler. Linux X11’de geçici fare yakalama sırasında XCB ile tıklama noktasındaki en üst pencerenin çerçeveleri izlenir. Windows’ta yerel pencere tanıtıcısı ve sahibi çözülür. Kayıtlı akışta tıklanan sürece ait tekil, geçerli laboratuvar kaydı ve bilinen pencere adı eşleşirse arka planda okuma başlar. Aynı başlık, benzer sınıf adı veya koordinat yeterli değildir. Linux’ta kullanıcı, özel oturum dizininin izinleri, ekran, başlatıcı ve alt sürecin kimliği doğrulanır. Güncel `object-studio-lab/1` başlatıcıları aynı kullanıcı ve ekranda farklı proje kopyalarından çalışabilir. Sürümsüz kayıtlar için aynı kaynak dizini şartı sürer. Oturumu kapatmak bağımsız örneği sonlandırmaz.

Linux’ta kayıt bulunmadığında yalnız iki proje laboratuvarı için `IndependentLab` yolu vardır. Aynı kullanıcı, süreç başlangıç kimliği, çalıştırılabilir dosya, proje betiği veya JAR yolu ve beklenen başlık doğrulanır. Yalnız başlıktan uygulama seçilmez. AT-SPI oturumu ortak olmalıdır. Uygulama bir işlem dosyası veya model dosyası kullanmaz. Okuma ve eylem desteği her düğümün yayımladığı arayüzlerden gelir. Metin ve işaret durumu geri okunur. Düğme tıklamasının iş sonucunu betik ayrıca doğrular. [Oturumlar ve sınırlar](linux_sessions.md)

JavaFX örneği aynı özel yerel oturumun içinden mantıksal sahne ağacındaki ek denetimleri raporlar. `Tab.getContent()` iç sekme kapsamını, `Label.getLabelFor()` etiket bağını taşır. Denetim derileri gezilmez. Sahne ağacından bulunan kayıtlar salt okunur ve sağlayıcı adı katalogda saklanır.

[Windows UI Automation](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-obtainingelements), [Java Access Bridge 11 API](https://docs.oracle.com/en/java/javase/11/access/java-access-bridge-api.html) ve [AT-SPI Accessible API](https://gnome.pages.gitlab.gnome.org/at-spi2-core/libatspi/class.Accessible.html).

Pencere taraması ve canlı tarama Qt iş havuzunda çalışır. Windows yerel taramalarını iptal etmek için yardımcı işlem kapatılır. Canlı tarama seçili kayıtlı sentetik hedefin açık ana ve ikincil pencerelerini kapsar. Canlı tarama anlık görüntüler alır, tekil nesne sayısını durum çubuğunda gösterir ve değişiklikleri doğrudan kataloğa ekler. Çok kısa durumlar iki görüntü arasına denk gelebilir. Sanallaştırılmış listelerde kullanıcı yeni görünür alanları ortaya çıkardıkça erişilebilir seçenekler birikir. Sağlayıcı toplam seçenek sayısını sunmazsa kapsam `unknown` kalır. Tıklamayla yakalanan nesne katalogda seçilir. Şekillerin ayrı erişilebilirlik düğümü yoksa çizim özelliği `unsupported` olarak gösterilir. Renk gözlemlenemediğinde `unknown` kalır.

Pencere, sekme, etiket, sütun adı ve hücre değeri kaynak dilinde görünür. Arayüz etiketleri Türkçe ve İngilizce gösterilebilir. İç içe sekmeler katalogda yol olarak saklanır. Gözlemlenen geometri ekran sırası çıkarmakta kullanılır. Etiket ile alan aynı kapsamda tekil bir eşleşme oluşturduğunda tek nesne gösterilir. Teknik seçici ayrı kalır.

Qt 5 UI Automation sağlayıcısı uzun listelerin yalnızca görünür öğelerini sunabilir. Harness tarafından başlatılan Qt örneği, gerçek liste ve tablo modellerini geçici bir yerel dosyada salt okunur anlık veri olarak yayımlar. Inspector bu veriyi yalnızca yerel erişilebilirlik ağacındaki tekil eşleşen bileşenlerde tamamlayıcı kaynak olarak gösterir. Swing seçenekleri ve hücreleri Java Access Bridge üzerinden okunur. Tamamlanamayan gözlemler kapsam göstergesinde belirtilir. Tablo sıralaması Inspector'a aittir. Hücre seçimi, sıralamadan bağımsız olarak kaynak koordinatını kullanır.

## Inspector işlemleri

Inspector, yeni bir yerel taramayla seçicinin tek bir gözlemlenebilir nesneye karşılık geldiğini doğrular. **Oku** bu taramanın değerini gösterir. Yazma, silme, tıklama, işaretleme, seçenek seçme ve sayı veya tarih değiştirme gibi işlemler, nesnenin türüne ve canlı durumuna bağlıdır. Inspector isteği örneğin geçici oturum dizinine bırakır. Örnek kendi arayüz iş parçacığında görünür ve etkin hedefi yeniden doğrular, işlemi uygular ve sonuç dosyasıyla yanıt döner. Inspector ardından açık örnek pencerelerini arka planda yeniden okur. Geçici oturum yalnızca proje içi sentetik örneğe aittir.

Etiket eşleştirmesinde UI Automation’ın ilişki bilgisi ve Swing için Java Access Bridge’in Label For ilişkisi önceliklidir. İlişki yoksa yalnızca tekil ve aynı kapsamdaki yerleşim eşleşmesi kullanılır. [Java Accessibility API](https://docs.oracle.com/en/java/javase/11/docs/api/java.desktop/javax/accessibility/AccessibleRelation.html)

Ağaçtan yeniden adlandırma bir katalog işlemidir. Özgün pencere, sekme ve seçici kimlikleri erişim kapsamını belirler. Görünen adlar yeniden taramada ve katalog dışa aktarmada korunur. Otomatik Python adları yeni kapsamı izler, elle özelleştirilmiş adlar korunur.

Depodaki sentetik betik testleri CPython/Jython 2.7 uyumlu `fixture_client.py` istemcisini ayrı olarak kullanabilir. İstemci alt süreç olarak Object Studio’nun Python 3 örnek çalıştırıcısını başlatır ve standart giriş/çıkışta JSON kullanır. Çalıştırıcı kendisinin başlattığı Qt, JavaFX veya eski Swing örneğine erişir. Katalog seçicisini her işlemde yeniden çözer. Inspector ve sentetik betikler okuma, temizleme, seçim ve yazma için aynı yerel işlem katmanını kullanır. Inspector’ın bağımsız başlatıcıdan açılan hedefleri yerel sentetik oturum kaydıyla sınırlıdır. Linux’ta başlatıcının kendi AT-SPI oturumu ayrıysa yalnız kendi örneğinin pencere ve erişilebilirlik sorgularına cevap veren yerel kanal kullanılır. [SikuliX istemci sözleşmesi](sikulix_automation.md)

Yazı tipi ailesi, ağırlığı ve boyutu Qt ayarlarında saklanır. `typography.py`, seçilebilen aileleri ve ağırlıkları tanımlar. Açık lisanslı statik fontlar uygulamayla birlikte gelir. Qt, izin verilen sistem fontlarına yerel veritabanından erişir. İşlem ikonları yerel Material SVG dosyalarından yüklenir ve etkin temaya göre renklendirilir. [Font ve lisans envanteri](../object_studio/assets/fonts/README.md) · [Material Icons](https://github.com/google/material-design-icons)

Kalıcı locator fixture, pencere, sekme, panel, rol ve erişilebilir adı kullanır. Alias önerisinde fixture öneki, kapsam, label ve rol bulunur. Aynı locator tek snapshot’ta birden fazla dönerse kayıtlar belirsiz işaretlenir ve export engellenir. Koordinat, PID, HWND ve Java referansları geçici yakalama verileridir. Veri hücreleri tablo gözlemi içinde, seçenekler kontrolün seçenekleri olarak tutulur. Ayrı sabit kimliği olan bir sentetik widget için fixture tarafından sunulan semantik anahtar kullanılabilir.

## Dışa aktarma

Önizleme dosya oluşturmaz. Onaylanan plan bilinen dosyaları bir dizin kilidi altında karşılaştırır, değişen mevcut dosyaları yedekler ve her dosyayı geçici dosyadan atomik olarak değiştirir. Python dosyasının marker dışındaki baytları korunur. Mevcut dosya önizleme sonrasında değişmişse onaylı plan durur. İşlem sırasında hata alınırsa değiştirilmiş dosyalar mümkün olduğu ölçüde geri alınır. Katalog ve örnek fonksiyonlar yerel, sentetik ve deklaratiftir.

Nesne dışa aktarımı seçilen kapsamı tek `<proje>_objects_lib.sikuli/<proje>_objects_lib.py` modülüne yazar. Her bileşen kendi Python 2.7 uyumlu literal atamasındadır. Dosya sonundaki `OBJECTS` bu atamaları indeksler. AST okuyucu yalnızca tekil, önceki literal atamaları çözer. Eski literal Python ve JSON katalogları okunabilir.

Her kayıt ortak özellikler ve sağlayıcı gözleminden oluşur. Teknik seçici ayrı saklanır. Etiket ilişkisi sağlayıcının bağıyla veya aynı kapsayıcıda tekil bir bitişik eşleşmeyle kurulur. Kimlik adayları pencere görüntüsündeki eşleşme sayılarıyla tutulur. Win32 UIA bildirilen özellik ve örüntüleri dinamik olarak sorgular. Java Access Bridge kullanılabilir bağlam alanlarını ve ilişkileri, AT-SPI kullanılabilir nesne özniteliklerini, durum ve arayüz verilerini taşır. Ham anlık ağaç yolu, UIA çalışma kimliği, mümkün olduğunda erişilebilirlik yolu ve ekran sınırları gözleme aittir. [Alan sözleşmesi](objects_format.md)

**Göster** doğrulama taraması yapar. Qt veya Swing hedef sekmesi kapalıysa kayıtlı sekme yolunu açar ve yeniden tarar. Yalnız tekil ve görünür eşleşme için tıklamaları geçiren sarı çerçeve gösterilir.

## Arayüz dili ve Java kapsamı

`ui.py` arayüz metnini gösterim sırasında `i18n.py` üzerinden çözer. Yeni metnin İngilizce karşılığını aynı değişiklikte ekleyin. `ui_text.py` iki çevrimdışı yardım sayfasını, sağlayıcı etiketlerini ve hata sunumunu taşır. Dil değişimi mevcut katalog, seçili kayıtlar, önizleme ve oturum korunarak arayüzü yeniler. Geçmiş olaylar kaydedildikleri dilde kalır. Kaynak bileşen adı, değer ve seçiciler çevrilmez.

JDK 11 ile derlenen `AwtPlayground` standart `java.awt` denetimlerini Swing’den bağımsız çalıştırır. Harness aynı Java köprüsü üzerinden kendi AWT penceresini keşfeder. AWT sağlayıcısının erişilebilirlik ağacı ve özellik desteği Swing’den ayrı ölçülür. AWT örneği okuma kapsamındadır. Java örneği AccessibleComponent ön ve arka plan renklerini, Choice seçenekleri ile seçili indeksi ve Label metnini kendi erişilebilir açıklamasında yayımlar. JAB sınırı için 1024 karaktere ulaşan açıklama yayımlanmaz. Tüketici seçenek sayısını, kodlamayı ve indeksi doğrular. Canvas görünürken çizilen BufferedImage içindeki iki piksel ayrı kaynakla raporlanır. Bu örneğe özgü veri sözleşmesi üçüncü taraf Java programlarında varsayılmaz. Java ile çizilmiş özel içerik için Canvas düğümünün bulunması, içindeki çizimlerin ayrı erişilebilir bileşenler olduğunu göstermez.

## Referans ve çizim kanıtı

Referans, oturumda dondurulan bir katalog veya güvenli içe aktarıcıyla okunan mevcut bir dosyadır. `comparison.py` teknik seçicileri eşler, eşleşme tekilse gözlem durumunu ve bildirilen özellikleri karşılaştırır. PID, çalışma kimliği, masaüstü koordinatı, zaman damgası ve alias eşleşme anahtarı olarak kullanılmaz. Gizlenen bir nesne için katman son okunan değeri hatırlayabilir. Bu durumda karşılaştırma görünürlük ya da erişim durumundaki farkı verir ve eski değeri yeni okunmuş saymaz. Bir katalogda olup diğerinde bulunmayan kayıt, kapsam farkı olarak gösterilir. JSON raporu önce ve sonra değerlerini ve kayıt sayılarını taşır.

Squish, nesne özelliklerini ve görsel çıktıyı ayrı doğrulama noktalarıyla ele alır. Accessibility Insights, sağlayıcının sunduğu UI Automation özelliklerine odaklanır. Object Studio erişilebilirlik ve çizim kanıtını ayrı kaynak bilgileriyle tutar. [Squish doğrulama noktaları](https://doc.qt.io/squish/how-to-create-and-use-verification-points.html) · [Accessibility Insights](https://canary.accessibilityinsights.io/docs/windows/getstarted/inspect/)

Özel çizim yüzeyi erişilebilirlik sağlayıcısında tek bileşen olarak görülebilir. Semantik alt öğeler, uygulamanın sunduğu erişilebilirlik arayüzüne bağlıdır. Qt sentetik geometri örneği, kendi QPainter yüzeyini bellekte oluşturur ve yalnızca dört piksel örneğini yerel laboratuvar veri kanalıyla bildirir. Uygulama bunları `rendered_colors` olarak, kaynağını belirterek dışa aktarır. Ölçüm ekranın tamamını veya özel OpenGL uygulamalarını kapsamaz. [Qt özel bileşen erişilebilirliği](https://doc.qt.io/QT-6/accessible-qwidget.html)

## Envanter laboratuvarı için isteğe bağlı Preloader

Başlatıcı `--preloader` seçildiğinde ayrı yardımcı JAR’ı sınıf yoluna ekler. Standart ana sınıf korunur. Yardımcı yalnız `FxPlayground` sınıfı ve tekil envanter penceresi eşleşince çalışır. Uygulamanın eski veri ve işlem değişkenleri verilmez. Kayıtta `preloader` bilgisi ve ayrı `preloader.json` dosyası kullanılır. Kaynak `JavaFX inventory preloader` olarak izlenir. Varsayılan yerel model ve AT-SPI seçimi değişmez.

JavaFX iş parçacığında 125 ms aralıkla sekmelerin, bölünmüş panelin ve grup içeriğinin mantıksal ağacı okunur. Açılır liste iç görünümü bağımsız liste sayılmaz. Sadece farklılaşan durum veya işlem sonrası sonuç atomik olarak yazılır. Denetim adresi tam sekme yolu, panel, ad ve türle eşleşmelidir. İşlem öncesi görünürlük, tekillik ve düzenleme desteği denetlenir. Yalnız sınırlı laboratuvar eylemleri kabul edilir. Özel oturumdaki istek ve cevap dosyaları mevcut Inspector protokolünü kullanır. Apply sonucu ayrı Status veya doğrulama durumu üzerinden ölçülür.

Bu yapı önceden açılmış bir JVM’e bağlanmaz. Kaynak ve JAR aynı kalsa da ayrı Java kodu başlangıçta yüklenir. Laboratuvar dışı genel erişim katmanı yoktur. Büyük veri kümelerinde her aralıkta tüm tabloyu tekrar okuma maliyeti ayrıca ölçülmelidir.

## Bağımsız laboratuvar penceresi doğrulaması

Pencere seçiminden sonra arka plan işi, pencere sahibinin PID’sini ve süreç başlangıç kimliğini doğrular. Bilinen pencere başlığı bir adaydır. Windows’ta [Win32_Process](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-process), Linux’ta seçili sürecin `/proc` girdisi bağımsız laboratuvarın bilinen kaynak girişini veya JAR ve ana sınıfını doğrular. Ardından yalnız bu sürecin sağlayıcı ağacı okunur. Windows Qt ve standart JavaFX UI Automation, Swing ve AWT Java Access Bridge kullanır. Linux AT-SPI kullanır. Sıradan JavaFX penceresinde alt nesne yayımlanmıyorsa katalogda uydurma kayıt oluşmaz. Doğrudan oturum hedef sürecin yaşam döngüsüne sahip değildir.
