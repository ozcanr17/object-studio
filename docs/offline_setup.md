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

İlk komut kurulum yapmadan paket ve sistem Python ortamlarında PyQt5, PyGObject ve PyAT-SPI içe aktarımlarını ve oturumun AT-SPI veri yolunu denetler. İkinci komut uygun ortamı seçip uygulamayı açar. Arşivdeki Python 3.11, sistem Python 3.6 paketlerini kendiliğinden görmez. Bir ortamda üç modül de bulunmalıdır. Ardından **Örneği Aç → Canlı Tarama** ile önce Qt örneğini deneyin.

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

**Yalnızca Qt örneği açılıyorsa** `bash setup-linux.sh --check` çıktısındaki **Sentetik örneklerin çalışma ortamı** bölümüne bakın. Swing ve AWT aynı `playground/java/build/playground.jar` dosyasını kullanır. Kaynak klasöründe JAR yoksa JDK 11 ile aşağıdaki derleme komutunu kullanın. Çevrimdışı arşivde JAR hazırdır. Başlatıcı `JAVA_HOME` verilmişse onu, aksi halde sistemdeki Java’yı kullanır ve gerektiğinde paket içindeki JRE’ye düşer. Swing/AWT için pencerenin açılması ve Linux Java–ATK köprüsüyle taranabilmesi ayrı kontrollerdir. GTK örneği için GTK 3 ve seçilen Python’da PyGObject gerekir.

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

### İsteğe bağlı JavaFX örneği

Yerel JavaFX 11 SDK’sının işletim sistemi ve mimariye uygun `lib` dizini ile javac içeren bir JDK 11 kullanın. JavaFX SDK çevrimdışı arşive eklenmez. [OpenJFX SDK kılavuzu](https://openjfx.io/openjfx-docs/install-javafx)

```bash
export JAVA_HOME=/yerel/jdk-11
export OBJECT_STUDIO_JAVAFX_LIB=/yerel/javafx-sdk-11/lib
bash setup-linux.sh --launch
```

Listeden **JavaFX örnek uygulaması → Örneği Aç** ile sentetik örneği başlatın. Windows’ta UI Automation, Linux’ta yalnızca sağlayıcının gerçekten sunduğu AT-SPI düğümleri kullanılır. Bir JavaFX penceresinin açılması, bileşen ağacının erişilebilir olduğu anlamına gelmez. Java–ATK köprüsü veya Windows JAB sonuçları JavaFX için destek kanıtı sayılmaz. JavaFX örneği okuma ve keşif denemesidir.
