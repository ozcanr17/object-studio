# Windows ve Linux çevrimdışı paketleri

| Arşiv | Başlatıcı | Pakette gelen çalışma ortamı |
|---|---|---|
| Object-Studio-Windows-x64.zip | `start.bat` | Windows x64 Python 3.11.7, PyQt5 5.15.11 ve Qt 5.15.2, Temurin 11, JavaFX 11.0.2 |
| Object-Studio-Linux-x64.tar.gz | `./start.sh` | Linux x64 Python 3.11.18, PyQt5 5.15.11 ve Qt 5.15.17, Temurin 11 / JavaFX 11, Temurin 25 / JavaFX 25 |

## Çevrimdışı dağıtım arşivi

İlk açılış için [LINUX-ILK-ADIM.txt](../LINUX-ILK-ADIM.txt) dosyasını kullanın. Dağıtımı yeni bir dizine açın. `bash setup-linux.sh --verify` arşivdeki normal dosyaları `SHA256SUMS.linux` ile karşılaştırır ve çalışma ortamlarının yürütme iznini denetler. Yerel kod düzenlemeleri de fark olarak bildirilir. Eklenen kişisel dosyalar kapsam dışındadır. Arşivin kaynağını doğrulamak için ayrıca güvenilir kanaldan alınan dış SHA-256 değerini kullanın.

