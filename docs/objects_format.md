# Nesne dosyasının alanları

Object Studio seçilen kapsamı `<proje>_objects_lib.sikuli/<proje>_objects_lib.py` dosyasına yazar. Modülde veri olarak `OBJECTS` sözlüğü bulunur. `format`, `schema` ve `components` katalog sözleşmesini oluşturur. Modül UTF-8 ve Python 2.7 uyumludur. Object Studio yeniden açarken veriyi Python kodunu çalıştırmadan ayrıştırır.

Her bileşen, sol kenardan başlayan bir `python_adi = {...}` atamasıdır. Alanlar, iç içe sözlükler ve uzun listeler girintiyle birden çok satıra bölünür. Uzun metinler kayıpsız biçimde bitişik Unicode literallerine ayrılır. Python adı geçersiz, boş veya yinelenmişse atama `component_001` gibi ayrı bir değişken kullanır. `OBJECTS["components"]` bu değişkenleri dosya sonunda sırayla listeler. Katalog açma yordamı yalnızca tekil, önceden tanımlı literal atamaları çözer. Eski tek satırlık Python çıktıları, literal `OBJECTS` listeleri ve JSON katalogları da açılır.

Büyük kataloglar, Jython’un derleme sınırına uymak için girintili veriyi okunabilir metin parçalarında taşır. Dosya içe aktarıldığında `_OBJECT_DATA` bu parçaları sözlüklere dönüştürür. Object Studio yeniden açarken parçaları yine AST üzerinden veri olarak ayrıştırır.

**Temel alanlar** varsayılan katalog profilidir. `profile: "core"` ve `selected_fields` ile işaretlenir. Özgün etiket, Python adı, pencere, sekme, teknik seçici, kimlik adayları, anlık adres, değer ve durumlar dahil önceki 25 alan korunur. Altı renk alanı ve çizim örnekleriyle birlikte katalog etiketi de dahil profil 33 alan ve alan grubundan oluşur. Renk alanları `properties` altında `foreground`, `background`, `border` ve bunların `_family` karşılıklarıdır. Satırlar gözlenen ekran sırasıyla saklanır. Erişim sağlayıcısının tanımlamadığı alanlar için kimlik uydurulmaz. Pencere gözleminde tekil bir adayın yeniden başlatmada aynı kalacağı garanti edilmez.

Temel çıktı tam seçenek, hücre veya ham sağlayıcı listesini içermez. Canlı okuma ve seçim, kaydı yeniden eşleyip güncel değerleri alır. **Tüm alanlar** bu koleksiyonları da kapsar. Her iki profil de Object Studio’da katalog olarak açılır. Kataloğa seçim ve sıralama için gerekli yerel alanlar korunur. Bilinen kaydırılabilir açılır liste, `properties.control_variant.value = "comboboxlist"` olarak görünür ve teknik seçicideki `role = "combobox"` sabit kalır.

**Alanları seç** çıktısında `format` değeri `object-studio-field-selection` olur. Örneğin `selected_fields=[["label"], ["properties", "options"]]` kapsamındaki kayıt `{"label": ..., "properties": {"options": ...}}` biçimindedir. Yol bölümleri ayrı saklanır. Alan bir bileşende yoksa sözlüğe eklenmez. Seçilen özelliklerde `status`, `source` ve varsa `value` birlikte korunur. Python adı alanını kaldırmak yalnızca sözlüğün `alias` anahtarını kaldırır. Atamanın solunda geçerli ve tekil Python adı her profilde korunur. Canlı kontrollerde tam `locator` gerekir. Eski `_objects.py` katalogları da açılabilir. Bu modül veri tüketicileri içindir.

