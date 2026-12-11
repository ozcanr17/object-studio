# Object Studio teslimi

12 Aralık 2026 · Windows x64 masaüstü doğrulaması

```powershell
.\start.bat
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.windows_gui
```

Windows’ta `start.bat` dosyasına çift tıklayın. Linux grafik oturumunda `./start.sh` çalıştırın. **Örneği Aç** ile başlayın. Ctrl+1 ile tek bir bileşeni seçin veya Ctrl+2 ile Canlı Tarama’yı açıp örnek pencereye tıklayın. **Göster** açık örnek penceredeki bileşeni Ayarlar’da belirlenen süreyle sarı çerçeveyle işaretler. **Dışa Aktar…** → **Klasör Seç** → **Kaydet** ile nesne dosyasını yazın. F1, adım adım Yardım’ı açar.

## Güncel teslim · Seçenekler, Python adı ve ilk kullanım

- Solda bir tür filtresi ve bir Ağaç/Tablo seçicisi var. Sağdaki **Seçenekler** sekmesi okunan seçenekleri arayıp sayar. İşlem için açılan seçim listesinde fare tekerleği ve dikey kaydırma çubuğu ile tüm seçeneklere erişilir. Açılır liste Qt’nin menü biçimi yerine görünür satır sayısını sınırlayan liste biçimini kullanır. [Seçenek arama](../.evidence/windows-inspector-option-search.png) · [Açılır liste](../.evidence/windows-inspector-option-popup-qt.png)
- Python adı kopyalama, kaydetme ve vazgeçme simgeleri hep görünür. Taslak turuncu, hatalı ad 1,4 saniye kırmızı görünür. Yerinde uyarı geçersiz veya çakışan adı açıklar. İşlem simgeleri ve Enter/Esc klavye akışı aynı kaydetme ve iptal mantığını kullanır. [Ad taslağı](../.evidence/windows-inspector-alias-draft.png) · [Ad çakışması](../.evidence/windows-inspector-alias-error.png)
- Katalogda her bileşen sola dayalı tek satırda bulunur. Ortak format ve şema dosyanın başında, kapsam ve rol bileşen satırının başındadır. İç içe sağlayıcı verisi, Unicode, tablo hücreleri ve seçenekler korunur. Eski Python ve JSON katalogları yüklenebilir. [Veri sözleşmesi](objects_format.md)
- Windows gerçek Qt ve Swing masaüstü testinde bileşen keşfi, 64 seçenekli liste, okuma ve değişiklik, 84 bileşenli dosyaya dışa aktarım ve nesne dosyasını örneksiz yeniden açma geçti. Windows %150 ölçekte ana pencere, Yardım, on satırlık açılır liste ve son öğenin seçilmesi doğrulandı. Python 3.6.8, 3.11.7 ve Ubuntu WSL’de 14 birim test geçti. Dışa aktarılan 84 tek satırlık bileşen CPython 2.7.18 ve SikuliX 2.0.5’in Jython 2.7.2 ortamında yüklendi. RHEL 8.10 ve CentOS grafik oturumunda canlı keşif henüz denenmedi. [Windows testi](../.evidence/windows-inspector-refinement.log) · [%150 ölçek](../.evidence/windows-inspector-popup-150.log) · [Jython](../.evidence/windows-inspector-objects-jython.log) · [Yardım](../.evidence/windows-turkish-help.png)
- Canlı okuma erişilebilirlik sağlayıcısına dayanır. Değişiklik, seçici yeniden doğrulandıktan sonra geçici yerel örnek oturumuna iletilir. Örnek komutu uygular ve Inspector sonucu tekrar okur. İşlemler proje içi Qt ve Swing örneklerinde uygun bağımlılıklarla çevrimdışı yürütülebilir. [Mimari](architecture.md) · [çevrimdışı ortam devir notu](offline_ai_handoff.md)
- Windows ve Linux çevrimdışı arşivleri güncellendi. Çıkarılan Windows paketinde `start.bat` gerçek pencereyi açtı. Ubuntu WSL X11 oturumunda Linux paketinin `./start.sh` komutu Qt uygulamasını başlattı. İki paketin kendi Python çalışma ortamı da paketteki 84 bileşenli kataloğu okudu. [Windows paket testi](../.evidence/windows-inspector-package.log) · [Linux paket testi](../.evidence/linux-inspector-package.log) · [Paket içeriği](offline_packages.md)

