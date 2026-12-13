# Windows ve Linux çevrimdışı paketleri

| Arşiv | Başlatıcı | Pakette gelen çalışma ortamı |
|---|---|---|
| Object-Studio-Windows-x64.zip | `start.bat` | Windows x64 Python 3.11.7, PyQt5 5.15.11 ve Qt 5.15.2, Temurin 11, JavaFX 11.0.2 |
| Object-Studio-Linux-x64.tar.gz | `./start.sh` | Linux x64 Python 3.11.18, PyQt5 5.15.11 ve Qt 5.15.17, Temurin 11 JRE, JavaFX 11.0.2 |

Linux'ta canlı tarama için grafik masaüstünde `bash setup-linux.sh --check` ile teşhis alın ve `bash setup-linux.sh --launch` ile uygun Python ortamından başlatın. Eksikler için `bash setup-linux.sh` önce yerel kaynakları dener, gerekirse çevrimiçi arama onayı ister. [Adımlar](offline_setup.md)

Arşivi yerel bir klasöre çıkarıp içindeki **Object-Studio** klasöründen başlatıcıyı çalıştırın. Qt ve JavaFX örneklerini Windows’ta `open-qt.bat` ve `open-javafx.bat`, Linux’ta `bash open-qt.sh` ve `bash open-javafx.sh` ile açın. Inspector’da **Tıklayarak Seç** veya **Canlı Tarama** düğmesine basıp sentetik pencerenin içine tıklayın. JavaFX SDK modülleri, yerel kitaplıklar ve hazır örnek JAR’ı her platform arşivinde bulunur. Çalıştırma sırasında paket indirilmez. Linux JavaFX için GTK 3, Qt erişilebilirlik keşfi için oturumun AT-SPI servisi gerekir.

Linux arşivinde Qt’nin kullandığı XCB ve xkbcommon kitaplıkları ile bunların AlmaLinux 8 RPM’leri bulunur. Grafik oturumu, temel sistem kütüphaneleri ve AT-SPI servisi hedef dağıtımda sağlanır. Başlatıcı, PyQt5, PyGObject ve PyAT-SPI’yi birlikte yükleyebilen Python’a öncelik verir. Dağıtım bu modülleri Python 3.6 için sağladığında, paket içindeki Python 3.11 yerine sistem yorumlayıcısı otomatik seçilebilir. AWT ve Swing’i Linux’ta `bash open-awt.sh` ve `bash open-swing.sh` ile açın. AT-SPI için uyumlu Java ATK Wrapper’ı ayrıca hazırlayın. Java 25 ile denemek için `OBJECT_STUDIO_JAVA_HOME` üzerinden ayrı çalışma ortamı seçilebilir. [Çevrimdışı kurulum](offline_setup.md) · [RHEL RPM envanteri](../requirements/linux-rhel8-rpm.txt) · [AlmaLinux depoları](https://almalinux.org/wiki/repos/AlmaLinux.html)

Doğrudan Linux laboratuvarı için [oturum ve ek bağımlılık rehberine](linux_sessions.md) bakın. JavaFX’in AT-SPI uyarlaması güncel JAR’da bulunur. Tam JDK, Java ATK Wrapper ve isteğe bağlı SikuliX ile OpenCV JAR’ları ayrıca sağlanır. Standart Inspector’ı açmak için bunları kurmak gerekmez.

**Temel alanlar** örneği `examples/playground_objects.sikuli/playground_objects.py` altında. **Katalog Aç** ile açın. [Nesne alanları](objects_format.md) · [AI ve geliştirici devir notu](offline_ai_handoff.md) · [Test kaydı](handoff.md)

Arşivlerin SHA-256 değerleri `SHA256SUMS.txt` dosyasındadır. Linux’ta arşivin bulunduğu dizinden `sha256sum --ignore-missing -c SHA256SUMS.txt` çalıştırın. Yeniden hazırlama aracı izlenen kaynakları, seçilen örnek çıktıyı ve yerel çalışma ortamlarını paketler. Paketleyici Windows JDK 11 ile JavaFX örneğini derler. Hazırlama klasöründe `.tools/javafx/openjfx-11.0.2-windows.zip` ve `.tools/javafx/openjfx-11.0.2-linux.zip` adlarıyla ilgili x64 SDK arşivlerini bekler. Kullanılan kaynaklar Python NuGet, Python Build Standalone, PyPI, Eclipse Temurin ve Gluon OpenJFX SDK dağıtımıdır. [OpenJFX SDK](https://openjfx.io/openjfx-docs/install-javafx)

## Envanter laboratuvarı JAR’ını koruma

Güncel iki pakette `.runtime/javafx/playground.jar` yanında ayrı `inventory-preloader.jar` bulunur. Bu yöntem Swing modülüne veya Java ATK Wrapper’a ihtiyaç duymaz. [Başlatma](offline_setup.md#inspector-ile-javafx-preloader). Hazırlama ortamında özgün laboratuvarı yeniden derlemeden paketlemek için iki JAR hazırken `python -m tools.package_offline --reuse-javafx-jar <playground_objects.py-yolu>` kullanın. Varsayılan paketleme işlemi iki JAR’ı yeniden üretir. Özgün JAR korunacaksa bu bayrağı atlamayın.
