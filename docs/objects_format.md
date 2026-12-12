# Nesne dosyasının alanları

Object Studio seçilen kapsamı `<proje>_objects.sikuli/<proje>_objects.py` dosyasına yazar. Modülde veri olarak `OBJECTS` sözlüğü bulunur. `format`, `schema` ve `components` katalog sözleşmesini oluşturur. Modül UTF-8 ve Python 2.7 uyumludur. Object Studio yeniden açarken veriyi Python kodunu çalıştırmadan ayrıştırır.

Her bileşen, sol kenardan başlayan bir `python_adi = {...}` atamasıdır. Alanlar, iç içe sözlükler ve uzun listeler girintiyle birden çok satıra bölünür. Uzun metinler kayıpsız biçimde bitişik Unicode literallerine ayrılır. Python adı geçersiz, boş veya yinelenmişse atama `component_001` gibi ayrı bir değişken kullanır. `OBJECTS["components"]` bu değişkenleri dosya sonunda sırayla listeler. Katalog açma yordamı yalnızca tekil, önceden tanımlı literal atamaları çözer. Eski tek satırlık Python çıktıları, literal `OBJECTS` listeleri ve JSON katalogları da açılır.

Büyük kataloglar, Jython’un derleme sınırına uymak için girintili veriyi okunabilir metin parçalarında taşır. Dosya içe aktarıldığında `_OBJECT_DATA` bu parçaları sözlüklere dönüştürür. Object Studio yeniden açarken parçaları yine AST üzerinden veri olarak ayrıştırır.

**Alanları seç** çıktısında `format` değeri `object-studio-field-selection` olur. Örneğin `selected_fields=[["label"], ["properties", "options"]]` kapsamındaki kayıt `{"label": ..., "properties": {"options": ...}}` biçimindedir. Yol bölümleri ayrı saklanır. Bu sayede nokta içeren sağlayıcı anahtarlarının özgün adları korunur. Alan bir bileşende yoksa sözlüğe eklenmez. Seçilen özelliklerde bildirilen `status`, `source` ve varsa `value` birlikte korunur. Python adı seçilmezse değişkenler `component_001` gibi sıralı adlar alır. Bu dosya veri tüketicileri içindir. Object Studio’da katalog olarak geri açılacak dosya için **Tüm alanlar** kullanılır.

| Alan | Anlamı |
|---|---|
| `label` | Sağlayıcıdan okunan özgün erişilebilir ad. Boş olabilir. |
| `display_label` | Eski kataloglarda bulunan uyumluluk alanı. |
| `alias`, `description` | Kullanıcının düzenleyebildiği Python adı ve açıklama. |
| `fixture`, `window`, `tab`, `panel`, `role` | Örnek, pencere ve sekme yolu, gözlenen grup bağlamı ve ortak rol. |
| `locator` | Aramada kullanılabilecek bileşen kapsamı, rol ve erişilebilir ad. Sağlayıcı bir sentetik anahtar verirse `fixture_key` de bulunur. |
| `identity_candidates` | Anlık pencere görüntüsündeki kimlik adayları ve her adayın eşleşme sayısı. |
| `properties` | Ortak değerler ve durumlar. Uygun bileşenlerde seçenekler, seçimler, tablo başlıkları ve hücreleri. |
| `observation.address` | Son gözleme ait sıfır tabanlı ağaç yolu. UIA için çalışma kimliği, AT-SPI sunarsa nesne yolu da bulunur. |
| `observation.provider_properties` | Sağlayıcı alanları. UIA özellikleri ve örüntüleri, Java Access Bridge bağlam alanları ve ilişkileri veya AT-SPI nesne bilgileri burada yer alır. |
| `observation.ancestors`, `observation.caption`, `observation.option_nodes` | Ham hiyerarşi, varsa bileşene bağlanan etiket düğümü ve gözlenen seçenek düğümleri. |
| `observation.bounds`, `provider_bounds`, `focused`, `child_count` | Görünümde kullanılan ve sağlayıcının bildirdiği sınırlar, odak ve çocuk sayısı. Sınırlar `[x, y, genişlik, yükseklik]` biçimindedir. |
| `availability`, `ambiguous`, `observed_at`, `source` | Keşif durumu, eşleşme belirsizliği, UTC gözlem zamanı ve kaynak. |

`status` ile `value` birlikte değerlendirilir. `supported` durumunda boş metin, boş liste ve `False` geçerli değerlerdir. `unsupported` sağlayıcının alanı sunmadığını, `unavailable` okumanın tamamlanamadığını ve `unknown` bilginin doğrulanamadığını belirtir. Eski kayıtlarda veya farklı sağlayıcılarda bazı anahtarlar bulunmayabilir.

Qt geometri örneğindeki `properties.rendered_colors`, çizim yüzeyinin kendisinden örneklenen dört renk değerini ve ayrı kaynak bilgisini taşır. Şekiller bu veriyle erişilebilirlik düğümüne dönüşmez. Geçmiş bir kayıttaki renklerin o anda uygulanıp uygulanmadığını anlamak için görünür örneği tekrar okuyun.

Desteklenen `#RRGGBB` renklerde `foreground_family`, `background_family` ve `border_family` alanları, rengin yaklaşık Türkçe adını taşır. Hex değer ve özgün kaynağı kendi alanında durur. Renk ailesi görsel sınıflandırmadır. Etkinlik veya Apply durumu kendi kanıt alanlarından okunur.

Ağaç yolu, PID, pencere tutamacı, çalışma kimliği ve koordinatlar anlık teşhis verileridir. Tüketici pencere, sekme, grup ve rolü karşılaştırmalı, eşleşme tekilse kullanmalıdır. Kimlik adaylarını yeniden açılan örnek oturumlarında ölçün. Anlık tekil eşleşme, oturumlar arasında kararlılık kanıtı sağlamaz. Sağlayıcı ilişkisi varsa `caption_method` bunu belirtir. Yakınlık çıkarımı aynı kapsayıcıdaki tek bir alan çiftiyle sınırlıdır.

Windows UI Automation bildirilen özellikleri çalışma anında sorgular. Java Access Bridge ve AT-SPI farklı alan kümeleri sunar. Qt modelinden tamamlanan tablo ve liste değerlerinin kaynağı ayrıdır. Katalog, daha önce taranan gizli ve erişilemeyen kayıtları durumlarıyla saklar. Açılmamış veya erişilebilirlik ağacında temsil edilmeyen bileşenler için gözlem oluşmaz. [UI Automation özellikleri](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/ui-automation-properties-for-clients) · [AT-SPI nesne arayüzü](https://gnome.pages.gitlab.gnome.org/at-spi2-core/devel-docs/doc-org.a11y.atspi.Accessible.html)

Önizleme dosyayı yazmadan kapsamı gösterir. Yeniden kayıtta yönetilen veri bölümü güncellenir ve önceki içerik yedeklenir.
