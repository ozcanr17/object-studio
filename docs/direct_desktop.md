# Başlatıcısız masaüstü laboratuvarı

Object Studio’yu normal şekilde açın. Sentetik hedefi ayrı bir terminalden doğrudan Python veya Java ile başlatın. Hedef penceresinde **Canlı Tarama** veya **Tıklayarak Seç** kullanın. Pencerenin ve Inspector’ın aynı grafik oturumunda çalışması gerekir. Hedef için Object Studio başlatıcı kaydı, model dosyası veya işlem kanalı gerekmez.

Doğrudan tarama, aynı proje dizinindeki doğrulanabilen sentetik girişlerle sınırlıdır. Bir pencere başlığının benzemesi tek başına yeterli sayılmaz. Aşağıdaki komutları bu özelliği içeren kaynak ağacı veya paket içinde çalıştırın.

## Windows x64

Paketin kökünde PowerShell açın. Kaynak ağacında çalışma ortamı ve örnek JAR’ları hazır olmalıdır. Kullanıyorsanız aşağıdaki `.runtime` yollarını kendi çalışma ortamınızla değiştirin. Qt komutu tam dosya yolu kullanır.

```powershell
$root = (Get-Location).Path
$env:PYTHONPATH = Join-Path $root '.runtime/qt'
$python = Join-Path $root '.runtime/python/python.exe'
$java = Join-Path $root '.runtime/java/bin/java.exe'
$fx = Join-Path $root '.runtime/javafx/lib'
$fxJar = Join-Path $root '.runtime/javafx/playground.jar'
$jar = Join-Path $root 'playground/java/build/playground.jar'
$jab = '-Djavax.accessibility.assistive_technologies=com.sun.java.accessibility.AccessBridge'

# Denemek istediğiniz hedef için ilgili satırı çalıştırın.
& $python (Join-Path $root 'playground/qt/playground.py')
& $java --module-path $fx --add-modules javafx.controls -cp $fxJar FxPlayground
& $java $jab -cp $jar Playground
& $java $jab -cp $jar AwtPlayground
```

Kaynak ağacında JavaFX JAR’ı `playground/java/build/fx-playground.jar` yolunda olabilir. Qt ve standart JavaFX UI Automation kullanır. Swing ve AWT için hedef Java sürecinde Java Access Bridge etkin olmalı ve kullanılan Java dağıtımı 64 bit köprü DLL’sini içermelidir.

## CentOS, X11 ve AT-SPI

Aşağıdaki komutlar hedefin grafik oturumunda çalıştırılır. Uygun Python ve sistem paketleri için [Linux ortam denetimine](offline_setup.md) bakın.

```bash
QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1 /usr/bin/python3.6 "$PWD/playground/qt/playground.py"
```

Swing ve AWT için aynı oturumda uyumlu Java ATK Wrapper ve Java 11 kullanın. `jdk` ve `atk` dizinlerini kurulumunuza göre ayarlayın.

```bash
jdk=/yol/jdk-11
atk=/yol/java-atk-wrapper
jar="$PWD/playground/java/build/playground.jar"
main=Playground # AWT için AwtPlayground
LD_LIBRARY_PATH="$atk:${LD_LIBRARY_PATH:-}" \
  "$jdk/bin/java" \
  -Djavax.accessibility.assistive_technologies=org.GNOME.Accessibility.AtkWrapper \
  "-Djava.library.path=$atk" \
  -cp "$jar:$atk/java-atk-wrapper.jar" "$main"
```

