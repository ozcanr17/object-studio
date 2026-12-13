# Çevrimdışı kurulum ve çalıştırma

Paketleri hedef platforma uygun bir hazırlama makinesinde edinin. Kaynak ağacını ve hedefe uygun wheel/RPM arşivini taşıyın. Python ortamı hedefte oluşturulur. Hedef CPython ile paket etiketlerini, JDK ile mimariyi eşleştirin. Çalışma zamanında yalnız yerel süreç, dosya sistemi ve işletim sisteminin erişilebilirlik servisleri kullanılır.

## Windows x64 ve CPython 3.11

Onaylı hazırlama ortamında wheel arşivini oluşturun. İlk komut wheel’leri indirir. Kalan komutlar yerel arşivi kullanır.

```powershell
py -3.11 -m pip download --only-binary=:all: -r requirements/windows.txt -d wheelhouse-win
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index --find-links wheelhouse-win -r requirements/windows.txt
.\.venv\Scripts\python.exe -m pip check
.\start.bat
```

JDK 11 çevrimdışı arşivinden yerel bir dizine açılabilir. `JAVA_HOME` bu JDK’yı gösteriyorsa Swing derleme ve başlatma onu kullanır. Mevcut geliştirme klasöründeki `.tools/java11/` altında hazırlanan JDK’yı uygulama da tanır.

```powershell
$env:JAVA_HOME = 'C:\yerel\jdk-11'
.\playground\java\build.ps1
& (Join-Path $env:JAVA_HOME 'bin/java.exe') -jar playground/java/build/playground.jar --self-test
.\.venv\Scripts\python.exe playground/qt/playground.py --self-test
```

PowerShell komut dosyası yürütme kısıtlıysa Java’nın `javac --release 11 -encoding UTF-8` ve `jar --create` komutlarıyla aynı işlemi yetkili kabukta izleyin. Windows Qt için OS UI Automation gereklidir. Swing erişimi Windows x64 Java Access Bridge DLL’li JDK 11 gerektirir.

## RHEL 8.10 ve CentOS

Linux grafik masaüstünde, Object Studio klasöründen şu komutları çalıştırın.

```bash
bash setup-linux.sh --check
bash setup-linux.sh --launch
```

İlk komut kurulum yapmadan paket ve sistem Python ortamlarında PyQt5, PyGObject ve PyAT-SPI içe aktarımlarını ve oturumun AT-SPI veri yolunu denetler. İkinci komut uygun ortamı seçip uygulamayı açar. Arşivdeki Python 3.11, sistem Python 3.6 paketlerini kendiliğinden görmez. Bir ortamda üç modül de bulunmalıdır. Ayrı bir terminalde `bash open-qt.sh` çalıştırın ve Inspector’da **Canlı Tarama** düğmesine, ardından Qt penceresinin içine tıklayın.

Eksik paket varsa hedef dağıtım, sürüm ve mimari için onaylı bir kaynaktan RPM’leri bağımlılıklarıyla birlikte yerel bir klasöre alın. Başlangıç noktası aşağıdaki RPM envanteridir. Paket adları ve modül akışları hedef dağıtımda doğrulanır. Arşivdeki X11 RPM’leri, PyAT-SPI ve PyQt sistem paketlerini tamamlayan bir kurulum seti değildir.

```bash
bash setup-linux.sh --rpm-dir /yol/onayli-rpmler
bash setup-linux.sh --launch
```

Betiğe verdiğiniz klasördeki RPM’lerin tamamı DNF işlemine dahil edilir. DNF depoları ve eklentileri kapatır, yerel RPM imzalarını sistemin güvendiği anahtarlarla doğrular ve işlem için onay ister. Bağımlılık eksikse DNF çıktısında belirtilen RPM’leri aynı hedef dağıtımın setine ekleyip tekrar deneyin. İmza hatasında onaylı anahtar ve paket kaynağını kontrol edin.

### Eksik paketleri tamamlama

```bash
bash setup-linux.sh
bash setup-linux.sh --launch
```