`Object-Studio-Linux-x64.tar.gz` uygulamayı, hazır JavaFX örneğini, Preloader’ı, iki Java çalışma ortamını, SikuliX örnek betiklerini, örnek nesne kataloğunu ve devir belgelerini içerir. Standart karşılaştırma için bu arşivi taşıyın. **Arşivle gelen** Java 25 paketteki Java 11’in yanında durur. Seçim için [devir notundaki JavaFX komutunu](handoff.md#ikinci-bir-inceleyiciyle-karşılaştırma) kullanın. Arşivi açacağınız yerde yaklaşık 900 MiB açılım alanı ve oluşacak çıktılar için ek boşluk ayırın.

**Hedef sistemden gerekenler** x86_64 Linux grafik oturumu, gerekli GTK ve X11 sistem kitaplıkları, D-Bus/AT-SPI ve canlı tarama için tek Python ortamında `PyQt5.QtWidgets`, `gi`, `pyatspi`. Yerel EL8 paketleri kuruluysa başlatıcı bunları otomatik seçer. PyQt5 5.15.0 depoda mevcut olarak bildirilmişti. `--check` eksik gösterirse paketleri hedef RHEL sürümü için onaylı depo veya RPM setinden edinin. Mevcut kurum Inspector’ını ve SikuliX’i kendi kurulumlarından açın. [EL8 paket envanteri](../requirements/linux-rhel8-rpm.txt)

Linux'ta canlı tarama için grafik masaüstünde `bash setup-linux.sh --check` ile teşhis alın ve `bash setup-linux.sh --launch` ile uygun Python ortamından başlatın. Eksikler için `bash setup-linux.sh` önce yerel kaynakları dener, gerekirse çevrimiçi arama onayı ister. [Adımlar](offline_setup.md)

Arşivi yerel bir klasöre çıkarıp içindeki **Object-Studio** klasöründen başlatıcıyı çalıştırın. Qt ve JavaFX örneklerini Windows’ta `open-qt.bat` ve `open-javafx.bat`, Linux’ta `bash open-qt.sh` ve `bash open-javafx.sh` ile açın. Inspector’da **Tıklayarak Seç** veya **Canlı Tarama** düğmesine basıp sentetik pencerenin içine tıklayın. JavaFX SDK modülleri, yerel kitaplıklar ve hazır örnek JAR’ı her platform arşivinde bulunur. Çalıştırma sırasında paket indirilmez. Linux JavaFX için GTK 3, Qt erişilebilirlik keşfi için oturumun AT-SPI servisi gerekir.

Linux arşivinde Qt’nin kullandığı XCB ve xkbcommon kitaplıkları ile bunların AlmaLinux 8 RPM’leri bulunur. Grafik oturumu, temel sistem kütüphaneleri ve AT-SPI servisi hedef dağıtımda sağlanır. Başlatıcı, PyQt5, PyGObject ve PyAT-SPI’yi birlikte yükleyebilen Python’a öncelik verir. Dağıtım bu modülleri Python 3.6 için sağladığında, paket içindeki Python 3.11 yerine sistem yorumlayıcısı otomatik seçilebilir. AWT ve Swing’i Linux’ta `bash open-awt.sh` ve `bash open-swing.sh` ile açın. AT-SPI için uyumlu Java ATK Wrapper’ı ayrıca hazırlayın. Java 25 için `OBJECT_STUDIO_JAVA_HOME="$PWD/.runtime/java25"` ve `OBJECT_STUDIO_JAVAFX_LIB="$PWD/.runtime/javafx25/lib"` kullanılabilir. [Çevrimdışı kurulum](offline_setup.md) · [RHEL RPM envanteri](../requirements/linux-rhel8-rpm.txt) · [AlmaLinux depoları](https://almalinux.org/wiki/repos/AlmaLinux.html)

Doğrudan Linux laboratuvarı için [oturum ve ek bağımlılık rehberine](linux_sessions.md) bakın. JavaFX’in AT-SPI uyarlaması güncel JAR’da bulunur. Java derleme ve Java ATK Wrapper deneyleri için tam JDK ve ilgili köprü kendi adımlarıyla sağlanır. Paketin içindeki `.sikuli` betiklerini kurulu SikuliX’te doğrudan açabilirsiniz. [SikuliX örneği](sikulix_automation.md#koleksiyon-senaryosunu-çalıştırın) Standart Inspector’ı açmak için bunları kurmak gerekmez.

**Temel alanlar** örneği `examples/playground_objects_lib.sikuli/playground_objects_lib.py` altında. **Katalog Aç** ile açın. [Nesne alanları](objects_format.md) · [AI ve geliştirici devir notu](offline_ai_handoff.md) · [Test kaydı](handoff.md)

## Çevrimdışı Git geçmişi

Linux arşiviyle birlikte aynı sürüm sayfasındaki `Object-Studio-v0.1.3.bundle` dosyasını taşıyın. Bundle yayımlanan `main` dalının geçmişini ve sürüm etiketlerini taşır. Arşiv çalışma ortamı, hazır örnekler ve belgeler için kullanılır.

```bash
tar -xzf Object-Studio-Linux-x64.tar.gz
git clone --branch main ./Object-Studio-v0.1.3.bundle Object-Studio-dev
cd Object-Studio-dev
git bundle verify ../Object-Studio-v0.1.3.bundle
git log -5 --oneline
export OBJECT_STUDIO_RUNTIME_DIR="$(cd ../Object-Studio/.runtime && pwd)"
bash start.sh
```

Görevi devralırken `docs/offline_ai_handoff.md` ile başlayın. Kullanıcı ayarlarında saklanan taslakları da taşıyacaksanız çalışma çıktısı için **Fonksiyon Kataloğu** modülünü, ilgili nesne kataloğuyla birlikte dışa aktarın. Bu modüller Git geçmişinden ayrı saklanır.

Yalnız arşivi taşıdığınızda `gzip -t Object-Studio-Linux-x64.tar.gz` ile sıkıştırılmış verinin bütünlüğünü kontrol edin. Beklenen SHA-256 ile karşılaştırmak için arşiv yanında doğrulama dosyasını da isteğe bağlı taşıyın. Arşivlerin SHA-256 değerleri `SHA256SUMS.txt` dosyasındadır. Linux’ta arşivin bulunduğu dizinden `sha256sum --ignore-missing -c SHA256SUMS.txt` çalıştırın. Yeniden hazırlama aracı izlenen kaynakları, seçilen örnek çıktıyı ve yerel çalışma ortamlarını paketler. Paketleyici Windows JDK 11 ile JavaFX örneğini derler. Hazırlama klasöründe `.tools/javafx/openjfx-11.0.2-windows.zip` ve `.tools/javafx/openjfx-11.0.2-linux.zip` adlarıyla ilgili x64 SDK arşivlerini bekler. Linux hazırlama makinesinde `.tools/java25/linux-jre.tar.gz` Temurin 25 JRE ve `.tools/java25/javafx25-linux.zip` OpenJFX 25 SDK’dır. Paketleyici Java/OpenJFX lisans dosyalarını korur. Kullanılan kaynaklar Python NuGet, Python Build Standalone, PyPI, Eclipse Temurin ve Gluon OpenJFX SDK’dır. [OpenJFX SDK](https://openjfx.io/openjfx-docs/install-javafx)

## Envanter laboratuvarı JAR’ını koruma

Taslak doğrulaması için ayrıca hazırlama bilgisayarında JDK 11 ile `draft-gallery.jar` üretilir. Hedefte derleme gerekmez. [SikuliX kontrolleri](draft_matrix.md)

Güncel iki pakette `.runtime/javafx/playground.jar` yanında ayrı `inventory-preloader.jar` bulunur. Bu yöntem Swing modülüne veya Java ATK Wrapper’a ihtiyaç duymaz. [Başlatma](offline_setup.md#inspector-ile-javafx-preloader). Hazırlama ortamında özgün laboratuvarı yeniden derlemeden paketlemek için iki JAR hazırken `python -m tools.package_offline --reuse-javafx-jar <playground_objects_lib.py-yolu>` kullanın. Varsayılan paketleme işlemi iki JAR’ı yeniden üretir. Özgün JAR korunacaksa bu bayrağı atlamayın.
