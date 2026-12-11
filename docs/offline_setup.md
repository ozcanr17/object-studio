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

Önce `bash tools/check_environment.sh` ile X11 oturumunu, PyQt5 ve PyAT-SPI içe aktarımlarını, Java 11’i ve RPM sürümlerini ölçün. Python 3.6 için [RPM envanterini](../requirements/linux-rhel8-rpm.txt) hedef dağıtımın onaylı çevrimdışı deposunda çözümleyin. CentOS sürümünü ve türev paket adlarını ayrıca doğrulayın. Swing için yüklenmiş Java–ATK köprüsünü envantere ekleyin.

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
