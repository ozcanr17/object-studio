# Object Studio

Object Studio, projedeki bağımsız sentetik masaüstü fixture’larını erişilebilirlik üzerinden inceleyen ve taşınabilir nesne katalogları oluşturan yerel bir Qt uygulamasıdır. Windows x64 üzerinde Qt ve Java için ayrı erişilebilirlik adaptörleri kullanır. Aynı kaynak ağacı Linux için AT-SPI adaptörü ve başlangıç komutu içerir. RHEL 8.10 ve CentOS doğrulama durumu [handoff belgesinde](docs/handoff.md) izlenir.

## Windows’ta açın

Proje klasöründe `start.bat` dosyasına çift tıklayın. PowerShell’de karşılığı aşağıdadır.

```powershell
.\start.bat
```

Yeni ve çevrimdışı ortamlar için [kurulum belgesini](docs/offline_setup.md) kullanın. Uygulama Python kaynaklarından başlar. Seçicide Qt ve JavaFX bulunur. Platform paketinde JavaFX çalışma ortamı ve hazır örnek JAR’ı vardır.

1. **Qt örnek uygulaması** seçiliyken **Örneği Aç**’a basın. **Tıklayarak Seç** (Ctrl+1) ile açık örnekteki bir bileşeni kataloğa ekleyin veya var olan kaydını seçin.
2. Birden çok bileşen için **Canlı Tarama**’ya (Ctrl+2) basıp açık örneğin ana penceresine tıklayın. Sekmeleri, iç içe sekmeleri ve ana pencereden açtığınız ikincil pencereleri gezin. Bileşenler tarama sırasında listeye eklenir. Alt çubukta sayacı izleyin. Ctrl+2 ile taramayı durdurun.
3. Sol panelde bir bileşen seçin. Sol alttaki **Tablo Görünümü** ve **Ağaç Görünümü** düğmesiyle düzeni değiştirin. Tablo ilk kullanımda alanın %60’ını alır. İki görünümün ayırıcı konumları ayrı saklanır. Sağ bölümde Python adı, özellikler, seçenekler veya tablo verisi açılır. **Göster** açık örnek penceredeki bileşeni ayarlanan süre boyunca sarı çerçeveyle işaretler.
4. **Dışa Aktar** sekmesinde kapsamı seçin ve **Önizle** ile proje adını girin. **Klasör Seç** ile konumu ve değişiklikleri inceleyip **Kaydet**’e basın. Önceden kaydedilmiş bir listeyi **Katalog Aç** (Ctrl+O) ile inceleyebilirsiniz.

Adım adım açıklamalar için **Yardım** sayfasını veya F1’i kullanın.

Qt ve JavaFX örneklerinde sağ panel seçili bileşenin geçerli işlemlerini gösterir. **Oku** gözlemi yeniler. **Seçenekler** sekmesinde arama yapabilirsiniz. **Seç** menüsünde en fazla 10 satır görünür. Sayı alanında **Artır**, **Azalt** veya **Değer Ata** kullanılabilir. JavaFX örneğinde **Canlı Tarama** kendi modelinden doğrudan başlar.

**Ayarlar → Dil** ile Türkçe ve İngilizce arasında geçin. Tercih sonraki açılış için saklanır. Örneğin özgün etiketleri ve değerleri kendi dilinde kalır. Aynı menüde yazı tipi, ağırlık, boyut ve vurgu süresi ayarlanır.

Python adını kopyalama, kaydetme ve geri alma simgeleri ad alanının yanındadır. F2 ile düzenleyin, Enter ile kaydedin veya Esc ile taslaktan vazgeçin. **Özellikler**, okunabilen renkleri HEX kodu, İngilizce renk ailesi ve ölçüm kaynağıyla gösterir. Desteklenmeyen veya bilinmeyen değerler **Okunamayan alanlar** grubundadır.

Tablo başlıkları yerel sıralama yapar. **Satır / Sütun → Git** sıralama sonrasında da özgün koordinatı kullanır. Seçili hücre, CSV veya JSON panoya kopyalanabilir.

## Bir değişikliği doğrulayın

Bir bileşende **Kontrol**’e basın. Okunacak alanı, beklenen değeri ve bekleme süresini seçin. Varsayılan süre 2 saniyedir. **Doğrulanan son değer** alanı örneğin Apply ile uyguladığı değeri kontrol eder. Beklerken hedef örnekte değişiklik yapabilir veya Inspector’da kayıtlar arasında gezinebilirsiniz. **İptal Et** veya başka bir bileşen işlemi beklemeyi durdurur.

**İşlem Geçmişi → Karşılaştırma** sekmesinde **Referans Al** ile mevcut kataloğu dondurun veya **Referans Aç…** ile daha önce dışa aktardığınız kataloğu açın. Örnekteki işlemi yapıp yeni durumu tekrar okuyun, ardından **Karşılaştır**’a basın. Önceki ve sonraki değerleri bir sonuç satırından inceleyebilir, kanıtı JSON olarak kopyalayabilirsiniz. Karşılaştırma tüm katalog üzerinde çalışır. Son katalogda bulunmayan bir kayıt keşif kapsamı değiştiğinde de görülebilir.

Qt örneğinin **Graphics** sekmesinde **Geometry canvas** seçiliyken **Oku**, çizimden örneklenen dört renk değerini gösterir. Daire rengini değiştirmek için geometri yüzeyine tıklayın. **Reset Shapes** başlangıç rengini geri getirir. Bu ölçüm proje içindeki çizim yüzeyinin kendi piksel örneklerini kullanır. Çizilen şekiller erişilebilirlik ağacında bağımsız nesneler olarak sunulmaz.

