# Object Studio kullanım kılavuzu

## Windows’ta açın

Proje klasöründe `start.bat` dosyasına çift tıklayın. PowerShell’de karşılığı aşağıdadır.

```powershell
.\start.bat
```

Yeni ve çevrimdışı ortamlar için [kurulum belgesini](offline_setup.md) kullanın. Uygulama Python kaynaklarından başlar. Platform paketinde JavaFX çalışma ortamı ve hazır örnek JAR’ı vardır.

1. Qt için `open-qt.bat`, JavaFX için `open-javafx.bat` dosyasını ayrı çalıştırın. Inspector ve örnek aynı masaüstünde açık olsun. Örneğin bir kısmını görünür bırakın.
2. **Canlı Tarama** (Ctrl+2) düğmesine, sonra örnek pencerenin içine tıklayın. Sağda ana pencere adı görünür. Beklerken Esc ile iptal edebilirsiniz. Ana pencere ve aynı örneğin açık ikincil pencereleri birlikte izlenir. Hedefte sekmeleri ve alt sekmeleri açarak taramanın kapsamını artırın. Alt sayaç taramada görünür olarak gözlenen farklı nesneleri sayar. **Tıklayarak Seç** (Ctrl+1) desteklenen örnekte tıklanan nesneyi ekler veya mevcut kaydını seçer.
3. Sol panelde bir nesne seçin. Sol alttaki **Tablo Görünümü** ve **Ağaç Görünümü** düğmesiyle düzeni değiştirin. Tür seçicisinin yanındaki düğmelerle tüm ağaç dallarını daraltın veya genişletin. Sağ bölümde Python adı, özellikler, seçenekler veya tablo verisi açılır. **Göster** ile seçili pencereyi veya pencere içindeki nesneyi sarı çerçeveyle işaretleyin.
4. **Dışa Aktar** sekmesinde kapsamı seçin ve **Önizle** ile proje adını girin. **Klasör Seç** ile konumu ve değişiklikleri inceleyip **Kaydet**’e basın. Önceden kaydedilmiş bir listeyi **Katalog Aç** (Ctrl+O) ile inceleyebilirsiniz.

Adım adım açıklamalar için **Yardım** sayfasını veya F1’i kullanın.

Qt ve JavaFX örneklerinde sağ panel seçili nesnenin geçerli işlemlerini gösterir. **Oku** gözlemi yeniler. **Seçenekler** sekmesinde arama yapabilirsiniz. **Seç** menüsünde en fazla 10 satır görünür. Sayı alanında **Artır**, **Azalt** veya **Değer Ata** kullanılabilir. JavaFX örneğinde **Canlı Tarama** kendi modelinden doğrudan başlar.

**Ayarlar → Dil** ile Türkçe ve İngilizce arasında geçin. Tercih sonraki açılış için saklanır. Örneğin özgün etiketleri ve değerleri kendi dilinde kalır. Aynı menüde yazı tipi, ağırlık, boyut ve vurgu süresi ayarlanır.

Python adını kopyalama, kaydetme ve geri alma simgeleri ad alanının yanındadır. F2 ile düzenleyin, Enter ile kaydedin veya Esc ile taslaktan vazgeçin. **Özellikler**, okunabilen renkleri HEX kodu, İngilizce renk ailesi ve ölçüm kaynağıyla gösterir. Desteklenmeyen veya bilinmeyen değerler **Okunamayan alanlar** grubundadır.

Tablo başlıkları yerel sıralama yapar. **Satır / Sütun → Git** sıralama sonrasında da özgün koordinatı kullanır. Seçili hücre, CSV veya JSON panoya kopyalanabilir.

## Bir nesnenin nasıl tanındığını inceleyin

1. **Canlı Tarama** ile hedefi seçin. İlgili sekmeleri açın ve en az bir okuma tamamlanınca **Taramayı Durdur** düğmesine basın. Alt çubuktan **Tarama Raporu**’nu açın.
2. Önce **Belirsiz seçici**, ardından **Eksik veya genel etiket** ve **Güven · Düşük** filtrelerini inceleyin. Bir nesne birden çok filtreye girebilir. Rapor, gözlenen pencereyi ve gizli kayıtları da içerir. Bu yüzden toplam, canlı görünür nesne sayısından farklı olabilir. Henüz ziyaret edilmemiş ve sağlayıcının sunmadığı nesneler sayılamaz.
3. Satırı seçince eşleşmenin dayanağı altta görünür. **Nesneye Git** tekil kaydın **Özellikler** sekmesini açar. Aynı seçiciyle birden çok nesne bulunduğunda bu düğme devre dışıdır. Farklı Python adları vererek çakışmayı çözemezsiniz.
4. **Tanıma güveni** ve **Dayanak** alanlarına bakın. Yüksek güven, kapsamda tekil anlamlı bir kimlik veya açık etiket bağı olduğunu gösterir. Orta güvende yerleşimi veya aynı türdeki tekil adı kontrol edin. Düşük güvende ayırt edici veri yetersizdir. Bilinmiyor durumunda güncel bir gözlem veya eşleşme sayısı eksiktir. Bu sınıflar başarı yüzdesi vermez.

