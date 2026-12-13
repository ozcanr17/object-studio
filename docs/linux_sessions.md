# Linux’ta menü, kullanıcı ve tarama oturumu

## Hangi hesaptan açmalıyım?

Menüden başlattığınız laboratuvar penceresi normal masaüstü kullanıcısına aitse Object Studio’yu da **o masaüstünde, aynı kullanıcıyla** çalıştırın. Yönetim için ayrı terminaliniz root olarak kalabilir. O terminalde `su` kullanmanız, menüden daha sonra açacağınız uygulamanın kullanıcısını değiştirmez. Açık bir pencerenin sahibi de değişmez.

| Durum | Yapılacak işlem |
| --- | --- |
| Hedef normal kullanıcının menüsünden açıldı | Aynı masaüstünde yeni bir terminal açın. `id -un` ile hesabı doğrulayın. Proje klasöründe `bash start.sh` çalıştırın. |
| Terminalde `su` yaptınız, hedef normal hesapta | Yeni bir masaüstü terminali kullanın veya yalnızca `su` ile açtığınız kabuktan `exit` ile çıkın. Kullanıcıyı tekrar kontrol edin. |
| Hedef ve Inspector root olacak | Kurumun izin verdiği root grafik oturumunu veya aşağıdaki ortak X11 test oturumunu kullanın. Bağımsız hedefi ve Inspector’ı aynı kabuktan başlatın. |
| UID aynı ama farklı masaüstleri veya ayrı özel oturumlar var | İki süreci aynı grafik oturumunda ve aynı AT-SPI veri yolunda yeniden başlatın. Bir terminalde oluşturulan özel oturumu diğer terminal kendiliğinden devralmaz. |
| Kullanıcılar farklı kalmak zorunda | Her hesapta kendi laboratuvarı için ayrı Inspector çalıştırın. Hesaplar arası canlı tarama desteklenmez. Yetkili katalog aktarımı kaydedilmiş veriyi taşır, canlı işlem yetkisi vermez. |

Object Studio bağımsız Linux laboratuvarında etkin kullanıcı kimliğini (UID) denetler. X11 pencereyi ekranda bulur, AT-SPI erişilebilir nesneleri ayrı bir veri yolunda yayımlar. İki tarafta da `DISPLAY=:0` görmek veya root olmak bu veri yolunun ortak olduğunu kanıtlamaz. Ayrıca yalnız projenin doğrulanabilen sentetik süreçleri desteklenir. Bir menü girdisi eklemek bu kapsamı değiştirmez.

## Menüden kendiniz çalıştırırken

- Komut olarak `/bin/bash "/mnt/hgfs/object_studio/start.sh"` kullanabilirsiniz. Dosya başka bir yerdeyse gerçek **mutlak yolu** yazın. Çalışma klasörü aynı proje kökü olabilir. `start.sh` kendi dizinine geçer.
- Menü girdisi grafik oturumunun hesabıyla çalışsın. Parola, `su`, `sudo`, başka kullanıcının D-Bus adresi veya X11 yetki bilgisi eklemeyin. Terminalinizdeki geçici `export` ayarları menüye otomatik geçmez.
- İlk denemeyi terminalden yapın. VMware paylaşımının bağlı, kaynakların güvenilir ve okunabilir olduğunu doğrulayın. Root ile başlatılacak kodu başka hesapların değiştiremediği güvenilir bir kurulum dizininde tutun. Paylaşılan geliştirme yolu yalnız laboratuvar örneğidir.
- Kullanıcıya özel çalışma ortamı varsayılan olarak `$HOME/.local/share/object-studio/Object-Studio/.runtime` altında aranır. Root ve masaüstü kullanıcısının `HOME` değerleri farklı olabilir. Tam arşivden çalışırken proje içindeki `.runtime` da kullanılabilir. [Kurulum ve arşiv yerleşimi](offline_setup.md)
- Proje herhangi bir menü girdisi oluşturmaz. Başlatıcıda yapılan bir seçim mevcut başka bir süreci farklı hesaba taşımaz.

## Ön kontrol

VMware kullanıyorsanız önce Linux tarafındaki paylaşımın görüldüğünü doğrulayın. Aşağıdaki dizin paylaşım adı `object_studio` ise geçerlidir. Kurulu bir Linux arşivi kullanıyorsanız doğrudan onun `Object-Studio` dizinine geçin.

```bash
ls -ld /mnt/hgfs/object_studio /mnt/hgfs/object_studio/start.sh
cd /mnt/hgfs/object_studio
```

