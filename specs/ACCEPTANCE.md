# Kabul kriterleri ve test planı

Her kriter için PASS / FAIL / BLOCKED / NOT RUN, kanıt ve çalıştırılan komut kaydedilir. GUI testleri gerçekten GUI açılmadan PASS olmaz. Mock veriden canlı erişim başarısı çıkarılmaz.

| ID | Kabul kriteri |
|---|---|
| ENV-01 | VM işletim sistemi, mimari, Python ve GUI paketleri doğrulandı. |
| ENV-02 | OS Python değiştirilmedi; onaysız sudo/paket kurulumu yok. |
| LAB-01 | Java 11 Swing fixture derleniyor, başlıyor ve resetleniyor. |
| LAB-02 | GTK fixture mevcutsa kaynak koddan çalışıyor. |
| LAB-03 | Java accessibility gerçekten gözlendi veya BLOCKED nedeni açıkça yazıldı. |
| GUI-01 | Türkçe ve İngilizce nesne ağacı ve tablosu gerçek masaüstünde açılıyor. Koyu tema, arama, tür filtresi, sıralama, Python adı düzenleme, isteğe bağlı ayrıntılar, araç ipuçları ve Yardım çalışıyor. |
| GUI-02 | 1280x720 ve mümkünse 4K/DPI davranışı doğrulandı; taşma/okunmaz metin yok. |
| GUI-03 | Uzun capture UI'ı kilitlemiyor; iptal ve hata durumu görünür. |
| CAP-01 | Yalnızca harness'ın başlattığı fixture seçilebiliyor. |
| CAP-02 | Canlı tarama, örneğin erişilebilirlik ağacında bulunan bileşenleri listeler. Tıklayarak Seç, tıklanan tek bileşeni ekler veya kaydını seçer. |
| CAP-03 | Live Capture sekme gezinimiyle yeni fixture nesnelerini topluyor, stop çalışıyor. |
| CAP-04 | Tekrar gezinim duplicate oluşturmaz; pencere/sekme kapsamı korunur. |
| CAP-05 | Hidden, disabled, not-yet-discovered ve unsupported ayrılır. |
| MOD-01 | Aynı label farklı pencerelerde/sekmede ayrı kayıttır. |
| MOD-02 | Unicode label ve çok kelimeli seçenekler bozulmaz. |
| MOD-03 | Bilinmeyen renk/state bilgisi false veya gerçek değer gibi sunulmaz. |
| MOD-04 | Geçici nesne kimliği kalıcı alias olarak kullanılmaz. |
| EXP-01 | Seçim, pencere ve tüm katalog için önizleme çalışır. |
| EXP-02 | `<proje>_objects.sikuli/<proje>_objects.py`, Python 2.7 uyumlu bir veri modülüdür. |
| EXP-07 | Temel alanlar varsayılandır. Renk gözleminin değeri, kaynağı ve durumu korunur. Yaklaşık renk ailesi yalnız okunan bir renk için yazılır. Temel ve tam çıktılar yeniden açılır. Seçimli dışa aktarmada arama ve onay kutuları ile seçilen anahtarlar özgün sözlük yapısında yazılır. Alan ipucu arayüz dilinde gösterilir. Seçimli çıktı veri modülüdür. |
| GUI-06 | Kaydırma davranışı kanıtlanan açılır listeler ayrı bir katalog türü olarak filtrelenebilir. Teknik seçici ve canlı seçim işlemleri uyumlu kalır. |
| GUI-07 | Katalog uyarıları tür bazında filtrelenebilir. Önizlemede yalnızca kapsama giren kayıtların uyarıları listelenir. İlgili satıra geçildiğinde çakışan bir seçiciyle canlı işlem başlatılmaz. Eski katalogdaki özgün veri korunur. |
| EXP-03 | Eksik alias ve seçici belirsizliği veri modülünde korunur. Aynı ada sahip kayıtlar birbirini silmez. |
| EXP-04 | Elle yazılmış kod korunur; değişiklik önizleme, onay ve yedek vardır. |
| EXP-05 | Aynı katalogdan tekrar export deterministiktir. |
| EXP-06 | Söylenen ve gözlenen sağlayıcı alanları, özgün etiket, etiket ilişkisi, kimlik adayları, seçici, yol, adres ve değerler yeniden açılan katalogda korunur. |
| GUI-04 | Etiket ilişkisi kaynağıyla saklanır. Göster, açık Qt veya Swing penceresinde kayıtlı sekme yolunu açıp tekil ve görünür eşleşmeyi ayarlanabilir süreyle işaretler. |
| GUI-08 | Eksik kaynak etiketi ve Python adı ayrı uyarılar üretir. Ad Öner yalnızca gereksinim olduğunda görünür. Öneri kaynak etiketi ve seçiciyi değiştirmeden katalog adını tamamlar. |
| EXP-08 | Yeniden açılan yönetilen Python kataloğu veya JSON katalog Ctrl+S ile özgün dosyasına kaydedilebilir. Önceki sürüm yedeklenir ve dış değişiklik denetlenir. |
| GUI-05 | Başlangıç kataloğu referans alınabilir veya dosyadan açılabilir. Tekil eşleşen bilinen özelliklerin önceki ve sonraki değerleri görüntülenir ve JSON olarak kopyalanır. |
| CAP-06 | Qt geometri örneği kendi çizim yüzeyinden renk örnekleri verir. Canlı renk değişikliği ve sıfırlama gözlemlenir. Çizilen şekiller ayrı erişilebilir nesne olarak gösterilmez. |
| LAB-04 | Combo, textbox, radio, checkbox, list, table, validation ve canvas davranışları sentetik fixture testlerinde doğrulanır. |
| RUN-01 | Python uygulaması derleme olmadan kaynak koddan başlatılır. |
| RUN-02 | Çalışma zamanında internet, CDN, harici AI veya telemetri gerektirmez. Kaydedilmiş katalog örnek uygulama açılmadan tabloda incelenebilir. |
| DOC-01 | README, environment, architecture, roadmap, offline_setup ve handoff güncel. |