## Nesne dosyası

Örneğin proje adı `playground` ise çıktı `playground_objects.sikuli/playground_objects.py` olur. Her bileşen kendi Python değişkenine atanır. Alanlar ve uzun listeler girintili satırlarda yer alır. Dosyanın sonundaki `OBJECTS["components"]` bu değişkenleri listeler. Dosya Python 2.7 ve Jython 2.7 ile uyumludur. Her kayıtta kaynak etiketi, teknik seçici, gözlenen sağlayıcı alanları ve geçici geometri bulunabilir.

**Katalog kontrolü** için Bileşenler sayfasının altındaki uyarı sayısına tıklayın. Tür filtresiyle ad çakışmalarını, belirsiz seçicileri, erişilemeyen kayıtları ve liste veya tablo kapsamı sorunlarını inceleyin. **Bileşene Git** ilgili kaydı açar. Önizleme, yalnızca kapsamdaki bileşenlere ait katalog uyarılarını gösterir. Bir bileşen birden fazla uyarı alabilir. **Ad Öner**, eksik etiket veya geçersiz Python adı olduğunda görünür. Etiket önerisi önce bağlı etiketi ve sağlayıcı kimliğini dener. Bunlar yoksa türden ve pencere kapsamından bir katalog adı üretir.

Açtığınız JSON veya Object Studio’nun yönetilen Python kataloğunu **Kataloğu Kaydet** (Ctrl+S) ile aynı dosyaya yazabilirsiniz. Uygulama önceki sürümü aynı klasörde yedekler. Dışarıdan yapılan değişiklikleri korumak için dosyayı açıldığı sürümle karşılaştırır. Yönetilen bölüm işaretleri bulunmayan eski Python kataloglarını yeni bir dosyaya aktarabilirsiniz.

**Dışa Aktar → Alan kapsamı** menüsünde **Temel alanlar** varsayılandır. Profil seçici, kimlik, etiket, değer ve kontrol durumuna ait 25 alan ve alan grubuna ek olarak altı renk alanı ve çizimden ölçülen piksel değerlerini içerir. Ön plan, arka plan ve çerçevenin HEX kodu ile renk ailesi gözlenebildiğinde saklanır. Liste seçenekleri ve ham sağlayıcı dökümü için **Tüm alanlar**’ı seçin. **Alanları seç → Alanları Düzenle…** ile yalnız ihtiyacınız olan ilave alanları işaretleyebilirsiniz. **Temel alanlar** ve **Tüm alanlar** dosyaları Object Studio’da tekrar açılabilir.

Tür filtresinde **Açılır liste** normal açılır denetimi, **Kaydırılabilir açılır liste** kaydırma davranışı doğrulanmış denetimi, **Liste** ise sürekli açık listeyi gösterir. Kaydırılabilir açılır liste, dışa aktarmada `properties.control_variant` alanında `comboboxlist` olarak görünür. Mevcut seçiciler aynı `combobox` rolünü kullanır.

Önizlemede **Bileşene git…** ile değişken adına göre ilgili bölümü açın. Kayıttan sonra tam dosya yolu görünür. **Kayıt Klasörünü Aç** dosyanın bulunduğu klasöre gider. Eski tek satırlık çıktıyı yenilemek için aynı proje adı ve kayıt konumuyla yeniden dışa aktarın. Değişiklikleri onayladığınızda önceki dosya yedeklenir.

[Çevrimdışı paketler](docs/offline_packages.md) · [Alan sözleşmesi](docs/objects_format.md) · [Çevrimdışı geliştirici ve AI notları](docs/offline_ai_handoff.md)

## Inspector işlemleri nasıl çalışır?

Qt örneğinde Windows UI Automation, Linux AT-SPI kullanılır. JavaFX laboratuvarı varsayılan olarak **Sentetik · JavaFX örnek modeli** kaynağını gösterir. Değişiklikten önce Inspector tekil eşleşmeyi doğrular ve isteği geçici yerel oturumla kendi örneğine gönderir. Sonucu ayrı bir okumayla günceller.

Projeye ait Qt ve Swing testlerinde Python 2.7/Jython istemcisi `get`, `set`, `copy`, `paste`, `clear`, `select`, `check`, `uncheck` ve `switch` sağlar. Kopyalanan metin betiğe döner ve oradan hedef alana gönderilebilir. Görünürlük, ekrandaki sınırlar ve varsa sağlayıcının bildirdiği renkler ekran görüntüsü almadan doğrulanabilir. Özel çizim ve piksel doğrulaması sağlayıcının sunduğu veriye bağlıdır. [Mimari](docs/architecture.md) · [Çevrimdışı test ve kapsam](docs/offline_ai_handoff.md)

## Linux’ta açın

Grafik oturumundaki bir terminalde proje klasörüne geçin.

```bash
./start.sh
```

Dosyanın çalıştırma izni bulunmuyorsa `bash start.sh` aynı uygulamayı açar. Özel yorumlayıcı için `OBJECT_STUDIO_PYTHON=python3.6 ./start.sh` kullanılabilir. [Linux bağımlılıkları](requirements/offline.md)

## Doğrulayın

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.sample_smoke qt javafx
```

Kısa GUI testi etkileşimli masaüstünde ve hazır JavaFX çalışma ortamıyla çalışır. Ekran görüntüsü için `--evidence .evidence/samples` ekleyin. Canlı erişim kanıtı ve platform durumları [handoff belgesinde](docs/handoff.md), mimari [architecture.md](docs/architecture.md) dosyasındadır.

