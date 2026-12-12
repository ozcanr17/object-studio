# Windows ve Linux çevrimdışı paketleri

| Arşiv | Başlatıcı | Pakette gelen çalışma ortamı |
|---|---|---|
| Object-Studio-Windows-x64.zip | `start.bat` | Windows x64 Python 3.11.7, PyQt5 5.15.11 ve Qt 5.15.2, Temurin 11 |
| Object-Studio-Linux-x64.tar.gz | `./start.sh` | Linux x64 Python 3.11.18, PyQt5 5.15.11 ve Qt 5.15.17, Temurin 11 JRE |

Linux'ta canlı tarama için grafik masaüstünde `bash setup-linux.sh --check` ile teşhis alın ve `bash setup-linux.sh --launch` ile uygun Python ortamından başlatın. Eksikler için `bash setup-linux.sh` önce yerel kaynakları dener, gerekirse çevrimiçi arama onayı ister. [Adımlar](offline_setup.md)

Arşivi yerel bir klasöre çıkarıp içindeki **Object-Studio** klasöründen başlatıcıyı çalıştırın. Uygulama kaynakları, platforma özel Python ve Qt, önceden derlenmiş sentetik Swing JAR’ı, Windows/Linux bağımlılık listeleri, nesne dosyası ve AI devir notları arşivde bulunur. Çalıştırma sırasında paket indirilmez. Kaynak kodu çalıştırmak için bir derleme veya paket kurma adımı gerekmez.

Linux arşivinde Qt’nin kullandığı XCB ve xkbcommon kitaplıkları ile bunların AlmaLinux 8 RPM’leri bulunur. Grafik oturumu, temel sistem kütüphaneleri ve AT-SPI servisi hedef dağıtımda sağlanır. Canlı erişilebilirlik için seçilen Python’da PyAT-SPI ve PyGObject bulunmalıdır. Dağıtımın Python 3.6 ile eşleşen Qt ve PyAT-SPI RPM’leri varsa `OBJECT_STUDIO_PYTHON=python3.6 ./start.sh` yolunu kullanın. Swing keşfi Linux Java ATK Wrapper eşleşmesine, GTK örneği sistemin GTK 3 ve PyGObject paketlerine bağlıdır. [Çevrimdışı kurulum](offline_setup.md) · [RHEL RPM envanteri](../requirements/linux-rhel8-rpm.txt) · [AlmaLinux depoları](https://almalinux.org/wiki/repos/AlmaLinux.html)

84 bileşenli **Temel alanlar** örneği `examples/playground_objects.sikuli/playground_objects.py` altında. **Katalog Aç** ile açın. [Nesne alanları](objects_format.md) · [AI ve geliştirici devir notu](offline_ai_handoff.md) · [Test kaydı](handoff.md)

Arşivlerin SHA-256 değerleri `SHA256SUMS.txt` dosyasındadır. Yeniden hazırlama aracı Git tarafından izlenen kaynakları, seçilen sentetik örnek çıktıyı, önceden derlenmiş Java fixture’ını ve hazırlanan yerel çalışma ortamlarını paketler. Geçerli runtime kaynakları Python NuGet, Python Build Standalone, PyPI wheels ve Eclipse Temurin’dir.