## Test sırası
1. Unit: alias normalization, JSON round-trip, duplicate kontrolü, scope, export preview/diff, atomik yazım, collision.
2. Integration: yalnızca sentetik fixture keşfi; Java/GTK backend destek matrisi ve capability sonuçları. Erişilebilirlik yoksa BLOCKED.
3. GUI: seçme, scan, live capture, filtre, çoklu seçim, export preview, tema ve pencere boyutu; gerçek ekran gözlemi.
4. Offline smoke: ağ bağlantısına ihtiyaç olmadan uygulama açılır ve sentetik örnek katalog dışa aktarılır.

## Ek çapraz platform kriterleri
| ID | Kabul kriteri |
|---|---|
| WIN-01 | Windows gerçek Qt UI ve Java fixture açılıyor; gerçek GUI kullanımı kanıtlandı. |
| WIN-02 | Windows Qt ve Java fixture erişim desteği ayrı ayrı doğrulandı veya BLOCKED. |
| LNX-01 | RHEL/CentOS ev VM'de aynı kaynak ağacı başlatıldı ve Qt UI gözlemlendi. |
| LNX-02 | Linux Qt/Swing/GTK fixture desteği ayrı ayrı doğrulandı veya BLOCKED. |
| LNX-03 | Qt, JavaFX, AWT ve Swing için Linux denetimi gerçek AT-SPI kaynağını ve alan kaynaklarını kaydeder. Yalnız pencere yayımlayan sağlayıcı `window_only` olarak kayda geçer. |
| XPL-01 | Python 3.6 ve 3.11 kaynak uyumluluğu ayrı test edildi; OS Python değiştirilmedi. |
| XPL-02 | Her platforma özgü kurulum/başlatma ve offline manifestler mevcut. |
| XPL-03 | Ortak sentetik katalog, Unicode, çakışma ve export çıktısı iki platformda tutarlı. |
| XPL-04 | Mock ve gerçek erişim açıkça ayrılıyor; platforma özgü import diğer OS'yi bozmuyor. |
| XPL-05 | Java fixture dışında proje build adımı gerektirmiyor. |