## Önceki teslim · Kompakt Inspector

- Python adı düzenlenince onay ve vazgeçme simgeleri açılır. Başka bileşene geçip geri dönüldüğünde taslak görülebilir. Kopyalama onaylanan adı panoya alır. Tabloda F2 ve Python adı hücresine çift tıklama aynı düzenleyiciyi açar. [Simgeli ad düzenleme](../.evidence/windows-compact-alias-draft.png)
- Bileşenler ve diğer üst sekmeler, gövde yazısı ve form kontrolleri daha kompakt ölçüler kullanır. Alt durum çubuğunun yüksekliği 30 mantıksal pikseldir.
- Tıklayarak Seç kapsamındaki pencere, kullanıcı tıklayana kadar odak değiştirmez. İlk tıklama bileşeni ekler. Tekrar tıklama aynı kaydı seçer. Canlı erişim proje sahibinin sentetik örnek oturumlarıyla sınırlıdır.
- Okunabilen sRGB renkler, ayrı bir yaklaşık renk ailesi alanıyla dışa aktarılır. Inspector renk örneğini, aileyi ve hex değeri bir arada gösterir. [Renk görünümü](../.evidence/windows-compact-color-families.png) · [Nesne alanları](objects_format.md)
- Windows’ta Qt ve Swing ile tam masaüstü testi ve %150 ölçek testi geçti. 84 bileşenli dışa aktarımda renk ailesi doğrulandı. CPython 3.6 ve 3.11’de 13 birim test geçti. [Windows günlüğü](../.evidence/windows-compact-inspector.log) · [%150 ölçek](../.evidence/windows-compact-inspector-150.log)

## Önceki teslim · Canlı liste ve doğrulama


- Qt ve Swing renk örnekleri aynı erişilebilir adı koruyarak beş ön plan ve arka plan çifti arasında geçiş yapar. Inspector **Özellikler** sekmesinde kaynak, hex değer ve renk örneği görünür. Renk şeması kendi başına etkinlik veya Apply kanıtı sayılmaz.
- Sentetik Qt/Swing General sekmesindeki Name alanı, aynı penceredeki salt okunur Status bilgisinden doğrulanır. `confirmed`, bildirilen son uygulanmış değerin düzenleyicideki değerle eşleştiğini gösterir. `pending` farklı taslak, `unconfirmed` ilk onay öncesi anlamına gelir. Bu kanıtı sağlayan bir okuma yoksa doğrulama bilinmiyor olarak ele alınır.
- Seçici ve nesne çıktısı dinamik sağlayıcı alanlarıyla birlikte `identity_candidates` listesini taşır. Sayaçlar yalnız bir pencere görüntüsüne aittir. Resmî erişilebilirlik ilişkisine öncelik verilir. Aynı kapsayıcıdaki bitişik etiket ve alan ancak karşılıklı tekilse bağlanır.
- Canlı tarama güncellemeleri doğrudan listeye girer. Esc, örnek pencere odaktayken tıklama bekleyişini iptal eder. Noto Sans 12 pt ve bir saniye vurgu yeni ayarların varsayılanlarıdır. Windows Qt ve Swing testlerinden çıkan 84 kayıt CPython 2.7’de de okundu. Python 3.6 ve 3.11’de 12 birim test geçti. [Windows GUI günlüğü](../.evidence/windows-session-live.log) · [DPI günlüğü](../.evidence/windows-session-scale150.log)
- Windows ve Linux x64 arşivleri yerel çalışma ortamı, başlatıcı, 84 bileşenli örnek veri ve AI notu içerir. Windows arşivindeki başlatıcı gerçek masaüstünde açıldı. Oradaki Python ile Qt ve Swing öz testleri geçti. Linux arşivi Ubuntu WSL X11 oturumunda açıldı ve paketteki kataloğu okudu. PyAT-SPI ve hedef RHEL/CentOS canlı keşfi bu oturumda doğrulanmadı. [Paket içeriği](offline_packages.md) · [Linux başlatma günlüğü](../.evidence/linux-offline-package.log)

## Önceki teslim · Tek nesne veri dosyası