Dizin bulunamıyorsa önce VMware Shared Folders ayarındaki paylaşım adını ve Linux bağlama noktasını kontrol edin. Bu durumda henüz tarama başlamamıştır. Başka bir dizinde kurulum komutlarını çalıştırmayın. Paylaşım üzerinden okunan dosyalarla yerel arşiv ayrı kopyalardır. Python kaynağı değiştiğinde uygulamayı yeniden açın.

Aşağıdaki komutları Inspector’ı çalıştıracak hesapta, proje kökünde çalıştırın. `--check` tanı içindir. Paket kurmaz.

```bash
id -un
id -u
printf 'HOME=%s  DISPLAY=%s  Oturum=%s\n' "$HOME" "${DISPLAY:-yok}" "${XDG_SESSION_TYPE:-bilinmiyor}"
bash setup-linux.sh --check
```

Kendi laboratuvar sürecinizin PID’si biliniyorsa örneğin `ps -o user=,uid=,pid=,comm= -p 1234` ile sahibini karşılaştırın. 1234 yerine gerçek PID’yi yazın. Başlatıcının kabuk süreciyle pencereyi oluşturan Python veya Java süreci farklı olabilir. PID her açılışta değişebilir. Aşağıdaki doğrudan başlatma komutlarında `$!` o anda başlatılan süreci verir.

## Root ile ortak X11 laboratuvar oturumu

Zaten çalışan root testiniz varsa değiştirmeyin. Aşağıdaki yol, yetkili X11 terminalinde root olarak çalışırken ortak kullanıcı veri yolu bulunmadığında bağımsız testler içindir. Önce `id -u` çıktısının 0 olduğunu ve mevcut hesabın bu X11 ekranında pencere açabildiğini doğrulayın. Wayland’da bu prosedürü kullanmayın. Grafik yetkisi yoksa ilgili hesabın yetkili masaüstü oturumunu kullanın.

```bash
source tools/linux-runtime.sh
export OBJECT_STUDIO_RUNTIME_DIR="$(studio_runtime "$PWD")"
studio_run_private_session "$PWD" /bin/bash --noprofile --norc
```

Açılan alt kabuğun içinde kalın. Yardımcı, mevcut X11 ekranında geçici D-Bus ve AT-SPI oturumu başlatır. Bunun için `dbus-run-session`, `gdbus` ve `at-spi2-core` gerekir. **Bu komutu hedef ve Inspector için iki kez çalıştırmayın.** Daha önce menüden açılmış bir süreç bu yeni oturuma geçmez. `start.sh` da devralınan kullanıcı oturumu geçersizse ayrı oturum başlatabilir. Bu yüzden tek başına açılabilmesi bağımsız hedefi okuyabildiği anlamına gelmez.

## Aynı kabuktan bağımsız deneme

Normal kullanıcıda doğrudan masaüstü terminalinde, root için gerekiyorsa yukarıdaki alt kabukta çalışın. Komutlar CentOS laboratuvarındaki Python 3.6 yolunu kullanır. Başka bir yorumlayıcı seçiyorsanız üç içe aktarma da onda çalışmalıdır.

```bash
export OBJECT_STUDIO_PYTHON=/usr/bin/python3.6
"$OBJECT_STUDIO_PYTHON" -c 'import PyQt5.QtWidgets, gi, pyatspi'
QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1 "$OBJECT_STUDIO_PYTHON" playground/qt/playground.py &
QT_PID=$!
bash start.sh &
```