## Etiket, iç sekme ve seçenek adları

- Qt ve Swing sentetik örneklerinde Advanced › Profiles ve Advanced › Defaults ayrı dallarda görünür. Her dalda ilişkili Mode etiketi ile giriş alanı tek kayıt oluşturur. Seçici ve Python adı tam sekme yolunu içerir.
- Açılır listenin Python adı kapsam, `combobox` ve ilişkili etiketten oluşur. Seçenek adı listenin Python adına `_item_` ve seçenek metninden çıkarılan tanımlayıcıyı ekler. Özgün metin ayrı alanda korunur. Birden fazla kez görülen aynı seçenek metni tekil kabul edilmez.
- Qt ve Swing Validation örneğindeki Numeric Value alanında etiket ve girdi ipuçları ayrı gözlenir. Girdi ipucundaki kabul koşulu kaynak metin olarak kalır.

## Qt ve JavaFX hızlı masaüstü kontrolü

- Bağımsız başlatıcılardan açılan kayıtlı Qt ve JavaFX örnekleri Hedef pencere listesinde görünür. Tek Canlı Tarama denetimi, seçili örnek oturumunun açık ana ve ikincil pencerelerini birlikte gözler. JavaFX, platform arşivindeki SDK kitaplıkları ve hazır JAR ile çevrimdışı açılır. Yerel JavaFX modeli ile işletim sistemi erişilebilirlik kaynağı ayırt edilir.
- Kısa açılır liste ve kaydırılabilir açılır liste farklı tür adları kullanır. Kaydırılabilir örnekte son seçeneğe doğrudan ulaşılır. Onay kutusu, radyo düğmesi ve iki durumlu anahtar ayrı gösterilir. Kaydırıcı değer alır. Sayı alanına değer girilebilir ve oklarla değiştirilebilir.
- Apply doğrulaması düzenlenen değer ve uygulanan değeri ayırır. Süre sonunda eşleşme görülmezse zaman aşımı raporlanır.
- Ana ve iç sekmeler kataloğa kendi Python adlarıyla girer. Kullanıcı hedef örnekte elle sekme değiştirdikten sonra bilinen bir bileşenden işlem isteyebilir. Doğru sekmenin açıldığı ve ilgili seçicinin tekil olduğu doğrulanır.
- Göster, Qt ve JavaFX örneklerinde ilgili sekmeyi açar ve sarı çerçeveyi örneğin içinde çizer. Kapalı pencere ve belirsiz seçici için başarı bildirilmez.
- Düz etiket okunur. Anahtarın Boolean durumu, değişen ekran yazısı ve renkleri ayrı alınır. 10–100 doğrulama örneğinde geçersiz girdi, geçerli taslak ve Apply ile kabul edilen girdi renk ve durum olarak ayrılır. Geçersiz girdi son kabul edilen değeri değiştirmez.
- Pencere kök satırından başlık, son konum, boyut ve bilinen uygulama bilgileri okunur. Ayrıntılardan pencere veya sekme adını değiştirmek otomatik alt adları yeniler ve teknik seçiciyi korur. F1 yardımında desteklenen örnek türlerinin Python adları gösterilir.
- Kontrol, okunabilir alanı türe uygun girdiyle 2 saniyelik varsayılan süre içinde karşılaştırır. Açık ve kapalı sekme gözlenirken hedefte sekme değiştirilmez. Nesne seçimi beklerken çalışır. İptal ve yeni işlem eski kontrolü durdurur. Sonuç ve geçici uyarılar 5 saniye içinde gizlenir.
- Düzenleyicide Enter gönderir, Shift+Enter yeni satır ekler. Boş alana tıklamak metin seçimini ve düzenleyici odağını temizler. Pencerenin Python adı otomatik alt adların ortak ön ekidir.