- Kullanıcı arayüzündeki üç kapsam, `<proje>_objects.sikuli/<proje>_objects.py` biçiminde tek bir dosya üretir. Nesne verisi, etiket ve seçici ayrı kalır. UIA sağlayıcı alanları dinamik sorgulanır. Windows Swing bağlam bilgileri ve ilişkileri, Linux AT-SPI nesne öznitelikleri ortak gözlem alanına taşınır. [Alan sözleşmesi](objects_format.md)
- Windows Qt ve Swing GUI testinde dışa aktarım, çevrimdışı geri açma, özel etiketin yeniden taramada korunması ve sarı çerçevenin bir saniyede kapanması geçti. Ekran görüntüsünde çerçevenin içi şeffaf ve sınırı sarı. Qt Name alanında 55 sağlayıcı girdisinden 25’i değerle okundu. Swing Name için 17 yerel bağlam alanı ölçüldü. Bu sayılar alan ve sağlayıcıya göre değişir. [Masaüstü günlüğü](../.evidence/windows-objects-gui.log) · [Nesne önizlemesi](../.evidence/windows-objects-export.png) · [Sarı çerçeve](../.evidence/windows-object-highlight.png)
- 80 bileşenli veri dosyası CPython 2.7.18 ve SikuliX’in Jython 2.7 çalıştırıcısında okundu. CPython 3.6.8 ve 3.11’de 11 birim test geçti. [Örnek nesne dosyası](../.evidence/objects-9haq5kiz/playground_objects.sikuli/playground_objects.py) · [Jython günlüğü](../.evidence/windows-objects-jython.log) · [Windows %150 ölçek](../.evidence/windows-objects-scale150.log)
- WSL Ubuntu’da Linux başlatıcısı çalıştı ve eksik PyQt5’i kurulum bağlantısıyla bildirdi. RHEL 8.10, CentOS ve Linux AT-SPI masaüstü doğrulaması bekliyor. [Linux başlatma günlüğü](../.evidence/linux-objects-launch.log) · [çevrimdışı ortam geliştirici ve AI notları](offline_ai_handoff.md)

## Önceki prototip · Çalıştırılabilir SikuliX projesi

Bu bölüm eski prototipte yapılan testleri kaydeder. Güncel dışa aktarım, yukarıdaki tek nesne dosyasıdır.