Örneğin iki iç sekmede de `Mode` varsa Python adı sekme yolunu da içerir. Kaynakta yalnızca `Input_2` gibi bir ad varsa uygulama aynı gruptaki uygun etiketi ve tekil teknik kimliği değerlendirir. **Ad Öner** ile oluşturduğunuz katalog adı veya F2 ile verdiğiniz özel ad, kaynak etiketini ve güven düzeyini değiştirmez.

Rapor oturum belleğinde tutulur. Aynı seçicinin son gözlemi gösterilir. Toplam süre tamamlanan okuma turlarını, ortalama ise tur başına okuma süresini ölçer.

## Bir değişikliği doğrulayın

Bir nesnede **Kontrol**’e basın. Okunacak alanı, beklenen değeri ve bekleme süresini seçin. Varsayılan süre 2 saniyedir. **Doğrulanan son değer** alanı örneğin Apply ile uyguladığı değeri kontrol eder. Eşleşmede okunan değer, süre dolduğunda beklenen ve son okunan değer gösterilir. Beklerken hedef örnekte değişiklik yapabilir veya Inspector’da kayıtlar arasında gezinebilirsiniz. **İptal Et** veya yeni bir nesne işlemi beklemeyi durdurur.

Listelerde ve açılır listelerde **Kontrol**, örnekten yeniden okunan seçenekleri gösterir. **Seçenekler** sekmesinde arayın ve **Seçimi Uygula** ile seçimi örneğe gönderin. Tablo kontrolünde istediğiniz görünür sütunları işaretleyip beklenen değerleri girin. Tüm değerler aynı satırda eşleşmelidir. Qt ve JavaFX örneklerinde **Advanced → Defaults → Deployment Tree** kaydını seçin. **Ağaç** sekmesi tüm dalları açık gösterir. **Dalı Aç**, **Dalı Kapat** ve **Seç** işlemleri örnekteki düğümü hedefler. `group` kaydı seçildiğinde **Oku** grubun güncel ekran bölgesini getirir.

JavaFX **Temperature** sekmesinde sayının sağındaki °C, °F veya K metnine tıklayarak birimi değiştirebilirsiniz. Inspector sıcaklık nesnesinin özetinde değerle birimi birlikte gösterir. Örnek ilişkiyi bildirdiği için seçicinin Python adı `javafx_settings_window_temperature_temperature_unit_button` olur. **Özellikler** sekmesi bildirilen ilişkiyi gösterir.

**İşlem Geçmişi → Karşılaştırma** sekmesinde **Referans Al** ile mevcut kataloğu dondurun veya **Referans Aç…** ile daha önce dışa aktardığınız kataloğu açın. Örnekteki işlemi yapıp yeni durumu tekrar okuyun, ardından **Karşılaştır**’a basın. Önceki ve sonraki değerleri bir sonuç satırından inceleyebilir, kanıtı JSON olarak kopyalayabilirsiniz. Karşılaştırma tüm katalog üzerinde çalışır. Son katalogda bulunmayan bir kayıt keşif kapsamı değiştiğinde de görülebilir.

Qt örneğinin **Graphics** sekmesinde **Geometry canvas** seçiliyken **Oku**, çizimden örneklenen dört renk değerini gösterir. Daire rengini değiştirmek için geometri yüzeyine tıklayın. **Reset Shapes** başlangıç rengini geri getirir. Bu ölçüm proje içindeki çizim yüzeyinin kendi piksel örneklerini kullanır. Çizilen şekiller erişilebilirlik ağacında bağımsız nesneler olarak sunulmaz.

## Nesne dosyası

Örneğin proje adı `playground` ise çıktı `playground_objects_lib.sikuli/playground_objects_lib.py` olur. Her nesne kendi Python değişkenine atanır. Alan seçimi yalnızca sözlüğün içeriğini değiştirir. **Dışa Aktar → Fonksiyon Taslakları → Fonksiyon Kataloğu** her tekil ad ve seçici için kaydedilen tür fonksiyonlarını üretir. [SikuliX ile çalıştırma ve sonuçlar](draft_matrix.md). Alanlar ve uzun listeler girintili satırlarda yer alır. Dosyanın sonundaki `OBJECTS["components"]` bu değişkenleri listeler. Dosya Python 2.7 ve Jython 2.7 ile uyumludur. Her kayıtta kaynak etiketi, teknik seçici, gözlenen sağlayıcı alanları ve geçici geometri bulunabilir.

