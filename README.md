# Object Studio

Object Studio, projedeki bağımsız sentetik masaüstü fixture’larını erişilebilirlik üzerinden inceleyen ve taşınabilir nesne katalogları oluşturan yerel bir Qt uygulamasıdır. Windows x64 üzerinde Qt ve Swing keşfi doğrulandı. Aynı kaynak ağacı Linux için AT-SPI adaptörü ve başlangıç komutu içerir. RHEL 8.10 ile CentOS masaüstü doğrulaması hedef VM’lerde yapılacak.

## Windows’ta açın

Proje klasöründe `start.bat` dosyasına çift tıklayın. PowerShell’de karşılığı aşağıdadır.

```powershell
.\start.bat
```

Yeni ve çevrimdışı ortamlar için [kurulum belgesini](docs/offline_setup.md) kullanın. Uygulama Python kaynaklarından başlar. İsteğe bağlı Swing fixture’ını yeniden derlemek için JDK 11 ile `playground/java/build.ps1` veya `playground/java/build.sh` çalıştırılır.

1. **Qt örnek uygulaması** için **Örneği Aç** düğmesine basın. Önceden kaydedilmiş bir liste için **Katalog Aç** kullanılabilir.
2. Sol ağaçta pencere ve sekmelerden bir bileşen seçin. Sağ bölümde Python adı, özellikler, seçenekler veya tablo verisi açılır. **Tablo Görünümü** sütunlu bileşen listesini gösterir. **Göster** açık örnek penceredeki bileşeni Ayarlar’da belirlediğiniz süre boyunca sarı çerçeveyle işaretler. F2 Python adını düzenler.
3. **Tıklayarak Seç** ile açık örnekteki bileşeni kataloğa ekleyin veya var olan kaydını seçin. **Canlı Tarama** için ekrandaki açık örnek pencereye tıklayın. Sekmeleri, iç içe sekmeleri ve ana örnek pencereden açtığınız ikincil pencereleri gezin. Bileşenler tarama sırasında listeye eklenir. Alt durum çubuğunda sayacı izleyin ve işiniz bitince **Taramayı Durdur**’a basın.
4. **Dışa Aktar…** ile proje adını girin. Bir seçim varsa o bileşenler önizlenir. Tüm nesneler için **Dışa Aktar** sekmesinde **Tüm katalog** kapsamını seçin. **Klasör Seç** ile konumu ve değişiklikleri inceleyip **Kaydet**’e basın.

Adım adım açıklamalar için **Yardım** sayfasını veya F1’i kullanın.

Qt ve Swing örneklerinde bir bileşen seçtiğinizde sağ panel geçerli işlemleri gösterir. **Oku** düğmesi metni, işaret veya seçim durumunu, liste kapsamını ya da tablo boyutunu sağ panelde gösterir. Listeler mevcut seçenekleri okumayı ve seçmeyi destekler. Pencere veya sekmeye sağ tıklayıp **Yeniden Adlandır** ile katalog adını düzenleyebilirsiniz.

**Ayarlar** menüsünden yazı tipini, ağırlığını ve boyutunu seçebilirsiniz. Varsayılan Noto Sans 12 pt. Vurgu süresi başlangıçta bir saniye.

Python adını kopyalama, uygulama ve değişiklikten vazgeçme simgeleri ad alanının yanındadır. **Özellikler**, okunabilen renkleri hex kod ve yaklaşık renk ailesiyle gösterir.

Tablo başlıkları yerel sıralama yapar. **Satır / Sütun → Git** sıralama sonrasında da özgün koordinatı kullanır. Seçili hücre, CSV veya JSON panoya kopyalanabilir.

## Nesne dosyası

Örneğin proje adı `playground` ise çıktı `playground_objects.sikuli/playground_objects.py` olur. Dosya, Python 2.7 ve Jython 2.7 uyumlu bir `OBJECTS` veri sözlüğü içerir. Her kayıtta kaynak ve özel etiket, teknik seçici, varsa sağlayıcı kimlikleri ve geçici adresler, hiyerarşi, geometrik sınırlar ve okunan özellikler bulunur. Tam alan listesi sağlayıcıya ve bileşene göre değişir. **Katalog Aç** ile dosyayı yeniden inceleyebilirsiniz.

[Çevrimdışı paketler](docs/offline_packages.md) · [Alan sözleşmesi](docs/objects_format.md) · [Çevrimdışı geliştirici ve AI notları](docs/offline_ai_handoff.md)

## Linux’ta açın

Grafik oturumundaki bir terminalde proje klasörüne geçin.

```bash
./start.sh
```

Dosyanın çalıştırma izni bulunmuyorsa `bash start.sh` aynı uygulamayı açar. Özel yorumlayıcı için `OBJECT_STUDIO_PYTHON=python3.6 ./start.sh` kullanılabilir. [Linux bağımlılıkları](requirements/offline.md)

## Doğrulayın

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.windows_gui --objects-evidence
```

Windows GUI testi etkileşimli masaüstü ve derlenmiş Swing fixture’ı gerektirir. Yalnız proje fixture’larını başlatır ve ekran görüntülerini yerel `.evidence/` klasörüne alır. Canlı erişim kanıtı ve platform durumları [handoff belgesinde](docs/handoff.md), mimari [architecture.md](docs/architecture.md) dosyasındadır.