| Alan | Anlamı |
|---|---|
| `label` | Sağlayıcıdan okunan özgün erişilebilir ad. Boş olabilir. |
| `display_label` | Kaynak etiketi boşsa Ad Öner ile oluşturulan katalog etiketi. |
| `alias`, `description` | Kullanıcının düzenleyebildiği Python adı ve açıklama. |
| `fixture`, `window`, `tab`, `panel`, `role` | Örnek, pencere ve sekme yolu, gözlenen grup bağlamı ve ortak rol. |
| `locator` | Aramada kullanılabilecek bileşen kapsamı, rol ve erişilebilir ad. Sağlayıcı bir sentetik anahtar verirse `fixture_key` de bulunur. |
| `identity_candidates` | Her adayın değeri ve aynı gözlemdeki eşleşme sayıları. `matches_in_window_snapshot` pencere genelini, `matches_in_scope_snapshot` aynı örnek, pencere, sekme yolu ve grubu kapsar. Eski kayıtlarda ikinci sayı yoksa ilk sayı kullanılır. Tekillik yalnızca bu gözlem için geçerlidir. |
| `properties` | Ortak değerler ve durumlar. Uygun bileşenlerde seçenekler, seçimler, tablo başlıkları ve hücreleri. |
| `observation.address` | Son gözleme ait sıfır tabanlı ağaç yolu. UIA için çalışma kimliği, AT-SPI sunarsa nesne yolu da bulunur. |
| `observation.provider_properties` | Sağlayıcı alanları. UIA özellikleri ve örüntüleri, Java Access Bridge bağlam alanları ve ilişkileri veya AT-SPI nesne bilgileri burada yer alır. |
| `observation.ancestors`, `observation.caption`, `observation.option_nodes` | Ham hiyerarşi, varsa bileşene bağlanan etiket düğümü ve gözlenen seçenek düğümleri. |
| `observation.bounds`, `provider_bounds`, `focused`, `child_count` | Görünümde kullanılan ve sağlayıcının bildirdiği sınırlar, odak ve çocuk sayısı. Sınırlar `[x, y, genişlik, yükseklik]` biçimindedir. |
| `availability`, `ambiguous`, `observed_at`, `source` | Keşif durumu, eşleşme belirsizliği, UTC gözlem zamanı ve kaynak. |

`status` ile `value` birlikte değerlendirilir. `supported` durumunda boş metin, boş liste ve `False` geçerli değerlerdir. `unsupported` sağlayıcının alanı sunmadığını, `unavailable` okumanın tamamlanamadığını ve `unknown` bilginin doğrulanamadığını belirtir. Eski kayıtlarda veya farklı sağlayıcılarda bazı anahtarlar bulunmayabilir.

Qt geometri örneğindeki `properties.rendered_colors`, çizim yüzeyinin kendisinden örneklenen dört renk değerini ve ayrı kaynak bilgisini taşır. AWT örneğinde aynı alan, Background ve Circle noktalarındaki HEX kodlarını `AWT render buffer` kaynağıyla saklar. Şekiller bu veriyle erişilebilirlik düğümüne dönüşmez. Geçmiş bir kayıttaki renklerin o anda uygulanıp uygulanmadığını anlamak için görünür örneği tekrar okuyun.

Desteklenen `#RRGGBB` renklerde `foreground_family`, `background_family` ve `border_family` alanları, rengin yaklaşık İngilizce adını taşır. Hex değer ve özgün kaynağı kendi alanında durur. Renk okunamazsa gözlem durumu korunur ve renk ailesi bulunmaz. Renk ailesi görsel sınıflandırmadır. Etkinlik veya Apply durumu kendi kanıt alanlarından okunur.

Ağaç yolu, PID, pencere tutamacı, çalışma kimliği ve koordinatlar anlık teşhis verileridir. Tüketici pencere, sekme, grup ve rolü karşılaştırmalı, eşleşme tekilse kullanmalıdır. Kimlik adaylarını yeniden açılan örnek oturumlarında ölçün. Anlık tekil eşleşme, oturumlar arasında kararlılık kanıtı sağlamaz. Sağlayıcı ilişkisi varsa `caption_method` bunu belirtir. Yakınlık çıkarımı aynı kapsayıcıdaki tek bir alan çiftiyle sınırlıdır.