**Katalog kontrolü** için Nesneler sayfasının altındaki uyarı sayısına tıklayın. Tür filtresiyle ad çakışmalarını, belirsiz seçicileri, erişilemeyen kayıtları ve liste veya tablo kapsamı sorunlarını inceleyin. **Nesneye Git** ilgili kaydı açar. Önizleme, yalnızca kapsamdaki nesnelere ait katalog uyarılarını gösterir. Bir nesne birden fazla uyarı alabilir. **Ad Öner**, eksik etiket veya geçersiz Python adı olduğunda görünür. Etiket önerisi önce bağlı etiketi ve sağlayıcı kimliğini dener. Bunlar yoksa türden ve pencere kapsamından bir katalog adı üretir.

Açtığınız JSON veya Object Studio’nun yönetilen Python kataloğunu **Kataloğu Kaydet** (Ctrl+S) ile aynı dosyaya yazabilirsiniz. Uygulama önceki sürümü aynı klasörde yedekler. Dışarıdan yapılan değişiklikleri korumak için dosyayı açıldığı sürümle karşılaştırır. Yönetilen bölüm işaretleri bulunmayan eski Python kataloglarını yeni bir dosyaya aktarabilirsiniz.

**Dışa Aktar → Alan kapsamı** menüsünde **Temel alanlar** varsayılandır. Profil seçici, kimlik, etiket, değer ve kontrol durumuna ait 25 alan ve alan grubuna ek olarak altı renk alanı ve çizimden ölçülen piksel değerlerini içerir. Ön plan, arka plan ve çerçevenin HEX kodu ile renk ailesi gözlenebildiğinde saklanır. Liste seçenekleri ve ham sağlayıcı dökümü için **Tüm alanlar**’ı seçin. **Alanları seç → Alanları Düzenle…** ile yalnız ihtiyacınız olan ilave alanları işaretleyebilirsiniz. **Temel alanlar** ve **Tüm alanlar** dosyaları Object Studio’da tekrar açılabilir.

Tür filtresinde `combobox` normal açılır listeyi, `comboboxlist` kaydırılabilir açılır listeyi ve `list` sürekli açık listeyi gösterir. Filtre aşağı açılır ve kaydırmadan en fazla 10 seçenek gösterir. Dışa aktarmada alt tür `properties.control_variant` alanındadır. İki açılır liste türü de seçicide `combobox` rolünü kullanır.

Önizlemede **Nesneye git…** ile değişken adına göre ilgili bölümü açın. Kayıttan sonra tam dosya yolu görünür. **Kayıt Klasörünü Aç** dosyanın bulunduğu klasöre gider. Eski tek satırlık çıktıyı yenilemek için aynı proje adı ve kayıt konumuyla yeniden dışa aktarın. Değişiklikleri onayladığınızda önceki dosya yedeklenir.

[Çevrimdışı paketler](offline_packages.md) · [Alan sözleşmesi](objects_format.md) · [Çevrimdışı geliştirici ve AI notları](offline_ai_handoff.md)

## Inspector işlemleri nasıl çalışır?

Qt örneğinde Windows UI Automation, Linux AT-SPI kullanılır. JavaFX laboratuvarı varsayılan olarak **Sentetik · Uygulama modeli** kaynağını gösterir. Kayıtlı oturumda değişiklikten önce Inspector tekil eşleşmeyi doğrular ve isteği geçici yerel oturumla kendi örneğine gönderir. Sonucu ayrı bir okumayla günceller.

Python 2.7/Jython istemcisi sentetik testler için `get`, `set`, `copy`, `paste`, `clear`, `select`, `check`, `uncheck` ve `switch` sağlar. Görünürlük, ekran sınırı ve sağlayıcının bildirdiği renkler görüntü kaydetmeden doğrulanabilir. [SikuliX işlemleri ve @staticmethod örneği](sikulix_automation.md) · [Mimari](architecture.md)

**Dışa Aktar → Fonksiyon Taslakları** her tür için düzenlenebilir Python fonksiyonları sunar. **Tür Taslağını Düzenle** seçeneği o tür için ortak fonksiyonları değiştirir. Katalog listesinden tek bir nesne seçip **Nesneye Özel Düzenle** ile yalnız o nesneye ekleme veya değişiklik yapabilirsiniz. **Taslağı Kaydet** ile saklayın. **Fonksiyon Kataloğu** özel ve ortak fonksiyonları bir araya getirir. Hazır genel taslaklar dağıtımın `examples/object_studio_functions.py` dosyasında bulunur.