Varsayılan komut önce projedeki isteğe bağlı `rpm-offline/` klasörünü, ardından Yum/DNF sistem önbelleğini dener. Yerel paketler yetersizse HTTPS erişimini kısa bir istekle kontrol eder. Kullanıcı onay verirse eksikler etkin depolarda aranır. Yum/DNF işlem özetini ayrıca onaya sunar. `--check` kurulum ve ağ kullanmadan teşhis alır. `--rpm-dir` yalnızca belirtilen yerel klasörü kullanır. Genel HTTPS denemesi başarısız olduğu halde yetkili kurum deposuna erişim varsa `--online` ile yalnızca etkin depoları sorgulayın. Renkleri kapatmak için `NO_COLOR=1` eklenebilir.

Paketler sistemin Yum/DNF ve RPM kurallarıyla kurulur. Dosya konumları RPM içeriğinde tanımlıdır. `rpm -ql python3-qt5 python3-pyatspi` ile kurulu dosyaları, teşhis çıktısındaki modül yollarıyla Python’un gerçekten hangi dosyaları yüklediğini görebilirsiniz.

CentOS **Linux** 8’in normal aynaları kapandıysa test VM’sinde `bash setup-linux.sh --centos-vault` çalıştırın. Bu mod, yalnızca çalıştırılan DNF işlemleri için resmî CentOS Linux 8.5.2111 BaseOS ve AppStream arşivlerini seçer, dağıtımın RPM anahtarını ve imza doğrulamasını kullanır. Sistem depo dosyaları düzenlenmez. CentOS Stream ve RHEL makinelerinde kendi etkin depolarını kullanın. [CentOS arşiv duyurusu](https://www.centos.org/centos-linux-eol/)

Python modülleri hazırken AT-SPI zaman aşımına uğrarsa grafik oturumundan çıkıp yeniden girin ve masaüstündeki terminalde teşhisi tekrarlayın. Sorun sürerse `journalctl --user -b | grep -Ei 'at-spi|a11y|dbus'` ile oturum başlangıcını inceleyin.

Önce `bash tools/check_environment.sh` ile X11 oturumunu, PyQt5 ve PyAT-SPI içe aktarımlarını, Java 11’i ve RPM sürümlerini ölçün. Python 3.6 için [RPM envanterini](../requirements/linux-rhel8-rpm.txt) hedef dağıtımın onaylı çevrimdışı deposunda çözümleyin. CentOS sürümünü ve türev paket adlarını ayrıca doğrulayın. Swing için yüklenmiş Java–ATK köprüsünü envantere ekleyin.

**Yalnızca Qt örneği açılıyorsa** `bash setup-linux.sh --check` çıktısındaki **Sentetik örneklerin çalışma ortamı** bölümüne bakın ve aşağıdaki JavaFX adımlarını izleyin. Swing, AWT ve GTK kaynakları önceki testler için depoda durur.

```bash
bash tools/check_environment.sh
OBJECT_STUDIO_PYTHON=python3.6 bash start.sh
bash playground/java/build.sh
java -jar playground/java/build/playground.jar --self-test
python3.6 playground/qt/playground.py --self-test
python3.6 playground/gtk/playground.py
```

Alternatif CPython 3.11 için hazırlama makinesinde Linux wheel’lerini indirin.

```bash
python3.11 -m pip download --only-binary=:all: -r requirements/linux.txt -d wheelhouse-linux
python3.11 -m venv .venv
.venv/bin/python -m pip install --no-index --find-links wheelhouse-linux -r requirements/linux.txt
bash start.sh
```

PyAT-SPI ve PyGObject içe aktarımlarını her yorumlayıcıda ayrı doğrulayın. Sistem Python 3.6 paketlerinin 3.11 ortamında çalışacağı varsayılmaz. Qt ile Linux keşfinin çalışması için oturum erişilebilirlik veri yolu ve Qt AT-SPI sağlayıcısı hazır olmalıdır. Yeniden dağıtım için PyQt GPL veya ticari lisans koşulları ayrıca değerlendirilir.

### JavaFX ve VMware paylaşılan kaynak klasörü

Güncel Linux arşivinde Linux JavaFX kitaplıkları, Java 11 ve hazır örnek JAR’ı vardır. Arşiv içindeki **Object-Studio** klasöründe `bash start.sh` yeterlidir. VMware paylaşılan kaynak klasöründen çalışırken arşivi Linux kullanıcısının veri dizinine bir kez çıkarın:

```bash
cd /mnt/hgfs/object_studio
mkdir -p "${XDG_DATA_HOME:-$HOME/.local/share}/object-studio"
tar -xzf /yol/Object-Studio-Linux-x64.tar.gz -C "${XDG_DATA_HOME:-$HOME/.local/share}/object-studio"
bash setup-linux.sh --check
bash start.sh
```

Başlatıcı aynı yorumlayıcıda PyQt5, gi ve PyAT-SPI yüklenebilen ortamı seçer. Yalnız PyQt5 bulunan ortamda Inspector ve JavaFX örnek modeli açılabilir. Qt canlı taraması için eksik çalışma zamanı ayrıca raporlanır. Yerel çalışma ortamı otomatik bulunur. Başka bir dizin kullandıysanız `OBJECT_STUDIO_RUNTIME_DIR` ile arşivdeki `.runtime` klasörünü gösterebilirsiniz. Paylaşılan klasördeki Python değişiklikleri programı yeniden açınca görünür. JavaFX örneğinin Java kodu için yeni JAR gerekir.

**Canlı Tarama**’ya basın ve açık örnek pencerenin görünen iç kısmına tıklayın. Tek nesne için **Tıklayarak Seç**’e, sonra ilgili alana tıklayın. Sağda ana pencere adı belirir. Seçimi Esc ile iptal edebilirsiniz. Eşleşme bulunamazsa Inspector’ı ve örneği aynı kullanıcıyla, aynı X11 ekranında, aynı güncel klasörden yeniden başlatın. Root ile çalışıyorsanız iki başlatıcıyı da root olarak çalıştırın. Doğrudan JAR başlatmak örnek oturumunu oluşturmaz. Pencere başlığı tek başına okuma yetkisi sağlamaz. Qt nesneleri gelmiyorsa `bash setup-linux.sh --check` ile aynı kullanıcıdaki PyAT-SPI ve oturum veri yolunu denetleyin.

### Root veya farklı bir kullanıcıyla açılış

**Önce hedefin sahibini belirleyin.** Menüden normal kullanıcıyla açılan laboratuvar için aynı masaüstü hesabında Inspector çalıştırın. Yönetim terminali root kalabilir. [Hangi hesabı seçmeliyim, ortak oturum nasıl açılır?](linux_sessions.md) Bu rehber ayrıca bağımsız Python ve Java süreçleri için adımları içerir. Aşağıdaki başlatıcılar kayıtlı oturum içindir.

X11 masaüstünde Object Studio’yu masaüstü kullanıcısıyla veya `su` sonrasında açabilirsiniz. Grafik terminalinde `su` çalıştırıp proje klasöründe `bash setup-linux.sh --check` ve `bash start.sh` komutlarını kullanın. Örneği aynı UID ile `bash open-qt.sh` veya `bash open-javafx.sh` ile açın. Teşhis, kullanıcı adını ve UID değerini gösterir. Başlatıcı başka bir kullanıcıya ait D-Bus veya çalışma dizini devralındığında, ya da belirtilen D-Bus soketi artık bulunmadığında geçici bir oturum açar.

Bu yol geçerli `DISPLAY` ve X11 oturumunun yetkilendirmesini kullanır. Oturum değişikliği bunları temizliyorsa yetkili X11 terminalinden başlatın veya hedef kullanıcının kendi grafik oturumunu açın. Wayland’da kullanıcı değiştirildiğinde hedef kullanıcının kendi grafik oturumu gerekir. Ayrı oturum için `dbus-run-session`, `gdbus` ve `at-spi2-core` bulunmalıdır.

Bir VMware paylaşılan kaynak klasöründe JavaFX çalıştıracaksanız Linux arşivini komutu çalıştıran kullanıcının veri dizinine çıkarın. Root için bu dizin varsayılan olarak `/root/.local/share/object-studio` olur. Tek bir yönetilen, güvenilir kurulum klasöründen birden fazla hesap çalıştırılacaksa platform arşivinin içindeki **Object-Studio** klasöründen başlatın.

Teşhis `GTK3 EKSİK` gösterirse `bash setup-linux.sh` ile dağıtımın `gtk3` RPM’ini kurun. Çevrimdışı makinede onaylı RPM setini `bash setup-linux.sh --rpm-dir /yol/rpmler` ile verin.

Ayrı terminalde `bash open-javafx.sh` çalıştırın. **Canlı Tarama**’ya, ardından JavaFX penceresinin içine tıklayın. Varsayılan **Sentetik · Uygulama modeli**, gerçek örnek kontrollerini kendi yerel test kanalından okur. Yerel sağlayıcıyı sınamak için örneği `OBJECT_STUDIO_JAVAFX_NATIVE=1 bash open-javafx.sh` ile açın. CentOS’ta OpenJFX 11.0.2 ve 25.0.2 bu modda pencereyi yayımladı ve doğrudan erişilebilir alt nesne sayısı sıfırdı.

### Inspector ile JavaFX Preloader

Bu seçenek yalnız projenin **FxPlayground** envanter laboratuvarı içindir. Mevcut uygulama JAR’ı ve kaynak dosyaları korunur. Yardımcı sınıfın uygulama açılırken aynı JVM’de çalışmasına izin verilmesi gerekir. Önceden açılmış bir pencereye bu yöntemle sonradan bağlanılamaz. Normal başlatıcı, AT-SPI denetimi ve Preloader ayrı kaynaklardır.

**Güncel pakette** arşivi çıkarın. Linux X11 masaüstünde aynı hesapla iki terminalde aynı proje klasörüne geçin. İlkinde `bash open-javafx.sh --preloader`, ikincisinde `bash start.sh` çalıştırın. Windows karşılıkları `open-javafx.bat --preloader` ve `start.bat`. Normal açılışta `--preloader` verilmezse önceki yerel model çalışır. Kayıtlı oturum ve kullanıcı koşulları için [Linux rehberi](linux_sessions.md) geçerlidir.

1. **Canlı Tarama**’ya basıp başlatılan envanter penceresinin açıkta kalan iç kısmına tıklayın. Altta **Laboratuvar · JavaFX Preloader** yazısını arayın. Başka bir kaynak görünürse açılış komutunu ve doğru pencereyi seçtiğinizi kontrol edin.
2. **General**, **Lists** ve **Advanced → Defaults** sayfalarını gezin. Canlı taramayı durdurun. **Tıklayarak Seç** ile de tek bir nesneyi seçebilirsiniz.
3. **Name** değerini değiştirip **Apply** düğmesini çalıştırın. **Status** alanında `Applied: …` sonucunu bekleyin. Yazma isteğinin alındığına dair bildirim tek başına Apply kanıtı sayılmaz.
4. **Lists** sayfasında uzun açılır listeden son öğeyi seçin. Bağımsız listedeki seçimi altındaki salt okunur alandan kontrol edin. Arama alanı `Find inventory item` ipucuyla ayırt edilir. **Hide Available column** işaretliyken tablo dört sütun vermelidir.

**Java 25 denemesi.** Hazır arşiv Java 11 kullanır. Linux’ta onaylı Java 25 ve OpenJFX 25 SDK hazırsa sadece laboratuvar terminalinde şu komutla seçebilirsiniz. Yolları kurulu dizinlerle değiştirin.

```bash
OBJECT_STUDIO_JAVA_HOME=/yol/java25 OBJECT_STUDIO_JAVAFX_LIB=/yol/javafx-sdk-25/lib \
  bash open-javafx.sh --preloader
```

**Kaynak ağacında yardımcı eksikse** ilk hazırlamada veya yardımcı Java kaynağı değiştiğinde bir kez tam JDK 11 ve OpenJFX 11 SDK ile proje kökünde çalıştırın. Bu işlem yalnız `inventory-preloader.jar` üretir. Python değişiklikleri derleme gerektirmez.

```bash
python3 -m tools.build_fx_preloader "$JDK11" "$FX11"
```

Burada `FX11` SDK’nın lib dizinidir. Varsayılan konum `playground/java/build/fx-playground.jar` yanıdır. Paket yerleşiminde `--lab .runtime/javafx/playground.jar` verin. Başlatıcı aynı klasördeki yardımcıyı arar. Eksik yardımcıda otomatik olarak başka sağlayıcıya geçmez. Yardımcı başka bir platformda hazırlandıysa iki JAR’ı aynı sürümle eşleştirin ve özeti doğrulayın. Açık oturum varken JAR’ları değiştirmeyin.

**Testi yineleme.** X11’de `xdotool`, PyQt5, Python 3.6+ ve laboratuvar çalışma ortamı gerekir. Fare testi hedef pencereyi sağa konumlandırır. Yeterli masaüstü genişliği bırakın. Proje kökünden `python3 -m tests.preloader_linux .evidence/preloader` komutu kendi Inspector ve sentetik uygulama süreçlerini açıp kapatır. İki Java sürümünü ayrı ayrı seçin. Komutlar yalnızca laboratuvarda kullanılmalıdır.

### JavaFX uygulama JAR’ını değiştirmeden okuma

**Başlangıç komutu sabitse** önce standart sağlayıcıyı ölçün. `bash start.sh --check-atspi --native-only --fixture javafx` bu projedeki standart JavaFX laboratuvarını özel model ve eylem dosyaları olmadan başlatır. `window_only` sonucu pencerenin tanındığını ama erişilebilir alt nesne bulunmadığını belirtir. Aynı komutta `--fixture qt` ile oturumu ayrıca kontrol edin. Oracle’ın [JavaFX 25.0.2 erişilebilirlik raporu](https://www.oracle.com/sa/corporate/accessibility/templates/t2-18894.html) Linux ve UNIX platformlarını kapsam dışında tutuyor. Tek bir sürümün sonucunu her dağıtıma genellemeyin.

**Başlangıç komutu değişebiliyorsa** ayrı [FxStartupCheck](../tests/java/FxStartupCheck.java) testi hazır laboratuvar JAR’ını yeniden derlemeden çalışır. [JavaFX 11 Preloader](https://openjfx.io/javadoc/11/javafx.graphics/javafx/application/Preloader.html) ve [JavaFX 25 Preloader](https://openjfx.io/javadoc/25/javafx.graphics/javafx/application/Preloader.html) uygulama başlarken devreye girer. Test yalnız `FxPlayground` açılışını kabul eder. Pencere görünür olduğunda aynı JavaFX çalışma ortamında [Window.getWindows()](https://openjfx.io/javadoc/25/javafx.graphics/javafx/stage/Window.html) ve genel denetim API’lerini kullanır. Ekran görüntüsü, AT-SPI, özel işlem dosyası veya JVM’e sonradan bağlanma gerekmez. Bu yöntem başlangıçta ek kod çalıştırma izni gerektirir. Önceden açılmış bir uygulamaya Inspector üzerinden bağlanma sağlamaz.

**Tekrar deneme.** Aşağıdaki test yalnız deponun kendi sentetik envanter uygulaması içindir. Grafik oturumunda proje kökünden çalıştırın. `JDK11` tam geliştirme kitini, `FX11` OpenJFX 11 SDK’nın `lib` dizinini göstermeli. `JAVA_HOME` ve `FX_LIB` koşumda kullanılacak eşleşen Java ve OpenJFX çiftini gösterir. Java 25 için de aynı test sınıfı kullanılır. Sadece test sınıfı derlenir. Derleme farklı makinede yapılırsa `FxStartupCheck` ile başlayan tüm sınıf dosyalarını birlikte taşıyın.

```bash
(
  set -euo pipefail
  jar=playground/java/build/fx-playground.jar
  [[ -f "$jar" ]] || jar=.runtime/javafx/playground.jar
  classes=$(mktemp -d)
  before=$(sha256sum "$jar")
  "$JDK11/bin/javac" --release 11 -encoding UTF-8 --module-path "$FX11" \
    --add-modules javafx.controls -cp "$jar" -d "$classes" tests/java/FxStartupCheck.java
  env -u OBJECT_STUDIO_FIXTURE_DATA -u OBJECT_STUDIO_FIXTURE_ACTION \
    NO_AT_BRIDGE=1 AT_SPI_BUS_ADDRESS="unix:path=$classes/no-atspi" \
    timeout 20 "$JAVA_HOME/bin/java" -Djavafx.preloader=FxStartupCheck \
    --module-path "$FX_LIB" --add-modules javafx.controls \
    -cp "$jar:$classes" FxPlayground
  [[ "$before" == "$(sha256sum "$jar")" ]]
)
```

Başarı için `PASS FxStartupCheck` satırını, sıfır çıkış kodunu ve değişmeyen JAR özetini birlikte arayın. Test kendi laboratuvarını kapatır. [OpenJFX başlatıcısının](https://github.com/openjdk/jfx/blob/jfx25/modules/javafx.graphics/src/main/java/com/sun/javafx/application/LauncherImpl.java) kullandığı `javafx.preloader` ayarı her özel başlatıcıda çalışmayabilir. Bu testte sekmelerin içeriği önceden oluşturulmuştu. Henüz oluşturulmamış, özel çizilmiş veya dışarıya sunulmayan nesnelere erişim doğrulanmadı. Test Inspector’a bir sağlayıcı eklemez.

### JavaFX sahne ağacını AT-SPI olmadan sınama

JavaFX örneği kendi JVM’sinde `Scene.getRoot()`, `Parent.getChildrenUnmodifiable()` ve `Tab.getContent()` üzerinden mantıksal arayüz ağacını okuyabilir. `Label.getLabelFor()` başlığı alanla ilişkilendirir. Koleksiyon verisi, görünen hücre sayısından bağımsız olarak kontrolün modelinden okunur. `Node.queryAccessibleAttribute()` aynı JVM’de sunulan erişilebilirlik değerini verir. Bu API’lerin kullanılabilmesi için okuma kodu uygulamanın içinde çalışır veya uygulama kendi okuma kanalını sunar. Oracle Java Access Bridge, Microsoft Windows için bir köprüdür. [JavaFX 11 Parent](https://openjfx.io/javadoc/11/javafx.graphics/javafx/scene/Parent.html) · [JavaFX 25 Node](https://openjfx.io/javadoc/25/javafx.graphics/javafx/scene/Node.html#queryAccessibleAttribute(javafx.scene.AccessibleAttribute,java.lang.Object...)) · [Java Access Bridge](https://docs.oracle.com/en/java/javase/25/access/java-access-bridge-overview.html)

Sahne ağacı denetimi depodaki `FxPlayground` örneğini kendi JVM’sinde açar. Açık bir grafik oturumunda `JDK11` ve `FX11` değişkenlerini sırasıyla JDK 11 dizini ve Linux OpenJFX 11 SDK’nın `lib` dizinine ayarlayın. Okuma denetimini bir kez hazırlayın:

```bash
classes=$(mktemp -d)
"$JDK11/bin/javac" --release 11 -encoding UTF-8 --module-path "$FX11" \
  --add-modules javafx.controls -d "$classes" \
  playground/java/src/FxPlayground.java tests/java/FxSceneProbe.java
```

`JAVA_HOME` ve `FX_LIB` değişkenlerine çalıştıracağınız Java ve OpenJFX ikilisinin dizinlerini verin. Aynı derlenmiş denetimi Java 11/OpenJFX 11 ve Java 25/OpenJFX 25 ile çalıştırabilirsiniz:

```bash
env -u OBJECT_STUDIO_FIXTURE_DATA -u OBJECT_STUDIO_FIXTURE_ACTION \
  NO_AT_BRIDGE=1 AT_SPI_BUS_ADDRESS="unix:path=$classes/no-atspi" \
  "$JAVA_HOME/bin/java" -Dfile.encoding=UTF-8 --module-path "$FX_LIB" \
  --add-modules javafx.controls -cp "$classes" FxSceneProbe
```

Inspector’ın **Oku** ve **Canlı Tarama** akışını sınamak için güncel örnek JAR’ı ile `bash open-javafx.sh` çalıştırın. **Temperature → Temperature progress** ve **Advanced → Defaults → Deployment inventory** kayıtları doğrudan sahne ağacından gelir. **Özellikler** sekmesinde kaynak **Sentetik · JavaFX sahne ağacı** olarak gösterilir. Bu kayıtlar güncel değer için okunabilir. Örneğin açıkça desteklediği yazma eylemleri mevcut denetim kayıtlarından yürür. `FxSceneProbe` geliştirici doğrulamasında ayrıca kullanılabilir. [Ölçüm sonuçları](handoff.md)

### AWT ve Swing ile gerçek AT-SPI

`java-atk-wrapper.jar` ve `libatk-wrapper.so` uyumlu bir çift olarak aynı dizinde bulunmalı. Dağıtıma uygun ATK, ATK Bridge ve AT-SPI kitaplıkları gerekir. Bazı Wrapper sürümleri `xprop` ve `dbus-send` komutlarına da ihtiyaç duyar. Dizin için `OBJECT_STUDIO_JAVA_ATK_DIR` ayarlanabilir. Kaynak ağacındaki varsayılan konum `.tools/java-atk/lib` dizinidir. Bu başlatıcılar köprüyü yalnız kendi süreçlerine verir. AccessibleFxLab için köprü ayrı komutla yüklenir. [GNOME Java ATK Wrapper](https://github.com/GNOME/java-atk-wrapper)

```bash
bash setup-linux.sh --check
bash start.sh --check-atspi --json .evidence/linux-atspi.json
```

Denetim Qt, JavaFX, AWT ve Swing’i proje örnekleriyle sınar. `observed` gözlenen kayıtları, `window_only` yalnız pencerenin yayımlandığını bildirir. `blocked` çalışma ortamı veya sağlayıcı engelini, `failed` beklenen örnek verisiyle uyuşmazlığı gösterir. JSON her alanın kaynağını saklar. Tek örnek için komuta `--fixture swing` gibi bir seçenek eklenebilir. Inspector’da incelemek için açık grafik oturumunda `bash open-awt.sh` veya `bash open-swing.sh` çalıştırın. Bu iki Linux başlatıcısı okuma içindir.

**Java 11 ve 25.** Platform arşivi Java 11’i taban alır. Sentetik koşumda ayrı bir Java çalışma ortamı seçmek için `OBJECT_STUDIO_JAVA_HOME=/yol/java-25` kullanın. Bu ayar sistem Java’sını değiştirmez. JavaFX SDK sürümünü ayrıca `OBJECT_STUDIO_JAVAFX_LIB=/yol/javafx-sdk/lib` ile gösterebilirsiniz. JavaFX 25, JDK 23 veya üzerini ve Linux’ta GTK 3.20 veya üzerini gerektirir. JDK ile SDK’nın açılabilmesi ve yerel erişilebilirlikte denetim yayımlaması ayrı sonuçlardır. [JavaFX 25 sürüm notları](https://docs.oracle.com/en/java/java-components/javafx/25/release-notes/)

## Özel veri kanalı olmadan laboratuvar denetimi

```bash
bash start.sh --check-atspi --native-only --json .evidence/native.json
```

Komut yalnız kendi Qt ve JavaFX örneklerini başlatır. Açık başka bir uygulamayı hedeflemez. Örneklerin özel model ve işlem dosyaları devre dışıdır. İlk ekranda AT-SPI üzerinden Name metninin Sample olduğunu ve Enabled kutusunun işaretli olduğunu doğrular. Rapor pencere hariç erişilebilir nesne sayısını içerir. Bu sayı görünmeyen nesneleri de içerebilir. Yalnızca Qt için `--fixture qt` ekleyebilirsiniz.

- `observed` iki okumanın da tekil eşleşmeyle doğrulandığını gösterir. Tüm alanları veya yazma yeteneğini garanti etmez.
- `partial` alt nesneler bulunduğu halde en az bir doğrulamanın eksik kaldığını, `window_only` yalnız pencerenin görüldüğünü, `empty` kayıt olmadığını belirtir.
- `blocked` çalıştırma ya da sağlayıcı engelini, `failed` test hatasını gösterir. Seçilen örneklerin tümü `observed` olmadıkça çıkış kodu 1 olur. Normal örnek oturumunun başarısı bu denetimin sonucunu değiştirmez.