Windows UI Automation bildirilen özellikleri çalışma anında sorgular. Java Access Bridge ve AT-SPI farklı alan kümeleri sunar. Qt modelinden tamamlanan tablo ve liste değerlerinin kaynağı ayrıdır. Katalog, daha önce taranan gizli ve erişilemeyen kayıtları durumlarıyla saklar. Açılmamış veya erişilebilirlik ağacında temsil edilmeyen bileşenler için gözlem oluşmaz. [UI Automation özellikleri](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/ui-automation-properties-for-clients) · [AT-SPI nesne arayüzü](https://gnome.pages.gitlab.gnome.org/at-spi2-core/devel-docs/doc-org.a11y.atspi.Accessible.html)

Önizleme dosyayı yazmadan kapsamı gösterir. Yeniden kayıtta yönetilen veri bölümü güncellenir ve önceki içerik yedeklenir.

## İlişkili etiketler ve açılır liste seçenekleri

- Bir etiket tek bir giriş alanına bağlandığında bileşenin görünen adı ve varsayılan Python adı etiketten gelir. Özgün erişilebilir ad, seçici ve etiket gözlemi ayrı kalır. `tab` iç içe sekmelerde tam yolu taşır.
- Açılır liste ve kaydırılabilir varyantının adları sırasıyla `…_combobox_<etiket>` ve `…_comboboxlist_<etiket>` biçimindedir. Varyant teknik seçicinin `combobox` rolünü değiştirmez. Seçenekler örnek modelinde tam metinle doğrudan seçilir. Tam dışa aktarımda `properties.option_aliases` eşlemesi bulunur. **Alanları seç** ile bu eşleme bağımsız seçilebilir. Kısa seçenek adı ilk beş normalleştirilmiş sözcüğü kullanır. Çakışmada daha uzun metin veya özgün metinden türetilen sabit bir son ek kullanılır. Aynı özgün metne sahip birden fazla seçenek tekil kabul edilmez.
- Liste, tablo ve etiket adlarında tür etiketten önce gelir. Seçim düğmelerinde `_radio_button`, iki durumlu anahtarlarda `_switch_button` son eki kullanılır. Önceki otomatik adlar yeniden taramada güncellenir. El ile atanmış farklı adlar korunur.
- Sekmeler `tabitem` rolüyle ayrı kayıt olur. Örneğin `qt_settings_window_tab_appearance` ve `qt_settings_window_advanced_tab_profiles`. `tab` ve teknik seçicide sekmenin tam yolu kalır.
- `properties.caption_tooltip` etiketin açıklamasını, `properties.tooltip` bileşenin ipucunu taşır. Kabul edilen metin veya sayı biçimi tooltip içinde gelirse özgün dilde saklanır. İpucu metni doğrulanmış bir şekil veya aralık kuralına dönüştürülmez. Alanların kaynağı saklanır.
- Sağlayıcı birim seçicisinin hangi ölçüme ait olduğunu `properties.unit_for` ile bildirirse ölçümün adı `…_<ölçüm>_unit_button` biçiminde kullanılır. `javafx_settings_window_temperature_temperature_unit_button` JavaFX örneğidir. Sağlayıcının rolü ve teknik locator korunur. Ölçümdeki `measurement_unit` güncel birim, `unit_selector` ise seçicinin bildirilen etiketidir. Birim ilişkisi kanıtlanmadığında olağan tür adı geçerlidir.

## Pencere, anahtar ve girdi durumu

- `window` rolü özgün başlığı, son gözlenen sol üst konumu ve boyutu taşır. `Settings Window · Qt` için pencerenin Python adı ve otomatik alt adların ortak ön eki `qt_settings_window` olur. Tür öneki kullanan örnekler arasında `qt_settings_window_appearance_slider_preview_scale`, `qt_settings_window_appearance_date_delivery_date` ve `qt_settings_window_graphics_canvas_geometry_canvas` vardır. Katalogda görünen ad değiştirildiğinde kapsam ve otomatik alt adlar güncellenir. Teknik seçiciler ve özel Python adları korunur.
- `application_id` başlatılan sentetik örneğin sabit kimliğidir. Örneğin bildirdiği sürüm `app_version` alanına girer. `root_directory` örneğin yerel çalışma dizinidir ve **Alanları seç** ve **Tüm alanlar** kapsamındadır. Koordinatlar anlık gözlemdir ve kalıcı kimlikten ayrıdır.
- Pencere için `pid` başlatıcının gözlediği süreçtir. `window_id` ve `window_pid` pencereye ait doğrulanabilen anlık HWND/XID ve süreç bilgisini taşır. Bu alanlar **Alanları seç** ve **Tüm alanlar** ile saklanabilir. Bir pencere kimliği okunamazsa durum `unknown` kalır.
- Anahtarın Boolean durumu `selected`, üzerinde görünen değişken yazı `display_text` alanında saklanır. `foreground`, `background` ve `border` gözlenebildiğinde renk kodu ve renk ailesini taşır.
- Validation örneklerinde `value` taslağı, `applied_value` son kabul edilen değeri taşır. `validation_state` durumları `invalid`, `valid` ve `applied` olur. Örneğin bildirdiği `minimum` ve `maximum` doğrulama sınırlarını kaydeder. Renk görünümü doğrulama durumuna eşlik eder. Apply sonucu ayrı bir değer ve durum olarak okunur.