**Kontrol → Test kodu** seçilen koşulu ve süreyi Python veya SikuliX betiğine taşır. Bir test oturumu için seçiciyi ya da katalog değişkenini kullanabilir, ana pencere için tam betik kopyalayabilirsiniz. [Kullanım ve sonuçlar](sikulix_automation.md)

## JavaFX Preloader ile laboratuvar

Güncel pakette aynı klasörden Linux’ta `bash open-javafx.sh --preloader` ve ayrı terminalde `bash start.sh` çalıştırın. Windows karşılıkları `open-javafx.bat --preloader` ve `start.bat`. Canlı Tarama’ya basıp envanter penceresine tıklayın. Kaynak **Laboratuvar · JavaFX Preloader** olmalı. Standart JAR korunur. Yardımcı sınıf açılışta yüklenir. [Kurulum ve Java 25 seçimi](offline_setup.md#inspector-ile-javafx-preloader) · [İki Inspector karşılaştırması](inspector_comparison.md)

## Linux’ta açın

Dağıtım arşivini yeni bir dizine çıkarın. [İlk çalıştırma](LINUX-ILK-ADIM.txt) adımlarında `bash setup-linux.sh --verify` paket dosyalarını, `bash setup-linux.sh --check` yerel çalışma ortamını denetler. İki komut da çevrimdışı çalışır.

**Menüden açılan hedef normal kullanıcıya aitse Inspector’ı aynı masaüstü kullanıcısıyla açın.** Yönetim terminaliniz root olarak kalabilir. İki süreç de root ise bağımsız test için ortak X11 ve AT-SPI oturumu gerekir. [Hesap seçimi, menü komutu, root oturumu ve sorun giderme](linux_sessions.md)

Linux’ta projenin doğrudan başlatılmış Qt ve erişilebilir JavaFX laboratuvarlarında sınırlı AT-SPI işlemleri desteklenir. JavaFX’te uygulama içinde erişilebilirlik desteği gerekir. [Inspector kapalıyken çalıştırma](sikulix_automation.md#bağımsız-linux-laboratuvarı)

Grafik oturumundaki bir terminalde proje klasörüne geçin.

```bash
./start.sh
```

Örnekleri aynı grafik oturumunda `bash open-qt.sh` ve `bash open-javafx.sh` ile ayrı terminallerden açın. Dosyanın çalıştırma izni bulunmuyorsa `bash start.sh` Inspector’ı açar. Özel yorumlayıcı için `OBJECT_STUDIO_PYTHON=python3.6 ./start.sh` kullanılabilir. [Linux bağımlılıkları](../requirements/offline.md) · [Çevrimdışı geliştirici ve AI devri](offline_ai_handoff.md)

Aynı kullanıcı ve X11 ekranında, iki ayrı terminalden `bash start.sh` ve `bash open-javafx.sh` çalıştırın. **Canlı Tarama**’ya, sonra JavaFX penceresinin görünen iç kısmına tıklayın. Tek nesne için **Tıklayarak Seç**’e, ardından örneğin **Name** kutusuna tıklayın. Eski bir örnek oturumu tanınmazsa örneği güncel başlatıcıyla yeniden açın. Örnek, kayıt listesi dışında sahne ağacında bulunan standart denetimleri de Canlı Tarama’ya bildirir. [JavaFX ve Linux kurulumu](offline_setup.md#javafx-ve-vmware-paylaşılan-kaynak-klasörü)

Uyumlu Java ATK Wrapper bulunan Linux laboratuvarında `bash open-awt.sh` ve `bash open-swing.sh` ile iki ek okuma örneği açılabilir. Dört sentetik arayüzün gerçek AT-SPI gözlemlerini toplamak için `bash start.sh --check-atspi --json .evidence/linux-atspi.json` kullanın. [Köprü kurulumu ve Java sürümü](offline_setup.md#awt-ve-swing-ile-gerçek-at-spi)

Özel model ve işlem dosyaları kapalıyken sentetik Qt ve JavaFX ilk ekranlarını ölçmek için `bash start.sh --check-atspi --native-only` çalıştırın. [Sonuçların anlamı](offline_setup.md#özel-veri-kanalı-olmadan-laboratuvar-denetimi)

## Doğrulayın

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.sample_smoke qt javafx
```

Kısa GUI testi etkileşimli masaüstünde ve hazır JavaFX çalışma ortamıyla çalışır. Ekran görüntüsü için `--evidence .evidence/samples` ekleyin. Canlı erişim kanıtı ve platform durumları [handoff belgesinde](handoff.md), mimari [architecture.md](architecture.md) dosyasındadır.