**Canlı Tarama** veya **Tıklayarak Seç** düğmesine basıp laboratuvar penceresinin açıkta kalan iç kısmına tıklayın. **Canlı · Linux AT-SPI** kaynağını ve nesneleri kontrol edin. JavaFX için aşağıdaki yöntemi aynı kabukta kullanın. Inspector kapalıyken betik denemeleri için [SikuliX ve Python](sikulix_automation.md#bağımsız-linux-laboratuvarı) bölümüne geçin. Test bittiğinde uygulamaları kendi pencerelerinden kapatın. Özel kabuk açtıysanız sonunda `exit` yazın. Bu oturumun veri yolu da kapanır.

### JavaFX için iki ayrı sonuç

`bash open-javafx.sh` ile açılan kayıtlı laboratuvar kendi sentetik modelini sunar. Bu kaynaktaki başarı, JavaFX’in tek başına AT-SPI alt nesneleri sunduğunu göstermez. CentOS’ta standart OpenJFX 11 ve 25 testinde model kapatılınca yalnız pencere görüldü.

Doğrudan deneme için projenin **AccessibleFxLab** sınıfı gerekir. Bu sınıf JavaFX sahnesini [JFXPanel](https://openjfx.io/javadoc/11/javafx.swing/javafx/embed/swing/JFXPanel.html) içinde çalıştırır. Uygulama kendi desteklenen denetimlerini [Java ATK Wrapper](https://github.com/GNOME/java-atk-wrapper) üzerinden AT-SPI’ye sunar. Özel işlem veya model dosyası kullanmaz. Bu, uygulama tarafında yapılan bir uyarlamadır. Katman yalnız etkin sayfadaki desteklenen metin, etiket ve düğme ailesini sunar. Liste, tablo, tarih, kaydırıcı ve özel çizim kapsamı bu yolda doğrulanmadı.

Tam JDK 11, OpenJFX 11 SDK, güncel proje JAR’ı ve uyumlu Linux Java ATK Wrapper gereklidir. Arşivdeki küçük Java çalışma ortamının yeterli olduğunu varsaymayın. Tam JDK ve köprü ayrıca sağlanır. Aşağıda `/yol/tam-jdk-11` değerini gerçek dizinle değiştirin. Wrapper klasöründe `java-atk-wrapper.jar` ve `libatk-wrapper.so` bulunmalıdır. Modül kontrolü sonuç vermiyorsa devam etmeyin.

```bash
source tools/linux-runtime.sh
export OBJECT_STUDIO_RUNTIME_DIR="$(studio_runtime "$PWD")"
jdk=/yol/tam-jdk-11
atk="${OBJECT_STUDIO_JAVA_ATK_DIR:-$PWD/.tools/java-atk/lib}"
fx="${OBJECT_STUDIO_JAVAFX_LIB:-$OBJECT_STUDIO_RUNTIME_DIR/javafx/lib}"
lab="$PWD/playground/java/build/fx-playground.jar"
[[ -f "$lab" ]] || lab="$PWD/.runtime/javafx/playground.jar"
"$jdk/bin/java" --list-modules | grep '^jdk.unsupported.desktop@'
"$jdk/bin/jar" tf "$lab" | grep '^AccessibleFxLab.class$'
```

İki satırda da sonuç varsa aynı terminalde çalıştırın. `NO_AT_BRIDGE` yalnız bu süreçte GTK ile Java köprüsünün aynı anda devreye girmesini önlemek için kullanılır. Diğer uygulamaların ortamını değiştirmeyin.

```bash
NO_AT_BRIDGE=1 LD_LIBRARY_PATH="$atk:${LD_LIBRARY_PATH:-}" \
  "$jdk/bin/java" -Djavax.accessibility.assistive_technologies=org.GNOME.Accessibility.AtkWrapper \
  -Djava.library.path="$atk:$fx" --module-path "$fx" --add-modules javafx.controls,javafx.swing \
  -cp "$lab:$atk/java-atk-wrapper.jar" AccessibleFxLab &
FX_PID=$!
```

## Sorunu ayırın

| Belirti | İzlenecek yol |
| --- | --- |
| Pencere başka kullanıcıya ait | Hedefi açan masaüstü kullanıcısının terminalinde Inspector’ı açın. |
| Pencere görünür ama AT-SPI bulamıyor | Hesabı ve ortak oturumu doğrulayın. `--check` çıktısında PyAT-SPI ve veri yolu durumunu kontrol edin. Aynı kabuktan tekrar deneyin. |
| Yalnız pencere okunabildi | Sağlayıcı alt nesne sunmuyor olabilir. Önce yukarıdaki doğrudan Qt testiyle oturumu, sonra JavaFX köprüsünü ayrı sınayın. |
| Uygulama doğrulanamadı | Aynı proje kopyasının desteklenen komutunu kullanın. Başlık ve PID tek başına yeterli değildir. |
| Tıklama başka pencereye gidiyor | Hedefi öne alın, Inspector’la örtüşmeyen görünen bir denetime tıklayın. |
| Okunuyor ama değiştirilemiyor | Nesne görünür ve etkin olmalı. Sağlayıcı yazma veya eylem arayüzünü de sunmalı. Salt okunur alanda yazma beklemeyin. |
| JavaFX açılmadan modül hatası veriyor | Tam JDK ve uygun SDK’yı doğrulayın. Denenen Java 25 paketinde `jdk.unsupported.desktop` eksikti. Bu sonuç tüm JDK 25 dağıtımları için genellenemez. |

Oturum sorununu çözmek için X11 izinlerini genişletmeyin veya başka hesabın oturum bilgilerini kopyalamayın. Tanı paylaşırken parola, çerez ve veri yolu adreslerini kaydetmeyin.