- **Bileşenler → SikuliX Projesi…** ile seçimi adlandırın, **Klasör Seç** ile dosya değişikliklerini inceleyin ve **Dosyaları Kaydet** ile yazın. Dört .sikuli paketi, bileşene özel işlemler ve ortak çağrılar hazırlanır. `_lib.py` ilk kayıtta oluşturulur. Tekrar dışa aktarma, kullanıcı kitaplığının baytlarını ve elle eklenen görselleri korur. `_image_lib.py` içindeki anahtarlar opsiyonel PNG referanslarını adlandırır. Çalışan işlemler yerel sentetik Qt/Swing erişilebilirlik seçicilerini kullanır.
- JDK 11 ile Windows masaüstü testi Inspector’dan 12 gerçek bileşeni seçip paketi kaydetti. İnaktif Swing sekmelerindeki kayıtların işlemleri üretilen betikle ilgili sekme açıldıktan sonra doğrulandı. SikuliX 2.0.5 IDE’de **Çalıştır** ile ve aynı uygulamanın Jython 2.7 komut satırı yoluyla her iki örneğe ait altışar bileşen işlendi. Düzenlenebilir öğeler için metin yazma, silme ve geri yükleme, onay durumunu değiştirme ve kaydırılabilir liste ile açılır listede 64 seçenekten seçim sınandı. [GUI kaydı](../.evidence/windows-direct-sikulix.log) · [Jython kaydı](../.evidence/windows-direct-sikulix-jython.log) · [Oluşturulan örnek paket](../.evidence/inspector-sikulix-iz58eagq/playground/playground.sikuli/playground.py)
- CPython 2.7.18’de üretilen bileşene özel çağrılarla Qt ve Swing’de düğmeye tıklama, kısmi pencere adı, bölge ve süre parametreleri ile 40. satırın başlıkla belirtilen hücresini okuma geçti. Swing tablo ve liste alanlarının görünür kaydırma alanıyla kesişimi kullanıldı. Windows örneklerinde pencere konumu ve ikincil pencere kapatma ayrıca doğrulandı. [Üretilen işlemler](../.evidence/windows-sikulix-operations.log) · [Bölge ve pencere testi](../.evidence/python27-fixture-regions.log)
- Üst çubuk ve temalı diyaloglar Fluent 2’nin boşluk, gruplama ve başlık düzenini izler. Sabit durum alanında üç nokta 2,7 saniyelik yumuşak bir döngüyle değişir. Ayarlar ve klasör diyalogları gerçek masaüstünde incelendi. Windows %150 ölçek testi geçti. Python 3.6.8 ve 3.11.7 altında 12 birim test geçti. RHEL ve CentOS masaüstü doğrulaması bekliyor. [Fluent 2 yerleşim](https://fluent2.microsoft.design/layout) · [Ayarlar](../.evidence/windows-appearance-settings.png) · [Klasör seçimi](../.evidence/windows-themed-folder.png) · [Canlı görünüm](../.evidence/windows-live-status.png) · [%150 ölçek günlüğü](../.evidence/windows-direct-sikulix-scale150.log)

## Canlı hedef seçimi, okuma ve görünüm

- **Canlı Tarama** açık yerel örnek pencereye tıklandığında başlar. Ana pencereden açılan ikincil pencereler, açık sekmeler ve iç içe sekmeler gezildikçe oturuma eklenir. İkincil pencere doğrudan seçildiğinde tarama o kapsamda kalır. Windows GUI testi, Qt ana pencere akışını ve doğrudan Swing ikincil pencere seçiminde ana pencere kayıtlarının korunduğunu doğruladı.
- Durum çubuğunda tekil bileşen sayısı ve sabit alanlı küçük ilerleme animasyonu var. GUI testi, hedef seçilirken ve arka plan taraması çalışırken ana panelin konumunu ve boyutunu karşılaştırdı. [Canlı tarama ekranı](../.evidence/windows-live-status.png)
- Qt ve Swing’de metin, onay kutusu, seçim düğmesi, 64 liste ve açılır liste seçeneği ile 40 × 4 tablo verisinin **Oku** yanıtı gerçek erişilebilirlik üzerinden sınandı. Qt’de boş metin, iki onay durumu ve tarih değeri de doğrulandı. Tabloya yazma denetimi, örneklerde yazma yeteneği olmadığından gösterilmiyor. [Okuma ekranı](../.evidence/windows-inspector-action-tools.png) · [Tablo ekranı](../.evidence/windows-inspector-actions.png)
- İki tema, birleşik açılır liste kenarı, 39 × 34 mantıksal piksel başlık denetimleri ve dar Inspector’da taşmayan işlem düğmeleri ekran görüntüleriyle incelendi. Windows GUI doğrulaması JDK 11 ile çalıştı. [GUI günlüğü](../.evidence/windows-read-live-polish.log) · [%150 ölçek günlüğü](../.evidence/windows-read-live-scale150.log)
- Yedi açık lisanslı font ailesi statik TrueType dosyaları ve lisanslarıyla çevrimdışı paketlendi. Windows’ta Segoe UI Regular ve Semibold sistemden doğrulandı. SF Pro bu makinede kurulu olmadığı için listede görünmüyor. [Görünüm ayarları](../.evidence/windows-appearance-settings.png) · [Font kaynakları](../object_studio/assets/fonts/README.md)

## SikuliX IDE ile dışa aktarılan bileşenleri çalıştırma

```powershell
.\.venv\Scripts\python.exe -m tools.prepare_sikulix_demo
.\tools\sikulix.ps1
```

- Hazırlayıcı altı gerçek Qt ve Swing gözlemini dışa aktarır. SikuliX 2.0.5 IDE’de `.evidence/sikulix-demo/fixture_demo.sikuli` açıldı ve **Çalıştır** düğmesiyle başlatıldı. IDE’nin Jython 2.7 çalışma ortamında her iki örnek için yazma ve okuma, silme ve boş metni okuma, onay durumunu değiştirme ve 64 seçenekten sonuncusunu seçip okuma geçti. IDE bu çalıştırmada mevcut JDK 17’yi kullandı.
- Aynı dışa aktarma paketi CPython 2.7.18 ve proje içi JDK 11 ile de geçti. [Çalıştırılan betik](../.evidence/sikulix-demo/fixture_demo.sikuli/fixture_demo.py) · [CPython 2.7 günlüğü](../.evidence/sikulix-demo/python27.log)

## Python 2.7 ve yeni Inspector işlemleri

- Windows’ta CPython 2.7.18 ve SikuliX 2.0.5 ile gelen Jython 2.7.2, bağımsız Qt ve Swing örneklerinde aynı işlem testini geçti. Türkçe metin, boş değere temizleme, tıklama, onay kutusu, radio, toggle, sayı, tarih, açılır liste, liste, hücre ve iç içe sekme sınandı. [CPython günlüğü](../.evidence/python27-fixture.log) · [SikuliX günlüğü](../.evidence/sikulix-2.0.5.log)
- Proje dışa aktarımı `fixture_client.py` içerir. Üretilen örnek betik her iki 2.7 çalışma ortamında Qt ve Swing bileşenlerini listeledi. Python 2.7 betiği, Python 3 örnek çalıştırıcısı ile yerel alt süreç üzerinden konuşur. SikuliX başlatıcısı Java yerel ayarını İngilizce seçer. Jython 2.7.2 ilk denemede Türkçe Java yerel ayarında başlatma hatası verdi.
- Masaüstü testinde yazı tipi ve boyut kaydı, tür sütununun ölçüsü, ikonlu **Oku** ve **Sil** komutları, onay kutusu ve tarih seçici doğrulandı. [Inspector ekranı](../.evidence/windows-inspector-action-tools.png) · [Masaüstü günlüğü](../.evidence/windows-typography-actions.log)

## İki panelli Inspector

- Windows gerçek masaüstünde Qt ve Swing taraması, ekran sırası, birleştirilmiş etiket ve salt okunur değer alanları, iç içe sekmeler, tam koleksiyon göstergesi ve yerel sütun sıralaması doğrulandı. İlk Qt pencere taraması örnek koşuda yaklaşık 0,5 saniye sürdü.
- Qt örneğinde kaydırma olmadan 64 liste seçeneği, 64 açılır liste seçeneği ve 160 tablo hücresi okundu. Swing örneğinde Java Access Bridge ile 160 hücre ve sütun başlıkları okundu. Inspector testinde kaynak satır ve sütundan hücre bulma, hücreyi kopyalama ve CSV/JSON kopyalama sınandı.
- [İki panelli tablo incelemesi](../.evidence/windows-inspector-data.png) ve [Windows masaüstü testi](../.evidence/windows-inspector.log).

## Etkileşimli Inspector ve pencere kabuğu

- Windows masaüstü testinde Qt ve Swing örneklerinde Inspector’dan metin değiştirildi, düğmeye tıklandı ve liste ile açılır listeden seçenek seçildi. Okunan son değerler sağ panelde doğrulandı. İkinci pencere, iç içe Swing/Qt sekmeleri, yerel etiket ilişkisi ve canlı bileşen sayacı sınandı.
- Katalogda pencere ve sekme yeniden adlandırıldı. Otomatik Python adı güncellendi, özel Python adı ve özgün seçici korundu. Yeniden tarama ve işlem sonrası katalog adı kaldı.
- Temalı uygulama başlığı, 7 piksel mantıksal köşe şekli ve büyütme/geri yükleme Windows masaüstü testinde denendi. [İşlem paneli](../.evidence/windows-inspector-actions.png) ve [test günlüğü](../.evidence/windows-actions.log).

## Türkçe tablo akışının doğrulanması

- **Windows masaüstü PASS.** `python -m tests.windows_gui` ile tablo sütunları, Türkçe arama ve tür filtresi, sıralamada seçimin korunması, F2 ile yerinde düzenleme, isteğe bağlı ayrıntılar, açık/koyu tema ve Yardım test edildi. Aynı çalıştırmada gerçek Qt ve Swing keşfi, tıklamayla seçim, canlı tarama, çoklu seçim, önizleme, kayıt ve örnek süreç başlatmadan katalog açma doğrulandı.
- **DPI PASS.** `QT_SCALE_FACTOR=1.5` ile `python -m tests.windows_gui --scaled-layout`, %150 ölçekle açılan pencereyi ve Yardım görünümünü doğruladı.
- **Uyumluluk PASS.** Windows CPython 3.11.7 ve 3.6.8 altında katalog ve dışa aktarma için sekizer birim test geçti. Düzenlenen Python kaynakları 3.6.8 ile sözdizimi kontrolünden geçti. Hedef RHEL/CentOS masaüstü doğrulaması ve fiziksel 4K testi NOT RUN.
- **Yerel kanıt.** [Açık tablo](../.evidence/windows-table-light.png), [koyu tablo](../.evidence/windows-table-dark.png), [Ayrıntılar](../.evidence/windows-table-details.png), [önizleme](../.evidence/windows-table-export.png), [Yardım](../.evidence/windows-turkish-help.png), [%150 ölçek](../.evidence/windows-table-150.png) ve [GUI günlüğü](../.evidence/windows-table-gui.log).

## Windows kabul matrisi

| Kriter | Durum | Gerçek kanıt |
|---|---|---|
| ENV-01 | PASS (Windows) · NOT RUN (hedef Linux VM’leri) | Windows 11 Home x64, Python, Qt ve Java ölçüldü. WSL envanteri ayrıca alındı. |
| ENV-02 | PASS | Onaylı proje ortamı `.venv` ve `.tools`. OS Python’u ve yürütme ilkesi değişmedi. |
| LAB-01 | PASS | `playground/java/build.ps1 -JavaHome <JDK11>` JAR üretti. Temurin 11.0.33.1 ile `java -jar playground/java/build/playground.jar --self-test` geçti. |
| LAB-02 | BLOCKED (WSL) · NOT RUN (hedef Linux VM’leri) | `python3 playground/gtk/playground.py`, WSL’de GTK 3 introspection namespace’i yok uyarısı verdi. |
| LAB-03, WIN-02 | PASS | Qt UI Automation ve Swing Java Access Bridge ayrı ayrı fixture süreçlerinden okundu. Swing Name değeri, 64 liste seçeneği ve 160 tablo hücresi gözlendi. |
| LAB-04 | PASS (Windows) | Gerçek Qt ve Swing fixture pencereleri açıldı. İki `--self-test` de text, radio, checkbox, toggle, combo, liste, tablo, validation, gecikmeli bileşen, canvas ve reset davranışlarını doğruladı. |
| WIN-01, GUI-01 | PASS | `python -m tests.windows_gui` gerçek Studio, Qt ve Swing pencerelerinde çalıştı. Temalar, splitter, arama, rol filtresi ve alias düzenleme doğrulandı. |
| GUI-02 | PASS (1280×720 ve %150) · NOT RUN (fiziksel 4K) | 1280×720 istemci alanı açık ve koyu temada incelemeye alındı. `QT_SCALE_FACTOR=1.5` ile `python -m tests.windows_gui --scaled-layout`, 1920×1080 fiziksel masaüstünde gerçek pencereyi doğruladı. |
| GUI-03 | PASS | Arka plan taraması iptal edildi. Kapalı ikinci pencere uyarısı durum çubuğunda ve İşlem Geçmişi’nde gösterildi. |
| CAP-01, CAP-02 | PASS | Harness PID’sine göre Windows kökü seçildi. Pick gerçek fixture tıklamasını yakaladı ve kapsam dışına geçildiğinde iptal oldu. Scan gözlenen Qt değerlerini döndürdü. |
| CAP-03, CAP-04 | PASS | Live Capture yeni sekmeleri, 64 kaydırılan seçenek etiketini ve açılan ikinci pencereyi topladı. Tekrar gezinim duplicate oluşturmadı. Kullanıcı alias’ı merge sonrasında korundu. |
| CAP-05, MOD-03 | PASS | Gizli Swing bileşenleri, Qt disabled alanı, henüz oluşturulmayan Advanced alanları ve kaldırılıp geri eklenen nesne ayrı durumlar verdi. Renk unknown, canvas içindeki çizimler unsupported kaldı. |
| MOD-01, MOD-02, MOD-04 | PASS | Ayrı pencere ve panellerdeki Name gözlemleri, tam Unicode metin ve fixture/kapsam/rol temelli alias doğrulandı. |
| EXP-01, EXP-02 | PASS | GUI’de tekli ve çoklu seçim, pencere, seçili/tüm gözlenen seçenek ve proje önizlemesi. JSON, Python ve örnek dosyaları doğru yollara yazıldı. Native konum ve onay diyaloğu yanıtları testte kontrollü olarak verildi. |
| EXP-03, EXP-04, EXP-05 | PASS | Birim testinde locator ve alias çakışması, kilit, dışarıdan dosya değişimi, manuel kod ve CRLF koruması, yedek, deterministik tekrar. GUI testi mevcut katalog için diff ve yedek üretti. |
| RUN-01, XPL-05 | PASS | Python kaynak başlangıcı `start.bat`. Swing JAR’ı Java’ya özel build ile üretildi. |
| RUN-02 | PASS (uygulama süreci) | Windows tam GUI testi Python `socket.*` işlemlerini reddeden audit hook ile tekrar geçti. UI Automation, Java Access Bridge ve dışa aktarma yerel çalıştı. Fiziksel ağ kesintisi yapılmadı. |
| XPL-01 | PASS (ortak kod) | Windows CPython 3.6.8 taşınabilir yorumlayıcısı 14 Python dosyasını parse etti ve 8 birim testi geçti. Windows CPython 3.11.7’de 8 birim test ve masaüstü testi geçti. RHEL 3.6 GUI çalışması ayrı doğrulama gerektirir. |
| XPL-02, DOC-01 | PASS | Ayrı Windows wheel, Linux wheel/RPM manifestleri, kurulum ve başlangıç belgeleri eklendi. |
| XPL-03 | PASS (Windows ve WSL ortak çekirdek) · NOT RUN (hedef Linux VM’leri) | Sabit zamanlı Türkçe test girdisinin JSON, Python ve örnek dosyaları Windows ve WSL Ubuntu arasında SHA-256 ile eşleşti. Jython 2.7.4, Java 11 altında üretilen modülleri yükledi ve Unicode seçenekle örnek fonksiyonu çalıştırdı. |
| XPL-04 | PASS (Windows ve WSL ortak yükleme) | Ürün gözlemleri kaynak adına göre etiketlendi. Fixture oracle’ı ve sentetik birim test girdileri yalnız testlerde kullanıldı. Linux ortak çekirdek testleri Windows adaptörlerini yüklemeden geçti. |

## Linux durumları

| Ortam ve özellik | Durum | Kanıt |
|---|---|---|
| RHEL 8.10 ve CentOS, LNX-01 | NOT RUN | Hedef VM ve X11 masaüstü erişimi bu oturumda bulunmadı. |
| RHEL 8.10 ve CentOS Qt/Swing/GTK AT-SPI, LNX-02 | NOT RUN | Aynı kaynak ağacı ve AT-SPI/X11 adaptörü mevcut. Her fixture ayrı hedef oturumda denenmeli. |
| Ubuntu WSL Studio ve Qt | BLOCKED | `bash start.sh` PyQt5 eksikliğini bildirdi. |
| Ubuntu WSL Swing ve GTK | BLOCKED | WSL’de Java/Javac ve GTK 3 namespace’i yok. |
| Ubuntu WSL katalog ve export | PASS | `python3 -m unittest discover -s tests -v`, 8 test. `bash -n` başlangıç ve Java build kabuk dosyalarını kabul etti. |

Linux masaüstü doğrulamasında [offline kurulum](offline_setup.md) adımlarıyla doğrudan hedef dağıtımda envanter alın. Qt, Swing ve GTK için pencere açma, scan, Live Capture ve özellik desteğini ayrı kaydedin. Swing için hedef JDK ve Java–ATK köprüsü birlikte ölçülmelidir.

## Yerel kanıt

- [Koyu tema, 1280×720](../.evidence/windows-dark-1280.png) ve [açık tema, 1280×720](../.evidence/windows-light-1280.png).
- [%150 ölçekli pencere](../.evidence/windows-scale-150.png), [proje dosyası diff’i](../.evidence/windows-project-preview.png) ve [Swing Java Access Bridge Inspector](../.evidence/windows-swing-accessibility.png).
- [Windows GUI test kaydı](../.evidence/windows-gui.log).

Ekran görüntüleri incelendikten sonra Explorer kolon oranı, durum sütunu, seçili rolün okunabilirliği ve export önizleme akışı düzeltildi. Sonraki masaüstü testinde düzeltilen görünüm ve akış tekrar kullanıldı. Yerel Git geçmişi başlangıç belgeleri, fixture’lar, ortak çekirdek, erişilebilirlik, GUI ve teslimi ayrı commit’lerde tutar.
