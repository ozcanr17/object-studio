# Object Studio

Object Studio, projedeki bağımsız sentetik masaüstü fixture’larını erişilebilirlik üzerinden inceleyen ve taşınabilir nesne katalogları oluşturan yerel bir Qt uygulamasıdır. Windows x64 üzerinde Qt ve Swing keşfi doğrulandı. Aynı kaynak ağacı Linux için AT-SPI adaptörü ve başlangıç komutu içerir. RHEL 8.10 ile CentOS masaüstü doğrulaması hedef VM’lerde yapılacak.

## Windows’ta açın

Proje klasöründe `start.bat` dosyasına çift tıklayın. PowerShell’de karşılığı aşağıdadır.

```powershell
.\start.bat
```

Yeni ve çevrimdışı ortamlar için [kurulum belgesini](docs/offline_setup.md) kullanın. Uygulama Python kaynaklarından başlar. İsteğe bağlı Swing fixture’ını yeniden derlemek için JDK 11 ile `playground/java/build.ps1` veya `playground/java/build.sh` çalıştırılır.

1. **Qt örnek uygulaması** seçiliyken **Örneği Aç**’a basın. **Tıklayarak Seç** (Ctrl+1) ile açık örnekteki bir bileşeni kataloğa ekleyin veya var olan kaydını seçin.
2. Birden çok bileşen için **Canlı Tarama**’ya (Ctrl+2) basıp açık örneğin ana penceresine tıklayın. Sekmeleri, iç içe sekmeleri ve ana pencereden açtığınız ikincil pencereleri gezin. Bileşenler tarama sırasında listeye eklenir. Alt çubukta sayacı izleyin. Ctrl+2 ile taramayı durdurun.
3. Sol panelde bir bileşen seçin. **Ağaç** görünümü pencere ve sekme ilişkilerini, **Tablo** görünümü sütunları gösterir. Sağ bölümde Python adı, özellikler, seçenekler veya tablo verisi açılır. **Göster** açık örnek penceredeki bileşeni Ayarlar’da belirlediğiniz süre boyunca sarı çerçeveyle işaretler.
4. **Dışa Aktar** sekmesinde kapsamı seçin ve **Önizle** ile proje adını girin. **Klasör Seç** ile konumu ve değişiklikleri inceleyip **Kaydet**’e basın. Önceden kaydedilmiş bir listeyi **Katalog Aç** (Ctrl+O) ile inceleyebilirsiniz.

Adım adım açıklamalar için **Yardım** sayfasını veya F1’i kullanın.

Qt ve Swing örneklerinde bir bileşen seçtiğinizde sağ panel geçerli işlemleri gösterir. **Oku** metni, işaret veya seçim durumunu, liste kapsamını ya da tablo boyutunu günceller. **Seçenekler** sekmesinde arama yapıp eşleşme sayısını görebilirsiniz. **Seç** menüsünde en fazla 10 satır görünür ve diğer seçeneklere kaydırarak ulaşılır. Pencere veya sekmeye sağ tıklayıp **Yeniden Adlandır** ile katalog adını düzenleyebilirsiniz.

**Ayarlar** menüsünden yazı tipini, ağırlığını ve boyutunu seçebilirsiniz. Varsayılan Noto Sans 12 pt. Vurgu süresi başlangıçta bir saniye.

Python adını kopyalama, kaydetme ve geri alma simgeleri ad alanının yanındadır. F2 ile düzenleyin, Enter ile kaydedin veya Esc ile taslaktan vazgeçin. **Özellikler**, okunabilen renkleri hex kod ve yaklaşık renk ailesiyle gösterir.

Tablo başlıkları yerel sıralama yapar. **Satır / Sütun → Git** sıralama sonrasında da özgün koordinatı kullanır. Seçili hücre, CSV veya JSON panoya kopyalanabilir.

## Nesne dosyası

Örneğin proje adı `playground` ise çıktı `playground_objects.sikuli/playground_objects.py` olur. Dosya, Python 2.7 ve Jython 2.7 uyumlu bir `OBJECTS` veri sözlüğü içerir. Ortak bilgilerin ardından her bileşen bir satırda yer alır. Her kayıtta kaynak etiketi, Python adı, teknik seçici, varsa sağlayıcı kimlikleri ve geçici adresler, hiyerarşi, geometrik sınırlar ve okunan özellikler bulunur. Tam alan listesi sağlayıcıya ve bileşene göre değişir.

[Çevrimdışı paketler](docs/offline_packages.md) · [Alan sözleşmesi](docs/objects_format.md) · [Çevrimdışı geliştirici ve AI notları](docs/offline_ai_handoff.md)

## Inspector işlemleri nasıl çalışır?

Object Studio, kayıtları Windows’ta Qt için UI Automation ve Swing için Java Access Bridge üzerinden okur. Linux’ta AT-SPI kullanır. Inspector bir değişiklikten önce hedefi yeniden okur ve tekil eşleşmeyi doğrular. İsteği geçici yerel oturum dizini üzerinden kendi açtığı örneğe iletir. Örnek işlemi kendi arayüz iş parçacığında uygular, ardından Inspector bileşenleri yeniden okur.

Bu akış, platforma uygun paketler ve erişilebilirlik köprüsü hazırlandığında ağsız ortamda proje içi Qt ve Swing örnekleriyle çalışır. Açık sekme ve görünürlük ile sağlayıcının sunduğu özellikler hangi işlemlerin yapılabildiğini belirler. [Mimari ve erişim katmanları](docs/architecture.md)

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