CentOS’ta JavaFX nesnelerini taramak için [AccessibleFxLab komutunu](linux_sessions.md#javafx-için-iki-ayrı-sonuç) kullanın. Bu örnek, JavaFX denetimlerinin bir bölümünü JFXPanel ve Java ATK Wrapper ile AT-SPI’ye sunar. Aynı ortamda standart `FxPlayground` yalnızca pencereyi yayımladı.

## Masaüstü doğrulaması

İlk ekrandaki `Name` alanı her hedefte `Sample` olarak okundu. Canlı Tarama ve Tıklayarak Seç her satırda ayrı sınandı. Sayılar ilk taramada pencere dışında gözlenen kayıtları içerir. Bir sağlayıcının oluşturduğu yardımcı etiketler veya erişilebilirlik düğümleri sayıya dahil olabilir.

| Hedef | Windows x64 (26300) | CentOS 8.0.1905 x64 (X11) |
|---|---|---|
| Qt | UI Automation · 17 kayıt | AT-SPI · 39 kayıt |
| Swing | Java Access Bridge · 41 kayıt | AT-SPI · 41 kayıt |
| AWT | Java Access Bridge · 6 kayıt | AT-SPI · 6 kayıt |
| JavaFX | Standart JavaFX, UI Automation · 25 kayıt | AccessibleFxLab, AT-SPI · 9 kayıt. Standart JavaFX yalnız pencere |

Java denemelerinde Temurin 11.0.33.1 ve JavaFX denemelerinde OpenJFX 11.0.2 kullanıldı. Doğrudan başlattığınız hedefin PID’siyle `python -m tests.direct_desktop javafx <PID>` komutunu çalıştırarak başarılı yolu tekrarlayabilirsiniz. Qt, Swing ve AWT için `javafx` yerine `qt`, `swing` veya `awt` yazın. Test gerçek fare girdisi gönderdiği için deneme boyunca ilgili masaüstünü boş bırakın.

0.1.2 geliştirme testinde her hedefte en az iki tur okuma, rapordaki tekil seçici filtresi ve rapordan `Name` nesnesinin özelliklerine geçiş de doğrulandı. Raporun toplamına pencere de dahildir. `--evidence <klasör>` seçeneğiyle rapor ve Inspector görüntülerini kaydedebilirsiniz.

## Nesne işlemleri ve hata geri bildirimi

### Standart JavaFX ve CentOS

CentOS 8 X11 üzerinde Temurin 11.0.33.1 / JavaFX 11.0.2 ve Temurin 25.0.5.1 / JavaFX 25.0.2 kombinasyonlarında standart envanter laboratuvarının pencere düğümü görüldü. Her kombinasyonda Java ATK Wrapper ile ve onsuz 12’şer AT-SPI gözlemi yapıldı. Dört koşulda da pencerenin alt nesne sayısı sıfırdı. GTK’nin sunduğu pencere bilgisinden JavaFX sahne ağacı elde edilemedi. JavaFX 25 için GTK sürüm gereksinimi ve erişilebilirlik kapsamı ayrı konulardır. [OpenJFX 25 sürüm notları](https://github.com/openjdk/jfx/blob/master/doc-files/release-notes-25.md) · [Oracle JavaFX 25.0.2 erişilebilirlik raporu](https://www.oracle.com/sa/corporate/accessibility/templates/t2-18894.html)

Projeye ait Preloader, laboratuvar JVM’sinin başlangıcında yüklenir ve sahneye JavaFX’in `Window.getWindows()` API’si üzerinden ulaşır. İki sürümde aynı laboratuvar JAR’ı ile kullanıldı. JAR’ın özeti testten önce ve sonra eşleşti. AT-SPI kapalıyken canlı tarama, tıklayarak seçim, iç sekmeler, liste ve tablo, ağaç seçimi ve Apply doğrulaması geçti. JavaFX örneğini bu modda `bash open-javafx.sh --preloader` ile başlatın. Önceden açılmış standart bir JavaFX penceresi için Linux’ta bu mod kullanılabilir hâle gelmez. AccessibleFxLab ayrı bir erişilebilirlik uyarlamasıdır. [JavaFX Window API](https://openjfx.io/javadoc/25/javafx.graphics/javafx/stage/Window.html) · [Başlatma ayrıntıları](offline_setup.md#inspector-ile-javafx-preloader)

- **Windows UI Automation** sağlayıcının yayımladığı Value, RangeValue, Toggle, Invoke ve Selection örüntülerine göre işlemleri açar. Standart JavaFX, `IsOffscreen` bilgisini yayımlamadığında bu alan belirsiz kalır. İşleme izin vermek için nesnenin güncel sınırı aynı doğrulanmış pencerenin içinde olmalıdır.
- **Windows Java Access Bridge** düzenlenebilir Swing metin alanlarına yazabilir ve köprünün bildirdiği tıklama işlemini çağırabilir. AWT’nin standart metin bağlamı bu yazma yolunu sunmadığı için AWT yazma düğmesi gösterilmez.
- **Linux AT-SPI** EditableText, doğrulanmış Action, Value ve Selection arayüzlerine göre çalışır. Açılır listenin aranan öğesi yalnızca doğrulanmış ve tekil bir alt nesne olarak yayımlanıyorsa seçilir.
- İşlem öncesinde güncel seçici çözülür. Metin, seçim, sayı ve işaret durumu işlemden sonra yeniden okunur. Bir düğme tıklamasında sağlayıcının çağrıyı kabul etmesi, hedefin iş sonucunu kanıtlamaz. Bunun için ilgili durum nesnesini ayrıca **Kontrol** ile sınayın.
- Pencere doğrulaması, tarama, okuma ve işlem hataları ayrı başlıklarla görünür. Ayrıntı panelinde geri bildirim ve **İşlem Geçmişi** kaydı vardır. Kaybolan ve çoklu eşleşen nesneler ayrı bildirilir. İşlem zaman aşımında yeniden denemeden önce güncel değeri okuyun.

Canlı işlemleri de sınamak için `tests.direct_desktop` komutuna `--actions` ekleyin. Test metni değiştirir, temizler ve eski değerine döndürür. Onay kutusunu iki yönde kontrol eder ve Apply sonrası durum alanını okur. Qt’de liste ve sayısal aralık kontrolü de vardır. Sağlayıcının yayımlamadığı işlemler `UNAVAILABLE` olarak raporlanır.
