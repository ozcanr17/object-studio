# Object Studio devir notu

Güncel durum 14 Aralık 2026. Önce [README.md](../README.md), ardından değiştireceğiniz katman için [mimari](architecture.md) veya [veri sözleşmesi](objects_format.md). Önceki teslimlerin test kayıtları Git geçmişinde ve yerel `.evidence/` klasöründe bulunur.

## 0.1.3

Güncelleme, **Nesneye Özel Düzenle** ile tekil nesneye fonksiyon ekler ve aynı adlı tür fonksiyonunu yalnız o nesne için değiştirebilir. Kayıt teknik seçiciyle ilişkilidir. Özel fonksiyon yoksa ortak tür tanımı kullanılır. **Türden Fonksiyon Al…** tek bir tanımı kopyalar. **Özeli Temizle** ve kaydetme yeniden tür tanımına döndürür.

Windows ve CentOS 8 üzerinde 85 test ve taslak düzenleyicisinin masaüstü koşumu geçti. İki aynı türde nesneyle kapsam ayrımı, kalıcılık, türden kopyalama, varsayılana dönme ve Python adı değişirken doğru üretim sınandı. CentOS arayüz testi Xvfb’de çalıştırıldı. [Çevrimdışı Git geçmişi](offline_packages.md#çevrimdışı-git-geçmişi) bölümünde Linux arşivi ve bundle birlikte kullanılır.

Taslaklar tür bazında `QSettings` içinde saklanır. `function_templates.py` kullanıcı tanımlarını çalıştırmadan ayrıştırır, Python adlarına bağlar ve ortak pencere/bölge parametrelerini ekler. `fixture_rpc.py` başlık ve bölgeyi işlemden önce doğrular. Katalog penceresi değiştirilemez. Bölge kısıtı varken otomatik sekme açma uygulanmaz. Ana pencerenin açılması ve kapatılması yönetilen laboratuvar oturumuna bağlıdır. [Kullanım](sikulix_automation.md#fonksiyon-taslaklarını-düzenleyin)

84 birim testi Windows ve CentOS’ta geçti. Taslak düzenleyicisinde tür değiştirme, yerel kaydetme, yeniden başlatma ve iki nesneye özel fonksiyon üretimi sınandı. Üretilen fonksiyonlarla Qt ve JavaFX senaryoları SikuliX 2.0.5’te denendi. Pencere kapsamı, yanlış bölge reddi, metin yazma/okuma/silme, checkbox, sekme ve açılır liste işlemleri ile yönetilen ana pencereyi kapatma kapsandı. Önceden açılmış standart Linux JavaFX için 0.1.2 sağlayıcı bulgusu geçerlidir.

## 0.1.2

[Kullanım kılavuzu](user_guide.md) ve F1 sayfası tarama raporunu açıklar. [SikuliX rehberi](sikulix_automation.md) ve `examples/automation_contract.sikuli` güncel test API’sini örnekler. `capabilities` desteklenen işlemleri ve tanıma dayanağını döndürür. `assert_all` aynı tarama turunda birden fazla koşulu sınar. Boolean durum ataması tekrarlanabilir.

- `capture.py` tekilliği hem pencere hem sekme yolu ve panel kapsamında ölçer. `catalog.py` bağlı etiketleri, çelişmeyen yerleşim ipuçlarını ve anlamlı teknik kimlikleri değerlendirir. Geçici JavaFX numaraları, PID ve konum adlandırma dayanağı olamaz. Özel Python adı korunur.
- `recognition.py` güveni kaynak kanıtından hesaplar. Kullanıcının ad vermesi seçiciyi tekil hâle getirmez. `ui.py` son gözlemleri raporlar, aynı turdaki çakışmaları korur ve belirsiz satırdan gezinmeyi engeller. Rapor bellektedir. Filtreler örtüşebilir. Güven düzeyi işlem yetkisi sağlamaz.
- Windows Python 3.11 ve CentOS 8.0.1905 X11 Python 3.6.8 üzerinde `python -m unittest discover -s tests -q` ile 79 test geçti. Windows’ta İngilizce görünüm, ad önerisi ve belirsiz satırdan geçişin engellenmesi ayrıca denendi. SikuliX 2.0.5 ile Qt ve JavaFX senaryoları iki platformda da geçti. Linux JavaFX senaryosu Preloader üzerinden çalıştı.
- [Masaüstü testi](direct_desktop.md) iki platformda dört hedefin her birinde iki canlı okuma turu, filtre sayısı, rapordan özelliklere dönüş ve Tıklayarak Seç ile geçti. Aşağıdaki sayılar pencereyi içerir. Süreler iki turun toplam okuma süresidir, kullanıcı bekleme süresini içermez.

| Laboratuvar | Windows kayıt / süre | CentOS kayıt / süre |
|---|---|---|
| Qt | 18 / 0,656 sn | 40 / 2,095 sn |
| Swing | 42 / 0,531 sn | 42 / 1,626 sn |
| AWT | 7 / 0,187 sn | 7 / 0,051 sn |
| JavaFX | 26 / 1,734 sn | 10 / 0,051 sn |

Yerel görüntüler `.evidence/reports012/{windows,centos}/` altında. Tablodaki CentOS JavaFX testi AccessibleFxLab ile yapıldı. Standart JavaFX, Java 11 ve 25 ile Java ATK Wrapper açık ve kapalıyken AT-SPI üzerinden yalnızca pencereyi yayımladı. Aynı örnek JAR’ı başlangıçta Preloader yüklenerek iki sürümde de tarandı ve değiştirildi. [Deney ve kaynaklar](direct_desktop.md#standart-javafx-ve-centos) bölümüne bakın. Windows JavaFX’te iki düşük güvenli kayıt ve bir temel veri desteği eksiği raporlandı. Aynı metni taşıyan etiket ve denetimi salt ad benzerliğiyle birleştirmeyin. [Yerel model rehberi](offline_ai_handoff.md) ve [inceleme becerisi](../.agents/skills/fixture-review/SKILL.md) mevcut.

## Amaç ve kapsam

Object Studio, kayıtlı sentetik masaüstü örneklerini inceleyen ve çevrimdışı çalışan bir PyQt5 uygulamasıdır. Qt için Windows’ta UI Automation, Linux’ta AT-SPI kullanılır. Linux’ta AWT ve Swing denetimleri uyumlu Java ATK Wrapper ile okunur. JavaFX laboratuvarı varsayılan sentetik modelini ayrı kaynakla bildirir. Kayıtlı oturumlar geçici yerel işlem kanalını kullanır. Doğrudan başlatılan Linux laboratuvarları sınırlı işlemleri AT-SPI üzerinden sağlar. [Çevrimdışı AI ve geliştirici notu](offline_ai_handoff.md)

## Doğrudan açılan laboratuvar pencereleri

Windows ve CentOS 8.0.1905 X11 üzerinde Qt, JavaFX, Swing ve AWT laboratuvarları doğrudan Python veya Java ile açıldı. Başlatıcı kaydı, model dosyası ve işlem kanalı olmadan 8 Canlı Tarama ve 8 Tıklayarak Seç denemesi geçti. Windows’ta standart JavaFX UI Automation üzerinden 25 nesne sundu. CentOS’ta standart JavaFX yalnızca pencereyi yayımladı. Ayrı AccessibleFxLab örneği Java ATK Wrapper üzerinden 9 nesne sundu. Ayrıntılar, sınırlamalar ve tekrar komutları [bağımsız masaüstü rehberinde](direct_desktop.md).

## Doğrudan oturumlarda sağlayıcı işlemleri

UI Automation, Java Access Bridge ve AT-SPI doğrudan sentetik oturumlarda işleme göre yetenek bildirir. İşlem başlamadan önce güncel seçici çözülür. Metin, işaret, sayısal değer ve seçim işlemleri sağlayıcıdan tekrar okunarak doğrulanır. Windows’ta Qt, standart JavaFX ve Swing metin yazma/silme, iki yönlü onay kutusu ve Apply testlerini geçti. CentOS’ta Qt, Swing ve erişilebilir JavaFX örneğinde aynı işlemler gözlendi. AWT iki ortamda Apply tıklamasını ve sonuç okumasını geçti. AWT metin yazma ve onay kutusu işlemi sağlayıcı tarafından sunulmadı. Qt aralık denetimi ve 115 atama iki ortamda geçti. Qt liste seçimi Windows’ta geçti, CentOS sağlayıcısı bu liste için doğrulanmış seçme arayüzü sunmadı.

Pencere doğrulaması, tarama, okuma ve işlem hataları uygulamada ayrı başlıklarla gösterilir. Test, desteklenmeyen bir isteğin ayrıntı panelinde ve işlem geçmişinde yer aldığını doğrular. CentOS’ta standart JavaFX yalnızca pencereyi yayımladı. Erişilebilir JavaFX örneği ayrı bir koşumda GTK/GLib yerel hatasıyla açılışta kapandı. Bu durumda nesne verisi üretilemez. [Yetenekler ve tekrar komutları](direct_desktop.md).

## Açık kaynak örnekleriyle bağımsız sağlayıcı testi

Windows ve CentOS’ta geçici Qt Widget Gallery ve OpenJFX Hello denemeleri yapıldı. Qt Gallery’de metin, kaydırıcı ve liste seçimi iki ortamda geçti. CentOS Qt onay kutusunda sağlayıcının iki geçerli eylem bildirdiği görüldü. İzole testte tam Toggle adı seçilince işlem uygulandı. Windows OpenJFX örneklerinde beş etkileşim doğrulandı. CentOS OpenJFX örneklerinde AT-SPI yalnızca pencere kökünü verdi. Ürün kodu ve kapsamı bu denemelerde değişmedi. [Test matrisi](third_party_audit.md).

## İkinci bir inceleyiciyle karşılaştırma

İlk hedef, **önceden açılmış standart JavaFX laboratuvarını** mevcut Inspector’ın tıklayarak ne kadar okuyabildiğini görmek. Karşılaştırmayı deponun sentetik envanter ekranında baştan sona tamamlayın.

### Gitmeden önce

- Linux x64 arşivini alın. Java 11 ve 25, eşleşen OpenJFX sürümleri, örnek JAR, kurulu SikuliX’te açılabilen örnek betikler, örnek katalog, bu devir notu ve karşılaştırma tablosu tek arşivde hazır. Yaklaşık 900 MiB açılım alanı ve çıktı dosyaları için ek alan ayırın. Tek dosya taşırken `gzip -t Object-Studio-Linux-x64.tar.gz` ile arşivi denetleyin. SHA-256 dosyasını da alırsanız Linux’ta `sha256sum --ignore-missing -c SHA256SUMS.txt` ile karşılaştırın. [Paketler](offline_packages.md)
- Mevcut Inspector’ın uygulama içi yardımını veya araç sahibinin verdiği kullanım belgesini erişilebilir tutun. Özellikle **açık pencereyi seçme**, **nesne özelliklerini görme** ve **dışa aktarma** komutlarını bulun. Eldeki belgede tarif edilen başlangıç gereksinimlerini not edin.

| Katman | EL8 referansı ve paketlenen çalışma ortamı |
| --- | --- |
| Sistem | RHEL 8.10 x86_64, X11, GTK 3.22.30, PyAT-SPI 2.26 ve AT-SPI Core 2.28. Bunlar bildirilen referans sürümlerdir. İlk açılışta `--check` ile kurulu olanı kaydedin. |
| Python ve Qt | Sistem Python 3.6.8 birincil seçim, 3.11.7 alternatif. PyQt5 5.15.0 depoda mevcut olarak bildirilmişti. Kurulu durumunu doğrulamak için `--check` çıktısına bakın. AT-SPI taraması için **aynı** Python ortamında PyQt5, `gi` ve `pyatspi` gerekir. Paketteki Python 3.11.18, sistemdeki Python 3.6 modüllerini kullanmaz. |
| Java | Referans Java/Javac sürümü 11.0.13. İlk deneme arşivdeki Java 11 ve OpenJFX 11 ile yapılır. Yerel Java 11 ile karşılaştırma için `JAVA_RELEASE` dizinini değiştirin. Java 25, geçiş seçeneği olarak bildirildi. Arşivde denenmiş Temurin 25 / OpenJFX 25 ikilisi de hazır. |
| Eksik paket varsa | Hedef EL8 deposunda `python3-qt5`, `python3-pyqt5-sip`, `python3-gobject-base` ve `python3-pyatspi` sürümlerini kontrol edin. Tüm liste ve temel sistem bağımlılıkları [EL8 envanterinde](../requirements/linux-rhel8-rpm.txt). İsteğe bağlı `yum -C list --available python3-qt5 python3-pyqt5-sip python3-gobject-base python3-pyatspi` yalnız var olan depo önbelleğini okur. Önbellek yoksa depo sorumlusundan onaylı paket listesini isteyin. Yerel onaylı RPM seti için [çevrimdışı kurulum adımlarını](offline_setup.md#rhel-810-ve-centos) kullanın. |

### 1. Oturumu ve kayıt klasörünü hazırlayın

Arşivi çıkarın. Linux grafik masaüstündeki terminalde **Object-Studio** dizinine geçin. Araçları laboratuvarla aynı kullanıcı ve grafik oturumunda çalıştırın. Hedef bir masaüstü hesabıyla açılıyorsa o hesabı kullanın. Root oturumu kullanılacaksa laboratuvar ve Inspector için aynı yetkili oturumu seçin. [Linux oturum rehberi](linux_sessions.md)

```bash
SONUC="$PWD/inspector-sonuc-java11"
mkdir -p "$SONUC"
if [ ! -e "$SONUC/karsilastirma.csv" ]; then
  cp docs/inspector_comparison.csv "$SONUC/karsilastirma.csv"
fi
bash setup-linux.sh --check > "$SONUC/kurulum-kontrol.txt" 2>&1
```

`kurulum-kontrol.txt` içinde Python/PyQt, PyAT-SPI ve grafik oturumu durumuna bakın. AT-SPI devreye girmediyse Object Studio’nun AT-SPI sonucunu **oturum engeli** olarak kaydedin. Mevcut Inspector çalışabiliyorsa onun ölçümünü yine yapın. Java 25 için ayrı `inspector-sonuc-java25` klasörü kullanın.

`--check` **ayrı D-Bus ve AT-SPI oturumu başlatılabiliyor** diyorsa önce ortak alt kabuğu açın. Sonraki iki terminalde ayrı ayrı başlatma yerine, hedefi ve Object Studio’yu bu alt kabuktan arka planda açın. Böylece iki süreç de aynı AT-SPI veri yolunu kullanır. Hedefi en baştan bu kabukta başlatın. [Ortak root X11 oturumunun komutları](linux_sessions.md#root-ile-ortak-x11-laboratuvar-oturumu)

### 2. JavaFX hedefini bağımsız açın

İlk koşumda paket içindeki Java 11’i kullanın. İkinci koşumda aşağıdaki `JAVA_SURUM` değerini `25` yapın. Komut, Java ve OpenJFX yollarıyla sonuç klasörünü birlikte seçer. Kurumun kendi Java’sını da karşılaştıracaksanız ilgili `JAVA_RELEASE` ve `FX_LIB` değerlerini yerel dizinlerle değiştirin. Seçtiğiniz ikiliyi kurulum çıktısında görmek için değişkenleri dışa aktardıktan sonra `bash setup-linux.sh --check` çalıştırın. Oturum başına bir sentetik JavaFX penceresi açık tutun.

```bash
JAVA_SURUM=11
SONUC="$PWD/inspector-sonuc-java$JAVA_SURUM"
mkdir -p "$SONUC"
case "$JAVA_SURUM" in
  11) JAVA_RELEASE="$PWD/.runtime/java"; FX_LIB="$PWD/.runtime/javafx/lib" ;;
  25) JAVA_RELEASE="$PWD/.runtime/java25"; FX_LIB="$PWD/.runtime/javafx25/lib" ;;
esac
LAB_JAR="$PWD/.runtime/javafx/playground.jar"
export OBJECT_STUDIO_JAVA_HOME="$JAVA_RELEASE" OBJECT_STUDIO_JAVAFX_LIB="$FX_LIB"
"$JAVA_RELEASE/bin/java" -version
sha256sum "$LAB_JAR"
env -u OBJECT_STUDIO_FIXTURE_DATA -u OBJECT_STUDIO_FIXTURE_ACTION \
    -u OBJECT_STUDIO_INVENTORY_SESSION \
    "$JAVA_RELEASE/bin/java" --module-path "$FX_LIB" --add-modules javafx.controls \
    -cp "$LAB_JAR" FxPlayground > "$SONUC/javafx-baslatma.log" 2>&1 &
```

Pencere açılmazsa `javafx-baslatma.log` dosyasını inceleyin. Örneğin GTK kitaplığı yüklenemiyorsa `gtk3` kurulumunu, modül bulunamıyorsa `FX_LIB` dizinini ve Java sürümünü doğrulayın.

Başlık **Settings Window · JavaFX** ve ilk sekme **General** olmalı. Bu komut standart JAR’ı açar. Karşılaştırmanın bu adımında Preloader oturumu kapalı kalsın. Araç bir yardımcıyla yeniden başlatma istiyorsa bu isteği kaydedin. Ayrı bir koşumu ancak araç sahibinin belgelenmiş laboratuvar akışı varsa planlayın. İlk koşumu **açık pencereyi okuma doğrulanmadı** diye işaretleyin.

### 3. İki Inspector ile aynı alanları inceleyin

Mevcut Inspector’ı **hedef açıldıktan sonra** başlatın. Açık pencereyi veya öğeyi seçme özelliğiyle sentetik pencereye tıklayın. Hangi menü veya eylemi kullandığınızı yazın. İlk okumayı aşağıdaki sırada yapın. Her satıra `okundu`, `bulunamadı`, `engellendi` veya `denenmedi` durumunu ve gözlenen değeri yazın.

| Kontrol | Kaydedilecek gözlem |
| --- | --- |
| General → Name | Başlangıçta `Sample`. Tür, etiket, değer, varsa seçici ve pencerenin altında görünen nesne sayısı. Sayıya pencerenin kendisi dahil mi, belirtin. |
| General → Enabled | Başlangıçta işaretli. Onay kutusunun ayrı bir nesne olarak çıkıp çıkmadığını ve işaret durumunun okunup okunmadığını kaydedin. |
| Advanced → Profiles → Mode ve Advanced → Defaults → Mode | İki alan için ayrı ayrı tam yolu, değeri ve seçiciyi alın. Başlangıç değerleri `Profiles` ve `Defaults`. İlkinde sayfayı açmadan deneyin. Ardından sayfaları açıp tekrar okuyun. Sonuca **sekme açılmadan** veya **sekme açılınca** notu düşülmeli. |
| Lists → Inventory Option ve Inventory List | Açılır listede ve bağımsız listede 40’ar öğe var. Açılır listeyi açmadan ve açtıktan sonra ne görüldüğünü yazın. Son öğenin okunması görünür bölümün ötesine geçilip geçilmediğini gösterir. |
| Lists → Inventory Table | 40 satır, 5 sütun. Üçüncü satırdaki `Quantity` değeri `15`. Kaç satırın görüldüğünü ve doğrudan hücre değeri okunup okunmadığını yazın. |

Aynı pencere açıkken aynı terminalden `bash start.sh &` ile Object Studio’yu açın. **Tıklayarak Seç** veya **Canlı Tarama** ile aynı hedefe tıklayın. Önceki CentOS koşumunda standart JavaFX için yalnız pencere görüldü. Bu testte de alt nesne yoksa sonucu olduğu gibi kaydedin. Pencereyi bile bulamıyorsa hata metnini ayrı not edin. Diğer Inspector hedefi değiştirebiliyorsa ilk deneme boyunca salt okunur kalın. Gerekirse her araç için aynı başlangıç değerleriyle yeniden açın.

Aynı standart komutla laboratuvarı **bir kez yeniden açıp** iki `Mode` kaydını tekrar alın. Varsa seçicinin ne kadarının aynı kaldığını karşılaştırın. PID, ekran koordinatı ve pencere tanıtıcısı gibi oturuma bağlı alanları ayrı düşünün.

### 4. Sonucu doğrulayın

- **İlk başarı ölçütü** mevcut Inspector’ın önceden açık standart laboratuvarda `Name = Sample` ve `Enabled = işaretli` durumunu göstermesi ve aynı adlı iki `Mode` alanının farklı sekme yollarını ayırabilmesi. Alt sekmeleri açmak gerekiyorsa bu koşulu sonuca yazın.
- **Kısa teyit** için yalnız sentetik pencerede `Name` değerini elle `LAB-42` yapın. Mevcut Inspector’da yenileyip yeni değeri kaydedin. Bu adım okumanın güncelliğini sınar. Araç belgelenmiş yazma sunuyorsa onu ayrı bir satırda sınayın. **Apply** sonrası pencerenin `Status` alanı `Applied: LAB-42` gösterirse sonucu kaydedin.
- **Nesne bulunamazsa** hata mesajını ve hangi adımda çıktığını saklayın. Oturum sorununu ayırmak için isteğe bağlı olarak `bash start.sh --check-atspi --native-only --fixture qt --json "$SONUC/qt-atspi.json"` çalıştırın. JavaFX AT-SPI kontrolü için `bash start.sh --check-atspi --native-only --fixture javafx --json "$SONUC/javafx-atspi.json"` çalıştırın. Kontrol, ikinci adımda dışa aktarılan Java ve OpenJFX yollarını kullanır. Komutu aynı kabukta çalıştırın. JavaFX raporundaki `window_only` ve çıkış kodu 1, alt nesne okunmadığının geçerli bir sonucudur. Bu iki komut kendi test pencerelerini açıp kapatır.
- **İsteğe bağlı referans** olarak standart pencereyi kapatıp ayrı bir koşumda Object Studio Preloader’ını açabilirsiniz. CSV’de başlangıç biçimini `Preloader` olarak tutun. [Preloader başlatma adımları](offline_setup.md#inspector-ile-javafx-preloader)

### 5. Geri getirilecek dosyalar

Her Java sürümü için sonuç klasöründe şu dosyaları saklayın. Tekrar üretilebilir rapora yalnızca paylaşılabilir sentetik sonuçları ekleyin.

| Dosya | İçerik |
| --- | --- |
| **`ozet.txt`** | Diğer Inspector’ın adı ve sürümü, Linux sürümü, X11/Wayland, root/normal hesap türü, kullanılan Java ile OpenJFX sürümleri, JAR özeti, hedefi hangi komutla açtığınız, hangi Inspector özelliğiyle seçtiğiniz ve sonuç. Yardımda geçen sağlayıcı veya ek başlangıç gereksinimi varsa belge başlığını da yazın. |
| **`karsilastirma.csv`** | İki aracın standart koşum sonuçları. Açılan sekmeleri ve başarısız adımları işaretleyin. Şablondaki eski CentOS değerleri referanstır. Kendi ölçümünüzü ayrı kaydedin. |
| `mevcut-inspector.json`, `.csv` veya `.xml` | Araç izinli veri çıktısı sunuyorsa sentetik dört kaydın ham örneği. Name, Enabled ve iki Mode kaydında görünen alan adlarını koruyun. Dışa aktarım yoksa `ozet.txt` içine alanları elle yazın veya yalnız sentetik sonuç panelini gösteren bir ekran görüntüsü koyun. |
| `kurulum-kontrol.txt` ve varsa `qt-atspi.json` ile `javafx-atspi.json` | Oturum ve sağlayıcı sorununu ayırmak için. Pencere açılmazsa `javafx-baslatma.log` dosyasından hata satırını ekleyin. Paylaşmadan önce kullanıcı ve makine adlarını, kurum yollarını ve oturum bilgilerini çıkarın. |
| Varsa onaylı API veya dışa aktarım notu | Formatın sürümü, alan sözlüğü ve sorgulamanın desteklenip desteklenmediği. Veri örneği ve belge bölümü yeterli. |

**İlk dönüş için** özet, doldurulmuş CSV ve araçtan gelen bir sentetik örnek çıktı yeterli. Nesne ağacı veya seçici bilgisi belgelenmiş bir veri çıktısıyla geliyorsa sonraki adım alanları mevcut katalog sözleşmesine eşlemek. Çıktı yalnız ekran metni ve konumdan oluşuyorsa bunu görsel gözlem olarak kaydedin. Veri kaynağı bilinmiyorsa araç sahibinden yalnız yöntemin adını ve desteklenen veri arayüzünü öğrenin. [Ayrıntılı karşılaştırma rehberi](inspector_comparison.md)

## Kullanım

- Windows’ta `start.bat`, Linux grafik oturumunda `./start.sh`. Çevrimdışı arşivler hazır çalışma ortamı ve derlenmiş Java örnekleri içerir. [Paketler](offline_packages.md)
- Örneği Windows’ta `open-qt.bat` veya `open-javafx.bat`, Linux’ta `bash open-qt.sh` veya `bash open-javafx.sh` ile ayrı açın. Linux’ta AWT ve Swing için `bash open-awt.sh` ve `bash open-swing.sh` kullanılır. Üst çubuktan işlemi seçip örnek pencerenin görünen iç kısmına tıklayın. Sağda ana pencere adı görünür. Ctrl+1 tek nesne, Ctrl+2 canlı tarama, F1 yardım. **Ayarlar → Dil** ile Türkçe veya İngilizce seçilir. Kaynak etiketleri ve değerleri özgün dilinde kalır.
- Sol alttaki düğme ağaç ve tabloyu değiştirir. Tablo ilk açılışta %60, ayrıntılar %40 yer kaplar. Görünümlerin en son ayırıcı konumları ayrı saklanır.
- **Katalog kontrolü** alt çubukta tüm kataloğu, önizlemede seçilen kayıtları kapsar. Uyarılar kayıt başına sayılır. Aynı adı kullanan iki kayıt iki uyarı üretir. **Bileşene Git** arama ve tür filtrelerini temizler. Ad sorununda düzenleyiciyi, seçici çakışmasında teknik seçiciyi açar. Kimliği belirsiz satırlarda canlı işlem ve vurgu devre dışıdır. Denetim kayıtlı gözlemlere dayanır. Eksik gözlemi doğrulamak için ilgili örneği tekrar tarayın.
- **Ad Öner** eksik katalog etiketi veya geçersiz Python adı için kullanılır. Katalog etiketi özgün erişilebilir etiketten ayrı saklanır. **Göster** açık Qt veya Swing örneğinde gerekli sekme yolunu açar ve bileşeni yeniden doğrulayıp vurgular.
- **Kataloğu Kaydet** (Ctrl+S), açılmış JSON veya yönetilen Python kataloğunu kullanıcı onayından sonra aynı dosyaya kaydeder. Önceki sürüm için `.bak` oluşturulur. Dosya dışarıdan değiştirilmişse kullanıcı dosyayı yeniden açar. Yönetilen Python bölümünün dışındaki satırlar korunur.
- Çıktıda her bileşen bir Python değişkenidir. Alanlar ve uzun listeler girintili satırlara ayrılır. Dosyanın sonundaki `OBJECTS["components"]` bu değişkenlere başvurur. Önizlemede ada göre bileşene gidilebilir. Kaydetme tamamlandığında dosya yolu ve klasör açma düğmesi görünür. [Alanlar ve çakışma davranışı](objects_format.md)
- **Dışa Aktar → Alan kapsamı** içinde **Temel alanlar** kimlik, seçici, gözlem, pencere geometrisi, anahtar yazısı ve gözlenen doğrulama/Apply durumunu taşır. Pencere alanları yalnız ilgili kayıtta bulunur. Renk okunamazsa gözlem durumu saklanır. **Alanları seç → Alanları Düzenle…** ile yerel çalışma dizini, tam seçenekler, tablo hücreleri veya ham sağlayıcı alanları eklenebilir. [Alan sözleşmesi](objects_format.md)
- **Kaydırılabilir açılır liste**, popup kaydırma davranışı doğrulanmış Qt ve Swing örneklerinde ayrı tür olarak filtrelenebilir. Teknik rol `combobox` kalır. Python 2.7/Jython istemcisi güncel seçenekleri çalışırken okuyabilir.
- **İşlem Geçmişi → Karşılaştırma** altında mevcut veya kayıtlı bir kataloğu referans alın. İşlem ve tekrar okuma sonrasında **Karşılaştır** ile farkı inceleyin. Gözlem durumları ile önceki ve sonraki değerler JSON raporuna girer.
- Qt **Graphics** sekmesindeki **Geometry canvas**, çizim yüzeyinden dört renk değeri sağlar. Daire rengini değiştirip yeniden okuyarak kontrol edin. **Reset Shapes** başlangıç görüntüsünü geri getirir. Panel içindeki şekiller ayrı erişilebilirlik düğümleri değildir.

## Doğrulama

### Nesne türüne göre test taslakları

**Dışa Aktar → Fonksiyon Taslakları → Fonksiyon Kataloğu** kaydedilen tür taslağını her tekil nesneye uygular. `<proje>_objects_lib.sikuli/<proje>_objects_lib.py` içindeki değişkenler seçili alanlarda da aynı adı kullanır. Özel projeksiyon sözlükteki alanları sınırlar. Canlı kullanım için Temel veya Tüm alanları seçin. [Kod örnekleri](sikulix_automation.md)

CentOS’ta SikuliX 2.0.5 ile 34 genel taslak iki laboratuvarda ayrı ayrı geçti. İlk koşumda dört JavaFX öğesinde çizim zamanlaması sorunu görüldü. Test gerçek konumlar hazır olunca devam ediyor. [Kaynaklar ve tür bazında kapsam](draft_matrix.md). Önce yalnızca genel fonksiyonların içe aktarılması ve tek tablo sınanmıştı. Ek Coverage sekmesi normal kullanımda kapalıdır.

Arşivden gelen `playground_objects_lib` ve `object_studio_catalog_checks` ile katalog modunda da 68 kontrol geçti. Python 3.6.8 ve paket Python 3.11.18 üzerinde ayrı ayrı 57 birim testi çalıştı. Dosya denetimi ilk açılış öncesi ve test sonrasında sonuç verdi. GitHub Windows koşucusu kısa Windows yoluyla katalog kaydında hata gösterdi. Kayıt önizlemesi artık dosya yolunu karşılaştırmadan önce çözümler.

### Linux dağıtımı ve test kodu

CentOS'ta paket içindeki Python 3.11 ve sistem Python 3.6 ile 51 testin tamamı geçti. Çalıştırma sonrasındaki ikinci dosya denetiminde yorumlayıcının yenilediği dört önbellek dosyası değişiklik olarak göründü. Paketleyici artık çalışma ortamının yeniden üretilen `__pycache__` dizinlerini dağıtımın dışında tutuyor. Her yeni dağıtımda `--verify` komutunu ilk kullanımdan önce ve sonra tekrar çalıştırın.

13 Aralık 2026 dağıtımı için [ilk adımlar](../LINUX-ILK-ADIM.txt) ve [kontrol kodu](sikulix_automation.md) arşivde. Sistem paketleri değiştirilmeden CentOS grafik oturumunda, dış ağ kapalıyken Qt 39 nesne bildirdi. Paket içindeki Java 11 ve 25 ile standart JavaFX aşağıdaki `window_only` sonucunu tekrarladı. Ayrı SikuliX 2.0.5 / Jython 2.7.2 ile Qt ve JavaFX koleksiyon betiği seçim, kopyalama, aynı satır kontrolü, karışık satır reddi, grup ve ağaç adımlarını geçti. Bu son JavaFX akışı yardımcılı laboratuvarı kullanır.

Paketin `--verify` denetimi CentOS'ta temiz açılımı kabul etti, değiştirilen ilk adım dosyasını bildirdi ve geri yüklemeden sonra tekrar geçti. Python 3.6.8 ve Windows 3.11 üzerinde 51 birim testi geçti. **Kontrol → Test kodu** önizlemesinden kopyalanan JavaFX tablosu betiği CentOS'ta SikuliX ile ID 3 ve Quantity 15 için geçti. Python istemcisinde Quantity 20 ile yanlış eşleşme denemesi beklenen ve okunanı ayrı bildirdi. RHEL 8.10 hedefinde yerel bağımlılıklar ve kurulu SikuliX sürümü henüz doğrulanmadı. Yerel geliştirme kanıtları `.evidence/single-linux-package/` altındadır.

### Güncel Linux arşiviyle Preloader’sız CentOS koşumu

CentOS 8.0.1905 x86_64, X11 ve root ile arşiv geçici RAM dizinine açıldı. Sistem Python 3.6.8, PyQt5 5.15.0, PyGObject 3.28.3, PyAT-SPI 2.26.0, AT-SPI Core 2.28.0 ve GTK 3.22.30 kullanıldı. Başlatıcı Python 3.6 ortamını otomatik seçti. Kurulum denetiminde paket Python 3.11.18’de PyQt5 vardı. Aynı ortamda `gi` ve `pyatspi` bulunmadı. [CentOS paket envanteri](../.evidence/native-package/centos-installation.txt) · [Kurulum çıktısı](../.evidence/native-package/inspector-sonuc-java11/kurulum-kontrol.txt)

| Adım | Sonuç |
| --- | --- |
| Standart JavaFX JAR’ı | Paket Temurin 11.0.33.1 / OpenJFX 11.0.2 ile açıldı. Aynı JAR ayrıca Temurin 25.0.5.1 / OpenJFX 25.0.2 ile açıldı. Java 25 yerel kitaplık yükleme uyarısıyla çalıştı. |
| Object Studio sonradan açıldı | Her iki sürümde de gerçek X11 tıklamalarıyla **Tıklayarak Seç** ve **Canlı Tarama** pencereyi buldu. Nesne listesi 0 kaldı ve alt çubukta **Yalnız pencere okunabildi** uyarısı görüldü. |
| AT-SPI kontrol komutları | Qt, 39 alt nesne ile Name ve Enabled okumalarını doğruladı, çıkış kodu 0. JavaFX 11 ve 25 raporlarının ikisi de `window_only`, 0 alt nesne ve çıkış kodu 1 verdi. |
| Sentetik pencerenin elle kontrolü | Name ve Enabled başlangıç değerleri görüldü. Profiles ve Defaults ayrı açıldı, yeniden başlatınca iki Mode değeri geri geldi. İki koleksiyonda Item 40 ve tablonun üçüncü satırında Quantity 15 görüldü. Name elle değiştirilip Apply sonrasında `Applied: LAB-42` doğrulandı. |

[Java 11 standart AT-SPI ve başlatma](../.evidence/click/native-package.log) · [Java 11 Object Studio ekranı](../.evidence/native-package/native-mode1.png) · [Java 25 koşumu](../.evidence/click/native-package-java25.log) · [Java 25 Object Studio ekranı](../.evidence/native-package/java25/native-mode1.png)

İlk arşiv kontrolünde Windows satır sonları nedeniyle GNU `sha256sum` dosya adını eşleyemedi. Paketleyici özet dosyasını Linux uyumlu satır sonlarıyla yazacak şekilde güncellendi. Ortak root oturumu ve Java 25 için kontrol komutlarına aynı çalışma ortamını aktarma adımları devir planına eklendi. Test VM’sine paket kurulumu gerekmedi. Bildirilen RHEL 8.10 ortamının depo durumu ve ikinci inceleyici, CentOS koşumunda doğrulanamadı. İkinci aracın CSV sütunu ikinci araçla yapılan yerel denemede doldurulacak.

### JavaFX Preloader ve Inspector

[Çalıştırma](offline_setup.md#inspector-ile-javafx-preloader) · [Diğer Inspector için karşılaştırma rehberi](inspector_comparison.md) · [CSV](inspector_comparison.csv)

- CentOS 8.0.1905 X11, root, Python 3.6. Temurin 11.0.33.1 / OpenJFX 11.0.2 ve Temurin 25.0.5.1 / OpenJFX 25.0.2. Her iki koşumda standart `FxPlayground` JAR’ı aynı kaldı. SHA-256 `7c4fcbc6c2f38225aa168796864678765068d4926a45028d76211d2de170c1d0`. Laboratuvarın kaynak dosyaları ve orijinal yayımlayıcısı kullanılmadan ayrı yardımcı JAR devreye girdi. Orijinal model dosyasının oluşmadığı doğrulandı.
- Inspector gerçek X11 tıklamalarıyla Canlı Tarama ve Tıklayarak Seç adımlarını geçti. Başlangıçta pencere dahil 21 görünür kayıt vardı. Tüm sekme içerikleriyle 44 kayıt okundu. Metin yazma ve silme, Apply sonrası Status, salt okunur ve devre dışı alanlar, onay, seçim düğmesi, anahtar, kaydırıcı, sayı ve tarih alanları kontrol edildi. İki açılır liste, 35. liste öğesi, 40×5 tablo, üçüncü satır Quantity, arama ve gizli sütun, üç doğrulama durumu, iki iç sekmede Mode ayrımı, Computer 02 altındaki uygulama, sıcaklık birimi ve ilerleme göstergesi geçti. Denetimler Inspector işlem katmanından yapıldı. Her bir düğme için fiziksel fare testi yapılmadı.
- İlk çalışmada özel root kabuğu farklı başlatıcı PID’si oluşturdu. Test artık kendi süreç grubunu doğrular. Etiketsiz iki metin alanı önce çakıştı. Arama alanı ipucu ile, diğeri sınıf adıyla ayrıldı. Üst sekme kapalıyken iç sekme açma izni, etkin sekmenin tam yolu üzerinden düzeltildi. İlk hatalar giderildikten sonra iki sürüm yeniden sınandı.
- Preloader, AT-SPI çağrısı yapmadan oturum dizini üzerinden çalışır. Testte geçersiz AT-SPI adresi ve `NO_AT_BRIDGE=1` kullanıldı. Özel oturum kapanışında veri yolu bağlantı uyarısı yazıldı. İki uygulama testi ve komut sıfır koduyla tamamlandı. [Koşum](../.evidence/click/preui-final.log) · [Java 11 ekranı](../.evidence/click/pre-ui11/inspector.png) · [Java 25 ekranı](../.evidence/click/pre-ui25/inspector.png)
- Windows Python 3.6 ve 3.11’de 47’şer test geçti. Windows Preloader masaüstü ve RHEL 8.10 ayrıca doğrulanmadı. Önceden açılan dış uygulamalara erişim, diğer aracın API’si ve otomatik birleştirme doğrulanmadı. İlk karşılaştırma için yalnız sentetik katalog ve belgelenmiş bir veri sözleşmesi kullanılmalı.

Her iki çevrimdışı pakette orijinal JAR özeti, ayrı yardımcı, karşılaştırma dosyaları ve başlatıcılar doğrulandı. [Linux arşiviyle tekrar](../.evidence/click/release-preloader.log) CentOS root, sistem Python 3.6 ve paket Java 11 ile geçti. VM kök diskinde 351 MiB kaldığından arşiv geçici RAM dizinine açıldı ve test sonrası kaldırıldı. Güncel çift Java sürümlü arşiv için en az 1 GiB açılım alanı ayırın.

### Değiştirilmemiş JavaFX laboratuvar JAR’ı ile CentOS karşılaştırması

CentOS Linux 8.0.1905, X11 ve UID 0. Temurin 11.0.33.1 / OpenJFX 11.0.2 ve Temurin 25.0.5.1 / OpenJFX 25.0.2 kullanıldı. [Deneyi tekrarlama](offline_setup.md#javafx-uygulama-jarını-değiştirmeden-okuma)

| Ölçüm | Java 11 | Java 25 |
| --- | --- | --- |
| Standart FxPlayground, AT-SPI | window_only, 0 alt nesne | window_only, 0 alt nesne |
| Ham AT-SPI pencere kökü, varsayılan / Java ATK Wrapper talep edilerek | Her koşulda 12/12 kez frame, 0 çocuk | Her koşulda 12/12 kez frame, 0 çocuk |
| Ayrı FxStartupCheck, AT-SPI açık | Geçti | Geçti |
| Aynı açılış testi, AT-SPI kapalı | 3/3 geçti | 3/3 geçti |

- Özel model ve işlem dosyaları yoktu. Qt pozitif kontrolü 39 alt nesneyle Name ve Enabled doğrulamalarını geçti. Ham ağaçta da çocuk bulunmaması, bu denemede kaybın Inspector filtrelerinden önce gerçekleştiğini gösterir. Wrapper seçeneği isteği köprünün etkinleştiğine dair kanıt sayılmaz.
- Başlangıç testi Name=Sample, Enabled=true, Scale=100, iki açılır listede 3 ve 40 seçenek, 40 liste öğesi, 40×5 tablo, üçüncü satır Quantity=15 ve Advanced altındaki iki ayrı Mode değerini doğruladı. İlk denemede pencere henüz açılmamıştı. Görünür pencere olayı bekleniyor. İlk CSS liste eşleşmesi açılır listenin iç kontrolünü buldu. Test gerçek listeyi SplitPane içindeki doğrudan öğelerden ayırıyor.
- Aynı JAR’ın önceki ve sonraki SHA-256 değeri `7c4fcbc6c2f38225aa168796864678765068d4926a45028d76211d2de170c1d0`. Standart ana sınıf kullanıldı. AccessibleFxLab, JavaFX Swing modülü ve önceki sahne ağacı testinin yardımcı metotları kullanılmadı. Ayrı test kodu başlangıçta aynı JVM içinde çalıştı. Bu ilk deneyde Inspector kullanılmadı. Yukarıdaki yeni entegrasyon ayrı yardımcı kullanır. Başka başlatıcılar, RHEL 8.10 ve üçüncü taraf uygulamalar doğrulanmadı.
- Belgede verilen Linux derleme ve çalıştırma komutları ayrıca her iki sürümde geçti. Java 25, OpenJFX yerel kitaplığının yüklenmesi için uyarı verdi. Bu koşumda okumayı engellemedi. [Komut doğrulaması](../.evidence/click/fxdoccheck.log)
- Yerel kanıtlar [standart test](../.evidence/click/openfx.log), [ham AT-SPI](../.evidence/click/fxraw.log), [açılış](../.evidence/click/fxstartup.log), [AT-SPI’siz tekrarlar ve Qt kontrolü](../.evidence/click/fx-nobus.log).

### Linux’ta menüden başlatma ve bağımsız laboratuvarlar

- [Hesap seçimi ve ortak oturum](linux_sessions.md) menü komutunu, normal kullanıcı ve root ayrımını, VMware kontrolünü ve sorun gidermeyi içerir. Yönetim terminalinin hesabıyla menünün hesabı farklı olabilir. Kullanıcı menüsü, sistem izinleri ve oturum ayarları değiştirilmedi. Kurulum çıktısı güncel tıklama akışını gösterir.
- CentOS 8 X11’de root, Python 3.6 ve ortak geçici AT-SPI oturumunda bağımsız Qt ile uyarlanmış JavaFX açıldı. Başlatıcı kaydı ve özel model/işlem kanalı olmadan Canlı Tarama, Name seçimi, iptal ve desteklenmeyen pencere sonrası toparlanma geçti. İlk canlı sayılar pencere dahil Qt 18, JavaFX 10. İlk Qt denemesinde tıklanan koordinatın üstünde Inspector vardı. Hedefi sağa alıp açıkta kalan alanda doğruladık. [Koşum](../.evidence/click/gui3.log) · [Qt](../.evidence/click/independent-qt.png) · [JavaFX](../.evidence/click/independent-javafx.png)
- [Python](../.evidence/click/direct.log) ve [SikuliX 2.0.5](../.evidence/click/sikcheck.log) Inspector kapalıyken doğrudan okuma, metin ve işaret değişikliğini doğruladı. SikuliX ayrıca JavaFX Apply sonrasında Status alanında beklenen metni okudu. Pencere ve gizli kayıtlarla birlikte Qt 40, JavaFX 10. [Yeniden çalıştırma](sikulix_automation.md#bağımsız-linux-laboratuvarı)
- Tam Temurin JDK 11.0.33 ve OpenJFX 11.0.2 ile AccessibleFxLab, JFXPanel ve Java ATK Wrapper üzerinden sınırlı sayıda denetim yayımladı. Standart OpenJFX uygulamasının kendiliğinden alt nesne sunması beklenmemeli. [Denenen Java 25 paketinde](../.evidence/click/p25.log) javafx.swing için jdk.unsupported.desktop eksik. Tam JDK 25, RHEL 8.10 ve bu yolda koleksiyon denetimleri açık. İki kullanıcı arası erişim desteklenmiyor. Gerçek üçüncü taraf uygulama testi yapılmadı.
- Windows Python 3.6 ve 3.11’de ayrı ayrı 43 birim testi geçti. Diğer kullanıcı reddi ve arayüze göre yetenek gösterimi bu testlere dahil. Son belge komutlarını topluca tekrarlarken VM’de /mnt/hgfs/object_studio bulunamadı. Bu deneme hedefleri başlatmadan durdu. Başarılı önceki CentOS sonuçları yukarıda ayrı verildi. Menü girdisiyle başlatma denenmedi.

### Özel modelden bağımsız AT-SPI ölçümü

- CentOS 8 X11, root ve Python 3.6 ile `bash start.sh --check-atspi --native-only` denendi. Yalnız testin kendi başlattığı örneklerin ilk ekranları okundu. Oturum kaydı, model dosyası ve işlem kanalı kullanılmadı. Bu test harici uygulamaya bağlanma desteği sağlamaz.
- Qt’de pencere hariç 39 erişilebilir kayıt (13 tür) bulundu. Name ve Enabled alanları AT-SPI kaynağıyla doğrulandı. Bu sayı görünürlükle sınırlandırılan canlı sayaçtan farklıdır. JavaFX’te Java 11 ve 25 yalnız pencereyi yayımladı. İki koşumda da eksik erişim için beklenen çıkış kodu 1 alındı. [Java 11 ve Qt](../.evidence/click/native11.json) · [Java 25](../.evidence/click/native25.json)
- Bu ölçüm standart denetimler içindir. Uyarlanmış JavaFX laboratuvarı üstte ayrı değerlendirildi. Pencere tespiti, içerik okuma ve değişiklik yapabilme ayrı yeteneklerdir. Yalnız pencerenin görülmesi alt nesnelere erişim kanıtı değildir.

### Tıklamayla hedef belirleme ve JavaFX Canlı Tarama

- Eski hedef listesi X11 başlığı bulunan ancak doğrulanmış oturumu olmayan pencereleri de sunuyordu. Bu satırlarda tarama kapalıydı. Artık **Canlı Tarama** ve **Tıklayarak Seç** ilk açılışta etkin. Bir sonraki tıklamada yalnız doğrulanmış örnek ve doğru pencere seçilir. Başka pencere veya belirsiz kayıt taranmaz. Örneği kapatmak hedef adını temizler. Kurtarma adımları [kurulum belgesinde](offline_setup.md).
- Linux’ta XCB, tıklamanın altında görünen pencereyi belirler. Başka pencerenin arkasında kalan kontrol seçilmez. Yeni başlatıcılar sürümlü oturum kaydı kullanır. Kaynak ve arşiv kopyaları aynı kullanıcı ve ekranda eşleşebilir. Eski sürümle açılmış örneği gerekirse aynı klasörden yeniden başlatın. Qt okuyucusu ardışık istekleri sıraya aldığı için canlı taramadan hemen sonraki pencere sorgusu da iptal edilebilir sekiz saniyelik süreye sahip.
- CentOS 8 root ve Python 3.6 ile iki ayrı başlatıcı denendi. İlk görünür nesne sayıları Qt AT-SPI için 18, JavaFX örnek modeli için 21. İkisinde de tek tıklamayla Name seçildi ve kapanışta hedef temizlendi. [Başlatıcılar](../.evidence/click/launch.log) · [Java 11](../.evidence/click/centos-inspector-java11.log) · [Java 25](../.evidence/click/centos-inspector-java25.log) · [CentOS ekranı](../.evidence/click/centos-inspector-java25/javafx-click-target.png)
- Windows Qt ve JavaFX masaüstü denemeleri ve Windows regresyonu geçti. Python 3.6 ve 3.11’de 38 birim testi geçti. Linux masaüstü testinde gerçek tıklama üretmek için xdotool gerekir. RHEL 8.10 üzerinde bu değişiklik ayrıca sınanmadı. [Windows örnekleri](../.evidence/click/windows.log) · [Regresyon](../.evidence/click/reg.log)
- JavaFX örneği doğrudan sahne ağacında bulunan standart denetimleri mevcut özel veri kanalıyla bildirir. Pencere başlığı altındaki etiketler, `Advanced › Defaults` içindeki `Deployment inventory` ve `Temperature` içindeki `Temperature progress` doğru kapsamda göründü. Canlı Tarama ilerleme değerini `0.625` → `0.75` güncelledi. Kaynak `JavaFX scene graph` olarak saklanır. Keşfedilen ek kayıtlar okuma odaklıdır. Bu akış Java 11 ve Java 25 ile AT-SPI devre dışıyken, ayrıca Windows Java 11 masaüstünde geçti. [Inspector ekranı](../.evidence/fx-scene-live/centos-inspector-java11/javafx-scene-discovery.png) · [Windows](../.evidence/fx-scene-live/windows.log)

### JavaFX sahne ağacı, AT-SPI olmadan

- CentOS 8 X11 root oturumunda Temurin 11.0.33.1 + OpenJFX 11.0.2 ve Temurin 25.0.5.1 + OpenJFX 25.0.2 ile aynı Java 11 hedefli denetim çalıştırıldı. AT-SPI köprüsü süreç ortamında kapatıldı ve veri yolu var olmayan bir sokete yönlendirildi. Denetim yalnız kendi açtığı sentetik JavaFX sahnesini okudu. [Java 11](../.evidence/fx-scene-probe/centos-java11.log) · [Java 25](../.evidence/fx-scene-probe/centos-java25.log)
- `Scene` ve denetim API’leri başlığı, etiket–alan ilişkisini, canlı metni ve erişilebilir `TEXT` değerini, onay durumunu, tarih ve sayı verisini, tooltip’i, 40 açılır liste seçeneğini, 40 liste öğesini ve 200 tablo hücresini verdi. Gizlenen sütun görünür sütun listesinden çıktı. Açılmamış iki iç sekmenin `Mode` değerleri ve aynı adlı iki ağaç yaprağının ayrı yolları okundu. Örneğin kayıt tablosunda bulunmayan pencere içi başlık ve ilerleme çubuğu bulundu. Kaydırıcıyla ilerleme değeri `0.625` → `0.75` değişti. [Denetim kaynağı](../tests/java/FxSceneProbe.java)
- Aynı koşullarda normal Inspector’ın JavaFX örnek modeliyle ayrı süreçten okuma, güncel değer ve Apply kontrolü iki sürümde de geçti. Sahne ağacı denetimi bir geliştirici testidir. Normal Inspector, örneğin yayımladığı veriyi kullanmaya devam eder. Java 25, OpenJFX yerel kitaplığı yüklenirken uyarı verdi ve denetim 0 koduyla tamamlandı. [Inspector, Java 11](../.evidence/fx-scene-probe/centos-inspector-java11.log) · [Inspector, Java 25](../.evidence/fx-scene-probe/centos-inspector-java25.log) · [Ekran görüntüsü](../.evidence/fx-scene-probe/centos-inspector-java25/temperature-inspector.png)

### Linux AT-SPI kapsamı ve Java 25

CentOS Linux 8.0.1905 x86_64, X11, Python 3.6.8, PyAT-SPI 2.26 ve sistem AT-SPI 2.28 ile root oturumunda ölçüldü. Qt 5.15.0, Temurin 11.0.33.1 ve Temurin 25.0.5.1 test edildi. [Java 11 kaydı](../.evidence/atspi-java11.log) · [Java 25 kaydı](../.evidence/atspi-java25.log)

| Sentetik örnek | Sonuç |
| --- | --- |
| Qt | Pencere, sekme, etiket, metin, düğme, onay, radyo, sayı/kaydırıcı, liste, tablo, grup ve ağaç denetimleri bulundu. Tablonun 160 hücresi doğrudan AT-SPI ile okundu. Bazı koleksiyon ve biçim alanları ayrı kaynak etiketiyle örnekten tamamlanır. |
| Swing | Pencere, iç sekmeler, metin, onay/radyo, anahtar, tarih/sayı, açılır liste, liste ve tablo gerçek AT-SPI ile okundu. 64 liste seçeneği ve 40×4 hücre okundu. Açılır listenin seçimi değişince sağlayıcı adı değişse de bağlı etiketle kurulan katalog seçicisi aynı kaldı. |
| AWT | Pencere, textbox, checkbox, düğme, etiket, açılır liste ve canvas düğümü bulundu. Seçenekler ve renkler örneğin erişilebilir açıklamasındaki veriden geldi. Canvas pikselleri ayrı kaynak taşır. |
| JavaFX | 11.0.2 ve 25.0.2 çalışma ortamlarında yalnız pencere yayımlandı. AT-SPI doğrudan alt nesne sayısını sıfır bildirdi. Varsayılan JavaFX laboratuvar modeli ayrı kaynak olarak kalır. [JavaFX 25 kaydı](../.evidence/atspi-java25fx25.log) |

- AWT ve Swing için GNOME Java ATK Wrapper 0.38, uyumlu özel ATK 2.36 ve ATK Bridge/AT-SPI 2.38 kitaplıkları yalnız örnek JVM’lerine verildi. VM’de `xprop` bulunmadığından laboratuvar JAR’ı mevcut özel `AT_SPI_BUS_ADDRESS` ile başlayan GNOME sınıfıyla yerelde hazırlandı. JNI ve veriyi taşıyan AT-SPI gerçek. Sistem paketleri veya grafik oturumu ayarları değiştirilmedi. Dağıtım için köprüye ait uyumlu ve onaylı dosyaları yerelde hazırlayın. [Köprü çalışma ortamı](offline_setup.md#awt-ve-swing-ile-gerçek-at-spi)
- Bağımsız olarak açılan AWT ve Swing örneklerinde Inspector’ın Canlı Tarama akışı ve `Name` değeri ayrı D-Bus oturumlarıyla doğrulandı. [Linux Inspector](../.evidence/atspi-inspector.log)
- Python 3.6 ve 3.11’de 36’şar birim testi ve Windows masaüstü regresyonu geçti. Her iki çevrimdışı arşivin SHA-256 değerleri, başlatıcıları ve örnek kataloğu doğrulandı. Linux arşivi boş bir dizine çıkarıldı. CentOS root oturumunda teşhis ve dört örneğin yerel erişilebilirlik denetimi, ayrıca hazırlanan Java ATK Wrapper ile aynı sonuçları verdi. [CentOS arşiv koşumu](../.evidence/atspi-package-centos.log)

### Bağımsız hedefler ve türe uygun kontrol

- Üst çubukta **Canlı Tarama**, **Tıklayarak Seç** ve tıklanan ana pencerenin adı bu sırayla yer alır. Tek Canlı Tarama denetimi aynı kayıtlı örneğin ana penceresini ve açık ikincil pencerelerini izler. Sekme açma kullanıcıya aittir. Ağaçta **Nesne** ve **Tür** başlıkları var. Koyu tema ve genişletilmiş F1 rehberi kullanılır.
- CentOS 8’de root ile Canlı Tarama sürerken Qt’nin ikincil penceresi açıldı. İki pencerenin nesneleri aynı taramada gözlendi. JavaFX’in tek penceresi aynı denetimle tarandı. Windows ve CentOS’ta iki örnekte de üst çubuk sırası doğrulandı. Python 3.6 ve 3.11’de 36’şar birim testi geçti. [Windows](../.evidence/unified-live-windows.log) · [CentOS](../.evidence/unified-live-centos.log) · [Ekran görüntüsü](../.evidence/unified-live-centos/qt.png)
- Windows masaüstü testinin odağı almak için tıkladığı sabit koordinat yeni çubukta Canlı Tarama düğmesine denk geliyordu. Test artık başlığın boş bir noktasını Qt ile doğrulayıp tıklıyor. Tıklayarak Seç yeniden geçti. [Windows masaüstü regresyonu](../.evidence/unified-live-regression-final.log)
- **Kontrol** seçilen alana göre durum seçici, sayı girişi, takvim, seçenek listesi veya görünür tablo sütunlarına göre satır koşulu sunar. Sekme kontrolü hedefte gezinmeden güncel durumu okur. Qt’nin yerel sağlayıcıları açık iç sekme durumunu tutarlı bildirmediği için Qt laboratuvarı doğrudan `QTabWidget` üzerinden açık yolu bildirir. Kaynak, katalogda yerel örnek modeli olarak gösterilir.
- Birim seçicisi, bildirilen `unit_for` bağına göre `…_<ölçüm>_unit_button` adını alır. Teknik rol, seçenekler ve kullanıcı alias’ı korunur. Bağ gözlenmediyse mevcut adlandırma uygulanır.
- Windows’ta bağımsız Qt ve JavaFX hedeflerinin keşfi, odaklanması, doğrulanmış HWND ve PID’leri ile normal kapanışı geçti. CentOS 8 X11 UID 0’da ayrı özel AT-SPI oturumlarından Qt okundu, ana ve ikincil pencere ayrı XID ile doğrulandı. JavaFX sentetik model ve odak geçti. Linux JavaFX modelinde yerel pencere kimliği `unknown` kalır. RHEL 8.10 üzerinde bu tur çalıştırılmadı. [Windows](../.evidence/standalone-targets/windows.log) · [CentOS](../.evidence/standalone-targets/centos-close.log)
- Python 3.6 ve 3.11’de 36’şar birim testi geçti. Windows ve CentOS root masaüstü testlerinde Qt ve JavaFX pencereleriyle durum seçici, sayı girişi, tarih, iç sekme, tablo koşulu, iptal, zaman aşımı ve uygulanmış değer okuması sınandı. 1280×720’de ağaç, pencere ayrıntıları ve kontrol ekran görüntüleri incelendi. CentOS JavaFX kapanırken bir D-Bus uyarısı verdi, koşum başarılı tamamlandı. [Windows](../.evidence/standalone-targets/windows-smoke-final.log) · [CentOS](../.evidence/standalone-targets/centos-smoke.log) · [Sekme kontrolü](../.evidence/standalone-targets/centos-smoke/qt-tab-check.png)
- Platform arşivlerinin SHA-256 değeri, yeni başlatıcıları, JavaFX JAR’ı, devir notu ve açılabilir örnek kataloğu doğrulandı. Windows arşivinden Qt ve JavaFX açılıp okundu. Arka plandaki paket probunda Windows, öne getirme isteğini reddetti ve Inspector bunu başarı olarak göstermedi. CentOS root’ta Linux arşivinden `setup-linux.sh --check` ve JavaFX masaüstü testi geçti. [Windows paket testi](../.evidence/standalone-targets/windows-package.log) · [CentOS paket testi](../.evidence/standalone-targets/centos-package.log)
- CentOS root teşhisinde ortam artık bulunmayan bir D-Bus soketini gösterdiğinde başlatıcı X11 için özel oturumu seçer. Eksik soketle `setup-linux.sh --check` başarıyla tamamlandı ve yeni başlatma komutlarını gösterdi. [Teşhis](../.evidence/standalone-targets/centos-setup-final.log)

### Birim ilişkisi ve üst çubuk

- JavaFX örneğindeki **Temperature** sekmesinde sayının sağındaki birim metni açılır seçim olarak çalışır. Simüle edilen sıcaklık birim değişince yeniden biçimlendirilir. Gözlem kaydında `measurement_unit` geçerli birimi, `unit_selector` seçicinin etiketini, `unit_for` seçicinin bağlı olduğu değeri taşır. İlişkiyi sentetik örnek bildirir. Yalnızca nesnelerin yan yana durması ilişki kurmak için yeterli sayılmaz.
- Hedef seçimi ve tarama komutları geniş pencerede başlıkla aynı satırda, dar pencerede ikinci satırda görünür. Başlangıç ve boş alana tıklama odağı başlığa taşır. Klasör simgesi Tab ve Ctrl+O ile erişilebilir kalır.
- Windows Qt ve JavaFX masaüstü testleri, CentOS X11 UID 0 JavaFX testi ve Python 3.6/3.11’de 33’er birim test geçti. °C, °F ve K dönüşümü, kaydırıcıyla güncellenen değer ve Inspector özeti doğrulandı. 960 pikselde ikinci satır, 1600 pikselde başlık içi yerleşim ve boş alanda odak geçişi ayrıca sınandı. CentOS’ta JavaFX kapanırken önceki testlerdeki D-Bus bağlantı uyarısı görüldü. Koşum çıkış kodu 0 oldu. [Windows günlüğü](../.evidence/units-header/windows.log) · [CentOS günlüğü](../.evidence/units-header/centos.log) · [Inspector](../.evidence/units-header/temperature-inspector.png) · [JavaFX örneği](../.evidence/units-header/temperature-fixture.png)

### Ağaç, grup ve tarama süresi

- **Deployment Tree** ayrıntılarda tüm dalları açık bir ağaç olarak gösterilir. Örnek uygulamadaki açma ve kapatma işlemi ayrı kalır. Qt otomatik adı `qt_settings_window_advanced_defaults_tree_deployment_tree` biçimindedir. Eski otomatik adlar katalog açıldığında güncellenir. El ile verilmiş adlar korunur.
- CentOS AT-SPI kaydı, Qt’nin iç ve dış sekme çubuklarında `Scroll Left` ve `Scroll Right` öğelerini görünmez ve ekranda sınırı olmadan bildirdi. Yalnızca Qt sekme çubuğu altındaki bu iki iç öğe katalogdan çıkarılır. [Ham CentOS kaydı](../.evidence/tree-groups/centos-chrome.log)
- Qt Panel A/B ve JavaFX Deployment Controls grup kaydı, seçim, `group_<ad>` takma adı, güncel bölge ve alt nesne kapsamı sağlar. Seçici kimliği ile ekran sınırı ayrı alanlardır. Windows’ta Qt ve JavaFX gerçek pencereleriyle ağaç seçimi, grup bölgesi ve tablo kontrolleri geçti. Nesne ağacında seçili ve seçilmemiş aynı yazının görünür başlangıç pikseli eşitlendi. [Windows masaüstü](../.evidence/tree-groups/windows-smoke.log) · [Qt ağaç görünümü](../.evidence/tree-groups/qt-target-tree.png)
- Windows UIA her taramada yeni veri çeker ve aynı örnek oturumu boyunca yardımcı işlemi yeniden kullanır. CentOS AT-SPI, içeriği tam okunan tablo hücrelerini ikinci kez dolaşmaz. Eksik tablo için erişilebilirlik ağacı dolaşılır.

| Qt Lists · Beş ölçümün medyanı | Windows önce → sonra | CentOS root önce → sonra |
| --- | --- | --- |
| Pencere taraması | 1,87 → 0,57 sn | 1,56 → 0,85 sn |
| Liste oku | 1,88 → 0,84 sn | 1,57 → 0,84 sn |
| Listeden seç | 1,98 → 0,88 sn | 1,41 → 0,92 sn |
| Tablo oku | 2,02 → 0,83 sn | 1,05 → 0,76 sn |

Süreler aynı Qt sekmesindeki beş çağrının medyanıdır. Uygulama başlangıcı ve sekme değiştirme ölçüme dahil değildir. [Windows önce](../.evidence/tree-groups/windows-before.log) · [Windows sonra](../.evidence/tree-groups/windows-after.log) · [CentOS önce](../.evidence/tree-groups/centos-before.log) · [CentOS sonra](../.evidence/tree-groups/centos-after.log)

SikuliX 2.0.5/Jython, Windows ve CentOS X11 UID 0 üzerinde Qt ve JavaFX için liste araması, seçim, betiğe kopyalama, aynı satırdaki birden fazla sütunun eşleşmesi, farklı satırların reddi, grup bölgesi ve ağaç seçimini doğruladı. Negatif kontrollerin bekleme süreleri dahil CentOS koşumu 25,36 saniye sürdü. Windows’ta SikuliX fare denetimi, CentOS kapanışında JavaFX D-Bus bağlantısı uyarı verdi. Betik iki platformda da 0 çıkış koduyla tamamlandı. [Windows SikuliX](../.evidence/tree-groups/windows-sikulix.log) · [CentOS SikuliX](../.evidence/collection-centos/sikulix.log) · [Yeniden çalıştırma](sikulix_automation.md#koleksiyon-senaryosunu-çalıştırın)

### Koleksiyon kontrolleri ve Linux başlatma

- Tablo kontrolünde işaretlenen sütunlar aynı satırda eşleşir. Örnekler gizli sütunları ve filtreden elenen satırları gözlemden çıkarır. Kaydırma alanının dışındaki satırlar veri kapsamında kalır. Zaman aşımında son okunabilen en yakın satır gösterilir. Liste, açılır liste ve ağaç kontrolleri seçenekleri önce yeniden okur.
- Qt ve JavaFX örneklerinde **Advanced → Defaults** altında iç içe Deployment Tree bulunur. Seçim, düğüm yolunu doğrular ve gerekiyorsa üst dalları açar. Liste seçimi örneğin seçim modeline gönderilir ve seçilen öğeye kaydırılır. Py2/Jython istemcisi `expect`, `expand`, `collapse` ve seçimden okuyan `copy` sağlar. [Koşum sözleşmesi](sikulix_automation.md)
- Linux başlatıcısı yerel arşivden JavaFX ortamını bulur ve PyQt5, gi, PyAT-SPI’yi bir arada yükleyebilen yorumlayıcıya öncelik verir. Qt Canlı Tarama, Linux’ta Inspector’ın başlattığı örnek oturumunu doğrudan tarar. `setup-linux.sh --check` arşiv yolunu, modül ve grafik oturum durumunu ayrı gösterir. [Çevrimdışı kurulum](offline_setup.md)
- CentOS 8 VM’de önceki başlatma hatası, grafik oturumu `admin` kullanıcısına aitken programın `root` olarak açılmasından kaynaklanıyordu. Grafik kullanıcı oturumunda Python 3.6.8, PyQt5 5.15.0, PyAT-SPI 2.26 ve AT-SPI veri yolu doğrulandı. Qt canlı taramasında Lists açılınca sayaç arttı. Qt ve JavaFX istemci koşumlarında satır eşleşmesi, seçim, kopyalama ve ağaç işlemleri geçti. CentOS sağlayıcısı açılır listenin adı yerine seçili metni bildirebiliyor. Qt örneğinin sabit erişilebilir adı ve sağlayıcının ham adı ayrı tutulur. Gizli sayfanın alt nesneleri görünür sayılmaz. [CentOS teşhis ve test günlüğü](../.evidence/collection-centos/probe.log)
- Windows’ta Qt ve JavaFX masaüstü testleri ile SikuliX 2.0.5’in Jython istemcisinde JavaFX satır, seçim, kopyalama ve ağaç testleri geçti. Ubuntu WSL’de JavaFX masaüstü ve Qt fixture iç testleri geçti. WSL’de PyAT-SPI eksikliği ayrıştırıldı. [Windows](../.evidence/collection-windows/smoke.log) · [Jython](../.evidence/collection-windows/jython.log) · [WSL](../.evidence/collection-linux/smoke.log)
- CentOS X11’de UID 0 ve masaüstü kullanıcısı sınandı. `su` sonrası farklı kullanıcıya ait bir oturum devralınırsa başlatıcı seçilen UID için geçici D-Bus ve AT-SPI kullanır. Qt 5 örneği ayrı AT-SPI bağlantısını QApplication’dan önce kaydeder. Sistem paketleri, SELinux ve ekran erişimi ayarları mevcut haliyle kullanıldı. Root altında Qt canlı taraması ile Qt ve JavaFX istemci testlerinde satır kontrolü, seçim, kopyalama ve ağaç işlemleri geçti. [Root koşum günlüğü](../.evidence/collection-centos/root-launcher-test.log) · [Linux başlatma](offline_setup.md#root-veya-farklı-bir-kullanıcıyla-açılış)

### Kontrol sonucu, pencere vurgusu ve nesne listesi

- **Kontrol** eşleştiğinde okunan değeri gösterir. Süre dolduğunda beklenen değer ile son başarılı okuma görünür. Başarılı okuma yoksa **Okunamadı** gösterilir. Seçici ve işlem hataları ayrı raporlanır. Önceki `TimeoutError` sözleşmesi alt sınıf yoluyla korunur.
- Qt ve JavaFX pencere kayıtlarında **Göster**, pencerenin istemci alanını sarı çerçeveyle vurgular. Qt ikincil pencereyi de test eder. Sekme ve denetim vurguları mevcut tekil eşleşme doğrulamasını kullanır.
- Sol panelin tür adları `textbox`, `combobox`, `comboboxlist`, `tab` gibi teknik değerlerdir. Türkçe ve İngilizcede aynıdır. Tür seçicisi aşağı açılır ve en fazla 10 satır gösterir. Dalları topluca daraltma ve genişletme tercihi yeniden taramada korunur.
- Canlı sayaç, filtre ve katalog toplamından bağımsız olarak o oturumda görünür gözlenen tekil nesne sayısını verir. JavaFX modelinde kapalı sekmelere ait kayıtlar baştan gelebilir. Görünür olduklarında sayaca eklenirler. Var olan bir sekmeye dönmek tekrar sayılmaz.
- Windows’ta Qt UI Automation ve JavaFX sentetik modeliyle masaüstü senaryoları geçti. Vurgu kenarları gerçek pencere görüntüsünden ölçüldü. JavaFX akışında eşleşme, zaman aşımı, canlı sayaç, filtre kaydırma, ağaç kontrolleri ve iki dil sınandı. [Windows günlüğü](../.evidence/object-inspector-win/smoke.log) · [Qt pencere çerçevesi](../.evidence/object-inspector-win/qt-window-outline.png) · [JavaFX pencere çerçevesi](../.evidence/object-inspector-win/javafx-window-outline.png)
- Ubuntu WSL grafik oturumunda JavaFX senaryosu ve Qt’nin ana/ikincil pencere vurgu testi geçti. Python 3.6, 3.11 ve WSL’de 33’er birim test geçti. Kullanıcı, önceki sürümün CentOS testlerini başarılı bildirdi. Bu değişiklikler CentOS/RHEL üzerinde bu çalışma sırasında yeniden çalıştırılmadı. [Linux günlüğü](../.evidence/object-inspector-linux/smoke.log) · [Tür filtresi](../.evidence/object-inspector-linux/type-filter.png)
- SikuliX 2.0.5 içindeki Jython, belgede yer alan `@staticmethod` örneğini çalıştırdı. Yeniden dışa aktarılan gerçek Qt örnek seçicileriyle metni yazdı, Apply’a tıkladı ve uygulanan `Sample check` değerini okudu. [SikuliX otomasyonu](sikulix_automation.md) · [Jython günlüğü](../.evidence/object-inspector-win/jython.log)

| Kontrol | Durum ve kanıt |
|---|---|
| Windows Qt ve Swing gerçek masaüstü | PASS. Tarama ve seçim, tablo ayırıcı oranı ve kayıt, dil değiştirme, canlı işlemler, 64 seçenek, tam tablo, vurgu ve 84 bileşenli dışa aktarım ve geri açma. [GUI günlüğü](../.evidence/windows-bilingual-awt.log) · [İngilizce Inspector](../.evidence/windows-inspector-english.png) |
| Windows standart AWT | PASS. JDK 11 ile sentetik AWT penceresinden Java Access Bridge üzerinden altı kayıt dışa aktarıldı ve yeniden açıldı. `Name` alanından `Sample`, `Enabled` kutusundan işaretli durumu okundu. Ağaç yolu ve kimlik adayları saklandı. Örneğin yayımladığı iki Choice seçeneği, seçili değer, filtreli kopyalama, Apply sonrası Status metni ve Red → Green geçişi doğrulandı. Beş denetimde AccessibleComponent renkleri, Color canvas üzerinde çizim tamponundan Blue daire okundu. [GUI testi](../.evidence/windows-awt-color-options.log) · [Liste](../.evidence/windows-awt-options.png) · [Piksel](../.evidence/windows-awt-pixels.png) [AWT ekranı](../.evidence/windows-inspector-awt.png) · [AWT kataloğu](../.evidence/awt-core-demo/awt_objects.sikuli/awt_objects.py) |
| Katalog ve çizim farkı | PASS. Gerçek Qt fixture’ında dondurulan referansa göre daire rengi `#2c63cf` → `#ee923e` tek kaynak farkı olarak bulundu. Sıfırlama ve yeniden okuma başlangıç rengini doğruladı. JSON raporu kopyalandı. 84 bileşenli kayıt tekrar açıldı ve kendisiyle karşılaştırıldığında sıfır fark verdi. [Masaüstü günlüğü](../.evidence/windows-catalog-comparison.log) · [Önce ve sonra](../.evidence/windows-fixture-comparison.png) |
| Seçimli dışa aktarma | PASS. Gerçek Qt örneğinden etiket, seçenekler ve tek bir UIA alanı seçilerek kaydedildi. Dosya içeriği seçilen üç yolla bire bir eşleşti. Dil ipuçları, klavyeyle ve aramayla seçim ile %150’de kaydırma doğrulandı. Dört alanlı Unicode örneği CPython 2.7 ve SikuliX Jython ile okundu. [Windows](../.evidence/windows-selective-export.log) · [%150](../.evidence/windows-selective-export-150.log) · [Örnek modül](../.evidence/selective-export-demo/inventory_fields_objects.sikuli/inventory_fields_objects.py) |
| Temel katalog ve kaydırılabilir açılır liste | PASS. Windows masaüstünde varsayılan profil, kayıt ve yeniden açma doğrulandı. Qt ve Swing’in yerel popup kaydırması doğrulandı. 84 bileşenli Qt ve Swing kataloğu temel ve tam profillerle sınandı. Yeniden açılan katalogda seçiciler, kimlik adayları, görsel sıra ve renk gözlemleri korundu. CPython 2.7 ve SikuliX Jython renk alanlarını okudu. Türkçe Java yerel ayarında Jython’u başlatmak için `-Duser.language=en -Duser.country=US` kullanıldı. [GUI günlüğü](../.evidence/windows-core-colors-awt.log) · [Önizleme](../.evidence/windows-core-color-preview.png) · [Temel katalog](../.evidence/core-export-demo/playground_objects.sikuli/playground_objects.py) |
| Okunabilir dışa aktarma | PASS. Gerçek Windows masaüstünde önizleme, bileşene atlama, diff ve kayıt doğrulandı. 84 bileşenli tam çıktıda en uzun satır 100 karakterdi. Tam ve seçimli çıktılar CPython 2.7 ve SikuliX Jython ile okundu. %150’de eski dosyanın aynı konuma yeniden yazıldığı, eski kopyanın yedeklendiği ve yönetilen bölüm dışındaki notun korunduğu doğrulandı. [Windows](../.evidence/windows-readable-export.log) · [%150 taşıma](../.evidence/windows-readable-export-migration.log) · [Kayıt ekranı](../.evidence/windows-readable-export-150.png) |
| Windows %150 | PASS. Ana pencere, yardım ve karşılaştırma paneli 1280 × 720 mantıksal çözünürlükte açıldı. Masaüstü odağı zaman aşımına uğradığından ölçek testi Qt içi odak ve pencere görüntüsü kullanıyor. Yerel tıklama normal ölçekte doğrulandı. [Koyu tema](../.evidence/windows-comparison-150.png) |
| Python ve katalog | CPython 3.6.8, 3.11.7 ve Ubuntu WSL’de 26 birim test geçti. Temel katalog seçici ve sıralamayı korudu. Seçimli çıktıda eksik anahtar, `False`, sağlayıcı hücre durumu ve eski katalog davranışı sınandı. Çok satırlı ve parçalı çıktıların Unicode, uzun dizeler, kaçışlar ve iç içe veriyle kayıpsız okunması doğrulandı. |
| Katalog kontrolü | PASS. Yeniden açılan sentetik katalogda bellekte oluşturulan ad ve seçici çakışmalarıyla filtreleme, düzeltme, önizleme kapsamı ve doğru satıra geçiş sınandı. Önceki katalogların kayıpsız okunması için çakışmalar kayda yazılmadan hesaplanır. Türkçe Windows masaüstünde, İngilizce açık tema ve %150 yerleşim Qt offscreen ile sınandı. [Türkçe](../.evidence/windows-catalog-review.png) · [İngilizce](../.evidence/windows-catalog-review-en.png) |
| Ad önerisi, Göster ve yeniden kayıt | Qt Lists sekmesine ve Swing Advanced › Defaults iç sekmesine geçiş ile sarı vurgu sınandı. Etiket ve Python adı uyarıları ayrı gösterildi. Öneri özgün seçiciyi korudu. Ctrl+S aynı dosyaya yazdı ve önceki sürümü yedekledi. Birim testleri JSON üst verisini, yönetilen Python bölümünün dışındaki satırları ve harici değişiklik denetimini kapsar. [Windows günlüğü](../.evidence/windows-naming-show-save.log) · [Önerilen etiket](../.evidence/windows-catalog-suggested-label.png) |
| Ekran görüntüsü gerektirmeyen betik | CPython 2.7 ve SikuliX Jython 2.7.2 ile gerçek Qt ve Swing örneklerinde metin yazma, okuma, aktarma, silme, onay durumu, liste, sekme, tablo hücresi ve ekran sınırı doğrulandı. [CPython](../.evidence/windows-fixture-operations-27.log) · [Jython](../.evidence/windows-fixture-operations-jython.log) |
| Temel katalog ile çalışan betik | CPython 2.7 ve SikuliX Jython 2.7.2, temel çıktının seçicilerini kullanarak sentetik Qt ve Swing’de metin değiştirdi ve sildi, onay kutusunu okudu ve değiştirdi, 64 güncel seçeneği okuyup sonuncusunu seçti, bir tablo hücresi okudu. [CPython](../.evidence/windows-core-profile-client-27.log) · [Jython](../.evidence/windows-core-profile-client-jython.log) |
| Çevrimdışı paketler | Windows paketindeki `start.bat` gerçek pencereyi açtı. Paket içi çalışma ortamıyla Qt metin yazma ve okuma çalıştı. Linux paketi Ubuntu WSL X11’de açıldı ve 84 kayıt okudu. Hedef RHEL 8.10 ve CentOS grafik oturumlarında AT-SPI doğrulanmadı. [Windows](../.evidence/windows-bilingual-package.log) · [Linux](../.evidence/linux-bilingual-package.log) |

Kaynak değişikliğinden sonra `python -m unittest discover -s tests -q` çalıştırın. Windows masaüstü için `python -m tests.windows_gui --objects-evidence` kullanın. Python 2.7/Jython istemcisi için `tests/fixture_27.py` Qt ve Swing örneklerine karşı çalışır. Java kaynakları değiştiyse önce `playground/java/build.ps1` veya `playground/java/build.sh` ile JDK 11 artefaktını oluşturun.

## Kalan doğrulama ve geliştirme

### Değer kontrolü ve düzenleme

- **Kontrol** seçilen okunabilir alanı beklenen değerle karşılaştırır. Süre varsayılan olarak 2 saniyedir. Destekleyen örnekte son uygulanan değer ayrıca seçilebilir. Bekleme iş parçacığında çalışır ve kayıt seçimini engellemez. İptal veya yeni bileşen işlemi eski kontrolün sonucunu bastırır. Qt UI Automation’da bir sağlayıcı sorgusunun tamamlanma süresi ortama bağlıdır.
- Başlık logosunun görünüm boyutu 26 pikselden 23 piksele indi. Girdi alanları Enter ile gönderilir. Shift+Enter satır ekler. Pasif alana tıklamak metin seçimini ve düzenleyici odağını temizler. Geçici geri bildirimler 5 saniye görünür ve hata ayrıntıları İşlem Geçmişi’nde kalır.
- Pencere adı artık otomatik alt adların ortak ön ekidir. Kaydırıcı, tarih seçici ve çizim alanı türü etiketten önce alır. Eski otomatik adlar yeniden taramada güncellenir. [Ad örnekleri](objects_format.md)
- Windows’ta Qt ve JavaFX kısa masaüstü testleri geçti. WSL’de JavaFX ile beklerken başka kayıt seçme, eşleşme, iptal, zaman aşımı ve girdi kısayolları çalıştı. WSL’de varsayılan Qt zamanlayıcısının uyarıyı 5 saniyeden uzun tutabildiği görüldü. Geçici uyarı ve durum mesajları hassas zamanlayıcı kullanır. Python 3.6, 3.11 ve WSL’de 33 birim test geçti. [Windows](../.evidence/value-check-windows.log) · [WSL](../.evidence/value-check-linux.log)

### Pencere bilgileri ve doğrulama görünümleri

- Pencere başlığı, son konumu ve boyutu canlı gözlemden gelir. Uygulama kimliği ve yerel çalışma dizini, Object Studio’nun başlattığı sentetik oturuma aittir. Sürüm, örnek tarafından bildirildiğinde saklanır. Pencere ve sekme görünen adları ayrıntı panelinden değiştirilebilir. Yeniden adlandırma alt kayıtların otomatik Python adlarını günceller ve teknik seçicilerini korur.
- Qt ve JavaFX Validation ekranlarında 10–100 dışında bir değer kırmızı metin ve çerçeveyle, geçerli taslak yeşille görünür. Apply ile kabul edilen değer örneğin normal metin rengine döner. Renklerden bağımsız olarak taslak değer, uygulanan değer ve doğrulama durumu ayrı kaydedilir. Düz etiketler okunabilir. Anahtarın sabit etiketi, değişken ekran yazısı, Boolean değeri ve renkleri birbirinden ayrıdır.
- Kod arayüzü inceleyenin özgün çalışma dizinini ve uygulama kimliğini yalnızca kendi başlattığı sentetik örnekler için bilir. Dış bir otomasyon istemcisi kalıcı sahiplik doğrulaması için anlık geometriyi veya çalışma zamanı yolunu kullanmamalıdır.
- Göster ve değişiklik istekleri doğrulanmış sekme yolunu örneğe taşır. Örnek, isteği aldığında denetimin gerçek sekmesini ve grubunu kontrol eder. Sekme değişince önceki vurgu kapanır. Regresyon testi, yanlış sekmedeki aynı adlı Apply düğmesine isteği reddeder ve çerçevenin kenarlarını seçilen kontrolün ölçülen kenarlarıyla karşılaştırır.
- Kullanıcının verdiği imleç ve seçim çerçevesi logosu SVG olarak başlık çubuğuna ve uygulama pencere simgesine eklendi.
- Windows kısa masaüstü testi Qt UI Automation ve JavaFX örnek modelinde geçersiz/kaydedilmemiş/kaydedilmiş renkleri, pencere bilgilerini, ad değişimini ve vurgu konumunu ölçer. Linux kısa test aynı JavaFX örneğini ve Qt’nin kendi pencere kontrollerini sınar. CentOS/RHEL’de Qt AT-SPI keşfi ayrıca doğrulanmalıdır. [Windows](../.evidence/state-controls-windows.log) · [Linux](../.evidence/state-controls-linux.log)

### Sekme, işlem ve vurgu hatalarının düzeltimi

- **Sekmeler** katalogda seçilebilir kayıtlar. `tab` teknik olarak tam yolu tutar. Python adı ana sekmede `qt_settings_window_tab_appearance`, iç sekmede `qt_settings_window_advanced_tab_profiles` biçiminde yazılır. Katalog sekme adı değişirse bağlı otomatik adlar güncellenir.
- **İşlem düğmeleri** eskiden son taramadaki görünürlüğe göre eleniyordu. Kullanıcı örnekte başka bir sekmeye geçtiğinde eski kayıt düğmeleri gösterebiliyor, güncel kayıtta ise denetim gizli olduğu için işlem reddediliyordu. Qt ve JavaFX örneklerinde desteklenen işlemler kapalı sekmedeki bilinen kayıtlarda görünür. Bir işlem istenirse araç güncel pencereyi okur, gerekirse bilinen sekmeyi açar ve tek bir eşleşme doğrular. Devre dışı ve salt okunur durumları ayrı ele alınır. Qt’nin Linux `entry` rolü metin alanı olarak sınıflandırılır.
- **Göster** eskiden Linux’ta pencere yöneticisinin öne getirme işlemini AT-SPI `grabFocus` sonucuna bağlıyordu. AT-SPI bu çağrıyı pencere öne getirme garantisi olarak sunmaz. Yeni akış Qt veya JavaFX örneğine, doğrulanmış denetim veya sekme için kendi penceresinde sarı vurgu çizmesini ve masaüstünden öne gelmeyi istemesini sağlar. Vurgu süresi ayardan gelir. Pencere yöneticisinin odak tercihi ayrıca garanti edilemez. JavaFX sentetik modelinde koordinatla tıklayarak seçme henüz sunulmuyor.
- **Regresyon senaryosu** önce Lists kaydını alıp örnekte General’a geçiyor, sonra eski kayıttan seçenek değiştiriyor. Ayrıca JavaFX Validation’daki salt okunur alanı okuyor ve kapalı iç sekmedeki alan ile sekme başlığını vurguluyor. Qt ve JavaFX için Windows’ta sarı çerçeve gerçek pencere görüntüsünden doğrulandı. WSL’de JavaFX aynı akışı çalıştırır. WSL’de Qt örneğinin kendi vurgu testi çalışır, Qt AT-SPI keşfi hedef CentOS/RHEL oturumunda ayrıca sınanmalıdır. [Windows kısa test günlüğü](../.evidence/tab-actions-windows.log) · [Linux kısa test günlüğü](../.evidence/tab-actions-linux.log)

### Önceki doğrulamalar ve açık konular

- Kullanıcı seçiminde Qt ve JavaFX var. 40 satırlı özgün JavaFX envanter laboratuvarı ve çalıştırmak için gereken platform kitaplıkları iki arşive de alındı. JavaFX’in yerel sentetik modeli ve Qt’nin işletim sistemi erişilebilirlik kaynağı arayüzde ayrı gösterilir. Qt ve JavaFX kısa test akışı, onay kutusu, radyo, anahtar, kaydırıcı, sayı alanı, seçenekler, tablo, iç sekme ve Apply doğrulaması için `python -m tests.sample_smoke qt javafx` komutunu kullanır.
- Windows karanlık tema masaüstü testinde Qt ve JavaFX geçti. Güncel Linux arşivi Ubuntu WSL X11’de JavaFX kontrol testini ve Qt örneğinin kendi kontrollerini çalıştırdı. Aynı WSL oturumunda PyAT-SPI geçici olarak sağlandığında Qt penceresi AT-SPI ağacında görünmedi. Hedef CentOS/RHEL oturumlarında Qt canlı taraması ayrıca doğrulanmalıdır. Açık tema ve yüzde 150 ölçek senaryoları bu kısa turda çalıştırılmadı. [Windows](../.evidence/samples-windows.log) · [Linux](../.evidence/samples-linux.log) · [VM kurulum adımları](offline_setup.md#javafx-ve-vmware-paylaşılan-kaynak-klasörü)

- Qt ve Swing örneklerinde aynı adlı Mode alanları Advanced › Profiles ve Advanced › Defaults yollarına ayrılır. İlişkili etiket tek satırda gösterilir. Tablo sekme sütununda son düzeyi, üzerine gelince ve ayrıntılarda tam yolu gösterir. Qt ve Swing Validation örneklerinde etiket ve girdi ipuçları ayrı doğrulandı. Qt için UI Automation ipucu sunmadığında yerel sentetik modelin kaynağı ayrıca belirtilir. [Windows masaüstü günlüğü](../.evidence/windows-nested-labels.log)
- JavaFX 11.0.2 örneği Windows’ta UI Automation üzerinden açıldı ve Numeric Value alanından `12` ile ipucu okundu. Sağlayıcı görünürlük alanını sunmadığında bileşenin görsel görünürlüğü bilinmiyor olarak kalır. Ubuntu WSL X11’de Swing, AWT ve JavaFX süreçlerinin kendi pencerelerini açtığı gözlendi. GTK örneği WSL’de Gtk 3 typelib eksikliği nedeniyle denenemedi. RHEL ve CentOS’ta Java–ATK ve JavaFX AT-SPI keşfi henüz doğrulanmadı. [Linux pencere günlüğü](../.evidence/linux-fixture-window-smoke.log) · [JavaFX kurulumu](offline_setup.md#isteğe-bağlı-javafx-örneği)
- Python 3.6.8, Windows Python 3.11 ve Ubuntu WSL’de 28 birim test geçti. Linux iç sekme normalizasyonu, görünür Windows masaüstü testinden ayrı olarak sentetik AT-SPI satırlarıyla sınandı.

CentOS Linux 8 test VM’sinde kullanıcının paylaştığı işlem kaydı, çevrimiçi RPM kurulumunun tamamlandığını ve Python 3.6.8’in PyQt5, gi ve PyAT-SPI modüllerini yüklediğini gösteriyor. Aynı oturumda AT-SPI zaman aşımına uğradı. Canlı keşfi grafik oturumunu açan kullanıcıyla ayrıca doğrulayın. Hazırlık betiği artık yerel kaynakla başlar ve çevrimiçi depo aramasına geçmeden önce onay ister. `--check` ağ ve kurulum kullanmaz.

Ubuntu WSL’de betiğin kaynak ve arşiv kopyaları, eksik modül uyarısı ve erişilebilirlik veri yolu teşhisi kontrol edildi. Taklit Yum, HTTPS ve oturum servisleriyle yerel RPM, önbellek, çevrimiçi onay ve ret, erişim yok ve salt teşhis yolları sınandı. RHEL’de RPM işlemi ve hedef grafik oturumlarında canlı keşif doğrulaması bekliyor. [Linux hazırlık adımları](offline_setup.md)

1. RHEL 8.10 ve CentOS üzerinde Qt başlangıcını, AT-SPI erişimini ve her Java/GTK örneğini ayrı doğrulayın. Bir köprü bulunmadığında bunu desteklenmeyen özellikten ayırın.
2. Standart AWT için kapsamı genişletirken uygulama değişikliğini ve erişilebilirlik değerini bir sentetik örnek üzerinde bağımsız gözlemlerle test edin. AWT yazma kanalı henüz yok. Özel çizim, tam piksel görünümü ve bir öğenin başka pencereyle kapanması erişilebilirlik verisinden kesin çıkarılamaz.
3. Yeni arayüz metinlerini aynı değişiklikte Türkçe ve İngilizce güncelleyin. Ham erişilebilirlik verileri, katalog adları ve kullanıcı açıklamaları kaynak dilde kalır.

